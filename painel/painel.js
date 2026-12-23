import { acceptInvite, getUser, handleAuthCallback, login, logout, requestPasswordRecovery, updateUser } from './identity.js';
import { lerValor, mostrarValor } from './util.js';

const $ = (id) => document.getElementById(id);
const SITUACOES = { rascunho: 'Rascunho', enviada: 'Enviada', visualizada: 'Visualizada', aguardando_aceite: 'Aguardando aceite', aguardando_pagamento: 'Aguardando pagamento', pagamento_pendente: 'Pagamento pendente', contratada: 'Contratada', em_execucao: 'Em execução', concluida: 'Concluída', expirada: 'Expirada', cancelada: 'Cancelada' };
const EVENTOS = { criada: 'Criada', duplicada: 'Criada por duplicação', enviada: 'Link liberado', email: 'E-mail enviado ao cliente', visualizada: 'Aberta pelo cliente', codigo: 'Código de aceite enviado ao cliente', aceita: 'Aceita pelo cliente', fechada: 'Cliente fechou', contratada: 'Pagamento confirmado', em_execucao: 'Execução iniciada', concluida: 'Concluída', email_falhou: 'Um e-mail do aceite não saiu', nova_versao: 'Nova versão aberta', cancelada: 'Cancelada', arquivada: 'Arquivada', desarquivada: 'Desarquivada' };

// Tudo que vem do banco entra por textContent, nunca por innerHTML.
function el(tag, props = {}, ...filhos) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...filhos);
  return e;
}
function avisar(texto, erro = false) {
  $('aviso').textContent = texto;
  $('aviso').classList.toggle('erro', erro);
  if (texto) $('aviso').scrollIntoView({ block: 'center' });
}
function mostrar(modelo) {
  $('tela').replaceChildren($(modelo).content.cloneNode(true));
}
async function api(metodo, caminho, corpo) {
  let r;
  try {
    r = await fetch(`/api/painel/${caminho}`, { method: metodo, headers: corpo ? { 'Content-Type': 'application/json' } : {}, body: corpo && JSON.stringify(corpo) });
  } catch {
    throw new Error('Sem conexão. Nada foi perdido: tente de novo.');
  }
  const dados = await r.json().catch(() => ({}));
  if (r.ok) return dados;
  if (r.status === 401) throw new Error('Sua sessão expirou. Entre de novo em outra aba e depois repita a ação aqui, para não perder o que digitou.');
  throw new Error(dados.erro ?? 'Algo deu errado. Tente de novo em instantes.');
}
// Trava o botão enquanto grava e mostra o erro, se houver.
async function executar(botao, fn) {
  if (botao) botao.disabled = true;
  avisar('');
  try { return await fn(); } catch (e) { avisar(e.message, true); } finally { if (botao) botao.disabled = false; }
}
const dataBR = (iso) => iso.split('-').reverse().join('/');
const FECHOU = ['Cliente fechou', 'O cliente confirmou que quer contratar? A proposta passa para Aguardando pagamento.'];
const AVANCAR = {
  enviada: FECHOU, visualizada: FECHOU, aguardando_aceite: FECHOU,
  aguardando_pagamento: ['Confirmar pagamento', 'Confirme só depois de ver o valor na sua conta. A proposta vira Contratada e não pode mais ser alterada nem cancelada. Continuar?'],
  contratada: ['Iniciar execução', 'Marcar o serviço como em execução?'],
  em_execucao: ['Concluir', 'Marcar o serviço como concluído?'],
};
const seloSituacao = (s) => el('span', { className: `situacao s-${s}`, textContent: SITUACOES[s] });

// ---- Alterações não salvas
let sujo = false;
let telaAtual = location.hash;
addEventListener('beforeunload', (e) => { if (sujo) e.preventDefault(); });

