# Importar na ordem correta para o SQLAlchemy resolver os relacionamentos
from app.core.database import Base
from app.models.licenciada import Licenciada
from app.models.usuario import Usuario
from app.models.auditoria import LogAuditoria
from app.models.comissao import Comissao
from app.models.oportunidade import Oportunidade
from app.models.condicao_comercial import CondicaoComercial
from app.models.regra_comercial import RegraComercial
from app.models.solicitacao_cliente import SolicitacaoCliente

__all__ = [
    "Base",
    "Licenciada",
    "Usuario",
    "LogAuditoria",
    "Comissao",
    "Oportunidade",
    "CondicaoComercial",
    "RegraComercial",
    "SolicitacaoCliente",
]
