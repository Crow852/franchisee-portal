from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import criar_token, hash_senha, verificar_senha
from app.models.usuario import Usuario
from app.repositories.usuario import UsuarioRepository
from app.schemas.usuario import TokenResponse, UsuarioCreate, UsuarioRead


class AuthService:

    @staticmethod
    def login(db: Session, email: str, senha: str) -> TokenResponse:
        usuario = UsuarioRepository.buscar_por_email(db, email)
        if not usuario or not verificar_senha(senha, usuario.senha_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email ou senha incorretos",
            )
        if not usuario.ativo:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuário inativo. Entre em contato com o administrador.",
            )
        token = criar_token({"sub": str(usuario.id), "role": usuario.role})
        return TokenResponse(
            access_token=token,
            usuario=UsuarioRead.model_validate(usuario),
        )

    @staticmethod
    def criar_usuario(db: Session, dados: UsuarioCreate) -> Usuario:
        """Cria um novo usuário. Valida duplicidade de e-mail."""
        existente = UsuarioRepository.buscar_por_email(db, dados.email)
        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="E-mail já cadastrado",
            )
        usuario = Usuario(
            nome=dados.nome,
            email=dados.email,
            senha_hash=hash_senha(dados.senha),
            role=dados.role,
            ativo=dados.ativo,
            licenciada_id=dados.licenciada_id,
        )
        return UsuarioRepository.criar(db, usuario)
