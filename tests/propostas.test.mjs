import test, { after, before } from 'node:test';
import assert from 'node:assert/strict';
import { NetlifyDB } from '@netlify/database-dev';
import { getDatabase } from '@netlify/database';
import { verifyRequestOrigin } from '@netlify/identity';
import { atenderProposta } from '../netlify/lib/aceite.mjs';
import { pagamento, paragrafos } from '../netlify/lib/pagina.mjs';
import { atender, hoje, pendencias } from '../netlify/lib/propostas.mjs';
import { documentoValido } from '../netlify/lib/documento.mjs';
import { lerValor, mostrarValor } from '../painel/util.js';

process.env.ACEITE_ONLINE = '1';
const servidor = new NetlifyDB({ logger: () => {} });
let pool;
before(async () => {
  const connectionString = await servidor.start();
  await servidor.applyMigrations('./netlify/database/migrations');
  pool = getDatabase({ connectionString }).pool;
});
after(async () => { await pool.end(); await servidor.stop(); });

// Nenhum teste envia e-mail de verdade: fica tudo em caixa.
let caixa = [], falhar = false;
const enviarEmail = async (m) => { if (falhar) throw new Error('fora do ar'); caixa.push(m); };
const site = 'https://exemplo.test';
const admin = { id: '1', email: 'admin@exemplo.test', roles: ['admin'] };
async function api(metodo, caminho, corpo, { usuario = admin, origem = site } = {}) {
  const r = await atender(new Request(`${site}/api/painel/${caminho}`, { method: metodo, headers: origem ? { origin: origem } : {}, body: metodo === 'GET' ? undefined : JSON.stringify(corpo ?? {}) }),
    { getUser: async () => usuario, verificarOrigem: verifyRequestOrigin, getPool: () => pool, enviarEmail });
  return { status: r.status, cabecalhos: r.headers, corpo: await r.json() };
}
const completo = (d) => ({ ...d, titulo: 'T', objeto: 'O', prazo: '8 dias úteis', escopo: [{ titulo: 'Etapa 1', texto: '' }], entregaveis: ['Relatório'], exclusoes: ['Obra'],
  cliente: { nome: 'Cliente Teste', email: 'c@exemplo.test' }, opcoes: [{ nome: 'A', valor: 100000, entrada: 50, segundaParcela: 'antes da revisão' }] });
const nova = async () => (await api('POST', 'propostas', { modelo: 'pba' })).corpo;

async function cliente(slug, campos, { busca = '', origem = site, usuario = null } = {}) {
  const r = await atenderProposta(new Request(`${site}/propostas/${slug}${busca}`, campos ? { method: 'POST', headers: origem ? { origin: origem, 'user-agent': 'Teste' } : {}, body: new URLSearchParams(campos) } : {}),
    { getUser: async () => usuario, verificarOrigem: verifyRequestOrigin, getPool: () => pool, enviarEmail, ip: '203.0.113.7' });
  return { status: r.status, cabecalhos: r.headers, texto: await r.text(), pedido: r.headers.get('location')?.match(/pedido=([^#]+)/)?.[1] };
}
async function enviada(extra = {}) {
  let p = await nova();
  p = (await api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: { ...completo(p.dados), ...extra } })).corpo;
  return (await api('POST', `propostas/${p.id}/enviar`, { revisao: p.revisao })).corpo;
}
const ver = async (p) => (await api('GET', `propostas/${p.id}`)).corpo;
const dadosAceite = { acao: 'codigo', versao: '1', opcao: '0', contratante: 'Cliente Teste LTDA', documento: '11.222.333/0001-81', aceito: 'sim' };
const codigoDaCaixa = () => caixa.at(-1).assunto.slice(0, 6);

test('sem login, sem papel de admin ou de outra origem não entra', async () => {
  assert.equal((await api('GET', 'propostas', null, { usuario: null })).status, 401);
  assert.equal((await api('GET', 'propostas', null, { usuario: { id: '2', roles: ['member'] } })).status, 403);
  assert.equal((await api('GET', 'propostas', null, { usuario: { id: '2' } })).status, 403);
  assert.equal((await api('POST', 'propostas', { modelo: 'pba' }, { origem: 'https://outro.test' })).status, 403);
  assert.equal((await api('POST', 'propostas', { modelo: 'pba' }, { origem: null })).status, 403);
  const r = await api('GET', 'propostas');
  assert.deepEqual(r.corpo, []);
  assert.match(r.cabecalhos.get('x-robots-tag'), /noindex/);
  assert.equal(r.cabecalhos.get('cache-control'), 'no-store');
});

test('numeração não repete com criações simultâneas e o link não é adivinhável', async () => {
  const ps = await Promise.all(Array.from({ length: 8 }, nova));
  assert.equal(new Set(ps.map((p) => p.numero)).size, 8);
  assert.match(ps[0].numero, new RegExp(`^${hoje().slice(0, 4)}-\\d{3}$`));
  assert.match(ps[0].slug, /^[0-9a-f]{32}$/);
});

test('enviar exige o essencial, guarda a versão e editar depois abre outra versão', async () => {
  let p = await nova();
  let r = await api('POST', `propostas/${p.id}/enviar`, { revisao: p.revisao });
  assert.equal(r.status, 422);
  assert.match(r.corpo.erro, /nome do cliente/);
  p = (await api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: completo(p.dados) })).corpo;
  assert.deepEqual(p.pendencias, []);
  assert.deepEqual(pendencias({ ...p.dados, objeto: 'Área do projeto: [área] m².' }), ['trechos entre colchetes, como [área]']);
  p = (await api('POST', `propostas/${p.id}/enviar`, { revisao: p.revisao })).corpo;
  assert.equal(p.situacao, 'enviada');
  p = (await api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: { ...p.dados, titulo: 'Outro' } })).corpo;
  assert.deepEqual([p.versao, p.situacao, p.dados.titulo], [2, 'rascunho', 'Outro']);
  const { rows } = await pool.query('SELECT versao, dados FROM versoes WHERE proposta_id = $1', [p.id]);
  assert.deepEqual(rows.map((v) => [v.versao, v.dados.titulo]), [[1, 'T']]);
  assert.deepEqual(p.eventos.map((e) => e.tipo), ['nova_versao', 'enviada', 'criada']);
});

