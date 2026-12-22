#!/usr/bin/env python3
"""Confere o que não pode quebrar: número do WhatsApp, JSON-LD, ids repetidos e sitemap. Uso: python3 tools/checar.py"""
import glob, json, os, re, sys
raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(raiz)
erros = []
paginas = ['index.html', 'privacidade.html'] + sorted(glob.glob('*/index.html')) + sorted(glob.glob('proposta/*/index.html'))
numero = re.search(r"whatsappNumber:\s*'(\d+)'", open('assets/js/config.js').read()).group(1)
for f in paginas + glob.glob('assets/js/*.js') + ['tools/gerar-paginas.py']:
    for n in re.findall(r'wa\.me/(\d+)', open(f).read()):
        if n != numero: erros.append(f'{f}: número {n} diferente de {numero}')
for f in paginas:
    s = open(f).read()
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(j)
        except ValueError as e: erros.append(f'{f}: JSON-LD inválido ({e})')
    ids = re.findall(r'\sid="([^"]+)"', s)
    for i in {i for i in ids if ids.count(i) > 1}: erros.append(f'{f}: id repetido "{i}"')
for u in re.findall(r'<loc>https://regularizasaudearq\.com\.br(/[^<]*)</loc>', open('sitemap.xml').read()):
    if not os.path.exists(u.lstrip('/') + ('index.html' if u.endswith('/') else '')): erros.append(f'sitemap: {u} sem arquivo')
# Links, imagens e srcset locais precisam existir; perguntas do FAQ visível e do JSON-LD precisam ser as mesmas.
for f in paginas + ['404.html']:
    s = open(f, encoding='utf-8').read()
    caminhos = re.findall(r'(?:href|src)="(/[^"#?]*)', s) + [x.split()[0] for g in re.findall(r'srcset="([^"]*)"', s) for x in g.split(',') if x.strip().startswith('/')]
    for u in set(caminhos):
        c = u.lstrip('/')
        if c and not any(os.path.exists(c + x) for x in ('', 'index.html', '/index.html')): erros.append(f'{f}: caminho {u} não existe')
# Propostas: fora do Google, fora do sitemap e iguais ao que o JSON gera.
import importlib.util, sys
sys.dont_write_bytecode = True
from pathlib import Path
spec = importlib.util.spec_from_file_location('propostas', 'tools/gerar-propostas.py'); gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
if '/proposta/' in open('sitemap.xml').read(): erros.append('sitemap: proposta não pode estar no sitemap')
for j in sorted(Path('tools/propostas').glob('*.json')):
    f = Path('proposta') / j.stem / 'index.html'
    if not f.exists() or f.read_text(encoding='utf-8') != gp.pagina(gp.carregar(j), j.stem): erros.append(f'{f}: desatualizada, rode python3 tools/gerar-propostas.py')
    elif 'content="noindex,nofollow"' not in f.read_text(encoding='utf-8'): erros.append(f'{f}: sem noindex')
s = open('index.html', encoding='utf-8').read()
visivel = re.findall(r'<summary>(.*?)</summary>', s)
ld = [q['name'] for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S) for n in json.loads(j).get('@graph', []) if n.get('@type') == 'FAQPage' for q in n['mainEntity']]
if visivel != ld: erros.append('index.html: perguntas do FAQ visível diferem do JSON-LD')
pend = [l.split('CONFIRMAR:', 1)[1].strip() for l in open('tools/gerar-paginas.py') if '# CONFIRMAR:' in l]
if pend: print(f'aviso: {len(pend)} pendências a confirmar (fora do texto publicado):\n- ' + '\n- '.join(pend))
print('\n'.join(erros) or 'ok'); sys.exit(1 if erros else 0)
