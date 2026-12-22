#!/usr/bin/env python3
"""Gera uma página de proposta comercial por arquivo em tools/propostas/*.json.

Uso (na raiz do repositório):  python3 tools/gerar-propostas.py
O nome do arquivo vira o endereço: tools/propostas/ABC.json -> /proposta/ABC/
Nos textos, {{cidade}}, {{uf}}, {{estabelecimento}}, {{servico}} e {{contratante}} vêm do bloco "projeto".
A Netlify roda este script a cada publicação. Passo a passo em tools/propostas/LEIA.md.
"""
import json, re
from html import escape as e
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
WA = re.search(r"whatsappNumber:\s*'(\d+)'", (ROOT / 'assets/js/config.js').read_text(encoding='utf-8')).group(1)


def carregar(f):
    bruto = f.read_text(encoding='utf-8')
    for k, v in json.loads(bruto)['projeto'].items():
        bruto = bruto.replace('{{%s}}' % k, json.dumps(str(v), ensure_ascii=False)[1:-1])
    d = json.loads(bruto)
    n = len(d['investimento']['modalidades'])
    for l in d['investimento']['linhas']:
        assert len(l) == n + 1, f'{f.name}: a linha "{l[0]}" precisa de {n} valores, um por modalidade'
    sobra = set(re.findall(r'{{\w+}}', bruto)) - {'{{modalidade}}'}
    assert not sobra, f'{f.name}: campo sem valor em "projeto": {sobra}'
    return d


def ul(itens, cls=''): return f'<ul{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>' + ''.join(f'<li>{e(i)}</li>' for i in itens) + '</ul>'
def num(n): return f'{n:,}'.replace(',', '.')


def wa(msg, texto, cls='btn btn-terra'):
    return f'<a class="{cls}" href="https://wa.me/{WA}?text={quote(msg)}" target="_blank" rel="noopener noreferrer">{e(texto)}</a>'


# ---------------------------------------------------------------- desenhos
# Planta esquemática em escala: 30 unidades = 1 m. Bloco de 15 x 13,33 m (200 m²) mais faixa de 15 x 6,67 m (100 m²).
# shortcut: o desenho é um só, de odontologia, com ampliação de metade da área; para outra tipologia ou proporção, desenhar outra planta.
def planta(completa=True):
    # porta: vão no papel, folha e arco de giro
    def porta(x, y, dx, dy, sx, sy, r=24):
        fx, fy = x + dx * r, y + dy * r
        ax, ay = x + sx * r, y + sy * r
        varre = 1 if dx * sy - dy * sx < 0 else 0
        return f'<path class="vao" d="M{x} {y}L{fx} {fy}"/><path class="fino" d="M{x} {y}L{ax} {ay}"/><path class="arco" d="M{ax} {ay}A{r} {r} 0 0 {varre} {fx} {fy}"/>'
    def cadeira(cx, cy, g=0):
        return f'<g class="fino" transform="translate({cx} {cy}) rotate({g})"><rect x="-7" y="-22" width="14" height="34" rx="6"/><path d="M-7 0H7M12 -14h9v14h-9zM21 -7h8"/></g>'
    portas = ''.join([
        porta(58, 300, 1, 0, 0, -1), porta(148, 300, 1, 0, 0, -1), porta(234, 300, 1, 0, 0, -1),
        porta(326, 300, 1, 0, 0, -1), porta(418, 300, 1, 0, 0, -1),
        porta(58, 348, 1, 0, 0, 1), porta(148, 348, 1, 0, 0, 1),
        porta(262, 348, 1, 0, 0, 1), porta(312, 348, 1, 0, 0, 1), porta(410, 348, 1, 0, 0, 1),
        porta(300, 460, 0, 1, 1, 0), porta(300, 556, 0, 1, 1, 0),
    ])
    mobiliario = ''.join(cadeira(x, y, g) for x, y, g in [(45, 248, 0), (135, 248, 0), (273, 248, 0), (45, 402, 180), (135, 402, 180)])
    fixos = ('<g class="fino"><path d="M0 214H88M92 214H178M230 214H316"/><path d="M320 212H382M386 212H448"/><rect x="340" y="203" width="18" height="7"/>'
             '<path d="M2 434H88M92 434H178"/><circle cx="330" cy="508" r="8"/><rect x="322" y="515" width="16" height="7"/><circle cx="244" cy="428" r="7"/>'
             '<rect x="14" y="470" width="20" height="96"/><rect x="70" y="492" width="44" height="26"/><path d="M190 500h70v18h-52v54h-18z"/><rect x="392" y="538" width="44" height="22"/></g>')
    rotulos = ''.join(f'<text x="{x}" y="{y}">{t}</text>' for x, y, t in [
        (45, 290, 'C1'), (135, 290, 'C2'), (273, 290, 'C3'), (351, 262, 'Limpeza'), (417, 262, 'Preparo'), (45, 368, 'C4'), (135, 368, 'C5'),
        (264, 402, 'San.'), (325, 402, 'DML'), (400, 402, 'Resíduos'), (84, 584, 'Recepção'), (351, 484, 'San. PcD'), (375, 582, 'Administração')])
    fluxos = ('<path class="fluxo paciente" pathLength="1" d="M150 592V440Q150 424 166 424H190Q204 424 204 410V332Q204 324 196 324H82M204 324V120"/>'
              '<path class="fluxo material" pathLength="1" d="M216 120V312Q216 320 224 320H338V288M364 240H398M430 288V328H224"/>')
    marcas = ''.join(f'<g class="marca"><circle cx="{x}" cy="{y}" r="13"/><text x="{x}" y="{y + 5}">{n}</text></g>' for x, y, n in [(204, 200, 1), (351, 230, 2), (280, 424, 3)])
    cotas = ('<g class="cota"><path d="M0 -26H450M0 -32V-20M450 -32V-20M-26 0V600M-32 0H-20M-32 200H-20M-32 600H-20"/>'
             '<text x="225" y="-34">15,00 m</text><text transform="translate(-34 100) rotate(-90)">6,67</text><text transform="translate(-34 400) rotate(-90)">13,33</text></g>')
    return f'''<svg class="planta" viewBox="-52 -56 514 670" aria-hidden="true" focusable="false">
<defs><pattern id="m2" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="var(--terra)" stroke-width=".7" opacity=".45"/></pattern></defs>
{cotas}
<g class="nova"><rect x="0" y="0" width="450" height="200" fill="url(#m2)"/><path class="tracejado" d="M0 200V0H450V200"/><text class="grande" x="24" y="52">+100 m²</text></g>
<g class="existente"><rect class="piso" x="0" y="200" width="450" height="400"/>
<path class="parede" pathLength="1" d="M0 200H450V600H0Z"/>
<path class="divisoria" pathLength="1" d="M0 300H180V200M90 200V300M228 200V300H450M318 200V300M384 200V300M0 348H180V448M90 348V448M228 348H450M228 348V448H450M300 348V448M350 348V448M0 448H180M300 448V600M300 524H380V448"/>
<path class="vao largo" d="M182 200H226M126 600H174M384 230V250"/>{portas}{mobiliario}{fixos}</g>
<g class="rotulos">{rotulos}</g>{fluxos}{marcas}</svg>'''


