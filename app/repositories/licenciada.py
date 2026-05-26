from sqlalchemy.orm import Session

from app.models.licenciada import Licenciada


class LicenciadaRepository:

    @staticmethod
    def listar(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        apenas_ativas: bool = False,
    ) -> list[Licenciada]:
        query = db.query(Licenciada)
        if apenas_ativas:
            query = query.filter(Licenciada.ativa.is_(True))
        return query.order_by(Licenciada.nome).offset(skip).limit(limit).all()

    @staticmethod
    def buscar_por_id(db: Session, licenciada_id: int) -> Licenciada | None:
        return db.query(Licenciada).filter(Licenciada.id == licenciada_id).first()

    @staticmethod
    def buscar_por_cnpj(db: Session, cnpj: str) -> Licenciada | None:
        return db.query(Licenciada).filter(Licenciada.cnpj == cnpj.strip()).first()

    @staticmethod
    def criar(db: Session, licenciada: Licenciada) -> Licenciada:
        db.add(licenciada)
        db.commit()
        db.refresh(licenciada)
        return licenciada

    @staticmethod
    def atualizar(db: Session, licenciada: Licenciada) -> Licenciada:
        db.commit()
        db.refresh(licenciada)
        return licenciada

    @staticmethod
    def contar(db: Session) -> int:
        return db.query(Licenciada).count()
