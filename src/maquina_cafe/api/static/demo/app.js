// Painel da máquina de café: um cliente da API, como o Swagger ou o Postman.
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
const CONCLUIDO = "CONCLUIDO";
const NAO_AUTORIZADO = 401;

const $ = (id) => document.getElementById(id);
const reais = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const hora = new Intl.DateTimeFormat("pt-BR", { timeStyle: "medium" });

let pedidoAtual = null;
let statusPedido = null;
let consulta = null;
let acucar = 0;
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

// Display de LED: uma mensagem grande e uma linha de detalhe.
function exibir(mensagem, detalhe = "", tipo = "info") {
  $("display").dataset.tipo = tipo;
  $("mensagem").textContent = mensagem;
  $("detalhe").replaceChildren(detalhe);
}

function exibirErro(resultado) {
  if (resultado.status === 0) {
    exibir("Falha de rede", "A API não respondeu. Confira se o servidor está no ar.", "erro");
    return;
  }
  const {
    erro = "SEM_ENVELOPE",
    mensagem = "Resposta sem o envelope de erro.",
    detalhes,
  } = resultado.data ?? {};
  exibir(mensagem, `Erro ${resultado.status} · ${erro}`, "erro");
  if (Array.isArray(detalhes) && detalhes.length > 0) {
    const lista = document.createElement("ul");
    for (const { campo, motivo } of detalhes) {
      const item = document.createElement("li");
      item.textContent = `${campo}: ${motivo}`;
      lista.append(item);
    }
    $("detalhe").append(lista);
  }
}

// Campo vazio vai como null: quem recusa o valor é o servidor.
function numero(id) {
  const valor = $(id).value.trim();
  return valor === "" ? null : Number(valor);
}

function texto(tag, classe, conteudo) {
  const elemento = document.createElement(tag);
  elemento.className = classe;
  elemento.textContent = conteudo;
  return elemento;
}

function celula(conteudo) {
  const td = document.createElement("td");
  td.textContent = conteudo;
  return td;
}

// Troca as opções de um select mantendo a escolha atual, se ela ainda existir.
function preencher(id, opcoes) {
  const escolhida = $(id).value;
  $(id).replaceChildren(...opcoes);
  if (escolhida) $(id).value = escolhida;
}

// Cada bebida vira uma tecla; a disponibilidade só é mostrada, nunca bloqueia o pedido.
function teclaBebida(bebida) {
  const tecla = document.createElement("button");
  tecla.type = "button";
  tecla.className = "bebida";
  tecla.dataset.disponivel = bebida.disponivel;
  tecla.append(
    texto("span", "bebida-nome", bebida.nome),
    texto("span", "bebida-preco", reais.format(bebida.preco)),
    texto("span", "bebida-tempo", `preparo: ${bebida.tempoPreparoSegundos} s`),
    texto("span", "bebida-aviso", bebida.disponivel ? "disponível" : "indisponível"),
  );
  tecla.addEventListener("click", () => pedir(bebida));
  return tecla;
}

async function carregarCardapio() {
  const r = await api(ROUTES.produtos);
  if (!r.ok) return exibirErro(r);
  $("cardapio").replaceChildren(...r.data.map(teclaBebida));
  preencher(
    "produto-preco",
    r.data.map((p) => new Option(p.nome, p.id)),
  );
}

async function atualizarStatus() {
  const r = await api(ROUTES.status);
  if (!r.ok) return exibirErro(r);
  $("display").dataset.estado = r.data.estado;
  $("estado").textContent = r.data.estado.replaceAll("_", " ");
  $("credito").textContent = reais.format(r.data.credito);
}

async function atualizarTudo() {
  await Promise.all([atualizarStatus(), carregarCardapio()]);
}

// Açúcar: o painel só conta as porções; o servidor diz se a quantidade vale.
function mostrarAcucar() {
  $("acucar").textContent = acucar;
  const cubos = Array.from({ length: acucar }, () => texto("span", "cubo", ""));
  $("cubos").replaceChildren(...cubos);
}

