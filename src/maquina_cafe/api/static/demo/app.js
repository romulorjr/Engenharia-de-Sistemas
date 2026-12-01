// Painel de demonstração: um cliente da API, como o Swagger ou o Postman.
// As regras ficam no servidor: esta página envia a requisição e mostra a resposta.
// Texto vindo da API entra sempre como texto (textContent, Option, replaceChildren).

const ROUTES = Object.freeze({
  produtos: ["GET", "/produtos"],
  status: ["GET", "/status"],
  credito: ["POST", "/credito"],
  troco: ["POST", "/troco"],
  criarPedido: ["POST", "/pedidos"],
  pedido: ["GET", "/pedidos/{id}"],
  cancelar: ["POST", "/pedidos/{id}/cancelar"],
  login: ["POST", "/operador/login"],
  estoque: ["GET", "/operador/estoque"],
  reabastecer: ["POST", "/operador/estoque/reabastecer"],
  manutencao: ["POST", "/operador/manutencao"],
  limpeza: ["POST", "/operador/limpeza"],
  preco: ["PUT", "/operador/produtos/{id}/preco"],
  relatorio: ["GET", "/operador/relatorio"],
});

const INTERVALO_CONSULTA_MS = 2000;
const EM_PREPARO = "EM_PREPARO";
const NAO_AUTORIZADO = 401;

const $ = (id) => document.getElementById(id);
const reais = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });

let pedidoAtual = null;
let statusPedido = null;
let consulta = null;
// Token do operador: só nesta variável do módulo, fora de qualquer armazenamento do navegador.
let token = null;

function caminho(modelo, params = {}, query = {}) {
  const url = modelo.replace(/\{(\w+)\}/g, (_, nome) => encodeURIComponent(params[nome]));
  const busca = new URLSearchParams(Object.entries(query).filter(([, valor]) => valor !== ""));
  const texto = busca.toString();
  return texto ? `${url}?${texto}` : url;
}

// Única chamada à API. Devolve {ok, status, data}; nunca lança por erro HTTP.
// status 0 indica falha de rede. O token vai só para as rotas do operador; 401 o descarta.
async function api([method, modelo], { params, query, body } = {}) {
  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const operador = modelo.startsWith("/operador/");
  if (operador && token !== null) headers.Authorization = `Bearer ${token}`;
  const opcoes = { method, headers, body: JSON.stringify(body) }; // undefined vira sem corpo
  const resposta = await fetch(caminho(modelo, params, query), opcoes).catch(() => null);
  if (resposta === null) return { ok: false, status: 0, data: null };
  if (operador && token !== null && resposta.status === NAO_AUTORIZADO) encerrarSessao();
  const data = await resposta.json().catch(() => null);
  return { ok: resposta.ok, status: resposta.status, data };
}

function mostrar(texto) {
  const alvo = $("mensagem");
  alvo.classList.remove("erro");
  alvo.replaceChildren(texto);
}

function mostrarErro(resultado) {
  const alvo = $("mensagem");
  alvo.classList.add("erro");
  if (resultado.status === 0) {
    alvo.replaceChildren("Falha de rede: a API não respondeu. Confira se o servidor está no ar.");
    return;
  }
  const { erro = "SEM_ENVELOPE", mensagem = "Resposta sem o envelope de erro.", detalhes } =
    resultado.data ?? {};
  alvo.replaceChildren(`HTTP ${resultado.status} ${erro}: ${mensagem}`);
  if (Array.isArray(detalhes) && detalhes.length > 0) {
    const lista = document.createElement("ul");
    for (const { campo, motivo } of detalhes) {
      const item = document.createElement("li");
      item.textContent = `${campo}: ${motivo}`;
      lista.append(item);
    }
    alvo.append(lista);
  }
}

// Campo vazio vai como null: quem recusa o valor é o servidor.
function numero(id) {
  const valor = $(id).value.trim();
  return valor === "" ? null : Number(valor);
}

function celula(texto) {
  const td = document.createElement("td");
  td.textContent = texto;
  return td;
}

