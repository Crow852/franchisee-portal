from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import exigir_admin, get_current_user
from app.schemas.regra_comercial import RegraComercialCreate, RegraComercialUpdate
from app.services.regra_comercial import RegraComercialService

router = APIRouter(prefix="/regras", tags=["Regras Comerciais"])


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
    """Total de regras ativas por categoria — usado no dashboard admin."""
    regras = RegraComercialService.listar(db, limit=500)
    por_categoria: dict[str, int] = {}
    for r in regras:
        por_categoria[r["categoria"]] = por_categoria.get(r["categoria"], 0) + 1
    return {"total": len(regras), "por_categoria": por_categoria}


@router.get("/")
def listar(
    categoria: str | None = None,
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """
    Lista regras comerciais.
    - Admin: vê todas as ativas (com filtro opcional por categoria).
    - Licenciada: vê apenas as visíveis no portal.
    """
    apenas_portal = usuario.role != "admin"
    return RegraComercialService.listar(db, categoria=categoria, apenas_visivel_portal=apenas_portal, skip=skip, limit=limit)


@router.get("/{regra_id}")
def buscar(
    regra_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """Retorna uma regra pelo ID."""
    return RegraComercialService.buscar(db, regra_id)


@router.post("/", status_code=201)
def criar(
    dados: RegraComercialCreate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Cria uma nova regra comercial. Apenas admins."""
    return RegraComercialService.criar(db, dados, usuario_id=admin.id, ip=_obter_ip(request))


@router.put("/{regra_id}")
def atualizar(
    regra_id: int,
    dados: RegraComercialUpdate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """
    Atualiza uma regra comercial. Apenas admins.
    Para soft delete, envie ativo=false.
    """
    return RegraComercialService.atualizar(db, regra_id, dados, usuario_id=admin.id, ip=_obter_ip(request))


@router.delete("/{regra_id}")
def excluir(
    regra_id: int,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Desativa uma regra (soft delete via ativo=false). Apenas admins."""
    return RegraComercialService.excluir(db, regra_id, usuario_id=admin.id, ip=_obter_ip(request))
