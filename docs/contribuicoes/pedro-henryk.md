# Contribuição individual — Pedro Henryk Bezerra Souza

Entrega E06 (declaração de contribuição individual) e evidência para a E05 (histórico de contribuições). Issue [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23). Modelo criado em 30/11/2026; **preenchido só por Pedro Henryk Bezerra Souza**, na branch `docs/declaracao-pedro-henryk`. Ninguém declara trabalho de outra pessoa ([contribuições](../contributions.md)).

- Conta GitHub: [pedro-henryk](https://github.com/pedro-henryk)
- Papel no grupo: _a preencher_

## Declaração (poucas linhas, como pede o PDF)
_A preencher: o que você fez (módulos, testes, revisões), em 3 a 6 linhas, com as suas palavras._

## Evidências
Cada linha precisa de um link verificável. O docente cruza esta lista com o histórico do Git.

### Issues de que fui responsável
| Issue (título no GitHub) | O que entreguei | PR |
|---|---|---|
| _ex.: [P07] Inserir crédito e validar limites (#7)_ | _`domain/credit.py`, rotas `POST /credito` e `GET /status`_ | _#nn_ |

### PRs de que fui autor
| PR | Arquivos ou módulos principais | Testes que escrevi |
|---|---|---|
| _#nn_ | | |

### Revisões que fiz
| PR revisado | Data | Tipo (aprovação, mudanças pedidas, comentário) | Principal observação |
|---|---|---|---|
| _#nn_ | | | |

### Outras contribuições
Specs, ADRs, relatório de qualidade, documento de projeto, vídeo, testes manuais (por exemplo, os comandos de Windows do README).

| Contribuição | Link |
|---|---|
| | |

## Uso de agente de IA
_A preencher: se usou o Kiro ou outro agente, em quais PRs, e o que você revisou ou mudou no que ele gerou. Commits com autor `Kiro Agent` contam para quem pediu o trabalho e revisou ([contribuições](../contributions.md#uso-de-agente-de-ia))._

## Como conferir
```bash
git log --author="pedro-henryk" --oneline
gh api "repos/romulorjr/Engenharia-de-Sistemas/pulls?state=all&per_page=100" --jq '.[] | select(.user.login=="pedro-henryk") | [.number, .title] | @tsv'
```

## Confirmação
- [ ] Conferi que cada item acima tem link e corresponde ao histórico do Git.
- [ ] Data da última revisão desta declaração: _DD/MM/2026_
