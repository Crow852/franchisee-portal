from datetime import datetime

from sqlalchemy.orm import Session, joinedload

from app.models.condicao_comercial import CondicaoComercial


class CondicaoComercialRepository:

    @staticmethod
    def listar(
        db: Session,
        licenciada_id: int | None = None,
        status: str | None = None,
        apenas_vigentes: bool = False,
        skip: int = 0,
        limit: int = 100,
    ) -> list[CondicaoComercial]:
        q = db.query(CondicaoComercial).options(joinedload(CondicaoComercial.licenciada))
        if licenciada_id is not None:
            q = q.filter(CondicaoComercial.licenciada_id == licenciada_id)
        if status:
            q = q.filter(CondicaoComercial.status == status)
        if apenas_vigentes:
            agora = datetime.utcnow()
            q = q.filter(
                CondicaoComercial.data_inicio <= agora,
                (CondicaoComercial.data_fim.is_(None)) | (CondicaoComercial.data_fim >= agora),
                CondicaoComercial.status == "ativa",
            )
        return (
            q.order_by(CondicaoComercial.data_inicio.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def buscar_por_id(db: Session, condicao_id: int) -> CondicaoComercial | None:
        return (
            db.query(CondicaoComercial)
            .options(joinedload(CondicaoComercial.licenciada))
            .filter(CondicaoComercial.id == condicao_id)
            .first()
        )

    @staticmethod
    def criar(db: Session, condicao: CondicaoComercial) -> CondicaoComercial:
        db.add(condicao)
        db.commit()
        db.refresh(condicao)
        return condicao

    @staticmethod
    def atualizar(db: Session, condicao: CondicaoComercial) -> CondicaoComercial:
        db.commit()
        db.refresh(condicao)
        return condicao
