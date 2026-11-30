#!/usr/bin/env python3
"""Planta humanizada (vista superior ortogonal) reconstruida da planta de layout original.

Geometria em px da imagem original (x, y; planta "deitada" 90 graus). Escala medida pelas
areas do projeto: ~89,7 px/m (WC 3,15 m2 -> 134x189 px). O grupo e rotacionado 90 graus
anti-horario para leitura natural; textos sao desenhados ja na orientacao final.
Uso: python3 gerar_planta.py > planta_humanizada.svg
"""
import math

W0 = 620  # x' = y ; y' = W0 - x
PXM = 89.7  # px por metro


def T(x, y):
    return (y, W0 - x)


C = dict(bg='#FAF8F5', wall='#454443', hatchbg='#F3F1ED', hatch='#C2BEB6',
         clin='#EFEEEB', circ='#F4F2EE', recep='#EFE6D8', serv='#EBE9E5',
         furn='#D6D4D0', furn_s='#ABA9A4', wood='#DCC8A8', wood_s='#B9A07D',
         sand='#E8DFCF', sand_s='#CBBDA5', green='#86A881', green_d='#5F8A5A',
         ink='#3A3938', mute='#8A8884', white='#FFFFFF')

o = []
a = o.append


def R(x1, y1, x2, y2, fill, stroke='none', sw=0.8, rx=0, extra=''):
    a(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def P(pts, fill, stroke='none', sw=0.8, extra=''):
    d = ' '.join(f'{x},{y}' for x, y in pts)
    a(f'<polygon points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>')


def CI(cx, cy, r, fill, stroke='none', sw=0.8):
    a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def L(x1, y1, x2, y2, stroke, sw=0.8, extra=''):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def door(h, e, t):
    """h=dobradica, e=extremo fechado, t=ponta da folha aberta."""
    r = math.dist(h, e)
    cross = (e[0]-h[0])*(t[1]-h[1]) - (e[1]-h[1])*(t[0]-h[0])
    sweep = 1 if cross > 0 else 0
    a(f'<path d="M{e[0]},{e[1]} A{r:.1f},{r:.1f} 0 0 {sweep} {t[0]},{t[1]}" fill="none" stroke="{C["mute"]}" stroke-width="0.7"/>')
    # folha: retangulo fino de h ate t
    ang = math.degrees(math.atan2(t[1]-h[1], t[0]-h[0]))
    ln = math.dist(h, t)
    a(f'<g transform="translate({h[0]},{h[1]}) rotate({ang:.2f})"><rect x="0" y="-1.3" width="{ln:.1f}" height="2.6" fill="{C["white"]}" stroke="{C["ink"]}" stroke-width="0.7"/></g>')


def chair(cx, cy, ang):
    """Cadeira odontologica (vista superior). +x aponta para os pes."""
    a(f'<g transform="translate({cx},{cy}) rotate({ang})" stroke="{C["furn_s"]}" stroke-width="0.8" fill="{C["furn"]}">')
    a('<rect x="-82" y="-9" width="18" height="18" rx="6"/>')
    a('<rect x="-64" y="-19" width="58" height="38" rx="9"/>')
    a('<rect x="-6" y="-20" width="38" height="40" rx="8"/>')
    a('<rect x="32" y="-12" width="50" height="24" rx="6"/>')
    a(f'<rect x="-48" y="-24" width="30" height="5" rx="2.5" fill="{C["sand"]}"/>')
    a(f'<rect x="-48" y="19" width="30" height="5" rx="2.5" fill="{C["sand"]}"/>')
    a(f'<path d="M-58,-12 H-12 M-58,0 H-12 M-58,12 H-12" stroke="{C["furn_s"]}" stroke-width="0.5" opacity="0.7"/>')
    a(f'<path d="M-82,0 C-82,-24 -100,-30 -112,-30" fill="none" stroke="{C["furn_s"]}" stroke-width="1.2"/>')
    a(f'<ellipse cx="-114" cy="-30" rx="9" ry="6" fill="{C["white"]}" stroke="{C["furn_s"]}" stroke-width="0.8"/>')
    a(f'<rect x="-4" y="22" width="30" height="12" rx="3" fill="{C["white"]}" stroke="{C["furn_s"]}" stroke-width="0.7"/>')
    a('</g>')


def stool(cx, cy, r=10):
    CI(cx, cy, r, C['sand'], C['sand_s'])
    CI(cx, cy, r*0.45, 'none', C['sand_s'], 0.6)


def cart(cx, cy, ang, w=30, h=36):
    a(f'<g transform="translate({cx},{cy}) rotate({ang})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="5" fill="{C["furn"]}" stroke="{C["furn_s"]}" stroke-width="0.8"/>'
      f'<circle r="6" fill="{C["white"]}" stroke="{C["furn_s"]}" stroke-width="0.7"/></g>')


def plant(cx, cy, r=6):
    CI(cx, cy, r, C['green'])
    for k in range(5):
        t = math.radians(72*k+20)
        CI(cx+math.cos(t)*r*0.5, cy+math.sin(t)*r*0.5, r*0.45, C['green_d'], 'none')
    CI(cx, cy, r*0.28, '#A9C7A3')


def armchair(cx, cy, ang, w=26, h=26):
    a(f'<g transform="translate({cx},{cy}) rotate({ang})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="7" fill="{C["furn"]}" stroke="{C["furn_s"]}" stroke-width="0.8"/>'
      f'<rect x="{-w/2}" y="{-h/2}" width="7" height="{h}" rx="3" fill="{C["furn_s"]}" opacity="0.45"/></g>')


# ------------------------------------------------------------------ SVG
VB = (10, -30, 1330, 640)
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]}" width="{VB[2]}" height="{VB[3]}" font-family="Inter, Helvetica, Arial, sans-serif">')
a('<title>Planta baixa humanizada</title>')
a(f'''<defs>
<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="{C['hatchbg']}"/><line x1="0" y1="0" x2="0" y2="5" stroke="{C['hatch']}" stroke-width="0.9"/></pattern>
<pattern id="tile" width="53.8" height="53.8" patternUnits="userSpaceOnUse"><path d="M53.8 0V53.8M0 53.8H53.8" fill="none" stroke="#000" stroke-opacity="0.045" stroke-width="0.6"/></pattern>
<pattern id="plank" width="120" height="26" patternUnits="userSpaceOnUse"><path d="M0 0H120M0 13H120" stroke="#B39F82" stroke-opacity="0.2" stroke-width="0.6"/><path d="M30 0V13M90 13V26" stroke="#B39F82" stroke-opacity="0.15" stroke-width="0.5"/></pattern>
<pattern id="grain" width="30" height="6" patternUnits="userSpaceOnUse"><path d="M0 3H30" stroke="#B9A07D" stroke-opacity="0.35" stroke-width="0.5"/></pattern>
<filter id="sh" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="0" dy="1.2" stdDeviation="1.1" flood-color="#5b5448" flood-opacity="0.16"/></filter>
</defs>''')
R(VB[0], VB[1], VB[0]+VB[2], VB[1]+VB[3], C['bg'], extra='')

