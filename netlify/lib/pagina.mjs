import { mostrarValor } from '../../painel/util.js';
import { html } from './html.mjs';

export const CABECALHOS_PAGINA = {
  'Content-Type': 'text/html; charset=utf-8',
  'Cache-Control': 'no-store',
  'X-Robots-Tag': 'noindex, nofollow, noarchive',
  'X-Content-Type-Options': 'nosniff',
  // same-origin: o endereço da proposta não vaza para outros sites e o formulário ainda envia a origem.
  'Referrer-Policy': 'same-origin',
  'Content-Security-Policy': "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
};

export const reais = (centavos) => `R$\u00a0${mostrarValor(centavos)}`;
export const dataBR = (iso) => iso.split('-').reverse().join('/');
export const momentoBR = (d) => new Date(d).toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo', dateStyle: 'short', timeStyle: 'short' });
export const declaracao = (p) =>
  `Li e aceito o objeto, o escopo, os entregáveis, o que não está incluído, o prazo, as revisões, o valor e as condições da proposta ${p.numero}, versão ${p.versao}.`;
const noCartao = (o, valor) => (o.parcelas > 1 ? `em até ${o.parcelas}x${valor ? ` de ${reais(Math.ceil(valor / o.parcelas))}` : ''} sem juros no cartão` : 'no cartão');
// Entrada de 30% e 2 parcelas iguais: os centavos que sobram ficam na entrada.
const entradaMais2 = (v) => { const parcela = Math.floor(v * 35 / 100); return `${reais(v)} com entrada de 30% (${reais(v - 2 * parcela)}) e 2 parcelas de ${reais(parcela)}, no Pix.`; };
export const pagamento = (o) => (o.entrada === 30 ? entradaMais2(o.valor) : o.entrada === 50
  ? `Metade na contratação (${reais(Math.ceil(o.valor / 2))}) e metade ${o.segundaParcela || 'depois'} (${reais(Math.floor(o.valor / 2))}). Cada parte no Pix ou ${noCartao(o)}.${o.valorAvista ? ` Tudo no Pix, na contratação: ${reais(o.valorAvista)}.` : ''}`
  : o.valorAvista ? `${reais(o.valor)} ${noCartao(o, o.valor)}, ou ${reais(o.valorAvista)} à vista no Pix.` : `No Pix ou ${noCartao(o, o.valor)}.`);
// Aceite com código por e-mail: desligado enquanto o cliente fecha pelo WhatsApp. Para ligar, ACEITE_ONLINE=1 e a chave da Resend.
export const aceiteOnline = () => process.env.ACEITE_ONLINE === '1';

const abrirWhats = (texto) => `https://wa.me/5537998287505?text=${encodeURIComponent(texto)}`;
const whats = (numero) => abrirWhats(numero ? `Olá! É sobre a proposta ${numero}.` : 'Olá! É sobre uma proposta.');
// Linhas seguidas que começam com "- " viram uma lista; as outras, parágrafos.
export const paragrafos = (t) => (t.match(/(?:^- .*\n?)+|^.+$/gm) ?? []).map((x) => (x.startsWith('- ')
  ? html`<ul class="topicos">${x.trim().split('\n').map((i) => html`<li>${i.slice(2)}</li>`)}</ul>`
  : html`<p>${x}</p>`));

const moldura = (titulo, corpo, script = false) => String(html`<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive">
<title>${titulo} | Regulariza Saúde</title>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/css/style.css">
<link rel="stylesheet" href="/assets/css/proposta.css">
${script && html`<script type="module" src="/assets/js/proposta.js"></script>`}
</head>
<body class="proposta">${corpo}</body>
</html>`);

const logo = html`<img class="marca" src="/assets/logo/regulariza-saude-verde.svg" alt="Regulariza Saúde" width="150" height="52">`;

export const paginaAviso = (titulo, texto, numero) => moldura(titulo, html`<main class="wrap so-aviso">${logo}<h1>${titulo}</h1><p>${texto}</p><a class="btn btn-accent" href="${whats(numero)}">Falar no WhatsApp</a></main>`);

// No cartão da opção o total já está em destaque logo acima.
const semTotal = (o) => pagamento(o).replace(`${reais(o.valor)} `, '').replace(/^./, (l) => l.toUpperCase());

function opcoes(d) {
  return d.opcoes.map((o) => html`<li class="opcao">
    <h3>${o.nome}</h3>
    <p class="preco">${o.valor ? reais(o.valor) : 'Valor a preencher'}</p>
    ${o.valor && html`<p class="forma">${semTotal(o)}</p>`}
    ${o.descricao && paragrafos(o.descricao)}
    ${o.itens.length > 0 && html`<ul>${o.itens.map((i) => html`<li>${i}</li>`)}</ul>`}
  </li>`);
}

