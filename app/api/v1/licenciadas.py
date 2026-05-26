from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import exigir_admin
from app.schemas.licenciada import LicenciadaCreate, LicenciadaRead, LicenciadaUpdate
from app.services.licenciada import LicenciadaService

router = APIRouter(prefix="/licenciadas", tags=["Licenciadas"])


def _obter_ip(request: Request) -> str | None:
    """Extrai o IP real do cliente, respeitando proxies."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


@router.get("/", response_model=list[LicenciadaRead])
def listar(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Lista todas as licenciadas. Apenas admins."""
    return LicenciadaService.listar(db, skip=skip, limit=limit)


@router.post("/", response_model=LicenciadaRead, status_code=201)
def criar(
    dados: LicenciadaCreate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Cadastra uma nova licenciada. Apenas admins."""
    return LicenciadaService.criar(db, dados, usuario_id=admin.id, ip=_obter_ip(request))


@router.get("/{licenciada_id}", response_model=LicenciadaRead)
def buscar(
    licenciada_id: int,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Retorna uma licenciada pelo ID. Apenas admins."""
    return LicenciadaService.buscar(db, licenciada_id)


@router.put("/{licenciada_id}", response_model=LicenciadaRead)
def atualizar(
    licenciada_id: int,
    dados: LicenciadaUpdate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Atualiza dados de uma licenciada. Apenas admins."""
    return LicenciadaService.atualizar(
        db, licenciada_id, dados, usuario_id=admin.id, ip=_obter_ip(request)
    )


@router.delete("/{licenciada_id}", response_model=LicenciadaRead)
def desativar(
    licenciada_id: int,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Desativa uma licenciada (soft delete). Apenas admins."""
    return LicenciadaService.desativar(
        db, licenciada_id, usuario_id=admin.id, ip=_obter_ip(request)
    )