a('<g transform="matrix(0,-1,1,0,0,620)">')

# 1) massa de parede (perimetro hachurado)
P([(175, 124), (604, 124), (595, 560), (595, 777), (536.5, 777), (536.5, 1232.5), (175, 1232.5)],
  'url(#hatch)', C['ink'], 0.9)

# 2) pisos
def floor(pts, base, pat=None):
    P(pts, base)
    if pat:
        P(pts, f'url(#{pat})')

floor([(188.5, 137.5), (291, 137.5), (291, 217.5), (188.5, 217.5)], '#E6E4E0')            # vazio sem identificacao
floor([(188.5, 231), (322, 231), (322, 420), (188.5, 420)], C['clin'], 'tile')              # WC
floor([(305, 147), (411, 137.5), (590, 137.5), (581, 560), (341, 560), (341, 230), (331, 230), (331, 222), (305, 222)], C['clin'], 'tile')  # Cons. I
floor([(341, 469), (331, 469), (331, 549), (341, 549)], C['circ'])
floor([(188.5, 420), (331, 420), (331, 560), (275, 560), (275, 972), (188.5, 972)], C['circ'], 'tile')  # Circulacao
floor([(284, 568), (581, 568), (581, 764), (522, 764), (522, 832), (284, 832)], C['clin'], 'tile')  # Cons. II
floor([(275, 636), (284, 636), (284, 719), (275, 719)], C['circ'])
floor([(284, 842), (424, 842), (424, 962), (284, 962)], C['serv'], 'tile')                   # Copa
floor([(433, 842), (522, 842), (522, 962), (433, 962)], C['serv'], 'tile')                   # DML
floor([(275, 905), (284, 905), (284, 962), (275, 962)], C['serv'])
floor([(424, 905), (433, 905), (433, 962), (424, 962)], C['serv'])
floor([(188.5, 972), (522, 972), (522, 1210), (188.5, 1210)], C['recep'], 'plank')           # Recepcao
R(188.5, 1210, 514, 1232.5, C['bg'])                                                         # soleira / vitrine

