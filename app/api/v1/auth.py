from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import exigir_admin, get_current_user
from app.schemas.usuario import TokenResponse, UsuarioCreate, UsuarioLogin, UsuarioRead
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
def login(dados: UsuarioLogin, db: Session = Depends(get_db)):
    """Autentica um usuário e retorna o token JWT."""
    return AuthService.login(db, dados.email, dados.senha)


@router.get("/me", response_model=UsuarioRead)
def perfil_atual(usuario=Depends(get_current_user)):
    """Retorna os dados do usuário autenticado."""
    return usuario


@router.post("/usuarios", response_model=UsuarioRead, status_code=201)
def criar_usuario(
    dados: UsuarioCreate,
    db: Session = Depends(get_db),
    admin=Depends(exigir_admin),
):
    """Cria um novo usuário. Apenas admins podem chamar este endpoint."""
    return AuthService.criar_usuario(db, dados)
