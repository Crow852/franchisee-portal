from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # JWT
    secret_key: str = "dev-secret-troque-em-producao"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480  # 8 horas

    # Banco de dados
    database_url: str = "sqlite:///./portal_licenciadas.db"

    # Admin inicial (usado pelo seed.py)
    admin_email: str = "admin@cpe.com.br"
    admin_senha: str = "admin123"
    admin_nome: str = "Administrador CPE"

    # Aplicação
    app_name: str = "Portal Licenciadas CPE"
    app_version: str = "1.0.0"
    app_debug: bool = False

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
