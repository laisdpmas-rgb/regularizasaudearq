import { createHash, randomInt, timingSafeEqual } from 'node:crypto';
import { documentoValido } from './documento.mjs';
import { CABECALHOS_PAGINA, aceiteOnline, declaracao, momentoBR, paginaAviso, paginaProposta, pagamento, reais } from './pagina.mjs';
import { COM_VALIDADE, Erro, UUID, evento, situacao, transacao } from './propostas.mjs';

const SLUG = /^[0-9a-f]{32}$/;
const resumo = (pedido, codigo) => createHash('sha256').update(`${pedido}:${codigo}`).digest();
const mascarar = (email) => email.replace(/^(.)[^@]*/, '$1•••');
const aberta = (p) => COM_VALIDADE.includes(situacao(p));

async function porSlug(c, slug, travar = false) {
  const { rows: [p] } = await c.query(`SELECT * FROM propostas WHERE slug = $1${travar ? ' FOR UPDATE' : ''}`, [slug]);
  // Rascunho que nunca saiu não existe para quem tem o link.
  if (!p || (p.status === 'rascunho' && p.versao === 1)) throw new Erro(404, 'Proposta não encontrada.');
  return p;
}
function exigirAberta(p, versao) {
  if (!aberta(p)) throw new Erro(409, 'Esta proposta não está mais aberta para aceite.');
  if (versao !== p.versao) throw new Erro(409, 'Esta proposta mudou depois que você abriu a página. Leia a versão atual, que já está acima, antes de aceitar.');
}

async function pedirCodigo(pool, slug, f, enviarEmail) {
  const contratante = (f.get('contratante') ?? '').trim(), documento = (f.get('documento') ?? '').trim();
  const { p, pedido, codigo, opcao } = await transacao(pool, async (c) => {
    const p = await porSlug(c, slug, true);
    exigirAberta(p, Number(f.get('versao')));
    const opcao = p.dados.opcoes[/^\d$/.test(f.get('opcao') ?? '') ? f.get('opcao') : -1];
    if (!opcao) throw new Erro(422, 'Escolha uma opção.');
    if (contratante.length < 3 || contratante.length > 200) throw new Erro(422, 'Preencha o nome completo ou a razão social.');
    if (!documentoValido(documento)) throw new Erro(422, 'CPF ou CNPJ inválido. Confira os números.');
    if (f.get('aceito') !== 'sim') throw new Erro(422, 'Marque a caixa para confirmar que leu e aceita a proposta.');
    const { rows: [n] } = await c.query(`SELECT count(*)::int AS hora, coalesce(bool_or(criado_em > now() - interval '1 minute'), false) AS agora
      FROM codigos WHERE proposta_id = $1 AND criado_em > now() - interval '1 hour'`, [p.id]);
    if (n.agora) throw new Erro(429, 'Acabamos de enviar um código. Confira seu e-mail ou espere um minuto para pedir outro.');
    if (n.hora >= 5) throw new Erro(429, 'Muitos códigos pedidos em pouco tempo. Espere uma hora ou fale no WhatsApp.');
    const pedido = crypto.randomUUID(), codigo = String(randomInt(1e6)).padStart(6, '0');
    await c.query('INSERT INTO codigos (id, proposta_id, versao, opcao, contratante, documento, codigo_hash) VALUES ($1, $2, $3, $4, $5, $6, $7)',
      [pedido, p.id, p.versao, Number(f.get('opcao')), contratante, documento, resumo(pedido, codigo).toString('hex')]);
    return { p, pedido, codigo, opcao };
  });
  try {
    await enviarEmail({
      para: p.dados.cliente.email,
      assunto: `${codigo} é o código para aceitar a proposta ${p.numero}`,
      paragrafos: [`Código: ${codigo}`, `Digite na página da proposta para aceitar a opção ${opcao.nome}, ${reais(opcao.valor)}, em nome de ${contratante}. O código vale por 15 minutos.`, 'Se não foi você quem pediu, não repasse o código a ninguém e ignore esta mensagem. Sem ele, nada é contratado.'],
    });
  } catch (e) {
    console.error('codigo', p.numero, e);
    await pool.query('DELETE FROM codigos WHERE id = $1', [pedido]);
    throw new Erro(503, 'Não conseguimos enviar o código agora. Tente de novo em instantes ou fale no WhatsApp.');
  }
  await pool.query(`UPDATE propostas SET status = 'aguardando_aceite', atualizada_em = now() WHERE id = $1 AND versao = $2 AND status IN ('enviada', 'visualizada')`, [p.id, p.versao]);
  await evento(pool, p, 'codigo', 'cliente');
  return pedido;
}

