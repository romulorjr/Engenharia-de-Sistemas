"""Fábrica da aplicação FastAPI.

Importar este módulo não cria a aplicação nem lê o ambiente. Para executar:
``uvicorn maquina_cafe.api.app:create_app --factory``. Criar a aplicação também
não abre o banco: a subida (``lifespan``) aplica as migrações (#4).
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from maquina_cafe import __version__
from maquina_cafe.api.auth import TokenService
from maquina_cafe.api.errors import register_error_handlers
from maquina_cafe.api.openapi import install_openapi
from maquina_cafe.api.responses import MoneyJSONResponse
from maquina_cafe.api.routes import ROUTERS
from maquina_cafe.config import Settings
from maquina_cafe.persistence.runtime import Database
from maquina_cafe.services.clock import Clock, SystemClock

logger = logging.getLogger("maquina_cafe")

# Página de demonstração (#33): cliente da API servido na mesma origem.
DEMO_DIR = Path(__file__).parent / "static" / "demo"

TITLE = "Máquina de Café ESI"
DESCRIPTION = (
    "API REST de uma máquina de café automática (disciplina ESI). "
    "Valores monetários em reais com duas casas decimais (ADRs 0005 e 0007); "
    'erros no formato {"erro", "mensagem", "detalhes"?} (ADR 0003).'
)
WEB_CONCURRENCY_WARNING = (
    "WEB_CONCURRENCY=%d: este projeto suporta um único processo; com vários, cada "
    "processo aplica as migrações ao iniciar (ADR 0001, adendo de 29/11/2026)."
)


def _lifespan(database: Database, settings: Settings):
    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        if settings.web_concurrency is not None and settings.web_concurrency > 1:
            logger.warning(WEB_CONCURRENCY_WARNING, settings.web_concurrency)
        database.initialize()
        try:
            yield
        finally:
            database.dispose()

    return lifespan


def create_app(settings: Settings | None = None, *, clock: Clock | None = None) -> FastAPI:
    """Monta a aplicação.

    Usa ``settings`` quando informado; caso contrário, lê a configuração das
    variáveis de ambiente (``Settings.from_env``). ``clock`` substitui o relógio do
    sistema (testes; contrato C-05). Registra o contrato de erros, a resposta
    padrão que escreve dinheiro com duas casas, as rotas de ``ROUTERS``, o OpenAPI
    ajustado, o banco (``app.state.unit_of_work_factory``, contrato C-03) e a página de
    demonstração em ``/demo`` (#33), quando a pasta estiver no pacote.
    """
    resolved = settings if settings is not None else Settings.from_env()
    database = Database(resolved.database_url)
    app = FastAPI(
        title=TITLE,
        version=__version__,
        description=DESCRIPTION,
        default_response_class=MoneyJSONResponse,
        lifespan=_lifespan(database, resolved),
    )
    app.state.settings = resolved
    app.state.unit_of_work_factory = database.unit_of_work
    app.state.clock = clock if clock is not None else SystemClock()
    app.state.token_service = TokenService(resolved, app.state.clock)
    register_error_handlers(app)
    for router in ROUTERS:
        app.include_router(router)
    install_openapi(app)
    if DEMO_DIR.is_dir():
        app.mount("/demo", StaticFiles(directory=DEMO_DIR, html=True), name="demo")
    return app
