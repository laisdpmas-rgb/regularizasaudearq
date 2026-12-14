#!/usr/bin/env python3
"""Campanha de pesquisa "Odontologia - PBA": confere limites de caracteres e gera os CSVs do Google Ads Editor.
Uso: python3 tools/google-ads/gerar.py   (falha se algum texto passar do limite)
Editor: Conta > Importar > De arquivo, um CSV por vez, na ordem 1 a 4. Tudo entra PAUSADO."""
import csv, pathlib

AQUI = pathlib.Path(__file__).parent
CAMP = 'Odontologia - PBA'
LP = 'https://regularizasaudearq.com.br/pba/odontologia/'
SUFIXO = 'utm_source=google&utm_medium=cpc&utm_campaign=odonto-pba'

# Títulos que valem para todos os grupos (só fatos que o site já publica).
COMUNS = ['Projeto para a Vigilância', 'Arquiteta com registro no CAU', 'Pós em Arquitetura Hospitalar',
          'Envie a planta pelo WhatsApp', 'Memorial, RRT e protocolo', 'Atendimento em todo o Brasil',
          'Proposta com valor por escrito']
D_COMUNS = ['PBA com memorial, RRT e protocolo na Vigilância, com acompanhamento até a 1ª resposta.',
            'Arquiteta com pós em Arquitetura Hospitalar. Proposta com valor por escrito.']

# grupo: (url final, caminho 1, caminho 2, títulos próprios [o 1º fica fixo na posição 1], descrições próprias, palavras-chave)
GRUPOS = {
 'G1 PBA odontologia': (LP, 'pba', 'odontologia',
   ['PBA para consultório odonto', 'PBA para clínica odontológica', 'Projeto Básico de Arquitetura', 'A RDC 1002 exige PBA aprovado',
    'Barreira de 50 cm na bancada', 'Abrir, reformar ou mudar?', 'Consultório já licenciado?', 'Adequação à RDC 1002/2025'],
   ['Eu analiso a planta do consultório e aponto o que mudar para a RDC 1002/2025.',
    'Abrir, reformar ou mudar de endereço: a RDC 1002 exige PBA aprovado. Fale comigo.'],
   [('pba consultório odontológico', 'ep'), ('pba clínica odontológica', 'ep'), ('projeto básico de arquitetura consultório odontológico', 'ep'),
    ('projeto básico de arquitetura clínica odontológica', 'p'), ('arquiteto pba odontologia', 'p'), ('arquiteta pba consultório', 'p')]),
 'G2 Vigilância odontologia': (LP, 'vigilancia', 'odontologia',
   ['Projeto do consultório na VISA', 'Vigilância pede projeto?', 'Consultório na Vigilância', 'Projeto Básico de Arquitetura',
    'Adequação à RDC 1002/2025', 'Barreira de 50 cm na bancada', 'Abrir, reformar ou mudar?', 'Consultório já licenciado?'],
   ['Projeto do consultório para a Vigilância Sanitária, já pela RDC 1002/2025.',
    'Eu analiso a planta do consultório e aponto o que mudar para a RDC 1002/2025.'],
   [('projeto vigilância sanitária consultório odontológico', 'ep'), ('projeto para vigilância sanitária clínica odontológica', 'ep'),
    ('projeto arquitetônico consultório odontológico vigilância', 'p'), ('licença sanitária consultório odontológico projeto', 'p'),
    ('exigência vigilância sanitária consultório odontológico', 'p')]),
 'G3 RDC 1002 adequação': (LP + '?utm_content=rdc1002', 'rdc-1002', 'consultorio',
   ['Adequação à RDC 1002/2025', 'O que muda com a RDC 1002', 'Consultório adequado à norma?', 'Áreas mínimas da RDC 1002',
    'Barreira de 50 cm na bancada', 'Consultório já licenciado?', 'PBA para consultório odonto', 'Projeto Básico de Arquitetura'],
   ['A RDC 1002 fixou barreira de 50 cm e áreas mínimas. Envie a planta do consultório.',
    'Eu analiso a planta do consultório e aponto o que mudar para a RDC 1002/2025.'],
   [('adequação rdc 1002', 'p'), ('rdc 1002 consultório adequação', 'p'), ('rdc 1002 2025 estrutura física', 'p'),
    ('rdc 1002 consultório odontológico', 'p')]),
 'G4 Abertura e reforma': (LP + '?utm_content=abrir', 'abrir', 'consultorio',
   ['Vai abrir um consultório?', 'Abrir, reformar ou mudar?', 'A RDC 1002 exige PBA aprovado', 'Revise a planta antes da obra',
    'PBA para consultório odonto', 'Projeto Básico de Arquitetura', 'Barreira de 50 cm na bancada', 'Adequação à RDC 1002/2025'],
   ['Abrir, reformar ou mudar de endereço: a RDC 1002 exige PBA aprovado. Fale comigo.',
    'Revise a planta antes de assinar o aluguel ou começar a obra. Envie pelo WhatsApp.'],
   [('abrir consultório odontológico vigilância sanitária', 'p'), ('reforma consultório odontológico vigilância sanitária', 'p'),
    ('montar consultório odontológico vigilância sanitária', 'p'), ('mudança de endereço consultório odontológico vigilância', 'p')]),
}