async function carregarCardapio() {
  const r = await api(ROUTES.produtos);
  if (!r.ok) return mostrarErro(r);
  $("cardapio").replaceChildren(
    ...r.data.map((p) => {
      const linha = document.createElement("tr");
      linha.append(
        celula(p.nome),
        celula(reais.format(p.preco)),
        celula(`${p.tempoPreparoSegundos} s`),
        celula(p.disponivel ? "sim" : "não"),
      );
      return linha;
    }),
  );
  for (const id of ["bebida", "produto-preco"]) {
    preencher(id, r.data.map((p) => new Option(p.nome, p.id)));
  }
}

// Troca as opções de um select mantendo a escolha atual, se ela ainda existir.
function preencher(id, opcoes) {
  const escolhida = $(id).value;
  $(id).replaceChildren(...opcoes);
  if (escolhida) $(id).value = escolhida;
}

async function atualizarStatus() {
  const r = await api(ROUTES.status);
  if (!r.ok) return mostrarErro(r);
  $("estado").textContent = r.data.estado;
  $("credito").textContent = reais.format(r.data.credito);
}

async function atualizarTudo() {
  await Promise.all([atualizarStatus(), carregarCardapio()]);
}

function agendarConsulta() {
  clearTimeout(consulta);
  consulta = statusPedido === EM_PREPARO ? setTimeout(consultarPedido, INTERVALO_CONSULTA_MS) : null;
}

function exibirPedido(pedido) {
  pedidoAtual = pedido.id;
  statusPedido = pedido.status;
  $("painel-pedido").hidden = false;
  $("pedido-id").textContent = `#${pedido.id}`;
  $("pedido-produto").textContent = pedido.produto;
  $("pedido-status").textContent = pedido.status;
  $("pedido-preco").textContent = reais.format(pedido.preco);
  if (pedido.creditoRestante !== undefined) {
    $("pedido-credito").textContent = reais.format(pedido.creditoRestante);
  }
  $("pedido-previsao").textContent = pedido.previsaoTermino ?? "—";
  agendarConsulta();
}

async function consultarPedido() {
  const r = await api(ROUTES.pedido, { params: { id: pedidoAtual } });
  if (!r.ok) {
    clearTimeout(consulta);
    return mostrarErro(r);
  }
  const anterior = statusPedido;
  exibirPedido(r.data);
  if (anterior !== r.data.status) {
    mostrar(`Pedido ${r.data.id}: ${r.data.status}.`);
    await atualizarTudo();
  }
}

$("atualizar").addEventListener("click", async () => {
  await atualizarTudo();
  if (pedidoAtual !== null) await consultarPedido();
});

$("form-credito").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const r = await api(ROUTES.credito, { body: { valor: numero("valor-credito") } });
  if (r.ok) mostrar(`Crédito atual: ${reais.format(r.data.credito)}.`);
  else mostrarErro(r);
  await atualizarStatus();
});

$("form-pedido").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const r = await api(ROUTES.criarPedido, {
    body: { produtoId: numero("bebida"), acucar: numero("acucar") },
  });
  if (r.ok) {
    mostrar(`Pedido ${r.data.id} aceito: ${r.data.produto}.`);
    exibirPedido(r.data);
  } else {
    mostrarErro(r);
  }
  await atualizarTudo();
});

$("cancelar").addEventListener("click", async () => {
  if (pedidoAtual === null) return;
  const r = await api(ROUTES.cancelar, { params: { id: pedidoAtual } });
  if (r.ok) {
    statusPedido = r.data.status;
    agendarConsulta();
    $("pedido-status").textContent = r.data.status;
    mostrar(
      `Pedido ${r.data.id} cancelado. Valor restituído: ${reais.format(r.data.valorDevolvido)}; ` +
        `crédito: ${reais.format(r.data.credito)}.`,
    );
  } else {
    mostrarErro(r);
  }
  await atualizarTudo();
});

$("troco").addEventListener("click", async () => {
  const r = await api(ROUTES.troco);
  if (r.ok) mostrar(`Troco devolvido: ${reais.format(r.data.valorDevolvido)}.`);
  else mostrarErro(r);
  await atualizarStatus();
});