def quadras(existente, nova):
    """1 quadrado = 1 m². Área existente em verde, ampliação em terracota tracejada."""
    alt = 10
    a, b = existente / alt, nova / alt
    return (f'<svg class="quadras" viewBox="-.1 -.1 {a + b + .2} {alt + .2}" role="img" aria-label="Diagrama em escala, um quadrado por metro quadrado: {num(existente)} m² existentes e {num(nova)} m² de ampliação">'
            f'<defs><pattern id="q" width="1" height="1" patternUnits="userSpaceOnUse"><rect width=".86" height=".86" x=".07" y=".07" fill="var(--sage)"/></pattern>'
            f'<pattern id="r" width="1" height="1" patternUnits="userSpaceOnUse"><rect width=".8" height=".8" x=".1" y=".1" fill="none" stroke="var(--terra)" stroke-width=".07"/></pattern></defs>'
            f'<rect width="{a}" height="{alt}" fill="url(#q)"/><rect class="cresce" x="{a}" width="{b}" height="{alt}" fill="url(#r)"/></svg>')


ETAPA = [  # três leituras da mesma planta
    '<path class="s" d="M10 50H170V130H10zM60 50V90M110 50V90M10 90H76M94 90H170"/><path class="t" d="M10 144H170M10 139V149M170 139V149M184 50V130M179 50H189M179 130H189"/><circle class="a" cx="60" cy="90" r="6"/><circle class="a" cx="140" cy="90" r="6"/>',
    '<path class="m" d="M10 50H170V130H10zM60 50V90M110 50V90M10 90H76M94 90H170"/><path class="s" d="M35 70V22H64M85 70V34H114M140 110V12H164"/><circle class="a" cx="35" cy="70" r="4"/><circle class="a" cx="85" cy="70" r="4"/><circle class="a" cx="140" cy="110" r="4"/><text x="68" y="26">art.</text><text x="118" y="38">art.</text><text x="168" y="16">art.</text>',
    '<path class="s" d="M10 50H170V130H10zM60 50V90M110 50V90M10 90H76M94 90H170"/><path class="d" d="M10 50V10H170V50"/><path class="f" d="M85 130V104H40M85 104V28H146"/><path class="f" d="M139 22l7 6-7 6"/>',
]