function formulario(p, { valores = {}, previa }) {
  const { opcoes: os } = p.dados;
  return html`<form method="post" action="#aceite" class="aceitar">
    <fieldset ${previa ? html`disabled` : ''}>
    <input type="hidden" name="acao" value="codigo"><input type="hidden" name="versao" value="${p.versao}">
    ${os.length > 1
      ? html`<fieldset class="escolha"><legend>Qual opção você quer contratar?</legend>${os.map((o, i) => html`<label><input type="radio" name="opcao" value="${i}" required ${valores.opcao === String(i) ? html`checked` : ''}><span><b>${o.nome}</b> ${o.valor && reais(o.valor)}</span></label>`)}</fieldset>`
      : html`<input type="hidden" name="opcao" value="0">`}
    <div class="field"><label for="contratante">Nome completo ou razão social de quem contrata</label><input id="contratante" name="contratante" autocomplete="name" required maxlength="200" value="${valores.contratante}"></div>
    <div class="field"><label for="documento">CPF ou CNPJ</label><input id="documento" name="documento" required maxlength="20" autocapitalize="characters" value="${valores.documento}"></div>
    <label class="concordo"><input type="checkbox" name="aceito" value="sim" required ${valores.aceito === 'sim' ? html`checked` : ''}><span>${declaracao(p)}</span></label>
    <button class="btn btn-accent">Receber código por e-mail</button>
    <p class="miudo">O código confirma que é você quem está aceitando. Ele vai para o e-mail que você informou à Regulariza Saúde. Registramos nome, CPF ou CNPJ, e-mail, data, hora, endereço IP e navegador como prova do aceite. Veja a <a href="/privacidade.html">política de privacidade</a>.</p>
    </fieldset>
  </form>`;
}

// A mensagem pronta diz o que foi lido e escolhido: é o registro do fechamento enquanto não há aceite na página.
const contratar = (p) => html`<div class="aceitar">
    <p>${p.dados.opcoes.length > 1 ? 'Escolha a opção.' : 'Toque no botão.'} O WhatsApp abre com a mensagem pronta e, na conversa, você recebe os dados para o pagamento.</p>
    ${p.dados.opcoes.map((o) => html`<a class="btn btn-accent" href="${abrirWhats(`Olá! Li a proposta ${p.numero}, versão ${p.versao}, e quero contratar: ${o.nome}${o.valor ? ` (${pagamento(o).replace(/\.$/, '')})` : ''}. Concordo com o escopo, o que não está incluído, o prazo e as condições.`)}">Contratar ${o.nome}</a>`)}
  </div>`;
const fechada = (p) => html`<div class="aceitar feito"><p class="ok">${p.status === 'aguardando_pagamento' ? 'Recebemos a sua confirmação.' : 'Proposta contratada.'}</p>
    ${p.status === 'aguardando_pagamento' && html`<p>O próximo passo é o pagamento. Você vai receber os dados pelo WhatsApp.</p>`}</div>`;

const formularioCodigo = (p, pedido) => html`<form method="post" action="?pedido=${pedido.id}#aceite" class="aceitar">
    <input type="hidden" name="acao" value="aceitar"><input type="hidden" name="pedido" value="${pedido.id}">
    <p>Enviamos um código de 6 números para <b>${pedido.email}</b>. Ele vale por 15 minutos. Se não chegar, confira o spam.</p>
    <dl class="dados"><div><dt>Quem contrata</dt><dd>${pedido.contratante}</dd></div><div><dt>Opção</dt><dd>${p.dados.opcoes[pedido.opcao].nome}, ${reais(p.dados.opcoes[pedido.opcao].valor)}</dd></div></dl>
    <div class="field"><label for="codigo">Código</label><input id="codigo" name="codigo" inputmode="numeric" autocomplete="one-time-code" required maxlength="7"></div>
    <button class="btn btn-accent">Aceitar proposta</button>
    <a class="voltar" href="?#aceite">Corrigir os dados ou pedir outro código</a>
  </form>`;

const comprovante = (p, a) => html`<div class="aceitar feito">
    <p class="ok">Proposta aceita em ${momentoBR(a.aceito_em)}, horário de Brasília.</p>
    <dl class="dados">
      <div><dt>Quem contrata</dt><dd>${a.contratante}</dd></div>
      <div><dt>Opção</dt><dd>${p.dados.opcoes[a.opcao].nome}, ${reais(p.dados.opcoes[a.opcao].valor)}</dd></div>
      <div><dt>Proposta</dt><dd>${p.numero}, versão ${p.versao}</dd></div>
      <div><dt>Código de verificação do texto aceito</dt><dd class="hash">${a.conteudo_hash}</dd></div>
    </dl>
    ${p.status === 'aguardando_pagamento' && html`<p>O próximo passo é o pagamento. Você vai receber os dados pelo WhatsApp.</p>`}
  </div>`;

