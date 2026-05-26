"""
Popula o banco com dados iniciais:
  1. Usuário admin da CPE
  2. Licenciadas importadas de dados_licenciados.json

Execute após `alembic upgrade head`:

    python seed.py
"""
import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal, engine
from app.core.security import hash_senha
from app.models import Base, Licenciada, LogAuditoria, Usuario  # noqa: garante registro no metadata
from app.models.regra_comercial import RegraComercial

# Caminho absoluto do arquivo de referência (externo ao projeto)
DADOS_JSON = Path(r"C:\dev\Projeto Automacao Comissao\dados_licenciados.json")


# ── Admin ─────────────────────────────────────────────────────────────────────

def seed_admin(db: Session) -> Usuario:
    """Cria o usuário admin inicial se não existir."""
    existente = db.query(Usuario).filter(Usuario.email == settings.admin_email).first()
    if existente:
        print(f"[admin] Já existe: {settings.admin_email}")
        return existente

    admin = Usuario(
        nome=settings.admin_nome,
        email=settings.admin_email,
        senha_hash=hash_senha(settings.admin_senha),
        role="admin",
        ativo=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)

    print("=" * 55)
    print("[admin] Criado com sucesso!")
    print(f"  E-mail : {settings.admin_email}")
    print(f"  Senha  : {settings.admin_senha}")
    print("=" * 55)
    print("  ALTERE A SENHA IMEDIATAMENTE EM PRODUÇÃO!")
    print("=" * 55)
    return admin


# ── Licenciadas ───────────────────────────────────────────────────────────────

def seed_licenciadas(db: Session) -> None:
    """
    Importa licenciadas do arquivo JSON de referência.

    O JSON contém nome, e-mail e comissão das ~65 licenciadas ativas.
    Campos não presentes no JSON (CNPJ, cidade, estado, responsável) recebem
    valores-placeholder que devem ser atualizados via painel admin.
    """
    if not DADOS_JSON.exists():
        print(f"\n[licenciadas] Arquivo não encontrado: {DADOS_JSON}")
        print("[licenciadas] Pulando importação — popule manualmente via painel admin.")
        return

    with open(DADOS_JSON, encoding="utf-8") as f:
        dados: dict = json.load(f)

    total_existentes = db.query(Licenciada).count()
    if total_existentes > 0:
        print(f"\n[licenciadas] {total_existentes} já cadastradas — importação ignorada.")
        return

    print(f"\n[licenciadas] Importando {len(dados)} registros…")
    criadas = 0

    for i, (nome, info) in enumerate(dados.items(), start=1):
        # CNPJ sequencial gerado como placeholder (14 dígitos numéricos).
        # O admin deve atualizar com o CNPJ real de cada licenciada.
        cnpj_placeholder = f"{i:014d}"

        licenciada = Licenciada(
            nome=nome.strip(),
            cnpj=cnpj_placeholder,
            email=info.get("email", "contato@cpe.com.br"),
            telefone=None,
            cidade="A definir",
            estado="SP",           # placeholder — atualizar via painel
            responsavel="A definir",
            ativa=True,
        )
        db.add(licenciada)
        criadas += 1

    db.commit()

    print(f"[licenciadas] {criadas} registros importados.")
    print()
    print("  ATENÇÃO: CNPJ, cidade, estado e responsável são placeholders.")
    print("  Atualize os dados reais de cada licenciada via painel admin.")


# ── Regras Comerciais ─────────────────────────────────────────────────────────

def seed_regras(db: Session) -> None:
    """Insere 6 regras comerciais de exemplo — uma por categoria."""
    total = db.query(RegraComercial).count()
    if total > 0:
        print(f"\n[regras] {total} regras já cadastradas — importação ignorada.")
        return

    exemplos = [
        RegraComercial(
            categoria="validacao_oportunidade",
            titulo="Critérios de qualificação de oportunidade",
            descricao=(
                "Toda oportunidade deve conter: nome do cliente, CNPJ, produto de interesse "
                "e estimativa de valor. Oportunidades sem esses dados serão devolvidas para "
                "complementação antes de avançar no funil."
            ),
            visivel_portal=True,
            ativo=True,
        ),
        RegraComercial(
            categoria="tempo_atendimento",
            titulo="Prazo de resposta para oportunidades enviadas",
            descricao=(
                "A equipe CPE possui até 3 dias úteis para analisar e retornar sobre "
                "oportunidades cadastradas pelas licenciadas. Após esse prazo, a licenciada "
                "pode acionar o canal de suporte para acompanhamento."
            ),
            visivel_portal=True,
            ativo=True,
        ),
        RegraComercial(
            categoria="cadastro",
            titulo="Documentos obrigatórios para cadastro de cliente",
            descricao=(
                "Para cadastrar um cliente pessoa jurídica são obrigatórios: contrato social "
                "ou última alteração, CNPJ ativo na Receita Federal, comprovante de endereço "
                "atualizado (últimos 90 dias) e dados do responsável financeiro. "
                "Clientes pessoa física devem apresentar CPF, RG e comprovante de renda."
            ),
            visivel_portal=True,
            ativo=True,
        ),
        RegraComercial(
            categoria="vendedor",
            titulo="Vínculo obrigatório do vendedor com a licenciada",
            descricao=(
                "Todas as oportunidades e solicitações de cadastro devem identificar o "
                "vendedor responsável. O vendedor deve estar previamente cadastrado e ativo "
                "no sistema da CPE, vinculado à respectiva licenciada. Oportunidades sem "
                "vendedor identificado não serão processadas."
            ),
            visivel_portal=True,
            ativo=True,
        ),
        RegraComercial(
            categoria="comissionamento",
            titulo="Cálculo e pagamento de comissões",
            descricao=(
                "As comissões são calculadas sobre o valor líquido da NF emitida, conforme "
                "percentual contratado. O pagamento ocorre até o 10º dia útil do mês seguinte "
                "ao da competência, condicionado à validação da NF e ausência de pendências "
                "financeiras. Comissões de operações canceladas são estornadas no período seguinte."
            ),
            visivel_portal=True,
            ativo=True,
        ),
        RegraComercial(
            categoria="emissao_nf",
            titulo="Regras para emissão de nota fiscal",
            descricao=(
                "A nota fiscal de comissão deve ser emitida pela licenciada com os dados "
                "da CPE como tomadora de serviço, dentro do mês de competência. "
                "NFs emitidas fora do prazo ou com dados incorretos serão devolvidas para "
                "correção, podendo impactar o prazo de pagamento. Enviar sempre para o "
                "e-mail fiscal cadastrado no sistema."
            ),
            visivel_portal=True,
            ativo=True,
        ),
    ]

    for regra in exemplos:
        db.add(regra)
    db.commit()
    print(f"\n[regras] {len(exemplos)} regras comerciais de exemplo inseridas.")


# ── Entrypoint ────────────────────────────────────────────────────────────────

def seed() -> None:
    # Garante que as tabelas existam (fallback caso alembic não tenha rodado)
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        seed_admin(db)
        seed_licenciadas(db)
        seed_regras(db)
    finally:
        db.close()

    print("\nSeed concluído. Acesse http://localhost:8000/docs para testar a API.")


if __name__ == "__main__":
    seed()
