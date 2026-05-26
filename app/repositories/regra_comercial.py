from sqlalchemy.orm import Session

from app.models.regra_comercial import RegraComercial


class RegraComercialRepository:

    @staticmethod
    def listar(
        db: Session,
        categoria: str | None = None,
        visivel_portal: bool | None = None,
        apenas_ativas: bool = True,
        skip: int = 0,
        limit: int = 200,
    ) -> list[RegraComercial]:
        q = db.query(RegraComercial)
        if apenas_ativas:
            q = q.filter(RegraComercial.ativo == True)  # noqa: E712
        if categoria:
            q = q.filter(RegraComercial.categoria == categoria)
        if visivel_portal is not None:
            q = q.filter(RegraComercial.visivel_portal == visivel_portal)
        return (
            q.order_by(RegraComercial.categoria, RegraComercial.titulo)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def buscar_por_id(db: Session, regra_id: int) -> RegraComercial | None:
        return db.query(RegraComercial).filter(RegraComercial.id == regra_id).first()

    @staticmethod
    def criar(db: Session, regra: RegraComercial) -> RegraComercial:
        db.add(regra)
        db.commit()
        db.refresh(regra)
        return regra

    @staticmethod
    def atualizar(db: Session, regra: RegraComercial) -> RegraComercial:
        db.commit()
        db.refresh(regra)
        return regra
