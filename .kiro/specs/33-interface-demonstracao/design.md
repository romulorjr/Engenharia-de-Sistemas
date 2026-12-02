# Design — Interface web de demonstração (#33)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026).

## Visão geral
```mermaid
flowchart LR
  Browser["Navegador: /demo/"] -->|GET| Static["StaticFiles: api/static/demo/"]
  Browser -->|fetch JSON, mesma origem| Api["Rotas da API (/produtos, /status, /credito, /troco, /pedidos, /operador/*)"]
  Api --> Services["services / domain"]
```
A página é um cliente da API, como Swagger ou Postman. Não importa nada do Python e não conhece regra nenhuma.

## Decisões
| Decisão | Escolha | Alternativa rejeitada e motivo |
|---|---|---|
| Como servir | `StaticFiles` do Starlette (já instalado com o FastAPI) montado em `/demo`, com `html=True` | `file://`: a página teria outra origem e o back-end precisaria liberar CORS |
| Arquivos | `src/maquina_cafe/api/static/demo/index.html`, `app.js`, `style.css`, no pacote por `package-data` | Pasta fora do pacote: não entra no wheel nem no `pip install` |
| Atualização do preparo | consulta a `GET /pedidos/{id}` a cada 2 s enquanto o status for `EM_PREPARO` | WebSocket ou SSE: exigiria rota nova fora do PDF |
| Crédito | campo numérico livre, sem botões das seis moedas | Botões fixos repetiriam a regra RN01 no cliente |
| Açúcar | campo numérico livre | Seletor 0–3 repetiria a regra RN02 |
| Token do operador | variável em memória; perde-se ao recarregar | `localStorage`: fica exposto a qualquer script da origem |
| Montagem | `create_app` monta `/demo` só se a pasta existir no pacote | Montar sempre: quebraria a aplicação se a pasta não fosse empacotada |

## Arquivos
```text
src/maquina_cafe/api/static/demo/index.html    duas áreas (cliente, operador), formulários com <label>
src/maquina_cafe/api/static/demo/app.js        chamadas fetch, renderização com textContent, consulta periódica
src/maquina_cafe/api/static/demo/style.css     uma coluna em telas estreitas
src/maquina_cafe/api/app.py                    app.mount("/demo", StaticFiles(...))
pyproject.toml                                 package-data: api/static/demo/*
tests/integration/test_demo_page.py
```

## Interface com a API
`app.js` tem uma única função de chamada:

```javascript
async function api(method, path, body) // devolve {ok, status, data}; nunca lança por erro HTTP
```
- Cabeçalho `Authorization: Bearer <token>` só nas rotas `/operador/*`, se houver token.
- Corpo de erro mostrado como "HTTP 402 CREDITO_INSUFICIENTE: Crédito de R$ 3,50 não cobre o preço de R$ 7,00.".
- Lista de rotas usadas, numa constante `ROUTES` no topo do arquivo, conferida pelo teste `test_demo_routes_exist_in_openapi`.

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_demo_page_is_served` | `tests/integration/test_demo_page.py` | integração | `GET /demo/` → 200 `text/html`; `app.js` e `style.css` → 200 | 5.1 |
| `test_demo_routes_exist_in_openapi` | `tests/integration/test_demo_page.py` | integração | cada par método + caminho de `ROUTES` em `app.js` existe no `/openapi.json` da aplicação | 1.3 |
| `test_demo_script_has_no_business_constants` | `tests/integration/test_demo_page.py` | integração | `app.js` não contém os preços, capacidades, limiares, denominações nem o limite de R$ 50,00 do PDF | 1.1 |
| `test_demo_script_never_uses_inner_html` | `tests/integration/test_demo_page.py` | integração | `app.js` não usa `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `localStorage`, `sessionStorage` nem `document.cookie` | 3.1, 5.2 |
| `test_demo_files_are_packaged` | etapa "Pacote" da CI | CI | o wheel contém os três arquivos de `api/static/demo/` | 5.3 |

**Roteiro manual** (evidência no PR, com capturas): exemplo de fluxo do PDF (R$ 10,00, cappuccino com 2 açúcares, PREPARANDO, CONCLUIDO, troco R$ 3,50); pedido durante o preparo (409); crédito insuficiente (402); cancelamento; login do operador, estoque, manutenção, reabastecimento acima da capacidade (422), limpeza, preço, relatório; token expirado (401 e novo login).

## Riscos
| Risco | Mitigação |
|---|---|
| A interface atrasar a API | Só começa depois do fluxo do cliente em `main`; prioridade da API decidida em 30/11 |
| JavaScript sem cobertura medida | Fora da medição do Python (ADR 0006); testes estruturais acima e roteiro manual no PR |
| Rotas mudarem depois da interface | `test_demo_routes_exist_in_openapi` falha na CI |
