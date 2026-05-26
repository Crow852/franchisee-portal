from sqlalchemy.orm import Session

from app.models.auditoria import LogAuditoria


def registrar_log(
    db: Session,
    usuario_id: int,
    acao: str,
    tabela: str,
    registro_id: int | None = None,
    dados_anteriores: dict | None = None,
    dados_novos: dict | None = None,
    ip: str | None = None,
) -> None:
    """Registra uma ação sensível na tabela de auditoria. Sempre commita separado."""
    log = LogAuditoria(
        usuario_id=usuario_id,
        acao=acao,
        tabela=tabela,
        registro_id=registro_id,
        dados_anteriores=dados_anteriores,
        dados_novos=dados_novos,
        ip=ip,
    )
    db.add(log)
    db.commit()
