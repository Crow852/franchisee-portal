from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.regra_comercial import CATEGORIAS_LABELS, RegraComercial
from app.repositories.regra_comercial import RegraComercialRepository
from app.schemas.regra_comercial import RegraComercialCreate, RegraComercialUpdate
from app.services.auditoria import registrar_log


class RegraComercialService:

    @staticmethod
    def listar(
        db: Session,
        categoria: str | None = None,
        apenas_visivel_portal: bool = False,
        skip: int = 0,
        limit: int = 200,
    ) -> list[dict]:
        visivel = True if apenas_visivel_portal else None
        regras = RegraComercialRepository.listar(
            db, categoria=categoria, visivel_portal=visivel, skip=skip, limit=limit
        )
        return [RegraComercialService._serializar(r) for r in regras]

    @staticmethod
    def buscar(db: Session, regra_id: int) -> dict:
        regra = RegraComercialRepository.buscar_por_id(db, regra_id)
        if not regra or not regra.ativo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Regra não encontrada")
        return RegraComercialService._serializar(regra)

    @staticmethod
    def criar(
        db: Session,
        dados: RegraComercialCreate,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        regra = RegraComercial(**dados.model_dump())
        regra = RegraComercialRepository.criar(db, regra)
        registrar_log(
            db, usuario_id, "criar", "regras_comerciais",
            registro_id=regra.id,
            dados_novos=dados.model_dump(mode="json"),
            ip=ip,
        )
        return RegraComercialService._serializar(regra)

    @staticmethod
    def atualizar(
        db: Session,
        regra_id: int,
        dados: RegraComercialUpdate,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        regra = RegraComercialRepository.buscar_por_id(db, regra_id)
        if not regra:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Regra não encontrada")

        payload = dados.model_dump(exclude_unset=True)
        dados_anteriores = {k: getattr(regra, k) for k in payload}

        for campo, valor in payload.items():
            setattr(regra, campo, valor)

        regra = RegraComercialRepository.atualizar(db, regra)
        registrar_log(
            db, usuario_id, "atualizar", "regras_comerciais",
            registro_id=regra_id,
            dados_anteriores=dados_anteriores,
            dados_novos=payload,
            ip=ip,
        )
        return RegraComercialService._serializar(regra)

    @staticmethod
    def excluir(
        db: Session,
        regra_id: int,
        usuario_id: int,
        ip: str | None = None,
    ) -> dict:
        """Soft delete: marca ativo=False em vez de remover o registro."""
        regra = RegraComercialRepository.buscar_por_id(db, regra_id)
        if not regra:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Regra não encontrada")

        regra.ativo = False
        RegraComercialRepository.atualizar(db, regra)
        registrar_log(
            db, usuario_id, "excluir", "regras_comerciais",
            registro_id=regra_id,
            dados_anteriores={"ativo": True},
            dados_novos={"ativo": False},
            ip=ip,
        )
        return {"detail": "Regra desativada com sucesso"}

    @staticmethod
    def _serializar(regra: RegraComercial) -> dict:
        return {
            "id": regra.id,
            "categoria": regra.categoria,
            "categoria_label": CATEGORIAS_LABELS.get(regra.categoria, regra.categoria),
            "titulo": regra.titulo,
            "descricao": regra.descricao,
            "visivel_portal": regra.visivel_portal,
            "ativo": regra.ativo,
            "created_at": regra.created_at.isoformat(),
            "updated_at": regra.updated_at.isoformat(),
        }