test('gravação com revisão antiga é recusada', async () => {
  const p = await nova();
  assert.equal((await api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: completo(p.dados) })).status, 200);
  assert.equal((await api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: p.dados })).status, 409);
});

test('proposta contratada ou cancelada não muda', async () => {
  let p = await nova();
  await pool.query(`UPDATE propostas SET status = 'contratada' WHERE id = $1`, [p.id]);
  assert.equal((await api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: completo(p.dados) })).status, 409);
  assert.equal((await api('POST', `propostas/${p.id}/cancelar`, { revisao: p.revisao })).status, 409);
  p = await nova();
  p = (await api('POST', `propostas/${p.id}/cancelar`, { revisao: p.revisao })).corpo;
  assert.equal((await api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: p.dados })).status, 409);
});

test('duplicar copia o conteúdo e não leva dados do cliente', async () => {
  let p = await nova();
  p = (await api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: completo(p.dados) })).corpo;
  const q = (await api('POST', 'propostas', { copiarDe: p.id })).corpo;
  assert.equal(q.dados.objeto, 'O');
  assert.equal(q.dados.cliente.nome, '');
  assert.equal(q.dados.validade, hoje(15));
  assert.notEqual(q.slug, p.slug);
});

test('enviada com validade vencida aparece como expirada; vence só no dia seguinte', async () => {
  const p = await nova();
  const com = async (validade) => {
    await pool.query(`UPDATE propostas SET status = 'enviada', dados = jsonb_set(dados, '{validade}', to_jsonb($2::text)) WHERE id = $1`, [p.id, validade]);
    return (await api('GET', `propostas/${p.id}`)).corpo.situacao;
  };
  assert.equal(await com(hoje()), 'enviada');
  assert.equal(await com(hoje(-1)), 'expirada');
});

test('entrada inválida é recusada e campo desconhecido não é gravado', async () => {
  const p = await nova();
  const tentar = (extra) => api('PUT', `propostas/${p.id}`, { revisao: p.revisao, dados: { ...completo(p.dados), ...extra } });
  for (const ruim of [{ validade: '2026-02-30' }, { validade: '2020-01-01' }, { titulo: 5 }, { escopo: 'x' }, { opcoes: [{ nome: 'A', valor: -1 }] }, { opcoes: [{ nome: 'A', valor: 1.5 }] },
    { opcoes: [{ nome: 'A', valor: 100, valorAvista: 200 }] }, { opcoes: [{ nome: 'A', valor: 100, parcelas: 13 }] }, { cliente: { documento: '111.111.111-11' } }, { cliente: { email: 'sem-arroba' } }]) {
    assert.equal((await tentar(ruim)).status, 400, JSON.stringify(ruim));
  }
  const ok = await tentar({ status: 'contratada', extra: 1 });
  assert.equal(ok.corpo.status, 'rascunho');
  assert.equal(ok.corpo.dados.extra, undefined);
  assert.equal((await api('GET', 'propostas/nao-e-id')).status, 404);
  assert.equal((await api('GET', 'nada')).status, 404);
});

