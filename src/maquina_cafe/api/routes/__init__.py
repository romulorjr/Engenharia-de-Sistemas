"""Rotas da API, uma por módulo. ``create_app`` inclui todos os ``ROUTERS``.

Cada issue que cria rotas acrescenta o seu router a esta tupla (contrato C-04).
"""

from maquina_cafe.api.routes import credit, login, maintenance, orders, products, report, stock

ROUTERS = (
    login.router,
    products.router,
    credit.router,
    orders.router,
    maintenance.router,
    stock.router,
    report.router,
)
