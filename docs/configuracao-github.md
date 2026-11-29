# Configuração administrativa do GitHub

## Estado atual
Conferido pelo agente em 29/11/2026, 13:31 (Brasília), com `gh api` só de leitura, pela conta do responsável.

| Item | Situação | Como foi feito |
|---|---|---|
| Issues #1–#24 | Criadas em 14/10/2026 | Conector |
| Milestones M1–M5 | **Criados** em 25/11/2026 (números 1–5 no GitHub) | `gh api` pelo agente |
| Vínculo issue → milestone | **Aplicado** para #1–#21, #23, #24, #27, #30 (M4), #31 (M1) e #33 (M5); #22 sem milestone. #4 e #18 passaram de M1 para M2 em 28/11 ([#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31)) | `gh api` pelo agente |
| Branch `develop` | **Arquivada** como tag `archive/develop` (ce5eca4) e removida em 25/11/2026 | `git push` pelo agente |
| **Proteção de `main`** | **Ruleset "Proteção da Main" (id 28239929), fonte única.** Atualizado pelo responsável em 29/11/2026 às 13:20 com `.github/ruleset-main.json`. Verificação abaixo: todos os critérios atendidos. Confirmada pelo responsável e #27 fechada em 29/11/2026, 15:37 | Responsável, `PUT .../rulesets/28239929` |
| Proteção clássica de `main` | **Removida.** `GET /branches/main/protection` responde 404; `GET /branches/main` mostra `protected: true` e `protection.enabled: false` | Responsável, `DELETE .../branches/main/protection` |
| Check obrigatório `testes-e-analise` | **Exigido** pelo ruleset, do app GitHub Actions (id 15368), com a branch atualizada em relação a `main` | Ruleset |
| Labels do plano | **Aplicadas** em 29/11/2026: dez labels criadas e aplicadas a #1–#24 e #27 pelo `configure-github.ps1 -Apply` do responsável. #30 e #31 não estavam no `repository-setup.json` de `main` e receberam as labels pelo agente, via API, conforme o JSON do PR #32 | Responsável (script) e agente (#30, #31) |

## Lacuna de governança: PRs #26 e #28
Em 26/11/2026 os PRs #26 (16:47) e #28 (16:49) foram mesclados com dois minutos de diferença, pela mesma conta, sem aprovação de outro integrante; `main` não tinha proteção ativa. Desde 29/11, o ruleset vale também para administradores, exige 1 aprovação e o check da CI e não tem bypass. Registro completo e pedido de revisão retroativa em [contribuições](contributions.md#lacuna-de-governança-prs-26-e-28-registrada-em-28112026).

## Proteção de `main`
Decisões: regras em 25/11/2026; ruleset com check obrigatório em 27/11; fonte única em 28/11; aplicada e verificada em 29/11.

**Fonte única: o ruleset de [ruleset-main.json](../.github/ruleset-main.json).**
- alvo: branch padrão (`~DEFAULT_BRANCH`, hoje `main`);
- bloqueia exclusão e force push;
- exige PR com 1 aprovação; aprovações descartadas após novo push; conversas resolvidas;
- exige o check `testes-e-analise` do app GitHub Actions (`integration_id` 15368), com a branch atualizada. Fixar o app impede que um status com o mesmo nome, enviado por outra origem, satisfaça a regra;
- **sem bypass** (`bypass_actors: []`). Um ruleset vale para todos, inclusive administradores, a menos que estejam na lista de bypass. Em ruleset não existe `enforce_admins`: "administradores incluídos" se verifica por `bypass_actors` vazio e `current_user_can_bypass: "never"` para a conta Admin.

