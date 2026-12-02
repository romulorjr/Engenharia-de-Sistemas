# Tarefas — Interface web de demonstração (#33)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec em rascunho (30/11/2026). Implementação depois do fluxo do cliente em `main` ([P05], [P07], [P08], [P09], [P10], [P11]).

- [ ] 1. `StaticFiles` em `/demo`, `package-data`, `index.html` e `style.css`; `test_demo_page_is_served`; etapa do wheel confere os arquivos. _Requisitos 5.1, 5.3_
- [ ] 2. Área do cliente em `app.js`; `test_demo_routes_exist_in_openapi`, `test_demo_script_has_no_business_constants`, `test_demo_script_never_uses_inner_html`. _Requisitos 1, 2, 4, 5.2_
- [ ] 3. Área do operador (depois das rotas do operador em `main`). _Requisito 3_
- [ ] 4. README (endereço e roteiro), roteiro manual executado com capturas no PR, CHANGELOG, CONTEXT, matriz.