# Negativas da campanha. Uma palavra = ampla; mais de uma = frase. Revisar os termos de pesquisa toda semana.
NEGATIVAS = ['curso', 'pós-graduação', 'faculdade', 'apostila', 'pdf', 'modelo', 'download', 'grátis', 'gratuito', 'exemplo',
             'tcc', 'monografia', 'concurso', 'vaga', 'emprego', 'salário', 'estágio', 'sketchup', 'autocad', 'revit', 'bloco',
             'dwg', 'planta pronta', 'decoração', 'design de interiores', 'móveis', 'cadeira odontológica', 'equipo',
             'autoclave preço', 'comprar', 'loja', 'aluguel sala', 'veterinária', 'farmácia', 'hospital',
             'laboratório de prótese', 'anvisa telefone', 'consulta cnpj', 'segunda via']

def checar():
    erros = []
    for g, (url, p1, p2, tit, desc, kws) in GRUPOS.items():
        t, d = tit + [x for x in COMUNS if x not in tit], desc + D_COMUNS
        erros += [f'{g}: título com {len(x)} (máx. 30): {x}' for x in t if len(x) > 30]
        erros += [f'{g}: descrição com {len(x)} (máx. 90): {x}' for x in d if len(x) > 90]
        erros += [f'{g}: caminho com {len(x)} (máx. 15): {x}' for x in (p1, p2) if len(x) > 15]
        if len(t) > 15 or len(t) < 3 or len(d) > 4 or len(d) < 2: erros.append(f'{g}: {len(t)} títulos e {len(d)} descrições')
        if len(set(t)) != len(t): erros.append(f'{g}: título repetido')
    proibido = ['garant', 'aprovação em', 'dias', 'sem burocracia', '100%', 'grátis']
    for g, v in GRUPOS.items():
        for x in v[3] + v[4] + COMUNS + D_COMUNS:
            erros += [f'{g}: termo proibido "{w}" em: {x}' for w in proibido if w in x.lower()]
    return sorted(set(erros))

def escrever(nome, cab, linhas):
    with open(AQUI / nome, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(cab); w.writerows(linhas)

def main():
    e = checar()
    if e: raise SystemExit('\n'.join(e))
    escrever('1-campanha.csv', ['Campaign', 'Campaign Type', 'Networks', 'Languages', 'Bid Strategy Type', 'Budget', 'Budget type', 'Final URL suffix', 'Campaign Status'],
             [[CAMP, 'Search', 'Google search', 'pt', 'Maximize clicks', '', 'Daily', SUFIXO, 'Paused']])
    escrever('2-grupos.csv', ['Campaign', 'Ad Group', 'Ad Group Status'], [[CAMP, g, 'Paused'] for g in GRUPOS])
    kw = []
    for g, v in GRUPOS.items():
        for k, tipos in v[5]:
            kw += [[CAMP, g, k, {'e': 'Exact', 'p': 'Phrase'}[c]] for c in tipos]
    kw += [[CAMP, '', n, 'Campaign Negative ' + ('Phrase' if ' ' in n else 'Broad')] for n in NEGATIVAS]
    escrever('3-palavras-chave.csv', ['Campaign', 'Ad Group', 'Keyword', 'Criterion Type'], kw)
    cab = ['Campaign', 'Ad Group', 'Ad type', 'Final URL', 'Path 1', 'Path 2'] + [f'Headline {i}' for i in range(1, 16)] + ['Headline 1 position'] + [f'Description {i}' for i in range(1, 5)] + ['Status']
    ads = []
    for g, (url, p1, p2, tit, desc, _) in GRUPOS.items():
        t, d = tit + [x for x in COMUNS if x not in tit], desc + D_COMUNS
        ads.append([CAMP, g, 'Responsive search ad', url, p1, p2] + (t + [''] * 15)[:15] + ['1'] + (d + [''] * 4)[:4] + ['Paused'])
    escrever('4-anuncios.csv', cab, ads)
    # Revisão legível, com a contagem de cada texto.
    md = [f'# {CAMP}: textos com contagem de caracteres', '', 'Gerado por `gerar.py`. Edite lá, não aqui.', '']
    for g, (url, p1, p2, tit, desc, kws) in GRUPOS.items():
        t, d = tit + [x for x in COMUNS if x not in tit], desc + D_COMUNS
        md += [f'## {g}', '', f'URL final: {url}  ', f'Caminho: /{p1}/{p2}', '', '**Títulos** (o 1º fixo na posição 1)', '']
        md += [f'{i}. {x} ({len(x)})' for i, x in enumerate(t, 1)] + ['', '**Descrições**', '']
        md += [f'{i}. {x} ({len(x)})' for i, x in enumerate(d, 1)] + ['', '**Palavras-chave**', '']
        md += [f'- {k} ({", ".join({"e": "exata", "p": "frase"}[c] for c in tipos)})' for k, tipos in kws] + ['']
    md += ['## Negativas da campanha', '', ', '.join(NEGATIVAS), '']
    (AQUI / 'textos.md').write_text('\n'.join(md), encoding='utf-8')
    print('ok:', ', '.join(sorted(p.name for p in AQUI.glob('[1-4]-*.csv'))), '+ textos.md')

if __name__ == '__main__':
    main()
