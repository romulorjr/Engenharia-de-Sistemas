# ADR 0001 — Stack do MVP

Data: 14/10/2026. Status: decisão inicial para implementação, revisável pelo grupo. Complementado em 25/11/2026 pelo [ADR 0002](0002-persistencia-e-atomicidade.md) (acesso ao banco e transações) e pelo [ADR 0004](0004-autenticacao-operador-jwt.md) (PyJWT). [Adendo de 29/11/2026](#adendo-de-29112026--um-único-processo): um único processo. A escolha foi delegada sem restrições tecnológicas; a experiência dos integrantes ainda não foi informada.

## Contexto e critérios
Entrega em 09/12/2026 com checkpoint em 18/11. Priorizar execução local simples, documentação HTTP, testes, persistência transacional, legibilidade e baixo custo de configuração. Não supor experiência prévia do grupo.

| Alternativa | Benefícios | Custos no contexto |
|---|---|---|
| Python + FastAPI + SQLAlchemy + SQLite | OpenAPI integrado, testes com pytest, banco local sem serviço externo | Tipagem exige disciplina; transações SQLite precisam ser configuradas e testadas |
| Java + Spring Boot + JPA | Tipagem estática, ecossistema integrado | Mais configuração inicial e conceitos de framework |
| TypeScript + NestJS + ORM relacional | Tipagem e módulos explícitos | Mais ferramentas no início; escolher e integrar ORM |
| Código local sem HTTP | Menor infraestrutura | Exige adaptar contrato e demonstração; opção de contingência permitida pelo PDF |

## Decisão
Python 3.12 como versão-base planejada; FastAPI com Pydantic e Uvicorn; SQLAlchemy 2.x síncrono; Alembic para migrações; SQLite em arquivo. pytest, pytest-cov e HTTPX para testes; Ruff para lint/formatação e Radon para métricas de complexidade. Versões exatas e compatibilidade serão verificadas e fixadas na issue de infraestrutura; não há dependências instaladas ou validadas neste PR.

SQLite atende à demonstração de uma máquina sem provisionar servidor. Operações que alteram crédito, estoque, pedido e estado devem ser atômicas; serialização das escritas e recuperação exigem testes com conexões independentes. Não usar apenas um lock em memória como garantia. Reavaliar PostgreSQL se houver múltiplos processos/clientes ou contenção incompatível com a demonstração.

## Arquitetura e consequências
Controllers finos → serviços/domínio → persistência. Dinheiro em centavos inteiros, evitando ponto flutuante binário. Relógio injetável para testes rápidos de preparo. Manter o preço cobrado no pedido. Banco não deve ser recriado a cada início.
Não adotar infraestrutura distribuída, filas ou frontend neste escopo. A escolha reduz preparação operacional, mas requer cuidado explícito com concorrência e tipos monetários.

## Padrões
Considerar Repository para isolar consultas e transações, sem interface genérica obrigatória. Para estados, começar com enum e tabela de transições; avaliar State apenas se simplificar o código. Strategy e Factory não serão introduzidos sem variação real. Registrar problema, benefícios, custos e decisão final no documento de projeto.

## Referências oficiais consultadas
- [FastAPI: recursos/OpenAPI](https://fastapi.tiangolo.com/features/)
- [FastAPI: testes](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy: SQLite e transações](https://docs.sqlalchemy.org/en/20/dialects/sqlite.html)
- [Ruff: análise](https://docs.astral.sh/ruff/linter/) e [formatação](https://docs.astral.sh/ruff/formatter/)

## Adendo de 29/11/2026 — um único processo
Aprovado pelo responsável (resposta 7 do PR #32). Não altera a stack.

A API aplica as migrações Alembic automaticamente ao iniciar (spec da #4, ADR 0002). Isso supõe um único processo.
- **Execução suportada:** um processo do uvicorn com um worker: `uvicorn maquina_cafe.api.app:create_app --factory`, sem `--workers` (ou com `--workers 1`) e sem `WEB_CONCURRENCY` maior que 1.
- **Com vários workers**, cada processo executa as migrações ao iniciar, ao mesmo tempo que os outros. No design da #4 a migração roda dentro de `BEGIN IMMEDIATE`, então os processos fazem fila e os seguintes encontram a versão já aplicada (`test_concurrent_initialization`). Mesmo assim, um processo que esperar mais que os 5 s de espera por bloqueio falha ao iniciar, e o SQLite serializa todas as escritas, então mais workers não trazem ganho. Não é suportado.
- **Aviso na inicialização:** se `WEB_CONCURRENCY` for um inteiro maior que 1, a aplicação registra um aviso no log e continua; não falha.
- **Limite do aviso:** o uvicorn só usa `WEB_CONCURRENCY` quando `--workers` não é informado, e `--workers N` não define essa variável (conferido no código do uvicorn 0.54.0, `uvicorn/config.py`). Por isso `--workers 4` na linha de comando não é detectado pela aplicação; o README registra a regra.
- **Reavaliar** se o projeto passar a usar vários processos ou outro banco: as migrações viram uma etapa separada (`alembic upgrade head`) antes de iniciar o servidor.
