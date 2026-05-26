from fastapi import APIRouter, Depends, File, Request, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import exigir_admin, get_current_user
from app.schemas.condicao_comercial import CondicaoComercialCreate, CondicaoComercialUpdate
from app.services.condicao_comercial import CondicaoComercialService

router = APIRouter(prefix="/condicoes-comerciais", tags=["Condições Comerciais"])


def _obter_ip(request: Request) -> str | None:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


@router.get("/")
def listar(
    licenciada_id: int | None = None,
    apenas_vigentes: bool = False,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """
    Lista condições comerciais.
    - Admin: vê todas; pode filtrar por licenciada_id.
    - Licenciada: vê apenas as suas; apenas_vigentes=true filtra condições ativas dentro do prazo.
    """
    if usuario.role == "admin":
        filtro_licenciada = licenciada_id
    else:
        filtro_licenciada = usuario.licenciada_id

    return CondicaoComercialService.listar(db, filtro_licenciada, apenas_vigentes, skip, limit)


@router.post("/", status_code=201)
def criar(
    dados: CondicaoComercialCreate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Cadastra uma nova condição comercial. Apenas admins."""
    return CondicaoComercialService.criar(db, dados, usuario_id=admin.id, ip=_obter_ip(request))


@router.get("/{condicao_id}")
def buscar(
    condicao_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """Retorna uma condição comercial pelo ID com isolamento de acesso."""
    filtro_licenciada = None if usuario.role == "admin" else usuario.licenciada_id
    return CondicaoComercialService.buscar(db, condicao_id, filtro_licenciada)


@router.put("/{condicao_id}")
def atualizar(
    condicao_id: int,
    dados: CondicaoComercialUpdate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Atualiza uma condição comercial. Apenas admins."""
    return CondicaoComercialService.atualizar(
        db, condicao_id, dados, usuario_id=admin.id, ip=_obter_ip(request)
    )


@router.post("/importar")
async def importar(
    request: Request,
    arquivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """
    Importa condições comerciais de CSV ou XLSX.
    Colunas obrigatórias: licenciada_id, tipo_condicao, descricao, data_inicio.
    Apenas admins.
    """
    return await CondicaoComercialService.importar_arquivo(
        db, arquivo, usuario_id=admin.id, ip=_obter_ip(request)
    )
