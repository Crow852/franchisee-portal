from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.solicitacao_cliente import STATUS_LABELS, SolicitacaoCliente
from app.repositories.solicitacao_cliente import SolicitacaoClienteRepository
from app.schemas.solicitacao_cliente import (
    SolicitacaoClienteAlterarStatus,
    SolicitacaoClienteCreate,
    SolicitacaoClienteUpdate,
)
from app.services.auditoria import registrar_log

# Transições permitidas pelo admin (equipe CPE)
TRANSICOES_ADMIN: dict[str, list[str]] = {
    "rascunho": [],
    "enviado": ["em_analise"],
    "em_analise": ["aprovado", "recusado", "aguardando_correcao"],
    "aguardando_correcao": ["em_analise"],
    "aprovado": ["cadastrado"],
    "recusado": [],
    "cadastrado": [],
}


class SolicitacaoClienteService:

    @staticmethod
    def listar(
        db: Session,
        licenciada_id: int | None = None,
        status_filtro: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[dict]:
        solicitacoes = SolicitacaoClienteRepository.listar(
            db, licenciada_id, status_filtro, skip, limit
        )
        return [SolicitacaoClienteService._serializar(s) for s in solicitacoes]

    @staticmethod
    def buscar(
        db: Session,
        solicitacao_id: int,
        licenciada_id: int | None = None,
    ) -> dict:
        sol = SolicitacaoClienteRepository.buscar_por_id(db, solicitacao_id)
        if not sol:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Solicitação não encontrada")
        # Isolamento: licenciada só acessa suas próprias solicitações
        if licenciada_id is not None and sol.licenciada_id != licenciada_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")
        return SolicitacaoClienteService._serializar(sol)

    @staticmethod
    def criar(
        db: Session,
        dados: SolicitacaoClienteCreate,
        licenciada_id: int,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        sol = SolicitacaoCliente(
            licenciada_id=licenciada_id,
            status="rascunho",
            **dados.model_dump(),
        )
        sol = SolicitacaoClienteRepository.criar(db, sol)
        registrar_log(
            db, usuario_id, "criar", "solicitacoes_clientes",
            registro_id=sol.id,
            dados_novos={"licenciada_id": licenciada_id, **dados.model_dump(mode="json")},
            ip=ip,
        )
        return SolicitacaoClienteService._serializar(sol)

    @staticmethod
    def atualizar(
        db: Session,
        solicitacao_id: int,
        dados: SolicitacaoClienteUpdate,
        licenciada_id: int,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        """
        Licenciada pode editar campos e/ou enviar a solicitação.
        Edição permitida apenas quando status=rascunho ou aguardando_correcao.
        """
        sol = SolicitacaoClienteRepository.buscar_por_id(db, solicitacao_id)
        if not sol:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Solicitação não encontrada")
        # Isolamento: licenciada só edita as próprias solicitações
        if sol.licenciada_id != licenciada_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")
        # Só é possível editar em rascunho ou aguardando_correcao
        if sol.status not in ("rascunho", "aguardando_correcao"):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Não é possível editar uma solicitação com status '{sol.status}'",
            )

        payload = dados.model_dump(exclude_unset=True)
        dados_anteriores = {k: getattr(sol, k) for k in payload}

        # Trata mudança de status pelo licenciado (apenas rascunho/aguardando → enviado)
        novo_status = payload.pop("status", None)
        if novo_status is not None:
            if novo_status != "enviado":
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Licenciada só pode alterar status para 'enviado'",
                )
            sol.status = "enviado"

        for campo, valor in payload.items():
            setattr(sol, campo, valor)

        sol = SolicitacaoClienteRepository.atualizar(db, sol)
        registrar_log(
            db, usuario_id, "atualizar", "solicitacoes_clientes",
            registro_id=solicitacao_id,
            dados_anteriores=dados_anteriores,
            dados_novos={**payload, **({"status": "enviado"} if novo_status else {})},
            ip=ip,
        )
        return SolicitacaoClienteService._serializar(sol)

    @staticmethod
    def alterar_status(
        db: Session,
        solicitacao_id: int,
        dados: SolicitacaoClienteAlterarStatus,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        """Transição de status pelo admin, respeitando a máquina de estados."""
        sol = SolicitacaoClienteRepository.buscar_por_id(db, solicitacao_id)
        if not sol:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Solicitação não encontrada")

        permitidos = TRANSICOES_ADMIN.get(sol.status, [])
        if dados.status not in permitidos:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f"Transição inválida: '{sol.status}' → '{dados.status}'. "
                    f"Permitidas a partir de '{sol.status}': {permitidos or ['nenhuma']}"
                ),
            )

        status_anterior = sol.status
        sol.status = dados.status

        # Acumula observações com timestamp para manter histórico
        if dados.observacoes:
            obs = sol.observacoes or ""
            ts = datetime.utcnow().strftime("%d/%m/%Y %H:%M")
            sol.observacoes = f"{obs}\n[{ts}] {dados.observacoes}".strip()

        sol = SolicitacaoClienteRepository.atualizar(db, sol)
        registrar_log(
            db, usuario_id, "alterar_status", "solicitacoes_clientes",
            registro_id=solicitacao_id,
            dados_anteriores={"status": status_anterior},
            dados_novos={"status": dados.status},
            ip=ip,
        )
        return SolicitacaoClienteService._serializar(sol)

    @staticmethod
    def resumo_admin(db: Session) -> dict:
        return {
            "aguardando_analise": SolicitacaoClienteRepository.contar_aguardando_analise(db),
        }

    @staticmethod
    def resumo_portal(db: Session, licenciada_id: int) -> dict:
        return {
            "solicitacoes_pendentes": SolicitacaoClienteRepository.contar_pendentes_portal(db, licenciada_id),
        }

    @staticmethod
    def _serializar(sol: SolicitacaoCliente) -> dict:
        return {
            "id": sol.id,
            "licenciada_id": sol.licenciada_id,
            "licenciada_nome": sol.licenciada.nome if sol.licenciada else None,
            "razao_social": sol.razao_social,
            "nome_fantasia": sol.nome_fantasia,
            "cnpj_cpf": sol.cnpj_cpf,
            "inscricao_estadual": sol.inscricao_estadual,
            "endereco_completo": sol.endereco_completo,
            "email_financeiro": sol.email_financeiro,
            "email_fiscal": sol.email_fiscal,
            "telefone": sol.telefone,
            "responsavel": sol.responsavel,
            "vendedor": sol.vendedor,
            "tipo_operacao": sol.tipo_operacao,
            "produto_interesse": sol.produto_interesse,
            "documentos_necessarios": sol.documentos_necessarios,
            "observacoes": sol.observacoes,
            "status": sol.status,
            "status_label": STATUS_LABELS.get(sol.status, sol.status),
            "sankhya_id": sol.sankhya_id,
            "created_at": sol.created_at.isoformat(),
            "updated_at": sol.updated_at.isoformat(),
        }
