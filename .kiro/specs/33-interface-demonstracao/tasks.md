# Tarefas — Interface web de demonstração (#33)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec em rascunho (30/11/2026), mesclada no [PR #52](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/52) em 30/11/2026. Em `main`: [PR #83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83) e [PR #84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84) (09/12/2026) e [PR #88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88) (12/12/2026). Implementação depois do fluxo do cliente em `main` ([P05], [P07], [P08], [P09], [P10], [P11]).

- [x] 1. `StaticFiles` em `/demo`, `package-data`, `index.html` e `style.css`; `test_demo_page_is_served`; etapa do wheel confere os arquivos. _Requisitos 5.1, 5.3_
- [x] 2. Área do cliente em `app.js`; `test_demo_routes_exist_in_openapi`, `test_demo_script_has_no_business_constants`, `test_demo_script_never_uses_inner_html`. _Requisitos 1, 2, 4, 5.2_
- [x] 3. Área do operador (depois das rotas do operador em `main`). _Requisito 3_
- [ ] 4. README (endereço e roteiro), roteiro manual executado com capturas no PR, CHANGELOG, CONTEXT, matriz. Feito, menos as capturas: README, CHANGELOG, CONTEXT e matriz estão atualizados, e o roteiro de 28 passos foi executado em Chrome headless e descrito no [PR #88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88), sem capturas de tela anexadas ao PR.
- [x] 5. Painel de máquina (decisão de 12/12, #88): display de LED, teclas de bebida, moedas e cédulas, contador de açúcar, Troco/Cancelar, copo animado, painel de serviço do operador no mesmo estilo; `test_demo_page_is_served` e `test_demo_script_has_no_business_constants` ampliados, sem teste novo (a suíte continua com 674). _Requisitos 1 a 5_
