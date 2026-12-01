# Checklist de entrega

Issue: [#24](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/24) "[P24] Auditar e entregar os sete artefatos". Entrega final: **09/12/2026**. Status: **modelo** (01/12/2026); a coluna "Situação" é preenchida no ensaio final.

## Os sete artefatos do PDF
| # | Artefato (PDF, seção 4) | Onde está | Como verificar | Responsável | Situação |
|---|---|---|---|---|---|
| E01 | Repositório com README (descrição, como rodar, como testar, decisões) | `README.md`; `docs/adr/` | Seguir o README em pasta limpa (ensaio abaixo), em Linux e em Windows | a definir | pendente |
| E02 | API em execução com Swagger ou Postman que demonstre o fluxo completo | `/docs` da aplicação; `docs/api/openapi.yaml`; coleção Postman (#21) | As 14 rotas no `/openapi.json`; coleção executa o fluxo do PDF sem erro | a definir | pendente |
| E03 | Relatório de qualidade (1 a 2 páginas): cobertura, análise estática, smells, métricas | `docs/quality-report.md` | Números iguais aos do último run verde de `main`; seção "Conclusão" preenchida | a definir | pendente |
| E04 | Documento de projeto: padrões (problema, padrão, benefícios e custos) e diagrama de uma página coerente com o código | `docs/documento-de-projeto.md` | Cada componente do diagrama existe no código; nenhum item "planejado" sobrando; cabe em uma página impressa | a definir | pendente |
| E05 | Histórico de contribuições no repositório | GitHub (commits, PRs, revisões); `docs/contributions.md` | Tabela de registro igual à lista de PRs mesclados | a definir | pendente |
| E06 | Declaração individual de cada aluno | `docs/contribuicoes/<conta>.md` | Cinco páginas preenchidas pelos próprios integrantes, com links | cada integrante | pendente |
| E07 | Vídeo de 10 a 15 minutos (código, testes, chamadas) | link no README; [roteiro](../video/roteiro.md) | Abre sem login; duração; commit e run da CI na descrição | a definir | pendente |

## Ensaio final em ambiente limpo
Executar em 07/12/2026, sobre o último commit de `main` com a CI verde, numa pasta nova e sem `.venv` nem banco antigos.

- [ ] `git clone` e checkout do commit; anotar o hash.
- [ ] Instalação pelo README (Linux/macOS e PowerShell).
- [ ] `ruff check .`, `ruff format --check .`, testes com cobertura ≥ 75% e `python scripts/ci/radon_gate.py src`: resultados iguais aos da CI.
- [ ] `python scripts/ci/smoke.py` OK.
- [ ] API no ar; fluxo do PDF pelo Swagger (roteiro do vídeo, "Fluxo do cliente") e do operador.
- [ ] Reiniciar a API e conferir que crédito, estoque, estado e pedidos continuam.
- [ ] Coleção Postman executada do começo ao fim.
- [ ] Interface web (#33), se estiver em `main`: roteiro manual da spec.

## Antes de entregar
- [ ] Nenhuma issue de M2 a M4 aberta sem justificativa; pendências declaradas no README.
- [ ] CHANGELOG: mover `[Unreleased]` para `[1.0.0] - 2026-12-09`.
- [ ] PR de release revisado (CHANGELOG e README) mesclado em `main`; depois, release `v1.0.0` criada no GitHub sobre esse commit de merge (nunca push direto em `main`).
- [ ] Links do vídeo, do relatório e do documento de projeto no README.
- [ ] Revisão do checklist por um segundo integrante.
