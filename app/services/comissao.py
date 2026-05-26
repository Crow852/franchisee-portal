import csv
import io
from datetime import datetime

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.comissao import Comissao
from app.repositories.comissao import ComissaoRepository
from app.schemas.comissao import ComissaoAlterarStatus, ComissaoCreate
from app.services.auditoria import registrar_log

# Máquina de estados: define quais transições são permitidas a partir de cada status
TRANSICOES_VALIDAS: dict[str, list[str]] = {
    "pendente": ["em_conferencia", "cancelada"],
    "em_conferencia": ["validada", "cancelada"],
    "validada": ["paga", "retida", "cancelada"],
    "paga": [],
    "retida": ["paga", "cancelada"],
    "cancelada": [],
}


class ComissaoService:

    @staticmethod
    def listar(
        db: Session,
        licenciada_id: int | None = None,
        status_filtro: str | None = None,
        periodo: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[dict]:
        comissoes = ComissaoRepository.listar(db, licenciada_id, status_filtro, periodo, skip, limit)
        return [ComissaoService._serializar(c) for c in comissoes]

    @staticmethod
    def buscar(db: Session, comissao_id: int, licenciada_id: int | None = None) -> dict:
        comissao = ComissaoRepository.buscar_por_id(db, comissao_id)
        if not comissao:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comissão não encontrada")
        # Isolamento: licenciada só acessa suas próprias comissões
        if licenciada_id is not None and comissao.licenciada_id != licenciada_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")
        return ComissaoService._serializar(comissao)

    @staticmethod
    def criar(
        db: Session,
        dados: ComissaoCreate,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        comissao = Comissao(**dados.model_dump())
        comissao = ComissaoRepository.criar(db, comissao)
        registrar_log(
            db, usuario_id, "criar", "comissoes",
            registro_id=comissao.id,
            dados_novos=dados.model_dump(mode="json"),
            ip=ip,
        )
        return ComissaoService._serializar(comissao)

    @staticmethod
    def alterar_status(
        db: Session,
        comissao_id: int,
        dados: ComissaoAlterarStatus,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        comissao = ComissaoRepository.buscar_por_id(db, comissao_id)
        if not comissao:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comissão não encontrada")

        transicoes_permitidas = TRANSICOES_VALIDAS.get(comissao.status, [])
        if dados.status not in transicoes_permitidas:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f"Transição inválida: '{comissao.status}' → '{dados.status}'. "
                    f"Transições permitidas a partir de '{comissao.status}': {transicoes_permitidas or ['nenhuma']}"
                ),
            )

        status_anterior = comissao.status
        comissao.status = dados.status

        # Acumula observações com timestamp para manter histórico
        if dados.observacoes:
            obs_existente = comissao.observacoes or ""
            ts = datetime.utcnow().strftime("%d/%m/%Y %H:%M")
            comissao.observacoes = f"{obs_existente}\n[{ts}] {dados.observacoes}".strip()

        # Define data de pagamento ao marcar como paga
        if dados.status == "paga":
            comissao.data_pagamento = dados.data_pagamento or datetime.utcnow()

        comissao = ComissaoRepository.atualizar(db, comissao)
        registrar_log(
            db, usuario_id, "alterar_status", "comissoes",
            registro_id=comissao_id,
            dados_anteriores={"status": status_anterior},
            dados_novos={"status": dados.status},
            ip=ip,
        )
        return ComissaoService._serializar(comissao)

    @staticmethod
    def resumo_admin(db: Session) -> dict:
        return {
            "total_pendentes_valor": ComissaoRepository.total_pendentes_valor(db),
            "total_pendentes_count": ComissaoRepository.total_pendentes_count(db),
        }

    @staticmethod
    def resumo_portal(db: Session, licenciada_id: int) -> dict:
        return ComissaoRepository.resumo_portal(db, licenciada_id)

    @staticmethod
    async def importar_arquivo(
        db: Session,
        arquivo: UploadFile,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        """Importa comissões de CSV ou XLSX. Valida cada linha antes de gravar."""
        conteudo = await arquivo.read()
        nome = arquivo.filename or ""

        registros = (
            ComissaoService._ler_xlsx(conteudo)
            if nome.endswith(".xlsx")
            else ComissaoService._ler_csv(conteudo)
        )

        importados = 0
        erros: list[dict] = []

        for i, linha in enumerate(registros, start=2):
            try:
                dados = ComissaoCreate(
                    licenciada_id=int(linha["licenciada_id"]),
                    periodo_competencia=str(linha["periodo_competencia"]).strip(),
                    tipo_operacao=str(linha.get("tipo_operacao", "venda")).strip(),
                    valor_base=float(linha["valor_base"]),
                    percentual=float(linha["percentual"]),
                    valor_comissao=float(linha["valor_comissao"]),
                    numero_nf=linha.get("numero_nf") or None,
                    numero_pedido=linha.get("numero_pedido") or None,
                    observacoes=linha.get("observacoes") or None,
                    origem="csv",
                )
                ComissaoService.criar(db, dados, usuario_id, ip)
                importados += 1
            except Exception as exc:
                erros.append({"linha": i, "erro": str(exc)})

        return {
            "importados": importados,
            "erros": erros,
            "total_linhas": len(registros),
        }

    @staticmethod
    def _ler_csv(conteudo: bytes) -> list[dict]:
        texto = conteudo.decode("utf-8-sig")
        return list(csv.DictReader(io.StringIO(texto)))

    @staticmethod
    def _ler_xlsx(conteudo: bytes) -> list[dict]:
        import openpyxl

        wb = openpyxl.load_workbook(io.BytesIO(conteudo), data_only=True)
        ws = wb.active
        cabecalho = [str(c.value) for c in next(ws.iter_rows(max_row=1))]
        return [
            dict(zip(cabecalho, [str(v) if v is not None else "" for v in row]))
            for row in ws.iter_rows(min_row=2, values_only=True)
        ]

    @staticmethod
    def _serializar(comissao: Comissao) -> dict:
        return {
            "id": comissao.id,
            "licenciada_id": comissao.licenciada_id,
            "licenciada_nome": comissao.licenciada.nome if comissao.licenciada else None,
            "periodo_competencia": comissao.periodo_competencia,
            "tipo_operacao": comissao.tipo_operacao,
            "valor_base": comissao.valor_base,
            "percentual": comissao.percentual,
            "valor_comissao": comissao.valor_comissao,
            "status": comissao.status,
            "data_pagamento": comissao.data_pagamento.isoformat() if comissao.data_pagamento else None,
            "numero_nf": comissao.numero_nf,
            "numero_pedido": comissao.numero_pedido,
            "origem": comissao.origem,
            "observacoes": comissao.observacoes,
            "salesforce_id": comissao.salesforce_id,
            "sankhya_id": comissao.sankhya_id,
            "created_at": comissao.created_at.isoformat(),
            "updated_at": comissao.updated_at.isoformat(),
        }