async function aceitar(pool, slug, f, { enviarEmail, ip, navegador, origem }) {
  const r = await transacao(pool, async (c) => {
    const p = await porSlug(c, slug, true);
    const id = f.get('pedido') ?? '';
    const { rows: [k] } = UUID.test(id) ? await c.query(`SELECT *, criado_em < now() - interval '15 minutes' AS vencido FROM codigos WHERE id = $1 AND proposta_id = $2`, [id, p.id]) : { rows: [] };
    // Clique repetido depois do aceite: mostra o comprovante, sem erro.
    const { rowCount: jaAceita } = await c.query('SELECT 1 FROM aceites WHERE proposta_id = $1 AND versao = $2', [p.id, p.versao]);
    if (jaAceita) return {};
    if (!k) throw new Erro(422, 'Peça um novo código para continuar.');
    exigirAberta(p, k.versao);
    if (k.vencido || k.tentativas >= 5) throw new Erro(422, 'Este código não vale mais. Peça outro.');
    const codigo = (f.get('codigo') ?? '').replace(/\s/g, '');
    if (!timingSafeEqual(resumo(id, codigo), Buffer.from(k.codigo_hash, 'hex'))) {
      // Retorna em vez de lançar: a tentativa precisa ficar gravada.
      await c.query('UPDATE codigos SET tentativas = tentativas + 1 WHERE id = $1', [id]);
      return { erro: 'Código incorreto. Confira os 6 números do e-mail.' };
    }
    const { rows: [a] } = await c.query(`INSERT INTO aceites (proposta_id, versao, opcao, contratante, documento, email, declaracao, conteudo_hash, ip, navegador)
      SELECT proposta_id, versao, $3, $4, $5, $6, $7, encode(sha256(convert_to(dados::text, 'UTF8')), 'hex'), $8, $9 FROM versoes WHERE proposta_id = $1 AND versao = $2 RETURNING *`,
      [p.id, p.versao, k.opcao, k.contratante, k.documento, p.dados.cliente.email, declaracao(p), ip, navegador]);
    await c.query(`UPDATE propostas SET status = 'aguardando_pagamento', revisao = revisao + 1, atualizada_em = now() WHERE id = $1`, [p.id]);
    await evento(c, p, 'aceita', 'cliente');
    const { rows: [envio] } = await c.query(`SELECT autor FROM eventos WHERE proposta_id = $1 AND tipo = 'enviada' ORDER BY id DESC LIMIT 1`, [p.id]);
    return { p, a, dona: envio?.autor.includes('@') ? envio.autor : null };
  });
  if (r.erro) throw new Erro(422, r.erro);
  if (!r.a) return;

  // O aceite já está gravado: falha de e-mail só vira registro no histórico.
  const { p, a, dona } = r, o = p.dados.opcoes[a.opcao], url = `${origem}/propostas/${slug}`;
  const linhas = [`Opção: ${o.nome}, ${reais(o.valor)}. ${pagamento(o)}`, `Quem contrata: ${a.contratante}.`, `Aceite em ${momentoBR(a.aceito_em)}, horário de Brasília. Versão ${a.versao}. Código de verificação do texto aceito: ${a.conteudo_hash}`];
  const envios = await Promise.allSettled([
    enviarEmail({ para: a.email, responder: dona, assunto: `Proposta ${p.numero} aceita`, paragrafos: [`Recebemos o aceite da proposta ${p.numero}, ${p.dados.titulo}.`, ...linhas, 'O próximo passo é o pagamento. Você vai receber os dados pelo WhatsApp.'], botao: { texto: 'Ver a proposta', url } }),
    ...(dona ? [enviarEmail({ para: dona, assunto: `Aceite recebido: proposta ${p.numero}`, paragrafos: [`${p.dados.cliente.nome} aceitou a proposta ${p.numero}, ${p.dados.titulo}.`, ...linhas, 'Falta enviar os dados para o pagamento pelo WhatsApp. Quando o valor cair, confirme no painel.'], botao: { texto: 'Abrir no painel', url: `${origem}/painel/#/proposta/${p.id}` } })] : []),
  ]);
  for (const e of envios) {
    if (e.status === 'rejected') { console.error('aceite', p.numero, e.reason); await evento(pool, p, 'email_falhou', 'sistema').catch(console.error); }
  }
}

