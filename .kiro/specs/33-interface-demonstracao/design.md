# Design — Interface web de demonstração (#33)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026), mesclado no [PR #52](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/52); implementado em `main` pelos [PR #83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83), [PR #84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84) e [PR #88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88).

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
| Crédito | botões de moedas e cédulas no HTML (atalhos) mais um campo de valor livre (decisão de 12/12) | Só o campo livre (decisão inicial): o painel não pareceria uma máquina. Os botões só enviam o valor; o servidor continua recusando o que não for denominação aceita |
| Açúcar | contador `−`/`+` que não fica negativo e não tem limite superior (decisão de 12/12) | Seletor 0–3: repetiria a regra RN02. Com o contador, pedir 4 porções mostra a recusa do servidor |
| Visual | painel de máquina física: display de LED (estado, crédito, mensagem), teclas de bebida geradas por `GET /produtos`, entrada de moedas e cédulas, botão Troco/Cancelar, saída com copo que enche até a `previsaoTermino` | Formulários simples (versão do #83): funcionais, mas sem cara de máquina para o vídeo |
| Troco / Cancelar | um botão: com um pedido em preparo na tela, `POST /pedidos/{id}/cancelar`; sem pedido em preparo, `POST /troco` | Dois botões: mais explícito, menos parecido com a máquina real. Se o pedido já tiver concluído, o servidor responde 409 e a página atualiza o pedido |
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
async function api([method, modelo], { params, body } = {}) // devolve {ok, status, data}; nunca lança por erro HTTP
```
- Cabeçalho `Authorization: Bearer <token>` só nas rotas `/operador/*`, se houver token. Resposta 401 de uma rota do operador com token descarta o token e mostra o login de novo.
- Corpo de erro mostrado como "HTTP 402 CREDITO_INSUFICIENTE: Crédito de R$ 3,50 não cobre o preço de R$ 7,00.".
- Lista de rotas usadas, numa constante `ROUTES` no topo do arquivo (`chave: ["MÉTODO", "/caminho/{param}"]`), conferida pelo teste `test_demo_routes_exist_in_openapi`. Toda chamada é `api(ROUTES.chave, ...)`; `fetch` aparece uma vez só, e não há URL absoluta.
- Status 0 no resultado indica falha de rede (Requisito 4.2).
- `app.js` é carregado como módulo (`type="module"`): as variáveis, inclusive o token do operador, não ficam em `window`.

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_demo_page_is_served` | `tests/integration/test_demo_page.py` | integração | `GET /demo/` → 200 `text/html`; `app.js` e `style.css` → 200; a página contém "Café" e os elementos do painel (display, cardápio, Troco/Cancelar, copo); `GET /demo` → 307 para `/demo/` (12/12) | 5.1 |
| `test_demo_routes_exist_in_openapi` | `tests/integration/test_demo_page.py` | integração | cada par método + caminho de `ROUTES` em `app.js` existe no `/openapi.json` da aplicação; fora de `ROUTES` o único caminho é o prefixo `/operador/`; não há URL absoluta; toda rota declarada é usada | 1.3 |
| `test_demo_script_has_no_business_constants` | `tests/integration/test_demo_page.py` | integração | fora dos comentários, os únicos números de `app.js` são 0, 401 (descarta o token) e 2000 (intervalo de consulta), e não há `R$` seguido de número: nenhum preço, capacidade, limiar, denominação, faixa de açúcar ou limite de crédito do PDF; desde 12/12, moedas e cédulas são `data-valor` no HTML, há campo de valor livre, e `app.js` só envia o valor a `POST /credito` | 1.1 |
| `test_app_starts_without_demo_folder` | `tests/integration/test_demo_page.py` | integração | sem a pasta da página, a aplicação sobe, as rotas respondem e `/demo/` dá 404 | 5.1 |
| `test_demo_missing_file_uses_error_envelope` | `tests/integration/test_demo_page.py` | integração | arquivo inexistente em `/demo/` → 404 `NAO_ENCONTRADO` no envelope do ADR 0003 | 4.1 |
| `test_demo_script_never_uses_inner_html` | `tests/integration/test_demo_page.py` | integração | `app.js` não usa `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `localStorage`, `sessionStorage` nem `document.cookie` | 3.1, 5.2 |
| etapa "Pacote (migrações e demonstração no wheel)" (não é função de teste) | `.github/workflows/ci.yml` | CI | o wheel contém os três arquivos de `api/static/demo/` | 5.3 |

**Roteiro manual** (evidência no PR, com capturas): exemplo de fluxo do PDF (R$ 10,00, cappuccino com 2 açúcares, PREPARANDO, CONCLUIDO, troco R$ 3,50); pedido durante o preparo (409); crédito insuficiente (402); cancelamento; login do operador, estoque, manutenção, reabastecimento acima da capacidade (422), limpeza, preço, relatório; token expirado (401 e novo login).

## Riscos
| Risco | Mitigação |
|---|---|
| A interface atrasar a API | Só começa depois do fluxo do cliente em `main`; prioridade da API decidida em 30/11 |
| JavaScript sem cobertura medida | Fora da medição do Python (ADR 0006); testes estruturais acima e roteiro manual no PR |
| Rotas mudarem depois da interface | `test_demo_routes_exist_in_openapi` falha na CI |
