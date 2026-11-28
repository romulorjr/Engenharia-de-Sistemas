# Configuração administrativa do GitHub

## Estado atual
Conferido pelo agente em 28/11/2026, 20:40 (Brasília), com `gh api` (só leitura).

| Item | Situação | Como foi feito |
|---|---|---|
| Issues #1–#24 | Criadas em 14/10/2026 | Conector |
| Milestones M1–M5 | **Criados** em 25/11/2026 (números 1–5 no GitHub) | `gh api` pelo agente |
| Vínculo issue → milestone | **Aplicado** para #1–#21, #23, #24, #27, #30 (M4) e #31 (M1); #22 sem milestone. #4 e #18 passaram de M1 para M2 em 28/11 ([#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31)) | `gh api` pelo agente |
| Branch `develop` | **Arquivada** como tag `archive/develop` (ce5eca4) e removida em 25/11/2026 | `git push` pelo agente |
| Proteção clássica de `main` | **Ativa.** Aplicada pelo responsável com `.github/branch-protection-main.json` da versão de `main` (sem check obrigatório). `GET /branches/main/protection` retorna 200 com: administradores incluídos (`enforce_admins: true`), 1 aprovação, aprovações descartadas após novo push, conversas resolvidas, force push e exclusão bloqueados, sem exceções de PR (`bypass_pull_request_allowances: null`), **`required_status_checks: null`** | Responsável, `gh api -X PUT .../branches/main/protection` |
| Ruleset "Proteção da Main" (id 28239929) | **Ativo, mas sem efeito.** `conditions.ref_name.include` vazio, então não se aplica a nenhuma branch: `GET /rules/branches/main` retorna `[]`. Regras: só `deletion` e `non_fast_forward`. Bypass "always" para a integração 2331586 | Responsável, pela interface, em 27/11 |
| Check obrigatório `testes-e-analise` | **Não exigido.** O check existe desde 27/11/2026 (app GitHub Actions, id 15368), mas nem a proteção clássica nem o ruleset o exigem hoje | Ruleset de `.github/ruleset-main.json` ([#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27)) |
| Labels do plano | Não aplicadas | `configure-github.ps1 -Apply`, pelo responsável (PowerShell 7 instalado em 28/11) |

Os dois relatos de 27–28/11 eram verdadeiros ao mesmo tempo: o PUT clássico do responsável funcionou (conta Admin), enquanto o agente recebe HTTP 403 nos mesmos endpoints de escrita (a integração não tem permissão de administração; o bypass do ruleset não concede essa permissão). Hoje coexistem uma proteção clássica efetiva e um ruleset sem alvo.

Vencimentos no GitHub: M1 27/11, M2 01/12, M3 03/12, M4 06/12, M5 09/12/2026. O GitHub guarda só a data (`T00:00:00Z`); o prazo vale até o fim do dia no horário de Brasília.

## Lacuna de governança: PRs #26 e #28
Em 26/11/2026 os PRs #26 (16:47) e #28 (16:49) foram mesclados com dois minutos de diferença, pela mesma conta, sem aprovação de outro integrante. `main` não tinha proteção ativa. Mudanças para não repetir: proteção clássica com administradores incluídos e 1 aprovação obrigatória (ativa desde 28/11); ruleset sem bypass e com CI obrigatória (decidido, a aplicar na #27). Registro completo e pedido de revisão retroativa em [contribuições](contributions.md#lacuna-de-governança-prs-26-e-28-registrada-em-28112026).

## Proteção de `main`
Decisões: regras em 25/11/2026; ruleset com check obrigatório em 27/11; fonte única em 28/11.

**Fonte única: o ruleset de [ruleset-main.json](../.github/ruleset-main.json).** Conteúdo:
- alvo: branch padrão (`~DEFAULT_BRANCH`, hoje `main`);
- bloqueia exclusão e force push;
- exige PR com 1 aprovação; aprovações descartadas após novo push; conversas resolvidas;
- exige o check `testes-e-analise` do app GitHub Actions (`integration_id` 15368), com a branch atualizada em relação a `main`. Fixar o app impede que um status com o mesmo nome, enviado por outra origem, satisfaça a regra;
- **sem bypass** (`bypass_actors: []`). Um ruleset vale para todos, inclusive administradores, a menos que estejam na lista de bypass. Por isso, em ruleset, "administradores incluídos" se verifica por `bypass_actors` vazio e `current_user_can_bypass: "never"` para a conta Admin. Não existe campo `enforce_admins` em rulesets.

A proteção clássica ([branch-protection-main.json](../.github/branch-protection-main.json)) fica só até o ruleset ser confirmado e depois é removida, para não haver duas fontes. Depois disso, remover também o arquivo e a opção `-ProtectBranches` do script (PR de acompanhamento da #27).

### Passos (responsável, conta Admin)
Executar na raiz de um checkout que contenha `.github/ruleset-main.json` (branch `feature/2-3-app-base-ci` ou `feature/4-18-persistence-errors`, ou `main` depois do merge do PR #29). Comandos em bash; no PowerShell 7.3 ou mais recente funcionam iguais.

1. **Corrigir o ruleset.** Escolher uma forma; o resultado final é o mesmo.
   - Atualizar no lugar (recomendado, um comando: corrige o alvo, acrescenta as regras e remove o bypass):
     ```bash
     gh api -X PUT repos/romulorjr/Engenharia-de-Sistemas/rulesets/28239929 --input .github/ruleset-main.json
     ```
   - Apagar e recriar (gera um id novo; usar esse id na verificação):
     ```bash
     gh api -X DELETE repos/romulorjr/Engenharia-de-Sistemas/rulesets/28239929
     gh api -X POST repos/romulorjr/Engenharia-de-Sistemas/rulesets --input .github/ruleset-main.json --jq .id
     ```
     O comando antigo da #27 (`PUT .../rulesets/28239929`) não funciona depois de apagar o ruleset: o id deixa de existir (404).

   Em ambos os casos, a proteção clássica continua ativa durante a troca, então `main` não fica desprotegida.
2. **Verificar o ruleset** (substituir `ID` por 28239929 ou pelo id novo):
   ```bash
   gh api repos/romulorjr/Engenharia-de-Sistemas/rulesets/ID --jq '{alvo: .conditions.ref_name.include, ativo: .enforcement, bypass: .bypass_actors, admin_pode_contornar: .current_user_can_bypass, aprovacoes: ([.rules[] | select(.type == "pull_request") | .parameters.required_approving_review_count] | first), conversas_resolvidas: ([.rules[] | select(.type == "pull_request") | .parameters.required_review_thread_resolution] | first), force_push_bloqueado: ([.rules[].type] | index("non_fast_forward") != null), exclusao_bloqueada: ([.rules[].type] | index("deletion") != null), checks: [.rules[] | select(.type == "required_status_checks") | .parameters.required_status_checks[] | "\(.context)@\(.integration_id)"]}'
   gh api repos/romulorjr/Engenharia-de-Sistemas/rules/branches/main --jq '[.[].type] | sort'
   ```
   Resultado esperado:
   ```json
   {"alvo":["~DEFAULT_BRANCH"],"ativo":"active","bypass":[],"admin_pode_contornar":"never","aprovacoes":1,"conversas_resolvidas":true,"force_push_bloqueado":true,"exclusao_bloqueada":true,"checks":["testes-e-analise@15368"]}
   ["deletion","non_fast_forward","pull_request","required_status_checks"]
   ```
   O `gh` pode imprimir as chaves em ordem alfabética; vale o valor de cada uma. O filtro foi testado em 28/11 contra o ruleset atual (que mostra `alvo: []`, `aprovacoes: null`, `checks: []` e o bypass da integração) e contra o conteúdo de `ruleset-main.json` (que dá o resultado acima).
3. **Remover a proteção clássica**, só depois de o passo 2 dar o resultado esperado:
   ```bash
   gh api -X DELETE repos/romulorjr/Engenharia-de-Sistemas/branches/main/protection
   gh api repos/romulorjr/Engenharia-de-Sistemas/branches/main/protection
   ```
   O segundo comando deve responder 404 ("Branch not protected"). Repetir o segundo comando do passo 2: a lista de regras deve continuar a mesma.
4. **Registrar**: colar as saídas dos passos 2 e 3 na #27 e atualizar a tabela "Estado atual".

**Critérios para fechar a #27** (decisão de 28/11/2026), todos confirmados pela saída do passo 2: administradores incluídos (`bypass: []` e `admin_pode_contornar: "never"`), 1 aprovação, conversas resolvidas, force push bloqueado, exclusão bloqueada, check `testes-e-analise@15368` obrigatório, sem bypass. O passo 3 garante a fonte única.

Efeito: nenhum push direto em `main`, nem do administrador; todo merge precisa de aprovação de outro integrante e do check verde. O PR #29 contém o workflow e já recebe o check. PRs abertos a partir de `main` antes do merge do #29 só recebem o check depois de atualizados com `main`.

## Script `configure-github.ps1`
[repository-setup.json](../.github/repository-setup.json) define dez labels, os milestones M1–M5 e o vínculo de cada issue. [configure-github.ps1](../scripts/configure-github.ps1) aplica essa configuração com PowerShell 7 e GitHub CLI autenticado. Não colocar tokens nos arquivos.

**É idempotente? Pode ser reexecutado?** Sim, para labels, milestones e issues:
- labels: cria só as que não existem (comparação por nome); não altera cor nem descrição das existentes; não apaga nenhuma;
- milestones: cria só os que não existem (comparação por título, abertos e fechados); não altera datas;
- issues: acrescenta as labels do JSON sem remover outras; define milestone só em issue sem milestone; se a issue já tiver outro milestone, apenas avisa e preserva; issues sem milestone no JSON (#22) só recebem labels;
- se falhar no meio, para com erro e pode ser executado de novo.

Ressalvas:
- Reexecutar recoloca as labels do JSON que alguém tenha removido à mão.
- **Windows:** o script de `main` não fixa a codificação. O PowerShell decodifica a saída do `gh` com `[Console]::OutputEncoding`, que no Windows é a página de código OEM ([about_Character_Encoding](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_character_encoding)). Os títulos com acento ou travessão ("M1 – Base técnica", "prioridade:média") deixam de ser reconhecidos, o script tenta recriá-los, o GitHub recusa (HTTP 422) e o script para. Nada é apagado, mas as issues ficam sem labels. Antes de executar a versão de `main`, rodar na mesma sessão: `[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)`. A versão da branch `feature/4-18-persistence-errors` já faz isso. Esse comportamento foi deduzido da documentação e não foi testado, porque o ambiente do agente não tem PowerShell.
- A versão de `main` ainda vincula #4 e #18 a M1; como elas já estão em M2, o script avisa "já tem outro milestone; preservado" e não as move. A versão da branch já tem M2 e inclui #30 e #31.

**Mexe em proteção ou rulesets?** Nunca lê nem altera rulesets. Só mexe em proteção com `-ProtectBranches`: nesse caso cria proteção **clássica** com regras escritas no próprio script (não usa os arquivos JSON de proteção), e apenas se `main` não estiver protegida. Sem `-ProtectBranches`, não toca em proteção. Portanto `-Apply` pode ser executado antes, depois ou durante a correção do ruleset sem interferência. **Não usar `-ProtectBranches`**: contraria a fonte única no ruleset.

Comandos (PowerShell 7, raiz do repositório):
```powershell
# 1. Ver o plano; não altera nada e não precisa de autenticação.
pwsh -File scripts/configure-github.ps1
# 2. Criar as labels e aplicá-las às issues.
pwsh -File scripts/configure-github.ps1 -Apply
```

Pré-requisitos:
- [GitHub CLI](https://cli.github.com/) autenticado (`gh auth login`) com conta de papel **Admin**. Conferir com `gh auth status` e `gh api repos/romulorjr/Engenharia-de-Sistemas --jq .permissions.admin` (deve imprimir `true`). Com token clássico, escopo `repo`; com token granular, "Administration: Read and write".
- **PowerShell 7 ou mais recente** (`pwsh`). O Windows PowerShell 5.1 não serve (`#Requires -Version 7.0`).

## Histórico
- 14/10/2026: issues criadas; labels, milestones (Fases 1–6) e proteção de `main`/`develop` planejados, não aplicados.
- 25/11/2026: Fases 1–6 substituídas por M1–M5; `develop` abandonada; milestones e vínculos aplicados; proteção pendente na #27.
- 26/11/2026: o responsável assumiu a execução da proteção (#27) e do script; PRs #26 e #28 mesclados sem revisão.
- 27/11/2026: o responsável criou o ruleset "Proteção da Main" com bypass para a integração do agente; o agente continuou sem permissão (HTTP 403) e preparou `ruleset-main.json`; o check `testes-e-analise` passou a existir.
- 28/11/2026: proteção clássica aplicada pelo responsável e confirmada pelo agente; ruleset ainda sem alvo; decisão de fonte única no ruleset; #4 e #18 movidas para M2 (#31); #30 em M4; script corrigido para UTF-8 no Windows.
