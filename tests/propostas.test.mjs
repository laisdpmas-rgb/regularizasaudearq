import test, { after, before } from 'node:test';
import assert from 'node:assert/strict';
import { NetlifyDB } from '@netlify/database-dev';
import { getDatabase } from '@netlify/database';
import { verifyRequestOrigin } from '@netlify/identity';
import { atender, hoje, pendencias } from '../netlify/lib/propostas.mjs';
import { documentoValido } from '../netlify/lib/documento.mjs';
import { lerValor, mostrarValor } from '../painel/util.js';

const servidor = new NetlifyDB({ logger: () => {} });
let pool;
before(async () => {
  const connectionString = await servidor.start();
  await servidor.applyMigrations('./netlify/database/migrations');
  pool = getDatabase({ connectionString }).pool;
});
after(async () => { await pool.end(); await servidor.stop(); });

const site = 'https://exemplo.test';
const admin = { id: '1', email: 'admin@exemplo.test', roles: ['admin'] };
async function api(metodo, caminho, corpo, { usuario = admin, origem = site } = {}) {
  const r = await atender(new Request(`${site}/api/painel/${caminho}`, { method: metodo, headers: origem ? { origin: origem } : {}, body: metodo === 'GET' ? undefined : JSON.stringify(corpo ?? {}) }),
    { getUser: async () => usuario, verificarOrigem: verifyRequestOrigin, getPool: () => pool });
  return { status: r.status, cabecalhos: r.headers, corpo: await r.json() };
}
const completo = (d) => ({ ...d, titulo: 'T', objeto: 'O', prazo: '8 dias úteis', escopo: [{ titulo: 'Etapa 1', texto: '' }], entregaveis: ['Relatório'], exclusoes: ['Obra'],
  cliente: { nome: 'Cliente Teste', email: 'c@exemplo.test' }, opcoes: [{ nome: 'A', valor: 100000, entrada: 50, segundaParcela: 'antes da revisão' }] });
const nova = async () => (await api('POST', 'propostas', { modelo: 'pba' })).corpo;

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
    { opcoes: [{ nome: 'A', valor: 100, valorAvista: 200 }] }, { cliente: { documento: '111.111.111-11' } }, { cliente: { email: 'sem-arroba' } }]) {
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
