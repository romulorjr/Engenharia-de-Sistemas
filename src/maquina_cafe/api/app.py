"""Fábrica da aplicação FastAPI.

Importar este módulo não cria a aplicação nem lê o ambiente. Para executar:
``uvicorn maquina_cafe.api.app:create_app --factory``.
"""

from fastapi import FastAPI

from maquina_cafe import __version__
from maquina_cafe.api.auth import TokenService
from maquina_cafe.api.errors import register_error_handlers
from maquina_cafe.api.openapi import install_openapi
from maquina_cafe.api.responses import MoneyJSONResponse
from maquina_cafe.api.routes import ROUTERS
from maquina_cafe.config import Settings
from maquina_cafe.services.clock import Clock, SystemClock

TITLE = "Máquina de Café ESI"
DESCRIPTION = (
    "API REST de uma máquina de café automática (disciplina ESI). "
    "Valores monetários em reais com duas casas decimais (ADRs 0005 e 0007); "
    'erros no formato {"erro", "mensagem", "detalhes"?} (ADR 0003).'
)


def create_app(settings: Settings | None = None, *, clock: Clock | None = None) -> FastAPI:
    """Monta a aplicação.

    Usa ``settings`` quando informado; caso contrário, lê a configuração das
    variáveis de ambiente (``Settings.from_env``). ``clock`` substitui o relógio do
    sistema (testes; contrato C-05). Registra o contrato de erros, a resposta
    padrão que escreve dinheiro com duas casas, as rotas de ``ROUTERS`` e o OpenAPI
    ajustado.
    """
    resolved = settings if settings is not None else Settings.from_env()
    app = FastAPI(
        title=TITLE,
        version=__version__,
        description=DESCRIPTION,
        default_response_class=MoneyJSONResponse,
    )
    app.state.settings = resolved
    app.state.clock = clock if clock is not None else SystemClock()
    app.state.token_service = TokenService(resolved, app.state.clock)
    register_error_handlers(app)
    for router in ROUTERS:
        app.include_router(router)
    install_openapi(app)
    return app
