# Contribuição individual — Rodrigo Franco de Moraes

Entrega E06 (declaração de contribuição individual) e evidência para a E05 (histórico de contribuições). Issue [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23). Modelo criado em 30/11/2026; **preenchido só por Rodrigo Franco de Moraes**, na branch `docs/declaracao-rodr1gofm`. Ninguém declara trabalho de outra pessoa ([contribuições](../contributions.md)).

- Conta GitHub: [rodr1gofm](https://github.com/rodr1gofm)
- Papel no grupo: concepção do projeto; revisão, teste local e aprovação de PRs (desde 01/12/2026); apresentação dos blocos 4 e 7 do vídeo

## Declaração (poucas linhas, como pede o PDF)
Participei da concepção do projeto junto com o grupo, nas discussões sobre o enunciado e as regras de negócio, a arquitetura e a stack, e a divisão das tarefas e do vídeo. Essas conversas foram feitas fora do repositório.
Na fase de revisão, li os diffs, rodei os testes no meu computador e aprovei PRs.
Aprovei o #55 (inicialização do banco pela aplicação) e o #56 (roteiro do vídeo e checklist de entrega).
Em 08/12 revisei o #71 (roteiro do vídeo) e o #72 (verificação do README no Windows), rodando a suíte completa, conferindo as linhas de código citadas no roteiro e testando a demonstração na API.
Não escrevi código de produção nem testes.
No vídeo, apresento testes, cobertura e CI (bloco 4) e persistência e recuperação após reinício (bloco 7).

## Evidências
Cada linha precisa de um link verificável. O docente cruza esta lista com o histórico do Git.

### Issues de que fui responsável
| Issue (título no GitHub) | O que entreguei | PR |
|---|---|---|
| Nenhuma issue atribuída à conta rodr1gofm | | |

### PRs de que fui autor
| PR | Arquivos ou módulos principais | Testes que escrevi |
|---|---|---|
| Este PR (declaração E06) | `docs/contribuicoes/rodr1gofm.md` | nenhum (documentação) |

### Revisões que fiz
Lista completa: [PRs revisados por rodr1gofm](https://github.com/romulorjr/Engenharia-de-Sistemas/pulls?q=is%3Apr+reviewed-by%3Arodr1gofm).

| PR revisado | Data | Tipo (aprovação, mudanças pedidas, comentário) | Principal observação |
|---|---|---|---|
| [#55](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/55) `create_app` abre e inicializa o banco (#4) | 01/12 | Aprovação | |
| [#56](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/56) roteiro do vídeo e checklist de entrega (#35, #24) | 01/12 | Aprovação | |
| [#71](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/71) roteiro do vídeo em teleprompter (#35) | 08/12 | Revisão | Conferi as linhas de código e os números citados (674 testes, 100% de cobertura) e testei os blocos 5 a 7 na API. Apontei que a frase "no máximo quatrocentas linhas" do bloco 8 estava errada, já que o #32 teve cerca de 1.450 linhas |
| [#72](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/72) README verificado no Windows (#24) | 08/12 | Revisão | Conferi os 495 testes com 100% de cobertura no commit `ff29082` |

### Outras contribuições
Specs, ADRs, relatório de qualidade, documento de projeto, vídeo, testes manuais (por exemplo, os comandos de Windows do README).

| Contribuição | Link |
|---|---|
| Concepção: enunciado e regras de negócio | [requisitos](../requisitos.md) |
| Concepção: arquitetura e stack | [arquitetura](../arquitetura.md), [ADR 0001](../adr/0001-escolha-da-stack.md) |
| Concepção: divisão de tarefas e do vídeo | [plano de projeto](../plano-de-projeto.md), [roteiro do vídeo](../video/roteiro.md) |
| Rodei a API no meu computador (Windows, Python 3.12) em 14/12/2026 para gravar o vídeo | [README](../../README.md#executar-localmente) |
| Vídeo: blocos 4 (testes, cobertura e CI) e 7 (persistência e recuperação após reinício) | [roteiro do vídeo](../video/roteiro.md) |

## Uso de agente de IA
Usei o Claude nas revisões do #71 e do #72, para rodar a suíte, conferir as referências de código e testar a demonstração. Li os resultados e decidi o que apontar na revisão. Também usei o Claude para preparar a gravação dos meus blocos do vídeo. Não usei o Kiro.

## Como conferir
```bash
git log --author="rodr1gofm" --oneline
gh api "repos/romulorjr/Engenharia-de-Sistemas/pulls?state=all&per_page=100" --jq '.[] | select(.user.login=="rodr1gofm") | [.number, .title] | @tsv'
```

## Confirmação
- [x] Conferi que cada item acima tem link e corresponde ao histórico do Git.
- [x] Data da última revisão desta declaração: 14/12/2026