// ---- Entrada
function telaEntrar() {
  $('menu').hidden = true;
  mostrar('t-entrar');
  $('f-entrar').addEventListener('submit', (e) => {
    e.preventDefault();
    const { email, senha } = e.target.elements;
    executar(e.submitter, async () => {
      try { await login(email.value.trim(), senha.value); } catch (erro) {
        console.error(erro);
        throw new Error(erro.status >= 400 && erro.status < 500 && erro.status !== 429 ? 'E-mail ou senha não conferem.' : 'Não foi possível entrar agora. Aguarde um pouco e tente de novo.');
      }
      await abrir();
    });
  });
  $('esqueci').addEventListener('click', (e) => executar(e.target, async () => {
    const campo = $('e-email');
    if (!campo.reportValidity()) return;
    // A mesma resposta exista ou não a conta, para não revelar quem tem acesso.
    await requestPasswordRecovery(campo.value.trim()).catch(console.error);
    avisar('Se este e-mail tem acesso, o link para criar outra senha chega em instantes. Se não chegar, espere 15 minutos antes de pedir de novo.');
  }));
}
function telaSenha(gravarSenha) {
  mostrar('t-senha');
  $('f-senha').addEventListener('submit', (e) => {
    e.preventDefault();
    const senha = e.target.elements.senha.value;
    executar(e.submitter, async () => {
      try { await gravarSenha(senha); } catch (erro) { console.error(erro); throw new Error('O link expirou ou já foi usado. Peça um novo e tente outra vez.'); }
      history.replaceState(null, '', '/painel/#/');
      await abrir();
    });
  });
}

// ---- Listas
async function telaPropostas() {
  const propostas = await api('GET', 'propostas');
  mostrar('t-lista');
  for (const [valor, nome] of Object.entries(SITUACOES)) $('filtro').append(new Option(nome, valor));
  $('filtro').append(new Option('Arquivadas', 'arquivadas'));
  const semAcento = (t) => t.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
  const desenhar = () => {
    const busca = semAcento($('busca').value.trim()), filtro = $('filtro').value;
    const visiveis = propostas.filter((p) => (filtro === 'arquivadas' ? p.arquivada : !p.arquivada && (!filtro || p.situacao === filtro))
      && semAcento([p.numero, p.titulo, p.cliente, p.estabelecimento].join(' ')).includes(busca));
    $('linhas').replaceChildren(...visiveis.map((p) => el('li', {}, el('a', { className: 'linha', href: `#/proposta/${p.id}` },
      el('span', { className: 'num', textContent: p.numero }),
      el('span', { className: 'quem' }, el('b', { textContent: p.cliente || p.estabelecimento || 'Cliente a preencher' }), [p.cliente && p.estabelecimento, p.titulo].filter(Boolean).join(', ') || 'Sem título'),
      el('span', { className: 'valor', textContent: p.valores.length ? p.valores.map((v) => `R$ ${mostrarValor(v)}`).join(' ou ') : 'Sem valor' }),
      seloSituacao(p.situacao)))));
    if (!visiveis.length) $('linhas').append(el('li', { className: 'vazio', textContent: propostas.length ? 'Nenhuma proposta com esse filtro.' : 'Nenhuma proposta ainda. Toque em Nova proposta para começar por um modelo.' }));
  };
  $('busca').addEventListener('input', desenhar);
  $('filtro').addEventListener('change', desenhar);
  desenhar();
  $('d-fechar').addEventListener('click', () => $('d-nova').close());
  $('nova').addEventListener('click', (e) => executar(e.target, async () => {
    const modelos = await api('GET', 'modelos');
    $('escolhas').replaceChildren(...modelos.map((m) => el('li', {}, el('button', { type: 'button', textContent: m.nome, onclick: (ev) => executar(ev.target, async () => {
      try {
        const p = await api('POST', 'propostas', { modelo: m.id });
        location.hash = `#/proposta/${p.id}`;
      } finally { $('d-nova')?.close(); }
    }) }))));
    $('d-nova').showModal();
  }));
}
async function telaModelos() {
  const modelos = await api('GET', 'modelos');
  mostrar('t-modelos');
  $('linhas-modelos').replaceChildren(...modelos.map((m) => el('li', {}, el('a', { className: 'linha', href: `#/modelo/${m.id}` },
    el('span', { className: 'quem' }, el('b', { textContent: m.nome }), m.dados.titulo || 'Ainda sem textos')))));
  $('importar').addEventListener('change', (e) => executar(null, async () => {
    const arquivo = e.target.files[0];
    if (!arquivo) return;
    let novos;
    try { novos = JSON.parse(await arquivo.text()); } catch { novos = null; }
    e.target.value = '';
    if (!Array.isArray(novos) || novos.some((n) => !modelos.some((m) => m.id === n?.id))) throw new Error('Este arquivo não é de modelos do painel.');
    if (!confirm(`Substituir os textos de ${novos.length} modelos pelos do arquivo?`)) return;
    for (const n of novos) await api('PUT', `modelos/${n.id}`, { nome: n.nome, dados: n.dados });
    await telaModelos();
    avisar('Textos importados.');
  }));
}