async function montar(pool, slug, { pedido: id = '', erro, valores } = {}) {
  const p = await porSlug(pool, slug);
  const s = situacao(p);
  if (s === 'rascunho') return paginaAviso('Esta proposta está sendo atualizada', 'A nova versão vai aparecer neste mesmo endereço assim que ficar pronta.', p.numero);
  if (s === 'expirada') return paginaAviso('Esta proposta venceu', 'Se você ainda quiser contratar, peça uma versão atualizada.', p.numero);
  if (s === 'cancelada') return paginaAviso('Esta proposta foi cancelada', 'Em caso de dúvida, fale com a gente.', p.numero);
  const { rows: [aceite] } = await pool.query('SELECT * FROM aceites WHERE proposta_id = $1 AND versao = $2', [p.id, p.versao]);
  let pedido;
  if (!aceite && UUID.test(id)) {
    ({ rows: [pedido] } = await pool.query(`SELECT id, opcao, contratante FROM codigos WHERE id = $1 AND proposta_id = $2 AND versao = $3 AND tentativas < 5 AND criado_em > now() - interval '15 minutes'`, [id, p.id, p.versao]));
    if (pedido) pedido.email = mascarar(p.dados.cliente.email);
  }
  return paginaProposta(p, { aceite, pedido, erro, valores, aberta: aberta(p) });
}

// Dependências vêm de fora para o teste rodar sem a Netlify e sem enviar e-mail.
export async function atenderProposta(req, { getPool, getUser, verificarOrigem, enviarEmail, ip }) {
  const url = new URL(req.url), slug = url.pathname.split('/')[2] ?? '';
  const pagina = (corpo, status = 200) => new Response(corpo, { status, headers: CABECALHOS_PAGINA });
  const ir = (destino) => new Response(null, { status: 303, headers: { ...CABECALHOS_PAGINA, Location: `/propostas/${slug}${destino}` } });
  let f;
  try {
    if (!SLUG.test(slug)) throw new Erro(404, 'Proposta não encontrada.');
    const pool = getPool();
    if (req.method !== 'POST') return pagina(await montar(pool, slug, { pedido: url.searchParams.get('pedido') ?? '' }));
    verificarOrigem(req);
    // URLSearchParams em vez de formData(): só texto, nunca arquivo.
    f = new URLSearchParams(await req.text());
    if (f.get('acao') === 'vista') {
      const usuario = await getUser().catch(() => null);
      if (!usuario?.roles?.includes('admin')) await transacao(pool, async (c) => {
        const p = await porSlug(c, slug, true);
        if (p.status !== 'enviada' || !aberta(p)) return;
        await c.query(`UPDATE propostas SET status = 'visualizada' WHERE id = $1`, [p.id]);
        await evento(c, p, 'visualizada', 'cliente');
      });
      return new Response(null, { status: 204, headers: CABECALHOS_PAGINA });
    }
    if (!aceiteOnline()) throw new Erro(409, 'Para contratar, fale pelo WhatsApp.');
    if (f.get('acao') === 'codigo') return ir(`?pedido=${await pedirCodigo(pool, slug, f, enviarEmail)}#aceite`);
    if (f.get('acao') === 'aceitar') {
      await aceitar(pool, slug, f, { enviarEmail, ip, navegador: (req.headers.get('user-agent') ?? '').slice(0, 300), origem: url.origin });
      return ir('#aceite');
    }
    throw new Erro(400, 'Pedido inválido.');
  } catch (e) {
    if (e.status === 404) return pagina(paginaAviso('Proposta não encontrada', 'Confira se o endereço está completo, como você recebeu.'), 404);
    if (e instanceof Erro && f) {
      return pagina(await montar(getPool(), slug, { erro: e.message, pedido: f.get('pedido') ?? '', valores: Object.fromEntries(f) }), e.status);
    }
    if (e.status >= 400 && e.status < 500) return pagina(paginaAviso('Não deu para continuar', 'Abra de novo o endereço que você recebeu e repita.'), e.status);
    console.error('proposta', req.method, e);
    return pagina(paginaAviso('Algo deu errado do nosso lado', 'Tente de novo em instantes.'), 500);
  }
}