test('modelo editado vale para a próxima proposta', async () => {
  const modelos = (await api('GET', 'modelos')).corpo;
  assert.equal(modelos.length, 6);
  assert.equal((await api('PUT', 'modelos/arq-prime', { nome: 'Arq Prime', dados: { objeto: 'Novo objeto', opcoes: [{ nome: 'Prime', valor: 5000 }] } })).status, 200);
  const p = (await api('POST', 'propostas', { modelo: 'arq-prime' })).corpo;
  assert.equal(p.dados.objeto, 'Novo objeto');
  assert.equal((await api('POST', 'propostas', { modelo: 'inexistente' })).status, 404);
});

test('CPF, CNPJ e CNPJ alfanumérico', () => {
  for (const d of ['529.982.247-25', '11.222.333/0001-81', '12.ABC.345/01DE-35', '12abc34501de35']) assert.ok(documentoValido(d), d);
  for (const d of ['529.982.247-24', '11.222.333/0001-80', '12.ABC.345/01DE-36', '00000000000', '123', '']) assert.ok(!documentoValido(d), d);
});

test('valor digitado em reais', () => {
  for (const [t, v] of [['2.900', 290000], ['2900', 290000], ['R$ 2.900,50', 290050], ['750,5', 75050], ['2900.50', 290050], ['', null]]) assert.equal(lerValor(t), v, t);
  for (const t of ['abc', '-5', '1.2.3', '2,900,00']) assert.ok(Number.isNaN(lerValor(t)), t);
  assert.equal(mostrarValor(290000), '2.900');
  assert.equal(mostrarValor(290050), '2.900,50');
});

