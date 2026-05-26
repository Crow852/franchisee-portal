from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.solicitacao_cliente import SolicitacaoCliente


class SolicitacaoClienteRepository:

    @staticmethod
    def listar(
        db: Session,
        licenciada_id: int | None = None,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[SolicitacaoCliente]:
        q = db.query(SolicitacaoCliente).options(
            joinedload(SolicitacaoCliente.licenciada)
        )
        if licenciada_id is not None:
            q = q.filter(SolicitacaoCliente.licenciada_id == licenciada_id)
        if status:
            q = q.filter(SolicitacaoCliente.status == status)
        return (
            q.order_by(SolicitacaoCliente.updated_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def buscar_por_id(db: Session, solicitacao_id: int) -> SolicitacaoCliente | None:
        return (
            db.query(SolicitacaoCliente)
            .options(joinedload(SolicitacaoCliente.licenciada))
            .filter(SolicitacaoCliente.id == solicitacao_id)
            .first()
        )

    @staticmethod
    def criar(db: Session, solicitacao: SolicitacaoCliente) -> SolicitacaoCliente:
        db.add(solicitacao)
        db.commit()
        db.refresh(solicitacao)
        return solicitacao

    @staticmethod
    def atualizar(db: Session, solicitacao: SolicitacaoCliente) -> SolicitacaoCliente:
        db.commit()
        db.refresh(solicitacao)
        return solicitacao

    @staticmethod
    def contar_aguardando_analise(db: Session) -> int:
        """Conta solicitações em status enviado ou em_analise — usado no dashboard admin."""
        return (
            db.query(func.count(SolicitacaoCliente.id))
            .filter(SolicitacaoCliente.status.in_(["enviado", "em_analise"]))
            .scalar()
            or 0
        )

    @staticmethod
    def contar_pendentes_portal(db: Session, licenciada_id: int) -> int:
        """Conta solicitações abertas da licenciada (não finalizadas)."""
        status_ativos = ["rascunho", "enviado", "em_analise", "aguardando_correcao"]
        return (
            db.query(func.count(SolicitacaoCliente.id))
            .filter(
                SolicitacaoCliente.licenciada_id == licenciada_id,
                SolicitacaoCliente.status.in_(status_ativos),
            )
            .scalar()
            or 0
        )