// ---- Formulário, comum a proposta e modelo
const pegar = (o, caminho) => caminho.split('.').reduce((a, k) => a?.[k], o);
function colocar(o, caminho, valor) {
  const ks = caminho.split('.'), ultimo = ks.pop();
  ks.reduce((a, k) => (a[k] ??= {}), o)[ultimo] = valor;
}
const emLinhas = (t) => t.split('\n').map((x) => x.trim()).filter(Boolean);

function novaEtapa(e = {}) {
  const li = $('t-etapa').content.cloneNode(true).firstElementChild;
  li.querySelectorAll('[data-e]').forEach((c) => { c.value = e[c.dataset.e] ?? ''; });
  li.querySelector('[data-remover]').addEventListener('click', () => { li.remove(); sujo = true; $('mais-etapa').focus(); });
  li.querySelector('[data-mover]').addEventListener('click', (ev) => { li.previousElementSibling?.before(li); sujo = true; ev.target.focus(); });
  $('etapas').append(li);
  return li;
}
function novaOpcao(o = {}) {
  const f = $('t-opcao').content.cloneNode(true).firstElementChild;
  const c = (nome) => f.querySelector(`[data-o="${nome}"]`);
  c('nome').value = o.nome ?? '';
  c('descricao').value = o.descricao ?? '';
  c('segundaParcela').value = o.segundaParcela ?? '';
  c('itens').value = (o.itens ?? []).join('\n');
  c('valor').value = mostrarValor(o.valor);
  c('valorAvista').value = mostrarValor(o.valorAvista);
  c('parcelas').value = o.parcelas ?? 1;
  c('entrada').value = o.entrada ?? 100;
  const segunda = () => {
    f.querySelector('[data-segunda]').hidden = c('entrada').value !== '50';
    f.querySelectorAll('[data-cartao]').forEach((e) => { e.hidden = c('entrada').value === '30'; });
  };
  c('entrada').addEventListener('change', segunda);
  segunda();
  const limite = () => { $('mais-opcao').hidden = $('opcoes').children.length >= 3; };
  f.querySelector('[data-remover]').addEventListener('click', () => { f.remove(); sujo = true; limite(); $('mais-opcao').focus(); });
  $('opcoes').append(f);
  limite();
  return f;
}
function preencher(dados) {
  document.querySelectorAll('[data-campo]').forEach((c) => { c.value = pegar(dados, c.dataset.campo) ?? ''; });
  document.querySelectorAll('[data-linhas]').forEach((c) => { c.value = (dados[c.dataset.linhas] ?? []).join('\n'); });
  $('etapas').replaceChildren();
  $('opcoes').replaceChildren();
  (dados.escopo ?? []).forEach(novaEtapa);
  (dados.opcoes?.length ? dados.opcoes : [{}]).forEach(novaOpcao);
}
function coletar() {
  const d = {};
  document.querySelectorAll('[data-campo]').forEach((c) => colocar(d, c.dataset.campo, c.value));
  document.querySelectorAll('[data-linhas]').forEach((c) => { d[c.dataset.linhas] = emLinhas(c.value); });
  d.escopo = [...$('etapas').children].map((li) => Object.fromEntries([...li.querySelectorAll('[data-e]')].map((c) => [c.dataset.e, c.value])));
  d.opcoes = [...$('opcoes').children].map((f) => {
    const c = (nome) => f.querySelector(`[data-o="${nome}"]`);
    const valor = (nome) => {
      const v = lerValor(c(nome).value);
      if (Number.isNaN(v)) { c(nome).focus(); throw new Error(`"${c(nome).value}" não é um valor válido. Escreva como 2.900 ou 2.900,50.`); }
      return v;
    };
    const entrada = Number(c('entrada').value);
    return { nome: c('nome').value, descricao: c('descricao').value, itens: emLinhas(c('itens').value), valor: valor('valor'), valorAvista: entrada === 30 ? null : valor('valorAvista'), parcelas: entrada === 30 ? 1 : Number(c('parcelas').value || 1), entrada, segundaParcela: entrada === 50 ? c('segundaParcela').value : '' };
  }).filter((o) => o.nome.trim() || o.descricao.trim() || o.itens.length || o.valor);
  return d;
}
function prepararForm(aoSalvar) {
  mostrar('t-form');
  $('mais-etapa').addEventListener('click', () => { sujo = true; novaEtapa().querySelector('input').focus(); });
  $('mais-opcao').addEventListener('click', () => { sujo = true; novaOpcao().querySelector('input').focus(); });
  $('f-proposta').addEventListener('input', () => { sujo = true; });
  $('f-proposta').addEventListener('submit', (e) => { e.preventDefault(); executar($('salvar'), aoSalvar); });
}

