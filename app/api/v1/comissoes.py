from fastapi import APIRouter, Depends, File, Request, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import exigir_admin, get_current_user
from app.schemas.comissao import ComissaoAlterarStatus, ComissaoCreate
from app.services.comissao import ComissaoService

router = APIRouter(prefix="/comissoes", tags=["Comissões"])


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
    """Totais de comissões pendentes — usado no dashboard admin."""
    return ComissaoService.resumo_admin(db)


@router.get("/")
def listar(
    licenciada_id: int | None = None,
    status: str | None = None,
    periodo: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """
    Lista comissões.
    - Admin: vê todas; pode filtrar por licenciada_id, status e período.
    - Licenciada: vê apenas as suas (licenciada_id ignorado do query param).
    """
    if usuario.role == "admin":
        filtro_licenciada = licenciada_id
    else:
        # Isolamento de dados: licenciada vê apenas o próprio histórico
        filtro_licenciada = usuario.licenciada_id

    return ComissaoService.listar(db, filtro_licenciada, status, periodo, skip, limit)


@router.post("/", status_code=201)
def criar(
    dados: ComissaoCreate,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Cadastra uma nova comissão. Apenas admins."""
    return ComissaoService.criar(db, dados, usuario_id=admin.id, ip=_obter_ip(request))


@router.get("/{comissao_id}")
def buscar(
    comissao_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_current_user),
):
    """Retorna uma comissão pelo ID com isolamento de acesso."""
    filtro_licenciada = None if usuario.role == "admin" else usuario.licenciada_id
    return ComissaoService.buscar(db, comissao_id, filtro_licenciada)


@router.put("/{comissao_id}/status")
def alterar_status(
    comissao_id: int,
    dados: ComissaoAlterarStatus,
    request: Request,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """
    Altera o status de uma comissão respeitando a máquina de estados:
    pendente → em_conferencia → validada → paga / retida / cancelada.
    Apenas admins.
    """
    return ComissaoService.alterar_status(db, comissao_id, dados, usuario_id=admin.id, ip=_obter_ip(request))


@router.post("/importar")
async def importar(
    request: Request,
    arquivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """
    Importa comissões de um arquivo CSV ou XLSX.
    Colunas obrigatórias: licenciada_id, periodo_competencia, tipo_operacao,
    valor_base, percentual, valor_comissao.
    Apenas admins.
    """
    return await ComissaoService.importar_arquivo(db, arquivo, usuario_id=admin.id, ip=_obter_ip(request))