# 3) mobiliario
a('<g filter="url(#sh)">')
# WC PNE
R(267, 238, 287, 252, C['furn'], C['furn_s'], 0.8, 3)
a(f'<ellipse cx="277" cy="268" rx="15" ry="17" fill="{C["furn"]}" stroke="{C["furn_s"]}" stroke-width="0.8"/>')
a(f'<ellipse cx="277" cy="268" rx="9.5" ry="11.5" fill="{C["white"]}" stroke="{C["furn_s"]}" stroke-width="0.6"/>')
L(230, 235, 306, 235, C['mute'], 3.2, 'stroke-linecap="round"')         # barra de apoio (fundo)
L(230, 235, 230, 243, C['mute'], 3.2, 'stroke-linecap="round"')
L(306, 235, 306, 243, C['mute'], 3.2, 'stroke-linecap="round"')
L(316.5, 255, 316.5, 330, C['mute'], 3.2, 'stroke-linecap="round"')   # barra lateral
R(291, 347, 322, 420, C['sand'], C['sand_s'], 0.8)
R(281, 364, 311, 401, C['white'], C['furn_s'], 0.9, 5)
R(285, 369, 307, 396, C['clin'], C['furn_s'], 0.6, 4)
L(309, 376, 309, 389, C['mute'], 1.4)

# Consultorio I
P([(305, 140), (376, 140), (376, 402), (331, 402), (331, 222), (305, 222)], C['sand'], C['sand_s'], 0.8)
R(321, 157, 365, 192, C['white'], C['furn_s'], 0.7, 2)
CI(355, 345, 16, C['white'], C['furn_s'], 0.9)
CI(355, 345, 11, 'none', C['furn_s'], 0.6)
L(355, 329, 347, 329, C['mute'], 1.6)
a(f'<path d="M590,137.5 L565,137.5 A25,25 0 0 0 590,162.5 Z" fill="{C["white"]}" stroke="{C["furn_s"]}" stroke-width="0.9"/>')
CI(583, 144, 2.2, C['mute'])
chair(521, 279, 43)
cart(472, 190, 43, 30, 36)
stool(522, 207)
# mesa + cadeiras
R(456, 407, 510, 557, C['wood'], C['wood_s'], 0.9, 2)
R(456, 407, 510, 557, 'url(#grain)', 'none')
armchair(441, 443, 0, 26, 26)
armchair(441, 505, 0, 26, 26)
armchair(526, 480, 180, 30, 40)
a(f'<g transform="translate(490,500) rotate(-22)"><rect x="-13" y="-20" width="26" height="40" rx="2" fill="{C["white"]}" stroke="{C["furn_s"]}" stroke-width="0.7"/><rect x="-10" y="-17" width="20" height="21" fill="{C["clin"]}" stroke="none"/></g>')