// aceite: a linha de aceites, se já houve. pedido: código enviado e ainda não digitado.
export function paginaProposta(p, { aceite, pedido, erro, valores, previa, aberta = true } = {}) {
  const online = aceiteOnline();
  const d = p.dados, c = d.cliente;
  const bloco = (classe, titulo, corpo, id) => html`<section class="${classe}"${id ? html` id="${id}"` : ''}><div class="wrap"><h2>${titulo}</h2>${corpo}</div></section>`;
  const fato = (nome, valor) => valor && html`<div><dt>${nome}</dt><dd>${valor}</dd></div>`;
  return moldura(`Proposta ${p.numero}`, html`
${previa && html`<p class="previa">Prévia: só você vê esta página.</p>`}
<header class="abertura"><div class="texto">
  ${logo}
  <p class="numero">Proposta ${p.numero}${p.versao > 1 && `, versão ${p.versao}`}</p>
  <h1>${d.titulo || 'Título a preencher'}</h1>
  ${d.apresentacao && paragrafos(d.apresentacao)}
  <dl class="dados">${fato('Preparada para', c.nome)}${fato('Emissão', dataBR(d.emissao))}${!aceite && fato('Válida até', dataBR(d.validade))}</dl>
  <a class="btn btn-accent" href="${aceite ? '#aceite' : '#investimento'}">${aceite ? 'Ver o aceite' : 'Ver investimento'}</a>
</div><img src="/assets/img/hero-consultorio.webp" alt=""></header>
<main>
${d.objeto && bloco('salvia', 'Objeto', html`<div class="duas"><div class="corrido">${paragrafos(d.objeto)}</div>
  <dl class="dados">${fato('Estabelecimento', c.estabelecimento)}${fato('Tipo', c.tipo)}${fato('Cidade', c.local)}</dl></div>`)}
${d.escopo.length > 0 && bloco('', 'Escopo', html`<ol class="etapas">${d.escopo.map((e) => html`<li><h3>${e.titulo}</h3><div>${paragrafos(e.texto)}</div></li>`)}</ol>`)}
${d.entregaveis.length > 0 && html`<section class="entregas"><img src="/assets/img/ambiente-lounge-neutro-800.webp" alt="" loading="lazy"><div><h2>O que você recebe</h2><ol>${d.entregaveis.map((e) => html`<li>${e}</li>`)}</ol></div></section>`}
${d.exclusoes.length > 0 && bloco('salvia', 'Não está incluído', html`<div class="duas"><ul class="filetes">${d.exclusoes.map((e) => html`<li>${e}</li>`)}</ul><div class="corrido">${d.observacoes && paragrafos(d.observacoes)}</div></div>`)}
${bloco('quem', 'Quem faz', html`<div class="duas"><img src="/assets/img/lais-abreu-480.webp" alt="Laís Abreu" loading="lazy"><div class="corrido"><h3>Laís Abreu</h3><p>Arquiteta e urbanista, CAU A263615-8. Pós-graduação em Arquitetura Hospitalar pelo Albert Einstein (2022).</p></div></div>`)}
${bloco('', 'Investimento', html`<ul class="opcoes">${opcoes(d)}</ul>
  <dl class="termos">${fato('Validade', `Até ${dataBR(d.validade)}`)}${d.condicoes && html`<div><dt>Condições</dt><dd>${paragrafos(d.condicoes)}</dd></div>`}${d.prazo && html`<div><dt>Prazo</dt><dd>${paragrafos(d.prazo)}</dd></div>`}${d.revisoes && html`<div><dt>Revisões</dt><dd>${paragrafos(d.revisoes)}</dd></div>`}</dl>`, 'investimento')}
${bloco('salvia', aceite || online ? 'Aceite' : 'Contratação', html`${erro && html`<p class="erro" role="alert">${erro}</p>`}${aceite ? comprovante(p, aceite) : !aberta ? fechada(p) : !online ? contratar(p) : pedido ? formularioCodigo(p, pedido) : formulario(p, { valores, previa })}`, 'aceite')}
</main>
<footer class="fecho"><div class="wrap">
  <div><h2>Ficou alguma dúvida?</h2><p>Fale com a gente antes de contratar. Mudança de escopo ou de valor exige uma nova versão desta proposta.</p></div>
  <a class="btn btn-accent" href="${whats(p.numero)}">Falar no WhatsApp</a>
  <p class="creditos">Laís Abreu Arquitetura LTDA, CNPJ 53.427.967/0001-10, CAU PJ61588-1</p>
</div></footer>`, !previa);
}