O GitHub preencheu no ruleset três campos que não estão no arquivo, com os valores padrão: `allowed_merge_methods` (merge, squash, rebase), `required_reviewers: []` e `require_extra_approval_for_unattributed_changes: true`. Este último pede uma aprovação a mais em PRs abertos pelo Copilot sem uma pessoa atribuída ([referência](https://microsoft.github.io/hve-core/docs/security/branch-protection/)); os PRs deste projeto são abertos pela conta do responsável. Reaplicar o arquivo não muda esses padrões.

Efeito: nenhum push direto em `main`, nem do administrador; todo merge precisa de aprovação de outro integrante e do check verde.

### Verificar
Qualquer conta com leitura; para `admin_pode_contornar`, usar a conta Admin.
```bash
gh api repos/romulorjr/Engenharia-de-Sistemas/rulesets/28239929 --jq '{alvo: .conditions.ref_name.include, ativo: .enforcement, bypass: .bypass_actors, admin_pode_contornar: .current_user_can_bypass, aprovacoes: ([.rules[] | select(.type == "pull_request") | .parameters.required_approving_review_count] | first), conversas_resolvidas: ([.rules[] | select(.type == "pull_request") | .parameters.required_review_thread_resolution] | first), force_push_bloqueado: ([.rules[].type] | index("non_fast_forward") != null), exclusao_bloqueada: ([.rules[].type] | index("deletion") != null), checks: [.rules[] | select(.type == "required_status_checks") | .parameters.required_status_checks[] | "\(.context)@\(.integration_id)"]}'
gh api repos/romulorjr/Engenharia-de-Sistemas/rules/branches/main --jq '[.[].type] | sort'
gh api repos/romulorjr/Engenharia-de-Sistemas/branches/main/protection
```

Saída obtida em 29/11/2026, 13:31 (o `gh` ordena as chaves):
```json
{"admin_pode_contornar":"never","alvo":["~DEFAULT_BRANCH"],"aprovacoes":1,"ativo":"active","bypass":[],"checks":["testes-e-analise@15368"],"conversas_resolvidas":true,"exclusao_bloqueada":true,"force_push_bloqueado":true}
["deletion","non_fast_forward","pull_request","required_status_checks"]
gh: Github returned a client error. (HTTP 404)
```

Lista de conferência:
- [x] alvo `["~DEFAULT_BRANCH"]` e `ativo: "active"`
- [x] administradores incluídos: `bypass: []` e `admin_pode_contornar: "never"`
- [x] `aprovacoes: 1`
- [x] `conversas_resolvidas: true`
- [x] `force_push_bloqueado: true`
- [x] `exclusao_bloqueada: true`
- [x] `checks: ["testes-e-analise@15368"]`
- [x] proteção clássica ausente (404), fonte única

### Reaplicar ou corrigir
Se a verificação divergir, a conta Admin reaplica o arquivo versionado e repete a verificação:
```bash
gh api -X PUT repos/romulorjr/Engenharia-de-Sistemas/rulesets/28239929 --input .github/ruleset-main.json
```
Mudanças de regra entram primeiro no arquivo, por PR revisado, e só depois são aplicadas. Não recriar proteção clássica nem usar `configure-github.ps1 -ProtectBranches`.

Pendente (PR de acompanhamento depois do fechamento da #27): remover `.github/branch-protection-main.json` e a opção `-ProtectBranches` do script, que ficaram obsoletos.

## Script `configure-github.ps1`
[repository-setup.json](../.github/repository-setup.json) define dez labels, os milestones M1–M5 e o vínculo de cada issue. [configure-github.ps1](../scripts/configure-github.ps1) aplica essa configuração com PowerShell 7 e GitHub CLI autenticado. Não colocar tokens nos arquivos. Executado pelo responsável em 29/11/2026 com `-Apply`, sem `-ProtectBranches`.

**É idempotente? Pode ser reexecutado?** Sim, para labels, milestones e issues:
- labels: cria só as que não existem (comparação por nome); não altera cor nem descrição das existentes; não apaga nenhuma;
- milestones: cria só os que não existem (comparação por título, abertos e fechados); não altera datas;
- issues: acrescenta as labels do JSON sem remover outras; define milestone só em issue sem milestone; se a issue já tiver outro milestone, apenas avisa e preserva; issues sem milestone no JSON (#22) só recebem labels;
- se falhar no meio, para com erro e pode ser executado de novo.

Ressalvas:
- Reexecutar recoloca as labels do JSON que alguém tenha removido à mão.
- **Windows:** o PowerShell decodifica a saída do `gh` com `[Console]::OutputEncoding`, que no Windows é a página de código OEM ([about_Character_Encoding](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_character_encoding)). Sem UTF-8, títulos com acento ou travessão ("M1 – Base técnica", "prioridade:média") não são reconhecidos e o script para com HTTP 422. A versão do PR #32 fixa UTF-8; com a versão de `main`, rodar antes, na mesma sessão: `[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)`.

**Mexe em proteção ou rulesets?** Nunca lê nem altera rulesets. Só mexe em proteção com `-ProtectBranches`, que cria proteção **clássica** com regras escritas no próprio script. **Não usar `-ProtectBranches`**: contraria a fonte única no ruleset.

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
- 29/11/2026: ruleset atualizado pelo responsável (13:20) com alvo, PR obrigatório, check obrigatório e sem bypass; proteção clássica removida; labels aplicadas pelo script; verificação do agente às 13:31 com todos os critérios atendidos e publicada na #27; confirmação do responsável e #27 fechada às 15:37; PR #29 mesclado às 16:03 com aprovação de pedro-henryk, primeiro merge sob o ruleset; #33 criada em M5.
