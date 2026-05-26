from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.comissao import Comissao


class ComissaoRepository:

    @staticmethod
    def listar(
        db: Session,
        licenciada_id: int | None = None,
        status: str | None = None,
        periodo: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Comissao]:
        q = db.query(Comissao).options(joinedload(Comissao.licenciada))
        if licenciada_id is not None:
            q = q.filter(Comissao.licenciada_id == licenciada_id)
        if status:
            q = q.filter(Comissao.status == status)
        if periodo:
            q = q.filter(Comissao.periodo_competencia == periodo)
        return (
            q.order_by(Comissao.periodo_competencia.desc(), Comissao.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def buscar_por_id(db: Session, comissao_id: int) -> Comissao | None:
        return (
            db.query(Comissao)
            .options(joinedload(Comissao.licenciada))
            .filter(Comissao.id == comissao_id)
            .first()
        )

    @staticmethod
    def criar(db: Session, comissao: Comissao) -> Comissao:
        db.add(comissao)
        db.commit()
        db.refresh(comissao)
        return comissao

    @staticmethod
    def atualizar(db: Session, comissao: Comissao) -> Comissao:
        db.commit()
        db.refresh(comissao)
        return comissao

    @staticmethod
    def total_pendentes_valor(db: Session) -> float:
        """Soma dos valores de comissões com status pendente ou em_conferencia."""
        resultado = (
            db.query(func.sum(Comissao.valor_comissao))
            .filter(Comissao.status.in_(["pendente", "em_conferencia"]))
            .scalar()
        )
        return resultado or 0.0

    @staticmethod
    def total_pendentes_count(db: Session) -> int:
        return (
            db.query(func.count(Comissao.id))
            .filter(Comissao.status.in_(["pendente", "em_conferencia"]))
            .scalar()
            or 0
        )

    @staticmethod
    def resumo_portal(db: Session, licenciada_id: int) -> dict:
        """Resumo de comissões do mês atual para o portal da licenciada."""
        mes_atual = datetime.utcnow().strftime("%Y-%m")

        previstas = (
            db.query(func.sum(Comissao.valor_comissao))
            .filter(
                Comissao.licenciada_id == licenciada_id,
                Comissao.periodo_competencia == mes_atual,
                Comissao.status.in_(["pendente", "em_conferencia", "validada"]),
            )
            .scalar()
        ) or 0.0

        pagas = (
            db.query(func.sum(Comissao.valor_comissao))
            .filter(
                Comissao.licenciada_id == licenciada_id,
                Comissao.periodo_competencia == mes_atual,
                Comissao.status == "paga",
            )
            .scalar()
        ) or 0.0

        return {"previstas_mes": previstas, "pagas_mes": pagas}
