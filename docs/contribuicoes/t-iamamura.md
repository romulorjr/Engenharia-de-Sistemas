# Contribuição individual — Thales Iamamura

Entrega E06 (declaração de contribuição individual) e evidência para a E05 (histórico de contribuições). Issue [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23). Modelo criado em 30/11/2026; **preenchido só por Thales Iamamura**, na branch `docs/declaracao-t-iamamura`. Ninguém declara trabalho de outra pessoa ([contribuições](../contributions.md)).

- Conta GitHub: [t-iamamura](https://github.com/t-iamamura)
- Papel no grupo: _a preencher_

## Declaração (poucas linhas, como pede o PDF)
Não participei na elaboração do projeto. Apenas fui responsável por apresentar a interface e funcionamento do sistema no vídeo final da disciplina

## Evidências
N/A

### Issues de que fui responsável
| Issue (título no GitHub) | O que entreguei | PR |
|N/A|N/A|N/A|

### PRs de que fui autor
| PR | Arquivos ou módulos principais | Testes que escrevi |
|N/A|N/A|N/A|

### Revisões que fiz
| PR revisado | Data | Tipo (aprovação, mudanças pedidas, comentário) | Principal observação |
|N/A|N/A|N/A|N/A|

### Outras contribuições
N/A

| Contribuição | Link |
|N/A|N/A|

## Uso de agente de IA
N/A

## Como conferir
```bash
git log --author="t-iamamura" --oneline
gh api "repos/romulorjr/Engenharia-de-Sistemas/pulls?state=all&per_page=100" --jq '.[] | select(.user.login=="t-iamamura") | [.number, .title] | @tsv'
```

## Confirmação
- [X] Conferi que cada item acima tem link e corresponde ao histórico do Git.
- [X] Data da última revisão desta declaração: _13/12/2026_
