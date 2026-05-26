from fastapi import APIRouter, Depends, File, Request, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import exigir_admin, get_current_user
from app.schemas.oportunidade import OportunidadeCreate, OportunidadeUpdate
from app.services.oportunidade import OportunidadeService

router = APIRouter(prefix="/oportunidades", tags=["Oportunidades"])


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
    """Totais de oportunidades — usado no dashboard admin."""
    return OportunidadeService.resumo_admin(db)


@router.get("/")
def listar(
    licenciada_id: int | None = None,
    status: str | None = None,
    fase: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """
    Lista oportunidades.
    - Admin: vê todas; pode filtrar por licenciada_id, status e fase.
    - Licenciada: vê apenas as suas.
    """
    if usuario.role == "admin":
        filtro_licenciada = licenciada_id
    else:
        filtro_licenciada = usuario.licenciada_id

    return OportunidadeService.listar(db, filtro_licenciada, status, fase, skip, limit)


@router.post("/", status_code=201)
def criar(
    dados: OportunidadeCreate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Cadastra uma nova oportunidade. Apenas admins."""
    return OportunidadeService.criar(db, dados, usuario_id=admin.id, ip=_obter_ip(request))


@router.get("/{oportunidade_id}")
def buscar(
    oportunidade_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """Retorna uma oportunidade pelo ID com isolamento de acesso."""
    filtro_licenciada = None if usuario.role == "admin" else usuario.licenciada_id
    return OportunidadeService.buscar(db, oportunidade_id, filtro_licenciada)


@router.put("/{oportunidade_id}")
def atualizar(
    oportunidade_id: int,
    dados: OportunidadeUpdate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Atualiza uma oportunidade e registra movimentação. Apenas admins."""
    return OportunidadeService.atualizar(
        db, oportunidade_id, dados, usuario_id=admin.id, ip=_obter_ip(request)
    )


@router.post("/importar")
async def importar(
    request: Request,
    arquivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """
    Importa oportunidades de CSV ou XLSX.
    Colunas obrigatórias: licenciada_id, nome, cliente.
    Apenas admins.
    """
    return await OportunidadeService.importar_arquivo(db, arquivo, usuario_id=admin.id, ip=_obter_ip(request))
