# Requisitos — Interface web de demonstração (#33)

Issue: [#33](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/33). Requisitos de rastreabilidade: E02 (API em execução que demonstre o fluxo completo), E07 (vídeo). Milestone: M5 – Entrega. Decisão do responsável de 30/11/2026: a interface faz parte do produto final pretendido, com área do cliente e área do operador; a API funcional, testada e documentada continua sendo a prioridade.

Status: **rascunho** (30/11/2026), mesclado no [PR #52](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/52); implementado em `main` pelos [PR #83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83), [PR #84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84) e [PR #88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88). Implementação só depois do fluxo do cliente estável em `main`: cardápio ([P05]), crédito e status ([P07]), troco ([P08]), pedido ([P09]), preparo ([P10]) e cancelamento ([P11]).

## Introdução
O PDF diz que o painel da máquina "é apenas um cliente" e que a API pode ser consumida por Swagger ou Postman (seção 1). Esta interface é esse painel, em uma página web: chama as rotas da API e mostra as respostas. Toda regra continua no back-end. Se o back-end recusar uma operação, a interface mostra a `mensagem` do erro.

## Glossário
- **Área do cliente:** cardápio, crédito, pedido, acompanhamento do preparo, cancelamento e troco.
- **Área do operador:** login, estoque, reabastecimento, manutenção, limpeza, preço e relatório.

## Requisito 1 — Sem regra de negócio no cliente
1. A interface NÃO DEVE conter preços, receitas, capacidades, limiares, denominações aceitas, limite de crédito, faixa de açúcar nem regras de estado. Todo valor exibido DEVE vir de uma resposta da API.
   - **Exceção decidida pelo responsável em 12/12/2026 (painel de máquina, #88):** os botões de moedas e cédulas (R$ 0,50, 1, 2, 5, 10 e 20) ficam no HTML como atalhos de valor, e o açúcar é um contador sem limite superior. Os dois só enviam o valor: quem aceita ou recusa é o servidor (RN01, RN02). O campo de valor livre continua, para mostrar a recusa de um valor fora das denominações.
2. A interface NÃO DEVE bloquear uma ação por conta própria (por exemplo, desabilitar o pedido por falta de crédito). Ela envia a requisição e mostra o resultado.
3. Cada chamada DEVE usar uma rota documentada no OpenAPI da aplicação.

## Requisito 2 — Área do cliente
1. A página DEVE listar as bebidas de `GET /produtos` com nome, preço, tempo de preparo e disponibilidade.
2. DEVE mostrar estado da máquina e crédito de `GET /status`, atualizados depois de cada operação.
3. DEVE permitir inserir um valor de crédito (`POST /credito`) digitado pelo cliente.
4. DEVE permitir criar um pedido escolhendo a bebida e as porções de açúcar (`POST /pedidos`) e mostrar id, preço, crédito restante e previsão de término.
5. ENQUANTO o pedido estiver EM_PREPARO, a página DEVE consultar `GET /pedidos/{id}` a cada 2 segundos e mostrar CONCLUIDO sem recarregar.
6. DEVE permitir cancelar o pedido em preparo (`POST /pedidos/{id}/cancelar`) e mostrar o valor restituído.
7. DEVE permitir pedir o troco (`POST /troco`) e mostrar o valor devolvido.

## Requisito 3 — Área do operador
1. DEVE ter login (`POST /operador/login`). O token fica só na memória da página (variável JavaScript): NÃO DEVE ir para `localStorage`, `sessionStorage` ou cookie.
2. Com token, DEVE mostrar o estoque e os alertas (`GET /operador/estoque`) e permitir reabastecer, entrar e sair da manutenção, registrar limpeza, alterar preço e consultar o relatório por período.
3. QUANDO a API responder 401, a página DEVE descartar o token e pedir login de novo.

## Requisito 4 — Erros
1. Toda resposta de erro DEVE aparecer com o código HTTP, o `erro` e a `mensagem` do envelope (ADR 0003); `detalhes`, quando houver, em lista.
2. Falha de rede DEVE aparecer como mensagem própria, sem travar a página.

## Requisito 5 — Entrega e segurança
1. A página DEVE ser servida pela própria API, na mesma origem (sem CORS).
2. Textos vindos da API DEVEM ser inseridos como texto (`textContent`), nunca como HTML, para não executar conteúdo recebido.
3. Sem framework, sem etapa de build e sem dependência nova de Python.
4. O README DEVE ter o endereço da página e um roteiro de demonstração.

## Fora do escopo
Testes automatizados no navegador; internacionalização; acessibilidade além de rótulos em todos os campos e foco visível; responsividade além de uma coluna em telas estreitas.
