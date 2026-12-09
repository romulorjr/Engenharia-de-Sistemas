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
});

const INTERVALO_CONSULTA_MS = 2000;
const EM_PREPARO = "EM_PREPARO";

const $ = (id) => document.getElementById(id);
const reais = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });

let pedidoAtual = null;
let statusPedido = null;
let consulta = null;

function caminho(modelo, params = {}) {
  return modelo.replace(/\{(\w+)\}/g, (_, nome) => encodeURIComponent(params[nome]));
}

// Única chamada à API. Devolve {ok, status, data}; nunca lança por erro HTTP.
// status 0 indica falha de rede.
async function api([method, modelo], { params, body } = {}) {
  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const opcoes = { method, headers, body: JSON.stringify(body) }; // undefined vira sem corpo
  const resposta = await fetch(caminho(modelo, params), opcoes).catch(() => null);
  if (resposta === null) return { ok: false, status: 0, data: null };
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
  const escolhida = $("bebida").value;
  $("bebida").replaceChildren(...r.data.map((p) => new Option(p.nome, p.id)));
  if (escolhida) $("bebida").value = escolhida;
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

atualizarTudo();
