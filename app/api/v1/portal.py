from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.repositories.licenciada import LicenciadaRepository
from app.repositories.comissao import ComissaoRepository
from app.repositories.oportunidade import OportunidadeRepository
from app.repositories.solicitacao_cliente import SolicitacaoClienteRepository
from app.schemas.licenciada import LicenciadaRead

router = APIRouter(prefix="/portal", tags=["Portal Licenciada"])


def _exigir_licenciada(usuario=Depends(get_current_user)):
    """Dependency: garante que o usuário autenticado tem role 'licenciada'."""
    if usuario.role != "licenciada":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Endpoint exclusivo para licenciadas",
        )
    return usuario


@router.get("/minha-licenciada", response_model=LicenciadaRead)
def minha_licenciada(
    usuario=Depends(_exigir_licenciada),
    db: Session = Depends(get_db),
):
    """
    Retorna os dados da licenciada vinculada ao usuário autenticado.
    O isolamento é garantido pelo licenciada_id extraído do token JWT —
    nunca por parâmetro de URL.
    """
    if not usuario.licenciada_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conta não vinculada a uma licenciada. Entre em contato com a CPE.",
        )

    licenciada = LicenciadaRepository.buscar_por_id(db, usuario.licenciada_id)
    if not licenciada or not licenciada.ativa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Licenciada não encontrada ou inativa",
        )
    return licenciada


@router.get("/resumo")
def resumo_portal(
    usuario=Depends(_exigir_licenciada),
    db: Session = Depends(get_db),
):
    """
    Resumo consolidado para o dashboard da licenciada:
    - Comissões previstas e pagas do mês atual
    - Total de oportunidades abertas
    O isolamento é garantido pelo licenciada_id do token JWT.
    """
    if not usuario.licenciada_id:
        return {"comissoes_previstas_mes": 0, "comissoes_pagas_mes": 0, "oportunidades_abertas": 0}

    comissoes = ComissaoRepository.resumo_portal(db, usuario.licenciada_id)
    oportunidades_abertas = OportunidadeRepository.contar_abertas(db, licenciada_id=usuario.licenciada_id)
    solicitacoes_pendentes = SolicitacaoClienteRepository.contar_pendentes_portal(db, usuario.licenciada_id)

    return {
        "comissoes_previstas_mes": comissoes["previstas_mes"],
        "comissoes_pagas_mes": comissoes["pagas_mes"],
        "oportunidades_abertas": oportunidades_abertas,
        "solicitacoes_pendentes": solicitacoes_pendentes,
    }
