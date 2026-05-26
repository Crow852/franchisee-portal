from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import exigir_admin, get_current_user
from app.schemas.solicitacao_cliente import (
    SolicitacaoClienteAlterarStatus,
    SolicitacaoClienteCreate,
    SolicitacaoClienteUpdate,
)
from app.services.solicitacao_cliente import SolicitacaoClienteService

router = APIRouter(prefix="/solicitacoes-clientes", tags=["Solicitações de Clientes"])


def _obter_ip(request: Request) -> str | None:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


@router.get("/resumo")
def resumo(
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Contagem de solicitações aguardando análise — usado no dashboard admin."""
    return SolicitacaoClienteService.resumo_admin(db)


@router.get("/")
def listar(
    licenciada_id: int | None = None,
    status: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """
    Lista solicitações de cadastro de clientes.
    - Admin: vê todas; pode filtrar por licenciada_id e status.
    - Licenciada: vê apenas as suas (licenciada_id do token, não da URL).
    """
    if usuario.role == "admin":
        filtro_licenciada = licenciada_id
    else:
        filtro_licenciada = usuario.licenciada_id

    return SolicitacaoClienteService.listar(db, filtro_licenciada, status, skip, limit)


@router.post("/", status_code=201)
def criar(
    dados: SolicitacaoClienteCreate,
    request: Request,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """
    Cria uma nova solicitação de cadastro de cliente (status inicial: rascunho).
    Licenciada cria para si; admin pode criar informando licenciada_id via token.
    """
    if usuario.role == "licenciada":
        if not usuario.licenciada_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Conta não vinculada a uma licenciada",
            )
        licenciada_id = usuario.licenciada_id
    else:
        # Admin criando — licenciada_id deve ser informado no body
        # Como o schema não tem licenciada_id, admin usa o endpoint normalmente
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solicitações são criadas apenas pela licenciada",
        )

    return SolicitacaoClienteService.criar(
        db, dados, licenciada_id=licenciada_id, usuario_id=usuario.id, ip=_obter_ip(request)
    )


@router.get("/{solicitacao_id}")
def buscar(
    solicitacao_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """Retorna uma solicitação pelo ID com isolamento de acesso."""
    filtro_licenciada = None if usuario.role == "admin" else usuario.licenciada_id
    return SolicitacaoClienteService.buscar(db, solicitacao_id, filtro_licenciada)


@router.put("/{solicitacao_id}")
def atualizar(
    solicitacao_id: int,
    dados: SolicitacaoClienteUpdate,
    request: Request,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """
    Licenciada edita e/ou envia sua solicitação.
    Edição permitida apenas quando status=rascunho ou aguardando_correcao.
    Para enviar, inclua status='enviado' no payload.
    """
    if usuario.role != "licenciada":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Use PUT /{id}/status para alterar status como admin",
        )
    if not usuario.licenciada_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Conta não vinculada a uma licenciada",
        )
    return SolicitacaoClienteService.atualizar(
        db, solicitacao_id, dados,
        licenciada_id=usuario.licenciada_id,
        usuario_id=usuario.id,
        ip=_obter_ip(request),
    )


@router.put("/{solicitacao_id}/status")
def alterar_status(
    solicitacao_id: int,
    dados: SolicitacaoClienteAlterarStatus,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """
    Admin altera status da solicitação respeitando a máquina de estados:
    enviado → em_analise → aprovado / recusado / aguardando_correcao → cadastrado
    """
    return SolicitacaoClienteService.alterar_status(
        db, solicitacao_id, dados, usuario_id=admin.id, ip=_obter_ip(request)
    )
