from sqlalchemy.orm import Session

from app.models.usuario import Usuario


class UsuarioRepository:

    @staticmethod
    def buscar_por_email(db: Session, email: str) -> Usuario | None:
        return db.query(Usuario).filter(Usuario.email == email).first()

    @staticmethod
    def buscar_por_id(db: Session, usuario_id: int) -> Usuario | None:
        return db.query(Usuario).filter(Usuario.id == usuario_id).first()

    @staticmethod
    def listar(db: Session, skip: int = 0, limit: int = 100) -> list[Usuario]:
        return db.query(Usuario).offset(skip).limit(limit).all()

    @staticmethod
    def criar(db: Session, usuario: Usuario) -> Usuario:
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
        return usuario

    @staticmethod
    def atualizar(db: Session, usuario: Usuario) -> Usuario:
        db.commit()
        db.refresh(usuario)
        return usuario