async function telaModelo(id) {
  let m = (await api('GET', 'modelos')).find((x) => x.id === id);
  if (!m) throw new Error('Modelo não encontrado.');
  prepararForm(async () => {
    m = await api('PUT', `modelos/${id}`, { nome: $('nomeModelo').value, dados: coletar() });
    desenhar();
    avisar('Modelo salvo.');
  });
  $('f-proposta').classList.add('modelo');
  const desenhar = () => { $('nome-tela').textContent = m.nome; $('nomeModelo').value = m.nome; preencher(m.dados); sujo = false; };
  desenhar();
}

async function telaProposta(id) {
  let p = await api('GET', `propostas/${id}`);
  const salvar = async () => { p = await api('PUT', `propostas/${id}`, { revisao: p.revisao, dados: coletar() }); desenhar(); };
  const exigirSalvo = () => { if (sujo) throw new Error('Há alterações não salvas. Salve ou recarregue a página antes de continuar.'); };
  const agir = (verbo) => async () => {
    // Enviar grava antes, para guardar o que está na tela. As outras ações não gravam nada por conta própria.
    if (sujo && verbo === 'enviar') await salvar();
    exigirSalvo();
    p = await api('POST', `propostas/${id}/${verbo}`, { revisao: p.revisao });
    desenhar();
  };
  prepararForm(async () => {
    const eraEnviada = p.status !== 'rascunho';
    const aceita = p.status === 'aguardando_pagamento';
    if (eraEnviada && !confirm(`Esta proposta já foi ${aceita ? 'aceita' : 'enviada'}. Salvar abre uma nova versão em rascunho: o link do cliente fica em espera até você liberar de novo${aceita ? ', e ele precisa aceitar outra vez' : ''}. Continuar?`)) return;
    await salvar();
    avisar(eraEnviada ? `Versão ${p.versao} aberta em rascunho.` : 'Proposta salva.');
  });
  function desenhar() {
    $('nome-tela').textContent = `Proposta ${p.numero}`;
    preencher(p.dados);
    document.querySelectorAll('.campos input,.campos textarea,.campos select,.campos button').forEach((c) => { c.disabled = !p.editavel; });
    $('salvar').hidden = !p.editavel;
    $('resumo').replaceChildren(
      el('dl', {}, el('div', {}, el('dt', { textContent: 'Situação' }), el('dd', {}, seloSituacao(p.situacao))),
        el('div', {}, el('dt', { textContent: 'Versão' }), el('dd', { textContent: p.versao })),
        el('div', {}, el('dt', { textContent: 'Válida até' }), el('dd', { textContent: dataBR(p.dados.validade) }))));
    if (p.status === 'rascunho' && p.pendencias.length) $('resumo').append(el('h2', { textContent: 'Falta para enviar' }), el('ul', {}, ...p.pendencias.map((t) => el('li', { textContent: t }))));
    const [aceite] = p.aceites;
    if (aceite) {
      // A opção é a da versão aceita; se o texto mudou depois, só o número da versão identifica.
      const opcao = aceite.versao === p.versao ? [['Opção', p.dados.opcoes[aceite.opcao].nome]] : [];
      $('resumo').append(el('h2', { textContent: `Aceite da versão ${aceite.versao}` }), el('dl', {}, ...[
        ['Quem contrata', aceite.contratante], ['CPF ou CNPJ', aceite.documento], ...opcao, ['E-mail confirmado', aceite.email],
        ['Data', new Date(aceite.aceito_em).toLocaleString('pt-BR')], ['IP', aceite.ip], ['Código de verificação', aceite.conteudo_hash],
      ].map(([nome, valor]) => el('div', {}, el('dt', { textContent: nome }), el('dd', { textContent: valor })))));
    }
    const link = `${location.origin}/propostas/${p.slug}`;
    const naRua = ['enviada', 'visualizada', 'aguardando_aceite'].includes(p.situacao);
    const botao = (texto, fn, classe = 'btn btn-outline') => el('button', { type: 'button', className: classe, textContent: texto, onclick: (e) => executar(e.target, fn) });
    $('acoes').replaceChildren(
      ...(p.status === 'rascunho' ? [botao('Liberar link', async () => { await agir('enviar')(); avisar('Link liberado. Copie e envie ao cliente.'); }, 'btn btn-primary')] : []),
      ...(!['rascunho', 'cancelada', 'expirada'].includes(p.situacao) ? [
        el('div', { className: 'field' }, el('label', { htmlFor: 'link', textContent: 'Link do cliente' }), el('input', { id: 'link', readOnly: true, value: link })),
        botao('Copiar link', async () => {
          try { await navigator.clipboard.writeText(link); avisar('Link copiado.'); } catch { $('link').select(); throw new Error('O navegador não deixou copiar. O link está selecionado: copie por ele.'); }
        }, 'btn btn-primary')] : []),
      ...(naRua && p.aceiteOnline ? [botao('Enviar por e-mail', async () => {
        if (!confirm(`Enviar o link para ${p.dados.cliente.email}?`)) return;
        await agir('email')();
        avisar(`E-mail enviado para ${p.dados.cliente.email}.`);
      })] : []),
      ...(AVANCAR[p.status] ? [botao(AVANCAR[p.status][0], async () => { if (confirm(AVANCAR[p.status][1])) await agir('avancar')(); }, 'btn btn-accent')] : []),
      el('a', { className: 'btn btn-outline', href: `/api/painel/propostas/${id}/ver`, target: '_blank', textContent: 'Ver como cliente' }),
      botao('Duplicar', async () => {
        exigirSalvo();
        const nova = await api('POST', 'propostas', { copiarDe: id });
        location.hash = `#/proposta/${nova.id}`;
      }),
      botao(p.arquivada ? 'Desarquivar' : 'Arquivar', agir(p.arquivada ? 'desarquivar' : 'arquivar')),
      ...(p.editavel ? [botao('Cancelar proposta', async () => { if (confirm(`Cancelar a proposta ${p.numero}? Não dá para desfazer, mas você pode duplicá-la.`)) await agir('cancelar')(); }, 'link')] : []));
    $('historico').replaceChildren(el('h2', { textContent: 'Histórico' }), el('ul', {}, ...p.eventos.map((e) => el('li', {}, `${EVENTOS[e.tipo] ?? e.tipo}, versão ${e.versao}`,
      el('small', { textContent: new Date(e.criado_em).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' }) })))));
    sujo = false;
  }
  desenhar();
}

// ---- Navegação
async function rota() {
  const [, tela = '', id] = location.hash.split('/');
  document.querySelectorAll('.menu a').forEach((a) => {
    if (a.hash === (tela.startsWith('modelo') ? '#/modelos' : '#/')) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  });
  await executar(null, async () => {
    if (tela === 'proposta') await telaProposta(id);
    else if (tela === 'modelo') await telaModelo(id);
    else if (tela === 'modelos') await telaModelos();
    else await telaPropostas();
  });
  scrollTo(0, 0);
}
addEventListener('hashchange', () => {
  if (location.hash === telaAtual) return;
  if (sujo && !confirm('Há alterações que não foram salvas. Sair mesmo assim?')) { history.replaceState(null, '', telaAtual || '#/'); return; }
  sujo = false;
  telaAtual = location.hash;
  if (!$('menu').hidden) rota();
});

async function abrir() {
  const usuario = await getUser();
  if (!usuario) return telaEntrar();
  $('menu').hidden = false;
  telaAtual = location.hash;
  await rota();
}
$('sair').addEventListener('click', (e) => {
  if (sujo && !confirm('Há alterações que não foram salvas. Sair mesmo assim?')) return;
  executar(e.target, async () => { sujo = false; await logout(); location.replace('/painel/'); });
});

let retorno = null;
try { retorno = await handleAuthCallback(); } catch (e) { console.error(e); avisar('Este link expirou ou já foi usado. Peça um novo.', true); }
if (retorno?.type === 'invite') telaSenha((senha) => acceptInvite(retorno.token, senha));
else if (retorno?.type === 'recovery') telaSenha((senha) => updateUser({ password: senha }));
else await abrir();
