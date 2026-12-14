# Checklist de entrega

Issue: [#24](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/24) "[P24] Auditar e entregar os sete artefatos". Prazo de entrega do PDF: **09/12/2026**. Das issues abaixo, só a #24 tem responsável atribuído no GitHub (BrunoKraker). Status: **situação em 14/12/2026**, preenchida com o que o repositório e a CI comprovam. O ensaio final ainda não foi registrado; cada item aberto diz o que falta.

Última CI verde de `main`: commit `3d0c2a1`, [run 49404664676](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49404664676) (674 testes, 100% de linhas e ramos, Ruff, Radon, pacote e fumaça sem falhas).

## Os sete artefatos do PDF
| # | Artefato (PDF, seção 4) | Onde está | Como verificar | Issue | Situação |
|---|---|---|---|---|---|
| E01 | Repositório com README (descrição, como rodar, como testar, decisões) | `README.md`; `docs/adr/` | Seguir o README em pasta limpa (ensaio abaixo), em Linux e em Windows | #1, #24 | README com a situação final em 14/12/2026. A CI instala e testa em ambiente novo a cada push em `main` (Linux); os comandos de Windows foram executados em 08/12/2026 no commit `ff29082` (README). Falta o ensaio no commit entregue |
| E02 | API em execução com Swagger ou Postman que demonstre o fluxo completo | `/docs` da aplicação; `docs/api/openapi.yaml`; coleção Postman | As 14 rotas no `/openapi.json`; coleção executa o fluxo do PDF sem erro | #21 | As 14 rotas estão implementadas; `test_openapi_contract` e `test_postman_collection_runs_end_to_end` passam na CI. Falta rodar a coleção e o Swagger à mão no ensaio |
| E03 | Relatório de qualidade (1 a 2 páginas): cobertura, análise estática, smells, métricas | `docs/quality-report.md` | Números iguais aos do último run verde de `main`; seção "Conclusão" preenchida | #20 | Pronto: versão final com conclusão, números do run 49404664676. Falta conferir no commit entregue |
| E04 | Documento de projeto: padrões (problema, padrão, benefícios e custos) e diagrama de uma página coerente com o código | `docs/documento-de-projeto.md` | Cada componente do diagrama existe no código; nenhum item "planejado" sobrando; cabe em uma página impressa | #34 | Conferido com o código em 14/12/2026 (seção 4 do documento); nenhum item planejado. Falta conferir no PDF da entrega que o diagrama cabe em uma página |
| E05 | Histórico de contribuições no repositório | GitHub (commits, PRs, revisões); `docs/contributions.md` | Tabela de registro igual à lista de PRs mesclados | #23 | Commits, PRs e revisões estão no GitHub. O registro em `docs/contributions.md` é completado pela equipe; a comparação com os PRs mesclados ainda não foi feita |
| E06 | Declaração individual de cada aluno | `docs/contribuicoes/<conta>.md` | Cinco páginas preenchidas pelos próprios integrantes, com links | #23 | Responsabilidade de cada integrante. Este checklist não registra a situação individual; a auditoria confere se as cinco páginas estão preenchidas e confirmadas |
| E07 | Vídeo de 10 a 15 minutos (código, testes, chamadas) | link no README; [roteiro](../video/roteiro.md) | Abre sem login; duração; commit e run da CI na descrição | #35 | Roteiro de teleprompter em `main`. Não há link de vídeo no repositório: falta gravar e publicar |

## Ensaio final em ambiente limpo
Planejado para 07/12/2026 e não registrado no repositório até 14/12/2026. Executar sobre o último commit de `main` com a CI verde, numa pasta nova e sem `.venv` nem banco antigos, e marcar cada item com o resultado.

- [ ] `git clone` e checkout do commit; anotar o hash.
- [ ] Instalação pelo README (Linux/macOS e PowerShell). Já existe: instalação na CI a cada push (Linux) e comandos de Windows executados em 08/12 no commit `ff29082`.
- [ ] `ruff check .`, `ruff format --check .`, testes com cobertura ≥ 75% e `python scripts/ci/radon_gate.py src`: resultados iguais aos da CI (674 testes, 100%, 0 avisos de classe C).
- [ ] `python scripts/ci/smoke.py` OK. Já existe: fumaça verde no run 49404664676.
- [ ] Banco criado do zero com `python -m alembic upgrade head` ou pela subida da API.
- [ ] API no ar; fluxo do PDF pelo Swagger (roteiro do vídeo, "Fluxo do cliente") e do operador. Já existe: o mesmo fluxo roda na CI pela coleção Postman, com relógio falso.
- [ ] Reiniciar a API e conferir que crédito, estoque, estado e pedidos continuam. Já existe: `tests/integration/test_restart_recovery.py` na CI.
- [ ] Coleção Postman executada do começo ao fim no Postman ou com `newman`.
- [ ] Interface web (#33): roteiro manual do README. Já existe: roteiro de 28 passos em Chrome headless em 12/12, descrito no [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88).

## Antes de entregar
- [x] Nenhuma issue de M2 a M4 aberta sem justificativa; pendências declaradas no README. M2 e M3 sem issue aberta; em M4 só a #30, adiada pela decisão de 28/11/2026. Pendências na seção "Pendências da entrega" do README.
- [ ] CHANGELOG: mover `[Unreleased]` para `[1.0.0] - 2026-12-09` (versão e data planejadas em 01/12). Não feito; versão e data dependem de decisão do responsável.
- [ ] PR de release revisado (CHANGELOG e README) mesclado em `main`; depois, release `v1.0.0` criada no GitHub sobre esse commit de merge (nunca push direto em `main`). Não feito: não há release nem tag de versão no GitHub.
- [ ] Links do vídeo, do relatório e do documento de projeto no README. O README liga o relatório e o documento de projeto; falta o link do vídeo.
- [ ] Revisão do checklist por um segundo integrante. Não registrada.