# ---------------------------------------------------------------- página
def pagina(d, slug):
    p, h, c, n = d['projeto'], d['hero'], d['contexto'], d['normas']
    inv, z = d['investimento'], d['whatsapp']
    ex, amp = p['area_existente'], p['area_ampliacao']
    total = ex + amp
    titulo = f"Consultoria técnica para {p['estabelecimento']} em {p['cidade']} | Regulariza Saúde"
    menu = [('projeto', 'Projeto'), ('solucao', 'Solução'), ('escopo', 'Escopo'), ('processo', 'Processo'), ('investimento', 'Investimento')]

    desafio = ''.join(f'<li><span class="n" aria-hidden="true">{i}</span><h3>{e(t)}</h3><p>{e(x)}</p></li>' for i, (t, x) in enumerate(d['desafio']['itens'], 1))
    etapas = ''.join(f'<li><svg viewBox="0 0 200 156" aria-hidden="true">{ETAPA[i]}</svg><p class="passo">Etapa {i + 1}</p><h3>{e(t)}</h3><p>{e(x)}</p></li>' for i, (t, x) in enumerate(d['solucao']['etapas']))
    grupos = ''.join(
        f'<details class="abre"{" open" if i == 0 else ""}><summary><span class="st st{i}" aria-hidden="true"></span><h3>{e(g["status"])}</h3><span class="qt">{len(g["itens"])}</span></summary><dl class="norma">'
        + ''.join(f'<div><dt>{e(t)}</dt><dd>{e(x)}</dd><dd class="ref">{e(r)}</dd></div>' for t, x, r in g['itens']) + '</dl></details>'
        for i, g in enumerate(n['grupos']))
    fontes = ''.join(f'<li><a href="{e(u)}" target="_blank" rel="noopener noreferrer">{e(t)}</a></li>' for t, u in n['fontes'])
    a = n['alerta']

    def modulo(i, m):
        ent = ''.join(f'<section class="ent"><h4>{e(x["nome"])}</h4>' + (f'<p class="em">{e(x["em"])}</p>' if x.get('em') else '') + ul(x['itens']) + '</section>' for x in m['entregaveis'])
        nota = f'<p class="nota">{e(m["nota"])}</p>' if m.get('nota') else ''
        return (f'<details class="abre modulo"{" open" if i == 1 else ""}><summary><span class="n" aria-hidden="true">{i:02d}</span><span class="cab"><h3><span class="sr">Módulo {i}: </span>{e(m["titulo"])}</h3>'
                f'<span class="obj"><strong>Você recebe:</strong> {e(m["recebe"])}</span></span></summary><p class="alvo">{e(m["objetivo"])}</p><div class="ents">{ent}</div>{nota}</details>')
    modulos = ''.join(modulo(i, m) for i, m in enumerate(d['escopo']['modulos'], 1))

    passos = ''.join(f'<li class="{q}"><span class="n">{i}</span><span class="quem">{"Você" if q == "voce" else "Regulariza Saúde"}</span><span class="oque">{e(t)}</span></li>' for i, (q, t) in enumerate(d['processo']['passos'], 1))

    mods = inv['modalidades']
    planos = ''.join(
        f'<article class="plano{" foco" if m.get("destaque") else ""}"><h3><span>Consultoria</span> {e(m["nome"])}</h3><p class="valor"><span>R$</span> {num(m["valor"])}</p><p>{e(m["resumo"])}</p>'
        + wa(z['modalidade'].replace('{{modalidade}}', m['nome']), f'Contratar a {m["nome"]}', 'btn btn-terra' if m.get('destaque') else 'btn btn-linha') + '</article>' for m in mods)
    def cel(v):
        if v is True: return '<td><span class="sim" aria-hidden="true"></span><span class="sr">Incluído</span></td>'
        if v is False: return '<td><span class="nao" aria-hidden="true"></span><span class="sr">Não incluído</span></td>'
        return f'<td>{e(v)}</td>'
    linhas = ''.join(f'<tr><th scope="row">{e(l[0])}</th>' + ''.join(cel(v) for v in l[1:]) + '</tr>' for l in inv['linhas'])
    cond = {**({'Contratante': p['contratante']} if p['contratante'] else {}), **d['condicoes']}
    condicoes = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v) if v else "A definir na contratação"}</dd></div>' for k, v in cond.items())

    evolucao = ''.join(f'<li{" class=" + chr(34) + "aqui" + chr(34) if i == 0 else ""}><span class="quem">{e(q)}</span><h3>{e(t)}</h3><p>{e(x)}</p></li>' for i, (t, q, x) in enumerate(d['continuidade']['etapas']))
    s, im = d['sobre'], d['imagem']
    ficha = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in s['ficha'])
    contatos = ''.join(f'<li>{e(x["rotulo"])}: <a href="{e(x["url"])}">{e(x["texto"])}</a></li>' for x in d['contatos'])
    foto = (f'<figure class="foto"><img src="{im["arquivo"]}" width="{im["largura"]}" height="{im["altura"]}" alt="{e(im["alt"])}" loading="lazy" decoding="async"><figcaption>{e(im["legenda"])}</figcaption></figure>'
            if im.get('arquivo') else '')
    para = f'<p class="para">Proposta para {e(p["contratante"])}</p>' if p['contratante'] else ''

    return f'''<!doctype html>
<!-- Gerado por tools/gerar-propostas.py a partir de tools/propostas/{slug}.json: edite lá, não aqui. -->
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(h['subtitulo'])}">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#F3F0E8">
<meta property="og:locale" content="pt_BR"><meta property="og:type" content="website"><meta property="og:site_name" content="Regulariza Saúde">
<meta property="og:title" content="Proposta de consultoria técnica | Regulariza Saúde"><meta property="og:description" content="{e(h['subtitulo'])}">
<meta property="og:image" content="https://regularizasaudearq.com.br/assets/og-image.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="preload" href="/assets/fonts/poppins-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/proposta.css">
<noscript><style>.menu-toggle{{display:none!important}}.navlinks{{position:static!important;display:flex!important}}</style></noscript>
</head>
<body>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="topo"><div class="w">
<a class="marca-topo" href="#inicio" aria-label="Regulariza Saúde, início da proposta"><img src="/assets/logo/regulariza-saude-verde.svg" alt="" width="164" height="44"></a>
<nav class="navlinks" id="navlinks" aria-label="Seções da proposta">{''.join(f'<a href="#{i}">{t}</a>' for i, t in menu)}</nav>
{wa(z['geral'], 'Contratar', 'btn btn-verde')}
<button class="menu-toggle" id="menuToggle" type="button" aria-expanded="false" aria-controls="navlinks" aria-label="Abrir menu">☰ Menu</button>
</div></header>
<main id="conteudo">

<section class="hero" id="inicio"><div class="w hero-g">
<div class="hero-t"><p class="ident"><strong>Regulariza Saúde</strong> Consultoria técnica | {e(p['servico'])}</p>{para}
<h1>{e(h['titulo'])}</h1><p class="lead">{e(h['subtitulo'])}</p><p class="hero-p">{e(h['texto'])}</p>
<p class="acoes"><a class="btn btn-terra" href="#solucao">{e(h['cta'])}</a><a class="link" href="#investimento">Ver modalidades e investimento</a></p></div>
<figure class="hero-f">{planta()}<figcaption>Planta esquemática, sem relação com a planta real da clínica.</figcaption></figure>
</div></section>

<section class="ctx" id="projeto"><div class="w">
<h2>{e(c['titulo'])}</h2>
<div class="ctx-g"><dl class="dados">
<div><dt>Localização</dt><dd>{e(p['cidade'])} <small>{e(p['uf'])}</small></dd></div>
<div><dt>Estrutura existente</dt><dd>{num(ex)} <small>m²</small></dd></div>
<div class="mais"><dt>Ampliação prevista</dt><dd>{num(amp)} <small>m²</small></dd></div>
<div><dt>Área total</dt><dd>{num(total)} <small>m²</small></dd></div></dl>
<figure>{quadras(ex, amp)}<figcaption>Um quadrado equivale a 1 m². Áreas aproximadas: a clínica cresce {round(amp / ex * 100)}%.</figcaption></figure></div>
<div class="ctx-t"><p class="lead">{e(c['texto'])}</p>
<div><h3>{e(c['pontos_titulo'])}</h3><ol class="pontos">{''.join(f'<li><strong>{e(t)}.</strong> {e(x)}</li>' for t, x in c['pontos'])}</ol></div></div>
<div class="destaque"><p>{e(c['destaque'])}</p><p class="nota">{e(c['nota'])}</p></div>
</div></section>

<section class="desafio" id="desafio"><div class="w"><div class="cab2"><h2>{e(d['desafio']['titulo'])}</h2><p>{e(d['desafio']['texto'])}</p></div><ol class="lista5">{desafio}</ol></div></section>

<section class="solucao" id="solucao"><div class="w"><div class="cab2"><h2>{e(d['solucao']['titulo'])}</h2><p>{e(d['solucao']['texto'])}</p></div><ol class="etapas">{etapas}</ol></div></section>

{foto}

<section class="normas" id="normas"><div class="w"><div class="cab2"><h2>{e(n['titulo'])}</h2><p>{e(n['texto'])}</p></div>
<aside class="alerta" aria-label="{e(a['rotulo'])}"><p class="rot">{e(a['rotulo'])}</p><h3>{e(a['titulo'])}</h3><p>{e(a['texto'])}</p><p class="conseq">{e(a['consequencia'])}</p></aside>
{grupos}
<details class="fontes"><summary>Fontes oficiais e institucionais</summary><ul>{fontes}</ul></details><p class="nota">{e(n['revisado'])}</p>
</div></section>

<section class="escopo" id="escopo"><div class="w"><div class="cab2"><h2>{e(d['escopo']['titulo'])}</h2><p>{e(d['escopo']['texto'])}</p></div>{modulos}</div></section>

<section class="processo" id="processo"><div class="w"><div class="cab2"><h2>{e(d['processo']['titulo'])}</h2><p>{e(d['processo']['texto'])}</p></div>
<ol class="jornada">{passos}</ol><p class="nota">{e(d['processo']['nota'])}</p></div></section>

<section class="limites" id="limites"><div class="w lim-g"><div><h2>{e(d['limites']['titulo'])}</h2><p>{e(d['limites']['texto'])}</p><p class="conseq">{e(d['limites']['aviso'])}</p></div>
<div><h3>Não está incluído na consultoria</h3>{ul(d['limites']['fora'], 'fora')}</div></div></section>

<section class="invest" id="investimento"><div class="w"><div class="cab2"><h2>{e(inv['titulo'])}</h2><p>{e(inv['texto'])}</p></div>
<div class="planos">{planos}</div>
<table class="tabela"><caption>O que cada modalidade inclui</caption><thead><tr><th scope="col">Entregável</th>{''.join(f'<th scope="col">{e(m["nome"])}</th>' for m in mods)}</tr></thead><tbody>{linhas}</tbody></table>
<div class="cond"><h3>Condições desta proposta</h3><dl>{condicoes}</dl></div>
<p>{wa(z['duvida'], 'Tirar uma dúvida pelo WhatsApp', 'link')}</p></div></section>

<section class="cont" id="pba"><div class="w"><div class="cab2"><h2>{e(d['continuidade']['titulo'])}</h2><p>{e(d['continuidade']['texto'])}</p></div>
<ol class="evolucao">{evolucao}</ol><div class="cont-f"><p class="conseq">{e(d['continuidade']['destaque'])}</p><a class="btn btn-linha" href="{e(d['continuidade']['url'])}">{e(d['continuidade']['cta'])}</a></div></div></section>

<section class="sobre" id="sobre"><div class="w sobre-g"><figure><img src="{s['foto']}" srcset="{s['foto_menor']} 480w, {s['foto']} 800w" sizes="(min-width:900px) 400px, 90vw" width="800" height="1000" alt="{e(s['foto_alt'])}" loading="lazy" decoding="async"></figure>
<div><h2>{e(s['titulo'])}</h2><p class="lead">{e(s['texto'])}</p><h3>{e(s['nome'])}</h3><dl class="ficha">{ficha}</dl></div></div></section>

<section class="final" id="contato"><div class="w"><h2>{e(d['final']['titulo'])}</h2><div><p>{e(d['final']['texto'])}</p>{wa(z['geral'], d['final']['cta'])}</div></div></section>
</main>

<footer class="rodape"><div class="w"><img src="/assets/logo/regulariza-saude-claro.svg" alt="Regulariza Saúde" width="164" height="44" loading="lazy">
<ul><li>WhatsApp: {wa(z['duvida'], f'({WA[2:4]}) {WA[4:-4]}-{WA[-4:]}', '')}</li>{contatos}</ul>
<p>Laís Abreu Arquitetura LTDA, CNPJ 53.427.967/0001-10, CAU nº A263615-8. <a href="/privacidade.html">Política de Privacidade</a></p></div></footer>
<script src="/assets/js/config.js"></script><script src="/assets/js/page.js"></script>
</body>
</html>
'''


if __name__ == '__main__':
    for f in sorted((ROOT / 'tools/propostas').glob('*.json')):
        destino = ROOT / 'proposta' / f.stem / 'index.html'
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(carregar(f), f.stem), encoding='utf-8')
        print(f'/proposta/{f.stem}/')