// Área do operador.

function encerrarSessao() {
  token = null;
  $("area-operador").hidden = true;
  $("form-login").hidden = false;
  $("usuario").focus();
}

async function carregarEstoque() {
  const r = await api(ROUTES.estoque);
  if (!r.ok) return mostrarErro(r);
  const { reservatorios } = r.data;
  $("estoque").replaceChildren(
    ...reservatorios.map((n) => {
      const linha = document.createElement("tr");
      linha.classList.toggle("alerta", n.nivelBaixo);
      const baixo = celula(n.nivelBaixo ? "sim" : "não");
      linha.append(celula(n.item), celula(n.atual), celula(n.capacidade), baixo);
      return linha;
    }),
  );
  const baixos = reservatorios.filter((n) => n.nivelBaixo).map((n) => n.item);
  $("alertas").textContent = baixos.length
    ? `Nível baixo: ${baixos.join(", ")}.`
    : "Nenhum alerta de nível baixo.";
  preencher("item", reservatorios.map((n) => new Option(n.item, n.item)));
}

async function operar(rota, opcoes, sucesso) {
  const r = await api(rota, opcoes);
  if (r.ok) mostrar(sucesso(r.data));
  else mostrarErro(r);
  await Promise.all([atualizarTudo(), token === null ? null : carregarEstoque()]);
}

$("form-login").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const body = { usuario: $("usuario").value, senha: $("senha").value };
  const r = await api(ROUTES.login, { body });
  $("senha").value = "";
  if (!r.ok) return mostrarErro(r);
  token = r.data.token;
  $("expira").textContent = r.data.expiraEm;
  $("form-login").hidden = true;
  $("area-operador").hidden = false;
  mostrar("Sessão do operador iniciada.");
  await carregarEstoque();
});

$("logout").addEventListener("click", () => {
  encerrarSessao();
  mostrar("Sessão do operador encerrada.");
});

$("atualizar-estoque").addEventListener("click", carregarEstoque);

for (const acao of ["ENTRAR", "SAIR"]) {
  $(`manutencao-${acao.toLowerCase()}`).addEventListener("click", () =>
    operar(ROUTES.manutencao, { body: { acao } }, (d) => `Estado da máquina: ${d.estado}.`),
  );
}

$("limpeza").addEventListener("click", () =>
  operar(ROUTES.limpeza, {}, (d) => {
    const contador = `preparos desde a limpeza: ${d.preparosDesdeLimpeza}`;
    return `Limpeza registrada. Estado: ${d.estado}; ${contador}.`;
  }),
);

$("form-reabastecer").addEventListener("submit", (evento) => {
  evento.preventDefault();
  const body = { item: $("item").value, quantidade: numero("quantidade") };
  operar(ROUTES.reabastecer, { body }, (d) => `${d.item}: ${d.atual} de ${d.capacidade}.`);
});

$("form-preco").addEventListener("submit", (evento) => {
  evento.preventDefault();
  const id = $("produto-preco").value;
  const opcoes = { params: { id }, body: { preco: numero("novo-preco") } };
  operar(ROUTES.preco, opcoes, (d) => `Novo preço de ${d.nome}: ${reais.format(d.preco)}.`);
});

$("form-relatorio").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const query = { from: $("relatorio-de").value.trim(), to: $("relatorio-ate").value.trim() };
  const r = await api(ROUTES.relatorio, { query });
  if (!r.ok) return mostrarErro(r);
  const d = r.data;
  mostrar(`Relatório de ${d.from} a ${d.to}.`);
  const total = reais.format(d.faturamentoTotal);
  $("relatorio-resumo").textContent = `${d.quantidadeTotal} bebida(s), ${total} no total.`;
  $("relatorio").replaceChildren(
    ...d.porBebida.map((v) => {
      const linha = document.createElement("tr");
      linha.append(celula(v.produto), celula(v.quantidade), celula(reais.format(v.faturamento)));
      return linha;
    }),
  );
});

atualizarTudo();
