from datetime import datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.oportunidade import Oportunidade


class OportunidadeRepository:

    @staticmethod
    def listar(
        db: Session,
        licenciada_id: int | None = None,
        status: str | None = None,
        fase: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Oportunidade]:
        q = db.query(Oportunidade).options(joinedload(Oportunidade.licenciada))
        if licenciada_id is not None:
            q = q.filter(Oportunidade.licenciada_id == licenciada_id)
        if status:
            q = q.filter(Oportunidade.status == status)
        if fase:
            q = q.filter(Oportunidade.fase == fase)
        return (
            q.order_by(Oportunidade.data_ultima_movimentacao.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def buscar_por_id(db: Session, oportunidade_id: int) -> Oportunidade | None:
        return (
            db.query(Oportunidade)
            .options(joinedload(Oportunidade.licenciada))
            .filter(Oportunidade.id == oportunidade_id)
            .first()
        )

    @staticmethod
    def criar(db: Session, oportunidade: Oportunidade) -> Oportunidade:
        db.add(oportunidade)
        db.commit()
        db.refresh(oportunidade)
        return oportunidade

    @staticmethod
    def atualizar(db: Session, oportunidade: Oportunidade) -> Oportunidade:
        db.commit()
        db.refresh(oportunidade)
        return oportunidade

    @staticmethod
    def contar_abertas(db: Session, licenciada_id: int | None = None) -> int:
        q = db.query(func.count(Oportunidade.id)).filter(Oportunidade.status == "aberta")
        if licenciada_id is not None:
            q = q.filter(Oportunidade.licenciada_id == licenciada_id)
        return q.scalar() or 0

    @staticmethod
    def contar_paradas(db: Session, dias: int = 30, licenciada_id: int | None = None) -> int:
        """Conta oportunidades abertas sem movimentação há mais de X dias."""
        limite = datetime.utcnow() - timedelta(days=dias)
        q = (
            db.query(func.count(Oportunidade.id))
            .filter(
                Oportunidade.status == "aberta",
                Oportunidade.data_ultima_movimentacao < limite,
            )
        )
        if licenciada_id is not None:
            q = q.filter(Oportunidade.licenciada_id == licenciada_id)
        return q.scalar() or 0