test('página do cliente: só existe depois de enviada, escapa o texto e não mostra contato nem documento', async () => {
  const r = await nova();
  assert.equal((await cliente(r.slug)).status, 404);
  assert.equal((await cliente('0'.repeat(32))).status, 404);
  assert.equal((await cliente('x')).status, 404);
  const p = await enviada({ titulo: '<script>alert(1)</script>', cliente: { nome: 'Ana "A" <b>', email: 'ana.secreta@exemplo.test', telefone: '37 90000-0000', documento: '529.982.247-25', endereco: 'Rua Reservada, 1' } });
  const pg = await cliente(p.slug);
  assert.equal(pg.status, 200);
  assert.doesNotMatch(pg.texto, /<script>alert|<b>"|ana\.secreta|90000-0000|529\.982|Rua Reservada|gtag|config\.js/);
  assert.match(pg.texto, /&#60;script&#62;alert/);
  assert.match(pg.cabecalhos.get('x-robots-tag'), /noindex/);
  assert.match(pg.cabecalhos.get('content-security-policy'), /default-src 'none'/);
  const previa = await atender(new Request(`${site}/api/painel/propostas/${r.id}/ver`), { getUser: async () => admin, verificarOrigem: verifyRequestOrigin, getPool: () => pool });
  assert.match(await previa.text(), /só você vê/);
});

test('visualização: conta uma vez, não conta a abertura simples nem a da dona', async () => {
  const p = await enviada();
  await cliente(p.slug);
  await cliente(p.slug, { acao: 'vista' }, { usuario: admin });
  assert.equal((await ver(p)).status, 'enviada');
  await cliente(p.slug, { acao: 'vista' });
  await cliente(p.slug, { acao: 'vista' });
  const q = await ver(p);
  assert.equal(q.status, 'visualizada');
  assert.equal(q.eventos.filter((e) => e.tipo === 'visualizada').length, 1);
  assert.equal(q.revisao, p.revisao);
});

test('aceite: código certo grava a prova, avisa os dois lados e repetir não duplica', async () => {
  const p = await enviada();
  caixa = [];
  const { status, pedido } = await cliente(p.slug, dadosAceite);
  assert.equal(status, 303);
  assert.equal(caixa[0].para, 'c@exemplo.test');
  assert.equal((await ver(p)).status, 'aguardando_aceite');
  assert.match((await cliente(p.slug, null, { busca: `?pedido=${pedido}` })).texto, /c•••@exemplo\.test/);
  const codigo = codigoDaCaixa();
  const errado = await cliente(p.slug, { acao: 'aceitar', pedido, codigo: codigo === '000000' ? '111111' : '000000' });
  assert.equal(errado.status, 422);
  assert.match(errado.texto, /Código incorreto/);
  // Clique repetido: um aceite só. Em sequência porque o banco de teste usa uma sessão única e mistura transações simultâneas.
  for (let i = 0; i < 2; i++) assert.equal((await cliente(p.slug, { acao: 'aceitar', pedido, codigo })).status, 303);
  const q = await ver(p);
  assert.equal(q.status, 'aguardando_pagamento');
  assert.equal(q.eventos.filter((e) => e.tipo === 'aceita').length, 1);
  assert.deepEqual([q.aceites.length, q.aceites[0].contratante, q.aceites[0].ip, q.aceites[0].email], [1, 'Cliente Teste LTDA', '203.0.113.7', 'c@exemplo.test']);
  const { rows: [h] } = await pool.query(`SELECT encode(sha256(convert_to(dados::text, 'UTF8')), 'hex') AS h FROM versoes WHERE proposta_id = $1`, [p.id]);
  assert.equal(q.aceites[0].conteudo_hash, h.h);
  assert.deepEqual(caixa.slice(1).map((m) => m.para).sort(), ['admin@exemplo.test', 'c@exemplo.test']);
  assert.match((await cliente(p.slug)).texto, /Proposta aceita em/);
  // Mudar depois do aceite: versão nova, aceite antigo guardado, link em espera.
  const n = (await api('PUT', `propostas/${p.id}`, { revisao: q.revisao, dados: { ...q.dados, objeto: 'Outro' } })).corpo;
  assert.deepEqual([n.versao, n.status, n.aceites.length], [2, 'rascunho', 1]);
  assert.match((await cliente(p.slug)).texto, /sendo atualizada/);
  await api('POST', `propostas/${p.id}/enviar`, { revisao: n.revisao });
  assert.doesNotMatch((await cliente(p.slug)).texto, /Proposta aceita em/);
});

test('aceite recusado: dados ruins, versão antiga, vencida, código velho, tentativas e outra origem', async () => {
  const p = await enviada();
  for (const ruim of [{ opcao: '7' }, { opcao: '__proto__' }, { contratante: '' }, { documento: '123' }, { aceito: '' }]) assert.equal((await cliente(p.slug, { ...dadosAceite, ...ruim })).status, 422, JSON.stringify(ruim));
  assert.equal((await cliente(p.slug, { ...dadosAceite, versao: '2' })).status, 409);
  assert.equal((await cliente(p.slug, dadosAceite, { origem: 'https://outro.test' })).status, 403);
  falhar = true;
  assert.equal((await cliente(p.slug, dadosAceite)).status, 503);
  falhar = false;
  assert.equal((await ver(p)).status, 'enviada');
  const { pedido } = await cliente(p.slug, dadosAceite);
  const codigo = codigoDaCaixa();
  assert.equal((await cliente(p.slug, dadosAceite)).status, 429);
  // Pedido de uma proposta não serve em outra.
  const outra = await enviada();
  assert.equal((await cliente(outra.slug, { acao: 'aceitar', pedido, codigo })).status, 422);
  for (let i = 0; i < 5; i++) await cliente(p.slug, { acao: 'aceitar', pedido, codigo: 'errado' });
  assert.match((await cliente(p.slug, { acao: 'aceitar', pedido, codigo })).texto, /não vale mais/);
  await pool.query(`UPDATE codigos SET tentativas = 0, criado_em = now() - interval '16 minutes' WHERE id = $1`, [pedido]);
  assert.match((await cliente(p.slug, { acao: 'aceitar', pedido, codigo })).texto, /não vale mais/);
  await pool.query(`UPDATE codigos SET criado_em = now() WHERE id = $1`, [pedido]);
  await pool.query(`UPDATE propostas SET dados = jsonb_set(dados, '{validade}', to_jsonb($2::text)) WHERE id = $1`, [p.id, hoje(-1)]);
  assert.equal((await cliente(p.slug, { acao: 'aceitar', pedido, codigo })).status, 409);
  assert.match((await cliente(p.slug)).texto, /Esta proposta venceu/);
  assert.equal((await ver(p)).aceites.length, 0);
});

test('falha de e-mail não desfaz o aceite', async () => {
  const p = await enviada();
  const { pedido } = await cliente(p.slug, dadosAceite);
  const codigo = codigoDaCaixa();
  falhar = true;
  assert.equal((await cliente(p.slug, { acao: 'aceitar', pedido, codigo })).status, 303);
  falhar = false;
  const q = await ver(p);
  assert.equal(q.status, 'aguardando_pagamento');
  assert.equal(q.eventos.filter((e) => e.tipo === 'email_falhou').length, 2);
});

test('envio da proposta por e-mail só com o link liberado', async () => {
  const r = await nova();
  assert.equal((await api('POST', `propostas/${r.id}/email`)).status, 409);
  const p = await enviada();
  caixa = [];
  assert.equal((await api('POST', `propostas/${p.id}/email`)).status, 200);
  assert.equal(caixa[0].botao.url, `${site}/propostas/${p.slug}`);
  falhar = true;
  assert.equal((await api('POST', `propostas/${p.id}/email`)).status, 503);
  falhar = false;
});

test('pagamento confirmado à mão: nunca a partir do rascunho, uma etapa por vez', async () => {
  const r = await nova();
  assert.equal((await api('POST', `propostas/${r.id}/avancar`, { revisao: r.revisao })).status, 409);
  const p = await enviada();
  const { pedido } = await cliente(p.slug, dadosAceite);
  await cliente(p.slug, { acao: 'aceitar', pedido, codigo: codigoDaCaixa() });
  let q = await ver(p);
  const antiga = q.revisao;
  for (const etapa of ['contratada', 'em_execucao', 'concluida']) {
    q = (await api('POST', `propostas/${p.id}/avancar`, { revisao: q.revisao })).corpo;
    assert.deepEqual([q.status, q.editavel, q.eventos[0].tipo], [etapa, false, etapa]);
  }
  // Clique repetido com a revisão antiga não pula etapa.
  assert.equal((await api('POST', `propostas/${p.id}/avancar`, { revisao: antiga })).status, 409);
  assert.equal((await api('POST', `propostas/${p.id}/avancar`, { revisao: q.revisao })).status, 409);
});

test('linhas com "- " viram lista e o resto continua parágrafo, tudo escapado', () => {
  assert.equal(paragrafos('Um\n\nEnvie:\n- a <b>\n- c\nFim-de - linha').join(''), '<p>Um</p><p>Envie:</p><ul class="topicos"><li>a &#60;b&#62;</li><li>c</li></ul><p>Fim-de - linha</p>');
  assert.equal(paragrafos('').length, 0);
});

test('fechamento pelo WhatsApp: sem formulário nem e-mail, e o painel registra', async () => {
  process.env.ACEITE_ONLINE = '';
  try {
    let p = await enviada({ cliente: { nome: 'Ana' }, opcoes: [{ nome: 'Prime', valor: 304000, valorAvista: 290000, parcelas: 4 }] });
    assert.equal(p.status, 'enviada');
    const pg = (await cliente(p.slug)).texto;
    assert.doesNotMatch(pg, /<form/);
    assert.match(pg, />Em até 4x de R\$\u00a0760 sem juros no cartão, ou R\$\u00a02.900 à vista no Pix\.</);
    assert.match(decodeURIComponent(pg.match(/href="([^"]*quero[^"]*)"/)[1]), new RegExp(`wa.me/5537998287505.*${p.numero}, versão 1.*Prime`));
    assert.equal((await cliente(p.slug, dadosAceite)).status, 409);
    p = (await api('POST', `propostas/${p.id}/avancar`, { revisao: p.revisao })).corpo;
    assert.deepEqual([p.status, p.eventos[0].tipo], ['aguardando_pagamento', 'fechada']);
    assert.match((await cliente(p.slug)).texto, /Recebemos a sua confirmação/);
  } finally { process.env.ACEITE_ONLINE = '1'; }
});

test('texto do pagamento', () => {
  const t = (o) => pagamento({ entrada: 100, parcelas: 1, ...o }).replace(/\u00a0/g, ' ');
  assert.equal(t({ valor: 304000, valorAvista: 290000, parcelas: 4 }), 'R$ 3.040 em até 4x de R$ 760 sem juros no cartão, ou R$ 2.900 à vista no Pix.');
  assert.equal(t({ valor: 75000, parcelas: 3 }), 'No Pix ou em até 3x de R$ 250 sem juros no cartão.');
  assert.equal(t({ valor: 75000 }), 'No Pix ou no cartão.');
  assert.equal(t({ valor: 346000, entrada: 30 }), 'R$ 3.460 com entrada de 30% (R$ 1.038) e 2 parcelas de R$ 1.211, no Pix.');
  assert.equal(t({ valor: 100001, entrada: 30 }), 'R$ 1.000,01 com entrada de 30% (R$ 300,01) e 2 parcelas de R$ 350, no Pix.');
  assert.match(t({ valor: 100001, entrada: 50, segundaParcela: 'antes da revisão', parcelas: 3 }), /^Metade na contratação \(R\$ 500,01\) e metade antes da revisão \(R\$ 500\)\. Cada parte no Pix ou em até 3x sem juros no cartão\.$/);
});
