from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.api.v1 import auth, licenciadas, portal, comissoes, oportunidades, condicoes, regras, solicitacoes

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — restringir origins em produção
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers da API
app.include_router(auth.router, prefix="/api/v1")
app.include_router(licenciadas.router, prefix="/api/v1")
app.include_router(portal.router, prefix="/api/v1")
app.include_router(comissoes.router, prefix="/api/v1")
app.include_router(oportunidades.router, prefix="/api/v1")
app.include_router(condicoes.router, prefix="/api/v1")
app.include_router(regras.router, prefix="/api/v1")
app.include_router(solicitacoes.router, prefix="/api/v1")

# Servir arquivos estáticos (CSS, JS, imagens)
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")


# ── Rotas HTML ──────────────────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
def pagina_login():
    return FileResponse("frontend/login.html")


@app.get("/admin", include_in_schema=False)
@app.get("/admin/", include_in_schema=False)
def painel_admin():
    return FileResponse("frontend/admin/dashboard.html")


@app.get("/admin/licenciadas", include_in_schema=False)
def admin_licenciadas():
    return FileResponse("frontend/admin/licenciadas.html")


@app.get("/admin/comissoes", include_in_schema=False)
def admin_comissoes():
    return FileResponse("frontend/admin/comissoes.html")


@app.get("/admin/oportunidades", include_in_schema=False)
def admin_oportunidades():
    return FileResponse("frontend/admin/oportunidades.html")


@app.get("/admin/condicoes", include_in_schema=False)
def admin_condicoes():
    return FileResponse("frontend/admin/condicoes.html")


@app.get("/admin/regras", include_in_schema=False)
def admin_regras():
    return FileResponse("frontend/admin/regras.html")


@app.get("/admin/solicitacoes", include_in_schema=False)
def admin_solicitacoes():
    return FileResponse("frontend/admin/solicitacoes.html")


@app.get("/portal", include_in_schema=False)
@app.get("/portal/", include_in_schema=False)
def portal_licenciada():
    return FileResponse("frontend/portal/dashboard.html")


@app.get("/portal/comissoes", include_in_schema=False)
def portal_comissoes():
    return FileResponse("frontend/portal/comissoes.html")


@app.get("/portal/oportunidades", include_in_schema=False)
def portal_oportunidades():
    return FileResponse("frontend/portal/oportunidades.html")


@app.get("/portal/condicoes", include_in_schema=False)
def portal_condicoes():
    return FileResponse("frontend/portal/condicoes.html")


@app.get("/portal/regras", include_in_schema=False)
def portal_regras():
    return FileResponse("frontend/portal/regras.html")


@app.get("/portal/solicitacoes", include_in_schema=False)
def portal_solicitacoes():
    return FileResponse("frontend/portal/solicitacoes.html")


# ── Health check ─────────────────────────────────────────────────────────────

@app.get("/health", tags=["Sistema"])
def health():
    return {"status": "ok", "app": settings.app_name, "versao": settings.app_version}