# Consultorio II
a(f'<path d="M284,568 L310,568 A26,26 0 0 1 284,594 Z" fill="{C["white"]}" stroke="{C["furn_s"]}" stroke-width="0.9"/>')
CI(293, 577, 2.2, C['mute'])
R(284, 597, 299, 632, 'url(#hatch)', C['ink'], 0.8)
R(284, 709, 327, 782, C['sand'], C['sand_s'], 0.8)
R(284, 782, 522, 832, C['sand'], C['sand_s'], 0.8)
R(323.5, 785, 359, 827.5, C['white'], C['furn_s'], 0.7, 2)
CI(462.5, 799.5, 13, C['white'], C['furn_s'], 0.9)
CI(462.5, 799.5, 8.5, 'none', C['furn_s'], 0.6)
L(462.5, 787, 455, 787, C['mute'], 1.6)
chair(452, 640, 137)
cart(405, 622, 0, 30, 30)
stool(482, 583)
R(522, 568, 581, 705, C['furn'], C['furn_s'], 0.8, 2)
R(528, 574, 575, 699, 'none', C['furn_s'], 0.5, 2, 'stroke-dasharray="3 2.5"')

# Copa e DML
R(284, 842, 424, 880, C['sand'], C['sand_s'], 0.8)
R(371, 847, 417, 894, C['white'], C['furn_s'], 0.7, 3)
L(371, 862, 417, 862, C['furn_s'], 0.6)
R(433, 842, 522, 880, C['furn'], C['furn_s'], 0.8)
R(480, 847, 515, 876, C['white'], C['furn_s'], 0.8, 5)
CI(497, 858, 6.5, C['clin'], C['furn_s'], 0.6)
R(484, 880, 513, 891, C['furn'], C['furn_s'], 0.6)
for i in range(4):
    L(487, 882.5+i*2.5, 510, 882.5+i*2.5, C['furn_s'], 0.5)

# Recepcao
R(188.5, 1103, 224, 1207, C['wood'], C['wood_s'], 0.9, 2)
R(188.5, 1103, 224, 1207, 'url(#grain)', 'none')
a(f'<path d="M295,1207 V1112 A27.5,27.5 0 0 1 350,1112 V1207 Z" fill="{C["furn"]}" stroke="{C["furn_s"]}" stroke-width="0.9"/>')
R(337, 1127, 354, 1207, C['wood'], C['wood_s'], 0.8, 2)
R(337, 1127, 354, 1207, 'url(#grain)', 'none')
for y0 in (974, 1054, 1134):
    R(490, y0, 509, y0+74, C['sand'], C['sand_s'], 0.8, 5)
    R(460, y0+1.5, 492, y0+37, C['sand'], C['sand_s'], 0.8, 6)
    R(460, y0+37, 492, y0+72.5, C['sand'], C['sand_s'], 0.8, 6)
for py in (982, 998, 1053, 1090, 1125, 1178, 1197):
    plant(516.5, py, 5.5)

a('</g>')
# 4) paredes macicas (poche escuro) -------------------------------------------
for r in [(322, 223, 331, 420), (305, 222, 331, 230), (272, 420, 331, 428), (331, 420, 341, 469),
          (331, 549, 341, 560), (275, 560, 581, 568), (275, 560, 284, 636), (275, 719, 284, 760),
          (275, 785, 284, 905), (275, 832, 522, 842), (424, 842, 433, 905), (273, 962, 522, 972),
          (188.5, 962, 193, 971)]:
    R(*r, C['wall'])
