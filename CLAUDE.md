# Portal Licenciadas CPE

## Contexto do projeto
Sistema interno de gestão de licenciadas/parceiras da CPE.
Cerca de 65 licenciadas ativas em todo o Brasil.
Este projeto é DISTINTO e SEPARADO do sistema de Afiliados CPE —
não copiar código ou fluxos de lá.

## Dados reais disponíveis
Existe um arquivo de referência com dados reais das licenciadas em:
C:\dev\Projeto Automacao Comissao\dados_licenciados.json
Esse arquivo contém nome, e-mail e valor de comissão de ~65 licenciadas reais.
Usar como base para o seed.py popular o banco com dados iniciais.

## Stack técnica
- Backend: FastAPI (Python 3.11+)
- ORM: SQLAlchemy 2.x
- Banco: SQLite no MVP, preparado para PostgreSQL
- Migrações: Alembic
- Auth: JWT + bcrypt
- Frontend: HTML + Tailwind CSS + JavaScript vanilla
- Importação MVP: CSV/XLSX via openpyxl

## Arquitetura de pastas
app/api/v1/       → routers FastAPI, um arquivo por módulo
app/models/       → models SQLAlchemy
app/schemas/      → schemas Pydantic
app/services/     → regras de negócio (nunca no router)
app/repositories/ → queries SQL isoladas
app/core/         → config, security, database
frontend/admin/   → telas do painel CPE
frontend/portal/  → telas do portal da licenciada
frontend/static/  → CSS, JS, imagens
alembic/          → migrações de banco

## Módulos do sistema

### Admin CPE
- Dashboard geral
- Cadastro e gestão de licenciadas
- Comissões (por competência, NF, status)
- Oportunidades (estilo Salesforce)
- Condições comerciais
- Solicitações de cadastro de clientes
- Regras comerciais (base de conhecimento)
- Ranking de licenciadas
- Relatórios
- Auditoria

### Portal da Licenciada
- Dashboard individual
- Minhas oportunidades
- Minhas comissões
- Meu faturamento
- Minhas condições comerciais
- Solicitar cadastro de cliente
- Regras e orientações
- Meu perfil

## Regras obrigatórias de desenvolvimento
- SEMPRE filtrar queries por licenciada_id no service layer
- NUNCA usar parâmetro de URL como único critério de isolamento de dados
- Roles: "admin" (equipe CPE) e "licenciada" (acesso individual)
- Toda ação sensível gera registro em LogAuditoria
- Campos salesforce_id e sankhya_id presentes em todos os models relevantes (nulos até integração)
- created_at e updated_at em todos os models
- Status de comissão é máquina de estados explícita:
  pendente → em_conferencia → validada → paga / retida / cancelada
- Importação CSV/XLSX sempre com preview e validação antes de gravar

## Integrações futuras (NÃO implementar no MVP)
- Salesforce (oportunidades)
- Sankhya (faturamento, NF)
- Google Sheets API (condições comerciais)
MVP usa importação manual via CSV/XLSX com validação.

## Fases do MVP
- Fase 1: Auth, cadastro de licenciadas, portal com login individual
- Fase 2: Comissões, oportunidades, condições comerciais, importação CSV
- Fase 3: Regras comerciais, solicitação de cadastro de clientes
- Fase 4: Ranking, dashboard completo, auditoria, relatórios

## Estilo de código
- Nomes de domínio em português (licenciada, comissao, oportunidade)
- Termos técnicos em inglês (router, service, model, schema, repository)
- Comentários em português
- Código profissional, organizado e escalável
- Separação clara entre router / service / repository

## O que NÃO fazer
- Não colocar regras de negócio nos routers
- Não inventar integrações automáticas não solicitadas
- Não copiar o sistema de Afiliados CPE
- Não hardcodar regras de comissionamento — deixar parametrizável
- Não criar features fora da fase atual sem confirmação