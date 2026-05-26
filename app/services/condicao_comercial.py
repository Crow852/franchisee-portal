import csv
import io
from datetime import datetime

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.condicao_comercial import CondicaoComercial
from app.repositories.condicao_comercial import CondicaoComercialRepository
from app.schemas.condicao_comercial import CondicaoComercialCreate, CondicaoComercialUpdate
from app.services.auditoria import registrar_log


class CondicaoComercialService:

    @staticmethod
    def listar(
        db: Session,
        licenciada_id: int | None = None,
        apenas_vigentes: bool = False,
        skip: int = 0,
        limit: int = 100,
    ) -> list[dict]:
        condicoes = CondicaoComercialRepository.listar(
            db, licenciada_id=licenciada_id, apenas_vigentes=apenas_vigentes, skip=skip, limit=limit
        )
        return [CondicaoComercialService._serializar(c) for c in condicoes]

    @staticmethod
    def buscar(db: Session, condicao_id: int, licenciada_id: int | None = None) -> dict:
        condicao = CondicaoComercialRepository.buscar_por_id(db, condicao_id)
        if not condicao:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Condição comercial não encontrada"
            )
        if licenciada_id is not None and condicao.licenciada_id != licenciada_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")
        return CondicaoComercialService._serializar(condicao)

    @staticmethod
    def criar(
        db: Session,
        dados: CondicaoComercialCreate,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        condicao = CondicaoComercial(**dados.model_dump())
        condicao = CondicaoComercialRepository.criar(db, condicao)
        registrar_log(
            db, usuario_id, "criar", "condicoes_comerciais",
            registro_id=condicao.id,
            dados_novos=dados.model_dump(mode="json"),
            ip=ip,
        )
        return CondicaoComercialService._serializar(condicao)

    @staticmethod
    def atualizar(
        db: Session,
        condicao_id: int,
        dados: CondicaoComercialUpdate,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        condicao = CondicaoComercialRepository.buscar_por_id(db, condicao_id)
        if not condicao:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Condição comercial não encontrada"
            )

        dados_anteriores = {
            "status": condicao.status,
            "data_fim": condicao.data_fim.isoformat() if condicao.data_fim else None,
        }

        campos = dados.model_dump(exclude_unset=True)
        for campo, valor in campos.items():
            setattr(condicao, campo, valor)

        condicao = CondicaoComercialRepository.atualizar(db, condicao)
        registrar_log(
            db, usuario_id, "editar", "condicoes_comerciais",
            registro_id=condicao_id,
            dados_anteriores=dados_anteriores,
            dados_novos=campos,
            ip=ip,
        )
        return CondicaoComercialService._serializar(condicao)

    @staticmethod
    async def importar_arquivo(
        db: Session,
        arquivo: UploadFile,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        """Importa condições comerciais de CSV ou XLSX. Valida cada linha antes de gravar."""
        conteudo = await arquivo.read()
        nome = arquivo.filename or ""

        registros = (
            CondicaoComercialService._ler_xlsx(conteudo)
            if nome.endswith(".xlsx")
            else CondicaoComercialService._ler_csv(conteudo)
        )

        importados = 0
        erros: list[dict] = []

        for i, linha in enumerate(registros, start=2):
            try:
                dados = CondicaoComercialCreate(
                    licenciada_id=int(linha["licenciada_id"]),
                    tipo_condicao=str(linha["tipo_condicao"]).strip(),
                    descricao=str(linha["descricao"]).strip(),
                    percentual=float(linha["percentual"]) if linha.get("percentual") else None,
                    desconto_permitido=(
                        float(linha["desconto_permitido"]) if linha.get("desconto_permitido") else None
                    ),
                    regra_aplicavel=linha.get("regra_aplicavel") or None,
                    data_inicio=datetime.fromisoformat(str(linha["data_inicio"]).strip()),
                    data_fim=(
                        datetime.fromisoformat(str(linha["data_fim"]).strip())
                        if linha.get("data_fim")
                        else None
                    ),
                    observacoes=linha.get("observacoes") or None,
                )
                CondicaoComercialService.criar(db, dados, usuario_id, ip)
                importados += 1
            except Exception as exc:
                erros.append({"linha": i, "erro": str(exc)})

        return {
            "importados": importados,
            "erros": erros,
            "total_linhas": len(registros),
        }

    @staticmethod
    def _verificar_vigencia(condicao: CondicaoComercial) -> bool:
        """Verifica se a condição está ativa e dentro do prazo de vigência."""
        if condicao.status != "ativa":
            return False
        agora = datetime.utcnow()
        iniciou = condicao.data_inicio <= agora
        nao_expirou = condicao.data_fim is None or condicao.data_fim >= agora
        return iniciou and nao_expirou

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
    def _serializar(condicao: CondicaoComercial) -> dict:
        return {
            "id": condicao.id,
            "licenciada_id": condicao.licenciada_id,
            "licenciada_nome": condicao.licenciada.nome if condicao.licenciada else None,
            "tipo_condicao": condicao.tipo_condicao,
            "descricao": condicao.descricao,
            "percentual": condicao.percentual,
            "desconto_permitido": condicao.desconto_permitido,
            "regra_aplicavel": condicao.regra_aplicavel,
            "data_inicio": condicao.data_inicio.isoformat(),
            "data_fim": condicao.data_fim.isoformat() if condicao.data_fim else None,
            "status": condicao.status,
            "observacoes": condicao.observacoes,
            "vigente": CondicaoComercialService._verificar_vigencia(condicao),
            "created_at": condicao.created_at.isoformat(),
            "updated_at": condicao.updated_at.isoformat(),
        }