R(275, 760, 286, 785, 'url(#hatch)', C['ink'], 0.9)   # pilar/elemento fixo existente

# "fechamento em placas"
R(331, 402, 341, 418, C['white'], C['ink'], 0.6)
L(331, 418, 341, 402, C['ink'], 0.5)

# 5) esquadrias e portas -------------------------------------------------------
# vitrine / fachada (vidro)
for yy in (1210.5, 1220, 1226):
    for (x1, x2) in ((188.5, 354), (432, 514)):
        L(x1, yy, x2, yy, C['ink'], 0.8 if yy == 1210.5 else 0.6)
L(188.5, 1210.5, 188.5, 1226, C['ink'], 0.6)
L(514, 1210.5, 514, 1226, C['ink'], 0.6)
R(514, 1210, 537, 1233, 'url(#hatch)', C['ink'], 0.9)
R(175, 1210, 188.5, 1233, 'url(#hatch)', C['ink'], 0.9)

door((190, 424), (272, 424), (190, 506))              # WC
door((338, 550), (338, 470), (418, 550))              # Consultorio I
door((279.5, 636), (279.5, 707), (350.5, 636))        # Consultorio II
door((279.5, 959), (279.5, 905), (225.5, 959))        # Copa
door((428.5, 959), (428.5, 905), (374.5, 959))        # DML
door((193, 967), (273, 967), (193, 1047))             # Recepcao <-> circulacao
door((432, 1210.5), (354, 1210.5), (432, 1289.5))     # Entrada principal

a('</g>')

# ------------------------------------------------------------------ texto (orientacao final)

def label(name, area, cx, cy, fs=10.5):
    x, y = T(cx, cy)
    a(f'<text x="{x:.1f}" y="{y-1:.1f}" text-anchor="middle" font-size="{fs}" font-weight="600" letter-spacing="1.1" fill="{C["ink"]}">{name}</text>')
    a(f'<text x="{x:.1f}" y="{y+fs+2:.1f}" text-anchor="middle" font-size="{fs-1.5}" font-weight="400" letter-spacing="0.4" fill="{C["mute"]}">{area}</text>')


label('CONSULTÓRIO I', '13,58 m²', 397, 405)
label('CONSULTÓRIO II', '9,15 m²', 432, 726, 9.5)
label('WC PNE', '3,15 m²', 228, 360)
label('CIRCULAÇÃO', '6,38 m²', 236, 640)
label('COPA', '2,10 m²', 331, 925, 9)
label('DML', '1,35 m²', 480, 925, 9)
label('RECEPÇÃO', '9,91 m²', 396, 1125)


def small(txt, cx, cy, fs=5.8, col=None):
    x, y = T(cx, cy)
    a(f'<text x="{x:.1f}" y="{y+fs*0.35:.1f}" text-anchor="middle" font-size="{fs}" letter-spacing="0.6" fill="{col or C["mute"]}">{txt}</text>')


small('AUTOCLAVE', 343, 174.5)
small('AUTOCLAVE', 341.2, 806.2)
small('fechamento em placas', 318, 484, 5.2)

# linhas de corte A e B (apenas extremidades)
def tri(cx, cy, txt, up=True):
    x, y = T(cx, cy)
    a(f'<path d="M{x-9},{y+8} L{x},{y-8} L{x+9},{y+8} Z" fill="{C["white"]}" stroke="{C["ink"]}" stroke-width="0.8" transform="rotate({90 if up else 0} {x} {y})"/>')
    a(f'<text x="{x}" y="{y+4}" text-anchor="middle" font-size="9" font-weight="600" fill="{C["ink"]}">{txt}</text>')

def cutline(p1, p2, **k):
    (x1, y1), (x2, y2) = T(*p1), T(*p2)
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{C["ink"]}" stroke-width="0.9" stroke-dasharray="14 3 2 3"/>')

