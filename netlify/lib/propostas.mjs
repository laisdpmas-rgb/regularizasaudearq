import { randomBytes } from 'node:crypto';
import { documentoValido } from './documento.mjs';
import { CABECALHOS_PAGINA, aceiteOnline, dataBR, paginaProposta } from './pagina.mjs';

export class Erro extends Error {
  constructor(status, mensagem) { super(mensagem); this.status = status; }
}

// Aceita e ainda sem pagamento também muda: abre nova versão, que pede novo aceite.
const EDITAVEIS = ['rascunho', 'enviada', 'visualizada', 'aguardando_aceite', 'aguardando_pagamento'];
// O pagamento é combinado fora do site: a dona confirma no painel e avança a proposta até a conclusão.
const PROXIMO = { enviada: 'aguardando_pagamento', visualizada: 'aguardando_pagamento', aguardando_aceite: 'aguardando_pagamento', aguardando_pagamento: 'contratada', contratada: 'em_execucao', em_execucao: 'concluida' };
export const COM_VALIDADE = ['enviada', 'visualizada', 'aguardando_aceite'];
export const UUID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;

export const hoje = (dias = 0) =>
  new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Sao_Paulo' }).format(Date.now() + dias * 864e5);

export const situacao = (p) =>
  COM_VALIDADE.includes(p.status) && p.dados.validade < hoje() ? 'expirada' : p.status;

// ---- Validação do que chega do navegador: só passam os campos conhecidos.
function texto(v, campo, max = 5000) {
  if (v == null) return '';
  if (typeof v !== 'string') throw new Erro(400, `${campo}: formato inválido.`);
  const t = v.trim();
  if (t.length > max) throw new Erro(400, `${campo}: passou do limite de ${max} caracteres.`);
  return t;
}
function lista(v, campo, max, fn) {
  if (v == null) return [];
  if (!Array.isArray(v) || v.length > max) throw new Erro(400, `${campo}: use até ${max} itens.`);
  return v.map(fn);
}
const linhas = (v, campo) => lista(v, campo, 60, (x) => texto(x, campo, 500)).filter(Boolean);
function centavos(v, campo) {
  if (v == null) return null;
  if (!Number.isSafeInteger(v) || v <= 0 || v > 1e9) throw new Erro(400, `${campo}: valor inválido.`);
  return v;
}
function data(v, campo) {
  const t = texto(v, campo, 10);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(t) || new Date(`${t}T00:00:00Z`).toJSON()?.slice(0, 10) !== t) throw new Erro(400, `${campo}: data inválida.`);
  return t;
}
const objeto = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});

export function limparConteudo(bruto) {
  const d = objeto(bruto);
  return {
    titulo: texto(d.titulo, 'Título', 200),
    apresentacao: texto(d.apresentacao, 'Apresentação'),
    objeto: texto(d.objeto, 'Objeto'),
    escopo: lista(d.escopo, 'Escopo', 30, (e) => ({ titulo: texto(objeto(e).titulo, 'Etapa', 200), texto: texto(objeto(e).texto, 'Etapa') })).filter((e) => e.titulo || e.texto),
    entregaveis: linhas(d.entregaveis, 'Entregáveis'),
    exclusoes: linhas(d.exclusoes, 'Exclusões'),
    prazo: texto(d.prazo, 'Prazo'),
    revisoes: texto(d.revisoes, 'Revisões'),
    opcoes: lista(d.opcoes, 'Opções', 3, (bruta) => {
      const o = objeto(bruta);
      const valor = centavos(o.valor, 'Valor'), valorAvista = centavos(o.valorAvista, 'Valor à vista');
      if (valorAvista && (!valor || valorAvista > valor)) throw new Erro(400, 'O valor no Pix não pode ser maior que o valor da opção.');
      if (![undefined, 30, 50, 100].includes(o.entrada)) throw new Erro(400, 'Forma de pagamento inválida.');
      const parcelas = o.parcelas ?? 1;
      if (!Number.isInteger(parcelas) || parcelas < 1 || parcelas > 12) throw new Erro(400, 'Parcelas no cartão: use de 1 a 12.');
      return { nome: texto(o.nome, 'Nome da opção', 100), descricao: texto(o.descricao, 'Descrição da opção', 1000), itens: linhas(o.itens, 'Itens da opção'), valor, valorAvista, parcelas, entrada: o.entrada ?? 100, segundaParcela: texto(o.segundaParcela, 'Segunda parte', 200) };
    }),
    condicoes: texto(d.condicoes, 'Condições'),
    observacoes: texto(d.observacoes, 'Observações'),
  };
}

