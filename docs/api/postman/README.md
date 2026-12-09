# Coleção Postman (E02)

`maquina-cafe.postman_collection.json` (formato v2.1) roda o fluxo completo da máquina, em ordem:

1. **Cliente, fluxo do PDF:** exemplos 1 a 7 (cardápio, R$ 10,00, cappuccino com 2 açúcares, pedido recusado durante o preparo, conclusão depois de 12 s, crédito insuficiente, troco de R$ 3,50).
2. **Cliente, cancelamento:** o preço volta ao crédito, o segundo cancelamento é 409.
3. **Operador:** sem token (exemplo 8), login, estoque (exemplo 9), manutenção, reabastecimento (e o 422 acima da capacidade), limpeza, preço e relatório.

Cada requisição tem testes (`pm.test`) com o status e os campos esperados.

## Como rodar
1. Inicie a API com um **banco novo** e as variáveis do operador (README, "Executar localmente"). Com um banco já usado, os números do estoque e do relatório não batem.
2. No Postman: *Import* → este arquivo. Em *Variables* da coleção, preencha `usuario` e `senha` com `OPERADOR_USUARIO` e `OPERADOR_SENHA`; `baseUrl` é `http://127.0.0.1:8000`.
3. *Run collection*, na ordem. A requisição "5. Pedido depois de 12 s" espera 12,5 s antes de enviar.

Linha de comando, com Node.js: `npx newman run docs/api/postman/maquina-cafe.postman_collection.json --env-var usuario=operador --env-var senha=...`.

## Verificação automática
`tests/integration/test_postman_collection.py` executa as 23 requisições contra a aplicação na CI, com relógio falso no lugar da espera, e confere as mesmas asserções. Se uma rota mudar sem a coleção acompanhar, a CI falha.
