from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.licenciada import Licenciada
from app.repositories.licenciada import LicenciadaRepository
from app.schemas.licenciada import LicenciadaCreate, LicenciadaUpdate
from app.services.auditoria import registrar_log


class LicenciadaService:

    @staticmethod
    def listar(db: Session, skip: int = 0, limit: int = 100) -> list[Licenciada]:
        return LicenciadaRepository.listar(db, skip=skip, limit=limit)

    @staticmethod
    def buscar(db: Session, licenciada_id: int) -> Licenciada:
        licenciada = LicenciadaRepository.buscar_por_id(db, licenciada_id)
        if not licenciada:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Licenciada não encontrada",
            )
        return licenciada

    @staticmethod
    def criar(
        db: Session,
        dados: LicenciadaCreate,
        usuario_id: int,
        ip: str | None = None,
    ) -> Licenciada:
        # Verificar duplicidade de CNPJ
        existente = LicenciadaRepository.buscar_por_cnpj(db, dados.cnpj)
        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="CNPJ já cadastrado",
            )

        licenciada = Licenciada(**dados.model_dump())
        licenciada = LicenciadaRepository.criar(db, licenciada)

        registrar_log(
            db=db,
            usuario_id=usuario_id,
            acao="criar",
            tabela="licenciadas",
            registro_id=licenciada.id,
            dados_novos=dados.model_dump(mode="json"),
            ip=ip,
        )
        return licenciada

    @staticmethod
    def atualizar(
        db: Session,
        licenciada_id: int,
        dados: LicenciadaUpdate,
        usuario_id: int,
        ip: str | None = None,
    ) -> Licenciada:
        licenciada = LicenciadaService.buscar(db, licenciada_id)

        # Captura estado anterior para auditoria
        dados_anteriores = {
            "nome": licenciada.nome,
            "email": licenciada.email,
            "cnpj": licenciada.cnpj,
            "ativa": licenciada.ativa,
            "responsavel": licenciada.responsavel,
        }

        campos_alterados = dados.model_dump(exclude_unset=True)
        for campo, valor in campos_alterados.items():
            setattr(licenciada, campo, valor)

        licenciada = LicenciadaRepository.atualizar(db, licenciada)

        registrar_log(
            db=db,
            usuario_id=usuario_id,
            acao="editar",
            tabela="licenciadas",
            registro_id=licenciada_id,
            dados_anteriores=dados_anteriores,
            dados_novos=campos_alterados,
            ip=ip,
        )
        return licenciada

    @staticmethod
    def desativar(
        db: Session,
        licenciada_id: int,
        usuario_id: int,
        ip: str | None = None,
    ) -> Licenciada:
        licenciada = LicenciadaService.buscar(db, licenciada_id)
        licenciada.ativa = False
        licenciada = LicenciadaRepository.atualizar(db, licenciada)

        registrar_log(
            db=db,
            usuario_id=usuario_id,
            acao="desativar",
            tabela="licenciadas",
            registro_id=licenciada_id,
            ip=ip,
        )
        return licenciada
