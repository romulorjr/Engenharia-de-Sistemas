# Contribuição individual — Bruno de Andrade Gama Kraker

Entrega E06 (declaração de contribuição individual) e evidência para a E05 (histórico de contribuições). Issue [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23). Modelo criado em 30/11/2026; **preenchido só por Bruno de Andrade Gama Kraker**, na branch `docs/declaracao-brunokraker`. Ninguém declara trabalho de outra pessoa ([contribuições](../contributions.md)).

- Conta GitHub: [BrunoKraker](https://github.com/BrunoKraker)
- Papel no grupo: revisão e teste local de PRs; verificação do README no Windows (#24)

## Declaração (poucas linhas, como pede o PDF)
Revisei e testei localmente, no Windows, os PRs da fila de pedidos e operador: rodei as suítes de teste,
conferi as rotas no Swagger e li o código e os testes de cada um antes de aprovar ou comentar.
Revisei o roteiro do vídeo, conferindo as linhas citadas no meu bloco contra o código.
Verifiquei os passos de instalação do README no Windows (#24). No vídeo, apresento o bloco 3:
a regra de aceitação do pedido (RN02, RN03) e os testes que a provam.

## Evidências

### Issues de que fui responsável
| Issue (título no GitHub) | O que entreguei | PR |
|---|---|---|
| [P24] Auditar e entregar os sete artefatos (#24), parte Windows | Verificação do README no Windows | [#72](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/72)|

### PRs de que fui autor
| PR | Arquivos ou módulos principais | Testes que escrevi |
|---|---|---|
| [#72](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/72) | `README.md`, `docs/CONTEXT.md`, `CHANGELOG.md` | nenhum (documentação) |
| #<número do PR> | `docs/contribuicoes/brunokraker.md` | nenhum (documentação) |

### Revisões que fiz
| PR revisado | Data | Tipo | Principal observação |
|---|---|---|---|
| [#68](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/68) | 08/12/2026 | Aprovação | Testes de pedido e migrações passando; o índice parcial impede dois pedidos EM_PREPARO |
| [#71](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/71) | 08/12/2026 | Aprovação | Linhas e arquivos citados no bloco 3 conferidos contra o código |
| [#63](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/63) | 08/12/2026 | Comentário | 527 testes; fluxo do PDF no Swagger (201 e 409); rollback garante a RN03. Mesclado na branch empilhada; o código entrou na main pelo #73 |
| [#66](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/66) | 08/12/2026 | Comentário | 582 testes; transições da RN08 conferidas no Swagger (200, 409, 503, 401). Mesclado na branch empilhada; o código entrou na main pelo #73 |
| [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) | 09/12/2026 | Aprovação | Consolidação do lote 2: 595 testes; commits e código conferidos contra o #63 a #67 |
| [#75](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/75) | 09/12/2026 | Comentário | 614 testes; RN07 (limpeza a cada 30 preparos) e rota de limpeza conferidas no Swagger |
| [#79](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/79) | 09/12/2026 | Comentário | 659 testes; reinício manual da API com pedido em preparo: estado e crédito preservados |
| [#83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83) | 09/12/2026 | Comentário | 606 testes; página /demo/ testada no navegador; sem innerHTML nem regra de negócio no script |

### Outras contribuições
| Contribuição | Link |
|---|---|
| Teste manual da API (Swagger e /demo/) no Windows, durante as revisões | PRs #68, #63, #66, #73, #75, #79 e #83 acima |
| Bloco 3 do vídeo | <link do vídeo> |

## Uso de agente de IA
Usei o Claude para analisar o repositório e o enunciado, entender a organização do projeto e o
fluxo de revisão no GitHub, e como guia durante as revisões. Os testes, as chamadas no Swagger e a
leitura do código foram feitos por mim; as aprovações e os comentários refletem o que eu verifiquei.

## Como conferir
```bash
git log --author="BrunoKraker" --oneline
gh api "repos/romulorjr/Engenharia-de-Sistemas/pulls?state=all&per_page=100" --jq '.[] | select(.user.login=="BrunoKraker") | [.number, .title] | @tsv'
```

## Confirmação
- [ ] Conferi que cada item acima tem link e corresponde ao histórico do Git.
- [ ] Data da última revisão desta declaração: _DD/MM/2026_
