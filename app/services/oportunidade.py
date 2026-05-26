import csv
import io
from datetime import datetime

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.oportunidade import Oportunidade
from app.repositories.oportunidade import OportunidadeRepository
from app.schemas.oportunidade import OportunidadeCreate, OportunidadeUpdate
from app.services.auditoria import registrar_log


class OportunidadeService:

    @staticmethod
    def listar(
        db: Session,
        licenciada_id: int | None = None,
        status_filtro: str | None = None,
        fase: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[dict]:
        oportunidades = OportunidadeRepository.listar(db, licenciada_id, status_filtro, fase, skip, limit)
        return [OportunidadeService._serializar(o) for o in oportunidades]

    @staticmethod
    def buscar(db: Session, oportunidade_id: int, licenciada_id: int | None = None) -> dict:
        oportunidade = OportunidadeRepository.buscar_por_id(db, oportunidade_id)
        if not oportunidade:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Oportunidade não encontrada")
        if licenciada_id is not None and oportunidade.licenciada_id != licenciada_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")
        return OportunidadeService._serializar(oportunidade)

    @staticmethod
    def criar(
        db: Session,
        dados: OportunidadeCreate,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        agora = datetime.utcnow()
        oportunidade = Oportunidade(**dados.model_dump())
        oportunidade.data_criacao = agora
        oportunidade.data_ultima_movimentacao = agora
        oportunidade = OportunidadeRepository.criar(db, oportunidade)
        registrar_log(
            db, usuario_id, "criar", "oportunidades",
            registro_id=oportunidade.id,
            dados_novos=dados.model_dump(mode="json"),
            ip=ip,
        )
        return OportunidadeService._serializar(oportunidade)

    @staticmethod
    def atualizar(
        db: Session,
        oportunidade_id: int,
        dados: OportunidadeUpdate,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        oportunidade = OportunidadeRepository.buscar_por_id(db, oportunidade_id)
        if not oportunidade:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Oportunidade não encontrada")

        dados_anteriores = {
            "fase": oportunidade.fase,
            "status": oportunidade.status,
            "valor_estimado": oportunidade.valor_estimado,
        }

        campos = dados.model_dump(exclude_unset=True)
        for campo, valor in campos.items():
            setattr(oportunidade, campo, valor)

        # Registra movimentação a cada alteração relevante
        oportunidade.data_ultima_movimentacao = datetime.utcnow()

        oportunidade = OportunidadeRepository.atualizar(db, oportunidade)
        registrar_log(
            db, usuario_id, "editar", "oportunidades",
            registro_id=oportunidade_id,
            dados_anteriores=dados_anteriores,
            dados_novos=campos,
            ip=ip,
        )
        return OportunidadeService._serializar(oportunidade)

    @staticmethod
    def resumo_admin(db: Session) -> dict:
        return {
            "total_abertas": OportunidadeRepository.contar_abertas(db),
            "paradas_30d": OportunidadeRepository.contar_paradas(db, dias=30),
        }

    @staticmethod
    def resumo_portal(db: Session, licenciada_id: int) -> dict:
        return {
            "total_abertas": OportunidadeRepository.contar_abertas(db, licenciada_id=licenciada_id),
        }

    @staticmethod
    async def importar_arquivo(
        db: Session,
        arquivo: UploadFile,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        """Importa oportunidades de CSV ou XLSX. Valida cada linha antes de gravar."""
        conteudo = await arquivo.read()
        nome = arquivo.filename or ""

        registros = (
            OportunidadeService._ler_xlsx(conteudo)
            if nome.endswith(".xlsx")
            else OportunidadeService._ler_csv(conteudo)
        )

        importados = 0
        erros: list[dict] = []

        for i, linha in enumerate(registros, start=2):
            try:
                dados = OportunidadeCreate(
                    licenciada_id=int(linha["licenciada_id"]),
                    nome=str(linha["nome"]).strip(),
                    cliente=str(linha["cliente"]).strip(),
                    origem=linha.get("origem") or None,
                    fase=str(linha.get("fase", "prospeccao")).strip(),
                    valor_estimado=float(linha["valor_estimado"]) if linha.get("valor_estimado") else None,
                    status=str(linha.get("status", "aberta")).strip(),
                    vendedor_responsavel=linha.get("vendedor_responsavel") or None,
                )
                OportunidadeService.criar(db, dados, usuario_id, ip)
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
    def _serializar(oportunidade: Oportunidade) -> dict:
        """Enriquece o objeto com campo calculado dias_parada."""
        dias_parada = None
        if oportunidade.status == "aberta":
            dias_parada = (datetime.utcnow() - oportunidade.data_ultima_movimentacao).days

        return {
            "id": oportunidade.id,
            "licenciada_id": oportunidade.licenciada_id,
            "licenciada_nome": oportunidade.licenciada.nome if oportunidade.licenciada else None,
            "nome": oportunidade.nome,
            "cliente": oportunidade.cliente,
            "origem": oportunidade.origem,
            "fase": oportunidade.fase,
            "valor_estimado": oportunidade.valor_estimado,
            "status": oportunidade.status,
            "vendedor_responsavel": oportunidade.vendedor_responsavel,
            "data_criacao": oportunidade.data_criacao.isoformat(),
            "data_ultima_movimentacao": oportunidade.data_ultima_movimentacao.isoformat(),
            "data_fechamento_prevista": (
                oportunidade.data_fechamento_prevista.isoformat()
                if oportunidade.data_fechamento_prevista
                else None
            ),
            "motivo_perda": oportunidade.motivo_perda,
            "salesforce_id": oportunidade.salesforce_id,
            "validada": oportunidade.validada,
            "dias_parada": dias_parada,
            "created_at": oportunidade.created_at.isoformat(),
            "updated_at": oportunidade.updated_at.isoformat(),
        }