// Copo e barra de progresso: animação com a duração até a previsão de término da API.
function animarPreparo(status, previsaoTermino) {
  for (const id of ["copo", "barra"]) {
    const elemento = $(id);
    if (previsaoTermino !== undefined) {
      const restante = Math.max(0, Date.parse(previsaoTermino) - Date.now());
      elemento.style.setProperty("--duracao", `${restante}ms`);
      elemento.dataset.status = "VAZIO";
      void elemento.offsetWidth;
    }
    elemento.dataset.status = status;
  }
}

function mostrarPedido(pedido) {
  const status = pedido.status.replaceAll("_", " ");
  const produto = pedido.produto ? ` · ${pedido.produto}` : "";
  $("pedido-info").textContent = `Pedido #${pedido.id}${produto} · ${status}`;
}

function acompanhar(pedido) {
  pedidoAtual = pedido.id;
  statusPedido = pedido.status;
  mostrarPedido(pedido);
  clearInterval(consulta);
  consulta =
    statusPedido === EM_PREPARO ? setInterval(consultarPedido, INTERVALO_CONSULTA_MS) : null;
}

async function consultarPedido() {
  const id = pedidoAtual;
  const r = await api(ROUTES.pedido, { params: { id } });
  // A resposta pode chegar depois de um cancelamento ou de outro pedido: só vale se nada mudou.
  if (id !== pedidoAtual || statusPedido !== EM_PREPARO) return;
  if (!r.ok) {
    clearInterval(consulta);
    return exibirErro(r);
  }
  statusPedido = r.data.status;
  mostrarPedido(r.data);
  await atualizarStatus();
  if (statusPedido === EM_PREPARO) return;
  clearInterval(consulta);
  animarPreparo(statusPedido);
  if (statusPedido === CONCLUIDO) exibir(`${r.data.produto} pronto!`, "Retire sua bebida.", "ok");
  await carregarCardapio();
}

async function inserirCredito(valor) {
  const r = await api(ROUTES.credito, { body: { valor } });
  if (r.ok) exibir(`Crédito: ${reais.format(r.data.credito)}`, "Escolha sua bebida.", "ok");
  else exibirErro(r);
  await atualizarStatus();
}

async function pedir(bebida) {
  const r = await api(ROUTES.criarPedido, { body: { produtoId: bebida.id, acucar } });
  if (!r.ok) {
    exibirErro(r);
    return atualizarTudo();
  }
  const d = r.data;
  const pronto = hora.format(new Date(d.previsaoTermino));
  const restante = reais.format(d.creditoRestante);
  const resumo = `Pedido #${d.id} · ${reais.format(d.preco)} · crédito restante ${restante}`;
  exibir(`Preparando ${d.produto}…`, `${resumo} · pronto às ${pronto}`, "preparo");
  acucar = 0;
  mostrarAcucar();
  acompanhar(d);
  animarPreparo(d.status, d.previsaoTermino);
  await atualizarTudo();
}

// Com um pedido em preparo na tela, cancela; sem pedido em preparo, devolve o troco.
async function trocoOuCancelar() {
  if (pedidoAtual !== null && statusPedido === EM_PREPARO) return cancelar();
  const r = await api(ROUTES.troco);
  if (r.ok) exibir(`Troco: ${reais.format(r.data.valorDevolvido)}`, "Retire seu dinheiro.", "ok");
  else exibirErro(r);
  await atualizarStatus();
}

async function cancelar() {
  const r = await api(ROUTES.cancelar, { params: { id: pedidoAtual } });
  if (r.ok) {
    acompanhar(r.data);
    animarPreparo(r.data.status);
    const devolvido = reais.format(r.data.valorDevolvido);
    const credito = reais.format(r.data.credito);
    const detalhe = `${devolvido} voltou ao crédito (${credito}). Aperte de novo para o troco.`;
    exibir(`Pedido #${r.data.id} cancelado`, detalhe, "ok");
  } else {
    exibirErro(r);
    const atual = await api(ROUTES.pedido, { params: { id: pedidoAtual } });
    if (atual.ok) {
      acompanhar(atual.data);
      animarPreparo(atual.data.status);
    }
  }
  await atualizarTudo();
}

for (const botao of document.querySelectorAll("[data-valor]")) {
  botao.addEventListener("click", () => inserirCredito(Number(botao.dataset.valor)));
}