cutline((460, 50), (460, 118)); cutline((460, 1240), (460, 1300))
cutline((130, 1082), (172, 1082)); cutline((538, 1082), (600, 1082))
for (cx, cy, t) in ((460, 46, 'A'), (460, 1304, 'A'), (126, 1082, 'B'), (606, 1082, 'B')):
    x, y = T(cx, cy)
    a(f'<circle cx="{x}" cy="{y}" r="8.5" fill="{C["white"]}" stroke="{C["ink"]}" stroke-width="0.8"/><text x="{x}" y="{y+3.4}" text-anchor="middle" font-size="9" font-weight="600" fill="{C["ink"]}">{t}</text>')

# carimbo
tx, ty = 124, 505
a(f'<text x="{tx}" y="{ty}" font-size="17" font-weight="600" letter-spacing="3" fill="{C["ink"]}">PLANTA BAIXA HUMANIZADA</text>')
a(f'<text x="{tx}" y="{ty+20}" font-size="10" letter-spacing="1.6" fill="{C["mute"]}">LAYOUT · VISTA SUPERIOR ORTOGONAL · ESC. ORIGINAL 1:50</text>')
L(tx, ty+32, tx+250, ty+32, C['ink'], 0.6)
a(f'<text x="{tx}" y="{ty+48}" font-size="8" fill="{C["mute"]}">Geometria, áreas e posições conforme a planta de layout original. Mobiliário e acabamentos ilustrativos.</text>')
# barra grafica 0-1-2 m
bx, by = 1060, 520
for i in range(2):
    R(bx+i*PXM, by, bx+(i+1)*PXM, by+5, C['ink'] if i == 0 else C['white'], C['ink'], 0.7)
for i, t in enumerate(('0', '1', '2 m')):
    a(f'<text x="{bx+i*PXM}" y="{by+19}" text-anchor="middle" font-size="8" fill="{C["ink"]}">{t}</text>')
a(f'<text x="{bx}" y="{by-8}" font-size="7.5" letter-spacing="1" fill="{C["mute"]}">ESCALA GRÁFICA (APROX.)</text>')

rooms=[('Consultório I','13,58'),('Consultório II','9,15'),('Recepção','9,91'),('Circulação','6,38'),('WC PNE','3,15'),('Copa','2,10'),('DML','1,35')]
qx,qy=560,505
a(f'<text x="{qx}" y="{qy}" font-size="9" font-weight="600" letter-spacing="1.6" fill="{C["ink"]}">QUADRO DE ÁREAS</text>')
for i,(n,v) in enumerate(rooms):
    col,row=divmod(i,4)
    x=qx+col*190; y=qy+18+row*14
    a(f'<text x="{x}" y="{y}" font-size="8.5" fill="{C["mute"]}">{n}</text><text x="{x+150}" y="{y}" text-anchor="end" font-size="8.5" fill="{C["ink"]}">{v} m²</text>')
tot=sum(float(v.replace(',','.')) for _,v in rooms)
a(f'<line x1="{qx+190}" y1="{qy+18+3*14+6}" x2="{qx+340}" y2="{qy+18+3*14+6}" stroke="{C["ink"]}" stroke-width="0.5"/>')
a(f'<text x="{qx+190}" y="{qy+18+3*14+18}" font-size="8.5" font-weight="600" fill="{C["ink"]}">Total</text><text x="{qx+340}" y="{qy+18+3*14+18}" text-anchor="end" font-size="8.5" font-weight="600" fill="{C["ink"]}">{tot:.2f} m²</text>'.replace('.',',',1) if False else f'<text x="{qx+190}" y="{qy+18+3*14+18}" font-size="8.5" font-weight="600" fill="{C["ink"]}">Total</text><text x="{qx+340}" y="{qy+18+3*14+18}" text-anchor="end" font-size="8.5" font-weight="600" fill="{C["ink"]}">{f"{tot:.2f}".replace(".",",")} m²</text>')
a('</svg>')
print('\n'.join(o))
