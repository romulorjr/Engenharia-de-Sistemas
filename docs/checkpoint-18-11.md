# Checkpoint de 18/11/2026

Issue [#22](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/22). Conversa com o docente sobre o andamento do projeto, prevista no PDF (seção 6).

**Situação:** realizado em 18/11/2026, confirmado pelo responsável (romulorjr) em 26/11/2026, no comentário que fechou a #22. Este registro só contém o que o histórico do Git e do GitHub comprova. Revisado em 14/12/2026: o repositório não guarda quem participou, o que foi dito nem o retorno do docente, e nada disso foi inferido.

## Estado do repositório na data
- Último commit em `main` antes de 18/11: `d1d8c44`, de 14/10/2026 (merge do PR #25). O commit seguinte em `main` é de 26/11 (PR #26).
- Sem código de aplicação, testes, CI ou banco: `src/` e `tests/` só tinham as pastas vazias das camadas (`api`, `domain`, `persistence`, `services`; `unit`, `integration`). Sem medição de cobertura.
- Issues #1 a #24 criadas em 14/10/2026, abertas e sem milestone (os milestones M1–M5 foram criados em 25/11). Labels e proteção de `main` planejadas, não aplicadas ([configuração do GitHub](configuracao-github.md)).

Consequência: o primeiro critério de aceite da #22 (demonstrar cardápio → crédito → pedido → conclusão → troco) não podia ser cumprido a partir do repositório.

## Material disponível no repositório em 18/11
O que foi mostrado na conversa não está registrado. Esta é a lista do material que existia em `d1d8c44` e podia ser apresentado:
- **Planejamento:** `README.md` ("Status: planejamento e estrutura inicial. A API ainda não está implementada."), `docs/requisitos.md` (transcrição do PDF e identificadores RN01–RN12, CAT01, EST01, ENG-*, E01–E07) e `docs/CONTEXT.md`.
- **Backlog e cronograma:** `docs/plano-de-projeto.md`, com as Fases 1–6 do PDF, o backlog P01–P24 ligado às issues #1–#24, critérios de aceite por issue, Definition of Done, regras de branch e commit e as sete entregas.
- **Riscos:** a tabela de riscos do plano, com nove itens: prazo e aprendizado da stack; débito duplicado ou estoque negativo; divergência de estado após reinício; requisitos ambíguos; SQLite e concorrência; cobertura apenas numérica; participação concentrada; vídeo e documentação tardios; administração do GitHub indisponível pelo conector.
- **Arquitetura inicial:** `docs/arquitetura.md` ("Arquitetura planejada": cliente → API → serviços → domínio e persistência → SQLite, com relógio substituível) e o [ADR 0001](adr/0001-escolha-da-stack.md) (stack: Python 3.12, FastAPI, SQLAlchemy, Alembic, SQLite, pytest, Ruff e Radon).
- **Rastreabilidade:** `docs/rastreabilidade.md`, requisito → issue → teste, com todos os testes ainda planejados.
- **GitHub:** templates de issue (`bug`, `feature`, `task`) e de PR, `.github/repository-setup.json` e `scripts/configure-github.ps1` (labels e milestones ainda não aplicados), `docs/configuracao-github.md`.

## Retorno do docente
Nenhum registro do retorno do docente foi guardado no repositório nem na issue #22. Para registrar, um integrante que participou precisa escrever aqui o que foi dito, com a data da anotação.

## Encaminhamentos
- 25/11/2026: replanejamento M1–M5 aprovado ([plano](plano-de-projeto.md#replanejamento-aprovado-em-25112026)), com congelamento de funcionalidades em 03/12 e linha de corte por prioridade.
- 25 e 26/11/2026: decisões de interpretação registradas em [requisitos](requisitos.md#decisões-de-interpretação-25112026) e ADRs 0002–0005.
- Pedidos do docente: nenhum registrado. As issues abertas depois do checkpoint (#27, #30, #31, #33 a #37 e #53) não citam o checkpoint nem o docente.

## Critérios de aceite da #22
| Critério | Situação |
|---|---|
| Demonstração de cardápio → crédito → pedido → conclusão → troco | Não atendido: não havia código em 18/11 |
| Estado do backlog, riscos, cobertura atual e limitações apresentados ao docente | Não verificável. O backlog, os riscos e as limitações estavam no plano de 14/10, e não havia cobertura para mostrar; o repositório não registra o que foi apresentado |

A #22 foi fechada em 26/11/2026 porque o evento já ocorreu. O fluxo que seria demonstrado foi implementado depois (M2, #5 e #7 a #11) e entra no vídeo (#35).