export function limparProposta(bruto) {
  const c = objeto(objeto(bruto).cliente);
  const cliente = {};
  for (const [campo, nome] of [['nome', 'Nome do cliente'], ['documento', 'CPF/CNPJ'], ['email', 'E-mail'], ['telefone', 'Telefone'], ['estabelecimento', 'Estabelecimento'], ['tipo', 'Tipo de estabelecimento'], ['endereco', 'Endereço'], ['local', 'Cidade/UF']]) {
    cliente[campo] = texto(c[campo], nome, 300);
  }
  if (cliente.documento && !documentoValido(cliente.documento)) throw new Erro(400, 'CPF/CNPJ inválido. Confira os números.');
  if (cliente.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cliente.email)) throw new Erro(400, 'E-mail inválido.');
  const emissao = data(bruto.emissao, 'Emissão'), validade = data(bruto.validade, 'Validade');
  if (validade < emissao) throw new Erro(400, 'A validade não pode ser anterior à emissão.');
  return { cliente, emissao, validade, ...limparConteudo(bruto) };
}

export function pendencias(d) {
  return [
    [!d.cliente.nome, 'nome do cliente'],
    [aceiteOnline() && !d.cliente.email, 'e-mail do cliente'],
    [!d.titulo, 'título'],
    [!d.objeto, 'objeto'],
    [!d.escopo.length, 'escopo'],
    [!d.entregaveis.length, 'entregáveis'],
    [!d.exclusoes.length, 'exclusões'],
    [!d.prazo, 'prazo'],
    [!d.opcoes.length || d.opcoes.some((o) => !o.valor || !o.nome), 'nome e valor de cada opção'],
    [d.opcoes.some((o) => o.entrada === 50 && !o.segundaParcela), 'quando a segunda metade é paga'],
    [d.validade < hoje(), 'validade a partir de hoje'],
    // Só casa com texto: no JSON, listas começam com [" ou [{.
    [/\[[^\]"{[]+\]/.test(JSON.stringify(d)), 'trechos entre colchetes, como [área]'],
  ].filter(([falta]) => falta).map(([, nome]) => nome);
}

// ---- Banco
export async function transacao(pool, fn) {
  const c = await pool.connect();
  try {
    await c.query('BEGIN');
    const r = await fn(c);
    await c.query('COMMIT');
    return r;
  } catch (e) {
    await c.query('ROLLBACK');
    throw e;
  } finally {
    c.release();
  }
}
export const evento = (c, p, tipo, autor) =>
  c.query('INSERT INTO eventos (proposta_id, tipo, versao, autor) VALUES ($1, $2, $3, $4)', [p.id, tipo, p.versao, autor]);

async function buscar(c, id, travar = false) {
  if (!UUID.test(id)) throw new Erro(404, 'Proposta não encontrada.');
  const { rows: [p] } = await c.query(`SELECT * FROM propostas WHERE id = $1${travar ? ' FOR UPDATE' : ''}`, [id]);
  if (!p) throw new Erro(404, 'Proposta não encontrada.');
  return p;
}
async function completa(c, id) {
  const p = await buscar(c, id);
  const { rows: eventos } = await c.query('SELECT tipo, versao, autor, criado_em FROM eventos WHERE proposta_id = $1 ORDER BY id DESC', [id]);
  const { rows: aceites } = await c.query('SELECT versao, opcao, contratante, documento, email, ip, conteudo_hash, aceito_em FROM aceites WHERE proposta_id = $1 ORDER BY versao DESC', [id]);
  return { ...p, aceites, aceiteOnline: aceiteOnline(), situacao: situacao(p), editavel: EDITAVEIS.includes(p.status), pendencias: pendencias(p.dados), eventos };
}

async function criar(pool, { modelo, copiarDe }, autor) {
  return transacao(pool, async (c) => {
    let base;
    if (copiarDe) base = (await buscar(c, copiarDe)).dados;
    else {
      const { rows: [m] } = await c.query('SELECT dados FROM modelos WHERE id = $1', [String(modelo)]);
      if (!m) throw new Erro(404, 'Modelo não encontrado.');
      base = m.dados;
    }
    // A cópia nunca leva os dados do cliente anterior.
    const dados = limparProposta({ ...base, cliente: {}, emissao: hoje(), validade: hoje(15) });
    const ano = Number(hoje().slice(0, 4));
    const { rows: [n] } = await c.query('INSERT INTO numeracao VALUES ($1, 1) ON CONFLICT (ano) DO UPDATE SET ultimo = numeracao.ultimo + 1 RETURNING ultimo', [ano]);
    const { rows: [p] } = await c.query('INSERT INTO propostas (numero, slug, dados) VALUES ($1, $2, $3) RETURNING *',
      [`${ano}-${String(n.ultimo).padStart(3, '0')}`, randomBytes(16).toString('hex'), dados]);
    await evento(c, p, copiarDe ? 'duplicada' : 'criada', autor);
    return completa(c, p.id);
  });
}

async function salvar(pool, id, corpo, autor) {
  const dados = limparProposta(objeto(corpo.dados));
  return transacao(pool, async (c) => {
    const p = await buscar(c, id, true);
    if (!EDITAVEIS.includes(p.status)) throw new Erro(409, 'Esta proposta não pode mais ser alterada.');
    if (p.revisao !== corpo.revisao) throw new Erro(409, 'Esta proposta foi alterada em outra aba. Recarregue a página antes de salvar.');
    // Depois de enviada, qualquer alteração abre uma nova versão em rascunho; a enviada fica guardada em versoes.
    const nova = p.status !== 'rascunho';
    const { rows: [q] } = await c.query(
      `UPDATE propostas SET dados = $2, status = 'rascunho', versao = versao + $3, revisao = revisao + 1, atualizada_em = now() WHERE id = $1 RETURNING *`,
      [id, dados, nova ? 1 : 0]);
    if (nova) await evento(c, q, 'nova_versao', autor);
    return completa(c, id);
  });
}

async function acao(pool, id, nome, corpo, autor) {
  return transacao(pool, async (c) => {
    const p = await buscar(c, id, true);
    if (p.revisao !== corpo.revisao) throw new Erro(409, 'Esta proposta foi alterada em outra aba. Recarregue a página.');
    const gravar = (campos) => c.query(`UPDATE propostas SET ${campos}, revisao = revisao + 1, atualizada_em = now() WHERE id = $1`, [id]);
    if (nome === 'enviar') {
      if (p.status !== 'rascunho') throw new Erro(409, 'Só um rascunho pode ser marcado como enviado.');
      const faltam = pendencias(p.dados);
      if (faltam.length) throw new Erro(422, `Antes de enviar, preencha: ${faltam.join(', ')}.`);
      await c.query('INSERT INTO versoes (proposta_id, versao, dados) VALUES ($1, $2, $3)', [id, p.versao, p.dados]);
      await gravar(`status = 'enviada'`);
    } else if (nome === 'avancar') {
      if (!PROXIMO[p.status]) throw new Erro(409, 'Esta proposta não tem próxima etapa.');
      await gravar(`status = '${PROXIMO[p.status]}'`);
    } else if (nome === 'cancelar') {
      if (!EDITAVEIS.includes(p.status)) throw new Erro(409, 'Esta proposta não pode ser cancelada.');
      await gravar(`status = 'cancelada'`);
    } else {
      await gravar(`arquivada = ${nome === 'arquivar'}`);
    }
    await evento(c, p, { enviar: 'enviada', cancelar: 'cancelada', avancar: PROXIMO[p.status] === 'aguardando_pagamento' ? 'fechada' : PROXIMO[p.status], arquivar: 'arquivada', desarquivar: 'desarquivada' }[nome], autor);
    return completa(c, id);
  });
}

async function enviarPorEmail(pool, id, autor, { enviarEmail, origem }) {
  const p = await buscar(pool, id);
  if (!COM_VALIDADE.includes(situacao(p))) throw new Erro(409, 'Só dá para enviar por e-mail uma proposta enviada e dentro da validade.');
  const { cliente, titulo, validade } = p.dados;
  try {
    await enviarEmail({
      para: cliente.email,
      responder: autor.includes('@') ? autor : null,
      assunto: `Proposta ${p.numero}: ${titulo}`,
      paragrafos: [`Olá, ${cliente.nome}.`, `A proposta ${p.numero}, ${titulo}, está pronta. Nela você encontra o escopo, o que não está incluído, o prazo e o investimento.`, `Ela vale até ${dataBR(validade)}. Quem tiver o link consegue ler a proposta, então repasse só a quem participa da decisão.`],
      botao: { texto: 'Abrir a proposta', url: `${origem}/propostas/${p.slug}` },
    });
  } catch (e) {
    console.error('email da proposta', p.numero, e);
    throw new Erro(503, 'O e-mail não saiu. O link continua valendo: copie e envie você, ou tente de novo em instantes.');
  }
  await evento(pool, p, 'email', autor);
  return completa(pool, id);
}

// ---- Rotas de /api/painel/*. Quem chama já passou pela checagem de login.
export async function rotear(req, pool, autor, enviarEmail) {
  const [recurso, id, verbo, ...resto] = new URL(req.url).pathname.split('/').slice(3);
  let corpo = {};
  if (req.method !== 'GET') {
    try { corpo = objeto(await req.json()); } catch { throw new Erro(400, 'Pedido inválido.'); }
  }
  const rota = `${req.method} ${recurso}${id ? '/:id' : ''}${verbo ? `/${verbo}` : ''}`;
  if (resto.length) throw new Erro(404, 'Endereço não encontrado.');

  switch (rota) {
    case 'GET modelos':
      return (await pool.query('SELECT id, nome, dados FROM modelos ORDER BY ordem')).rows;
    case 'PUT modelos/:id': {
      const nome = texto(corpo.nome, 'Nome do modelo', 200);
      if (!nome) throw new Erro(400, 'Dê um nome ao modelo.');
      const { rows: [m] } = await pool.query('UPDATE modelos SET nome = $2, dados = $3, atualizado_em = now() WHERE id = $1 RETURNING id, nome, dados', [id, nome, limparConteudo(corpo.dados)]);
      if (!m) throw new Erro(404, 'Modelo não encontrado.');
      return m;
    }
    case 'GET propostas': {
      // shortcut: lista as 500 mais recentes sem paginar; paginar quando passar disso.
      const { rows } = await pool.query('SELECT * FROM propostas ORDER BY criada_em DESC LIMIT 500');
      return rows.map((p) => ({ id: p.id, numero: p.numero, versao: p.versao, arquivada: p.arquivada, situacao: situacao(p), titulo: p.dados.titulo, cliente: p.dados.cliente.nome, estabelecimento: p.dados.cliente.estabelecimento, validade: p.dados.validade, valores: p.dados.opcoes.map((o) => o.valor).filter(Boolean) }));
    }
    case 'POST propostas': return criar(pool, corpo, autor);
    case 'GET propostas/:id': return completa(pool, id);
    case 'GET propostas/:id/ver': return new Response(paginaProposta(await buscar(pool, id), { previa: true }), { headers: CABECALHOS_PAGINA });
    case 'POST propostas/:id/email': return enviarPorEmail(pool, id, autor, { enviarEmail, origem: new URL(req.url).origin });
    case 'PUT propostas/:id': return salvar(pool, id, corpo, autor);
    case 'POST propostas/:id/enviar':
    case 'POST propostas/:id/avancar':
    case 'POST propostas/:id/cancelar':
    case 'POST propostas/:id/arquivar':
    case 'POST propostas/:id/desarquivar': return acao(pool, id, verbo, corpo, autor);
    default: throw new Erro(404, 'Endereço não encontrado.');
  }
}

const CABECALHOS = { 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow', 'X-Content-Type-Options': 'nosniff' };
const json = (dados, status = 200) => Response.json(dados, { status, headers: CABECALHOS });

// Dependências vêm de fora para o teste rodar sem a Netlify e sem enviar e-mail.
export async function atender(req, { getUser, verificarOrigem, getPool, enviarEmail }) {
  try {
    if (req.method !== 'GET') verificarOrigem(req);
    const usuario = await getUser();
    if (!usuario) throw new Erro(401, 'Entre para continuar.');
    if (!usuario.roles?.includes('admin')) throw new Erro(403, 'Este usuário não tem acesso ao painel.');
    const r = await rotear(req, getPool(), usuario.email ?? usuario.id, enviarEmail);
    return r instanceof Response ? r : json(r);
  } catch (e) {
    if (e instanceof Erro || (e.status >= 400 && e.status < 500)) return json({ erro: e.message }, e.status);
    console.error('painel', req.method, new URL(req.url).pathname, e);
    return json({ erro: 'Algo deu errado do nosso lado. Tente de novo em instantes.' }, 500);
  }
}