$("form-credito").addEventListener("submit", (evento) => {
  evento.preventDefault();
  inserirCredito(numero("valor-credito"));
});

$("acucar-mais").addEventListener("click", () => {
  acucar++;
  mostrarAcucar();
});

$("acucar-menos").addEventListener("click", () => {
  if (acucar > 0) acucar--;
  mostrarAcucar();
});

$("troco-cancelar").addEventListener("click", trocoOuCancelar);

// Área do operador (painel de serviço).

function encerrarSessao() {
  token = null;
  $("area-operador").hidden = true;
  $("form-login").hidden = false;
}

async function carregarEstoque() {
  const r = await api(ROUTES.estoque);
  if (!r.ok) return exibirErro(r);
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
  preencher(
    "item",
    reservatorios.map((n) => new Option(n.item, n.item)),
  );
}

async function operar(rota, opcoes, sucesso) {
  const r = await api(rota, opcoes);
  if (r.ok) exibir(...sucesso(r.data), "ok");
  else exibirErro(r);
  await Promise.all([atualizarTudo(), token === null ? null : carregarEstoque()]);
}

$("form-login").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const body = { usuario: $("usuario").value, senha: $("senha").value };
  const r = await api(ROUTES.login, { body });
  $("senha").value = "";
  if (!r.ok) return exibirErro(r);
  token = r.data.token;
  $("expira").textContent = r.data.expiraEm;
  $("form-login").hidden = true;
  $("area-operador").hidden = false;
  exibir("Modo operador", "Sessão do operador iniciada.", "ok");
  await carregarEstoque();
});

$("logout").addEventListener("click", () => {
  encerrarSessao();
  exibir("Modo cliente", "Sessão do operador encerrada.", "info");
});

$("atualizar-estoque").addEventListener("click", carregarEstoque);

for (const acao of ["ENTRAR", "SAIR"]) {
  $(`manutencao-${acao.toLowerCase()}`).addEventListener("click", () =>
    operar(ROUTES.manutencao, { body: { acao } }, (d) => [
      `Estado: ${d.estado.replaceAll("_", " ")}`,
      "Comando de manutenção aceito.",
    ]),
  );
}

$("limpeza").addEventListener("click", () =>
  operar(ROUTES.limpeza, {}, (d) => [
    "Limpeza registrada",
    `Estado: ${d.estado} · preparos desde a limpeza: ${d.preparosDesdeLimpeza}`,
  ]),
);

$("form-reabastecer").addEventListener("submit", (evento) => {
  evento.preventDefault();
  const body = { item: $("item").value, quantidade: numero("quantidade") };
  operar(ROUTES.reabastecer, { body }, (d) => [
    "Reabastecido",
    `${d.item}: ${d.atual} de ${d.capacidade}`,
  ]);
});

$("form-preco").addEventListener("submit", (evento) => {
  evento.preventDefault();
  const id = $("produto-preco").value;
  const opcoes = { params: { id }, body: { preco: numero("novo-preco") } };
  operar(ROUTES.preco, opcoes, (d) => ["Preço alterado", `${d.nome}: ${reais.format(d.preco)}`]);
});

$("form-relatorio").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const query = { from: $("relatorio-de").value.trim(), to: $("relatorio-ate").value.trim() };
  const r = await api(ROUTES.relatorio, { query });
  if (!r.ok) return exibirErro(r);
  const d = r.data;
  const total = reais.format(d.faturamentoTotal);
  exibir(
    "Relatório de vendas",
    `${d.from} a ${d.to} · ${d.quantidadeTotal} bebida(s) · ${total}`,
    "ok",
  );
  $("relatorio-resumo").textContent = `${d.quantidadeTotal} bebida(s), ${total} no total.`;
  $("relatorio").replaceChildren(
    ...d.porBebida.map((v) => {
      const linha = document.createElement("tr");
      linha.append(celula(v.produto), celula(v.quantidade), celula(reais.format(v.faturamento)));
      return linha;
    }),
  );
});

async function iniciar() {
  mostrarAcucar();
  await atualizarTudo();
  if ($("display").dataset.tipo !== "erro") {
    exibir("Insira o crédito e escolha sua bebida", "Moedas e cédulas à direita.", "info");
  }
}

iniciar();
