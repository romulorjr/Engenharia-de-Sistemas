# Requisitos — #4 Criar banco, migrações e inicialização idempotente

Issue: [#4](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/4). Requisitos de rastreabilidade: ENG-PERSIST, EST01 ("Ao iniciar pela primeira vez, todos os reservatórios estão cheios"). Milestone: M2 – Fluxo do cliente (veio de M1 em 28/11/2026, [#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31)). Decisões aplicáveis: [ADR 0001, adendo de 29/11](../../../docs/adr/0001-escolha-da-stack.md#adendo-de-29112026--um-único-processo) (um único processo), [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md) (SQLAlchemy 2.x + Alembic + SQLite; unidade de trabalho; `BEGIN IMMEDIATE`), [ADR 0006](../../../docs/adr/0006-estrategia-de-testes.md) (SQLite em arquivo temporário nos testes).

Status: **aprovada** pelo responsável em 29/11/2026 (rascunho de 28/11). Implementação depois da #18 e da confirmação da proteção de `main` (#27) pelo responsável. Implementada em `main` em quatro PRs ([PR #41](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/41), [PR #45](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/45), [PR #54](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/54) e [PR #55](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/55)), de 30/11 a 01/12/2026.

## Introdução
O PDF exige que estoque, crédito, estado da máquina e pedidos sobrevivam a uma reinicialização. Esta spec cria a base de persistência: conexão com o SQLite configurada para transações imediatas, migrações Alembic, a primeira versão do esquema com o estado da máquina e os seis reservatórios, a inicialização que deixa os reservatórios cheios só na primeira vez e a unidade de trabalho que os serviços vão usar. Não cria rotas nem regras RN01–RN12. Pedidos e preços entram nas issues que os usam (#9 e #5), cada uma com sua migração.

## Glossário
- **Unidade de trabalho:** bloco `with` que abre uma transação, entrega os repositories e faz `COMMIT` no fim ou `ROLLBACK` em caso de exceção (ADR 0002).
- **Inicialização:** aplicação das migrações pendentes, feita ao iniciar a API.
- **Reinício:** nova instância da aplicação, ou novo engine, apontando para o mesmo arquivo de banco.

## Requisito 1 — Banco configurável
**História:** Como integrante, quero que a API use o arquivo de banco indicado na configuração.

Critérios de aceite:
1. O SISTEMA DEVE abrir o banco indicado por `Settings.database_url` (`MAQUINA_CAFE_DATABASE_URL`, padrão `sqlite:///maquina_cafe.db`).
2. Toda conexão DEVE ativar chaves estrangeiras e esperar até 5 segundos por um bloqueio antes de falhar.
3. SE o banco não puder ser aberto na inicialização, ENTÃO a aplicação NÃO DEVE iniciar, e o erro DEVE indicar a URL.

## Requisito 2 — Migrações versionadas
**História:** Como integrante, quero que o esquema evolua por migrações revisadas no PR, para o banco de qualquer máquina chegar ao mesmo estado.

Critérios de aceite:
1. O esquema DEVE ser criado e alterado só por migrações Alembic dentro de `persistence/`, configuradas com `render_as_batch=True`.
2. QUANDO a API iniciar, O SISTEMA DEVE aplicar as migrações pendentes.
3. O repositório DEVE permitir aplicar e criar migrações pela linha de comando (`alembic upgrade head`, `alembic revision`), usando a mesma configuração da aplicação.
4. A migração inicial DEVE ter `downgrade`, e aplicar, reverter e aplicar de novo DEVE funcionar.
5. As migrações DEVEM ser distribuídas no pacote instalado, não só na pasta do repositório.
6. SE `WEB_CONCURRENCY` for um inteiro maior que 1, ENTÃO O SISTEMA DEVE registrar um aviso na inicialização e continuar, sem falhar. A execução suportada é um único processo (ADR 0001, adendo de 29/11).

## Requisito 3 — Inicialização idempotente
**História:** Como operador, quero que a máquina comece cheia na primeira vez e que reiniciar a API não apague nada.

Critérios de aceite:
1. QUANDO o banco for inicializado pela primeira vez, O SISTEMA DEVE gravar a máquina em PRONTA, com crédito 0 e contador de preparos 0, e os seis reservatórios na capacidade máxima do EST01 (água 2000 ml, café 500 g, leite 1000 ml, chocolate 400 g, açúcar 300 g, copos 50).
2. QUANDO a inicialização rodar de novo sobre um banco já inicializado, O SISTEMA NÃO DEVE alterar estado, crédito, contador nem quantidades.
3. QUANDO a aplicação for reiniciada, O SISTEMA DEVE ler os valores gravados antes do reinício.
4. SE duas instâncias iniciarem ao mesmo tempo sobre o mesmo arquivo, ENTÃO o banco DEVE terminar inicializado uma única vez.

## Requisito 4 — Transações (ADR 0002)
**História:** Como desenvolvedor de serviço, quero uma unidade de trabalho que torna atômico tudo o que faço dentro dela.

Critérios de aceite:
1. Os serviços DEVEM acessar o banco só pela unidade de trabalho, descrita por uma interface em `services/` sem dependência de SQLAlchemy.
2. QUANDO o bloco terminar sem exceção, O SISTEMA DEVE gravar tudo; SE terminar com exceção, ENTÃO NADA do que foi feito no bloco DEVE ficar gravado.
3. Repositories NÃO DEVEM fazer commit.
4. Toda transação DEVE obter o bloqueio de escrita do SQLite na primeira instrução (`BEGIN IMMEDIATE`), para que duas transações não leiam o mesmo estado e gravem por cima uma da outra.
5. QUANDO duas transações concorrentes alterarem o mesmo valor, nenhuma alteração DEVE se perder.

## Requisito 5 — Integridade no banco
Critérios de aceite:
1. O banco DEVE recusar crédito, quantidade e contador negativos, estado fora dos quatro do PDF, item de estoque fora dos seis do EST01 e mais de uma linha de máquina.
2. Limites de negócio que podem mudar com as regras (como o máximo de R$ 50,00 da RN01) NÃO DEVEM virar restrição do banco; ficam no domínio, conforme o steering.

## Requisito 6 — Verificação e documentação
Critérios de aceite:
1. Os testes de integração DEVEM usar SQLite em arquivo temporário (ADR 0006).
2. README (execução, variável de banco, como criar migração), diagrama de arquitetura, CHANGELOG, CONTEXT, matriz, relatório de qualidade e contribuições DEVEM ser atualizados no mesmo PR.

## Fora do escopo
Rotas; regras RN01–RN12; tabelas de pedidos (#9) e preços (#5); limiares de alerta (#6); recuperação de preparo após reinício (#19).
