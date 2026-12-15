#!/usr/bin/env python3
"""Instagram, 4 semanas: perfil, 12 carrosséis e 4 Reels sobre a RDC 1002/2025 no consultório odontológico.
Uso: python3 tools/instagram/gerar.py   (confere limites e termos proibidos e gera plano.md; falha se algo passar)
Todo fato vem da página /rdc-1002-2025-consultorio-odontologico/ ou da /pba/odontologia/. Fato novo: conferir na norma antes."""
import pathlib

AQUI = pathlib.Path(__file__).parent
LINK = 'https://regularizasaudearq.com.br/pba/odontologia/?utm_source=instagram&utm_medium=social&utm_campaign=bio'
CTA = 'Quer saber o que muda no seu consultório? Mande a planta e a cidade pelo WhatsApp. O link está na bio.'
AVISO = 'A Vigilância da sua cidade pode ter regra própria. Este post não substitui a orientação do órgão.'
TAGS = '#RDC1002 #consultorioodontologico #vigilanciasanitaria #odontologia #arquiteturadasaude'

PERFIL = {
    'nome': 'Laís Abreu | PBA odontológico',
    'bio': 'Arquiteta (CAU) | projeto do consultório odontológico para a Vigilância\n'
           'PBA pela RDC 1002/2025, atendimento remoto\n'
           'Envie a planta pelo WhatsApp:',
    'categoria': 'Arquiteto(a)',
    'link': LINK,
    'botao': 'WhatsApp (botão de contato do perfil, com o mesmo número do site)',
    'destaques': ['RDC 1002: os posts sobre a norma', 'PBA: o que é e quando precisa', 'Como funciona: do envio da planta ao protocolo',
                  'Quem sou: formação e registro'],
    'fixados': ['P1 (o que mudou)', 'P2 (o que é PBA)', 'R1 (o prazo terminou)'],
}

# (código, semana, título interno, [(texto do slide, nota visual)], legenda)
POSTS = [
 ('P1', 1, 'O que mudou com a RDC 1002/2025', [
   ('RDC 1002/2025: o que mudou no consultório odontológico', 'capa: título grande, fundo claro, número da norma em destaque'),
   ('É a norma da Anvisa para todo serviço que presta assistência odontológica. Foi publicada em 16/12/2025.', 'texto + ícone de documento'),
   ('Ela fixa medidas mínimas para a estrutura: área do consultório, esterilização, sanitários, acabamentos e raio-X.', 'lista com 5 ícones'),
   ('Para abrir, reformar, ampliar ou mudar de endereço, ela exige Projeto Básico de Arquitetura (PBA) aprovado (art. 13).', 'destaque em "PBA aprovado"'),
   ('O prazo para os consultórios já licenciados se adequarem terminou em dezembro de 2026 (art. 182).', 'data em destaque, sem alarme'),
   ('Nos próximos posts, explico cada ponto com o número do artigo.', 'assinatura: Laís Abreu, arquiteta (CAU)')],
  'A RDC 1002/2025 é a norma da Anvisa para consultórios e clínicas odontológicas. Ela trouxe medidas mínimas '
  'para a estrutura física e exige o Projeto Básico de Arquitetura (PBA), o projeto que a Vigilância Sanitária '
  'analisa, para abrir, reformar, ampliar ou mudar de endereço.\n\nO prazo de 360 dias para a adequação, contado da '
  'publicação, terminou em dezembro de 2026. Neste mês vou explicar, post a post, o que a norma pede, sempre com o '
  'número do artigo.\n\nSalve para consultar depois.'),
 ('P2', 1, 'O que é PBA', [
   ('PBA: o projeto que a Vigilância Sanitária analisa', 'capa'),
   ('PBA é a sigla de Projeto Básico de Arquitetura.', 'sigla grande, por extenso embaixo'),
   ('São as plantas com layout, fluxos, dimensões e acabamentos do consultório, mais o memorial descritivo.', 'esquema ilustrativo de planta, com a etiqueta "esquema ilustrativo"'),
   ('Quem assina registra a responsabilidade técnica no conselho. No meu caso, o RRT no CAU.', 'ícone de carimbo/assinatura'),
   ('Pela RDC 1002/2025, o PBA aprovado é obrigatório para estabelecimento novo, reforma, ampliação e mudança de endereço ou de atividade (art. 13).', 'lista com as 4 situações'),
   ('Em ajustes pequenos e de baixo risco, a Vigilância local pode dispensar um projeto novo, caso a caso.', 'nota em caixa'),
   ('Eu faço o projeto e a documentação. A análise e a licença são da Vigilância.', 'assinatura')],
  'Muita gente ouve "PBA" pela primeira vez quando a Vigilância pede. É o Projeto Básico de Arquitetura: as plantas '
  'e o memorial que mostram como o consultório funciona e se ele atende à norma.\n\nPela RDC 1002/2025, ele é '
  'obrigatório para abrir, reformar, ampliar ou mudar de endereço (art. 13). Em ajustes pequenos e de baixo risco, '
  'a Vigilância local pode dispensar a análise de um projeto novo, caso a caso (Perguntas & Respostas da Anvisa).'),
 ('P3', 1, 'Quem sou e o que eu faço', [
   ('Quem faz o projeto do seu consultório para a Vigilância', 'capa com foto real da Laís'),
   ('Sou a Laís Abreu, arquiteta e urbanista, com registro no CAU.', 'foto + nome'),
   ('Fiz pós-graduação em Arquitetura Hospitalar e trabalho com projetos e documentação para estabelecimentos de saúde.', 'texto'),
   ('O que eu faço: diagnóstico, PBA, memorial, RRT, protocolo e acompanhamento até a primeira resposta da Vigilância.', 'lista'),
   ('O que não está incluído: obra, decoração e taxas públicas.', 'lista em tom neutro'),
   ('O atendimento é remoto: você manda a planta, e eu leio a norma e as regras da sua cidade.', 'ícone de celular + planta')],
  'Prazer, sou a Laís. Sou arquiteta e faço o projeto e a documentação que a Vigilância Sanitária analisa, para '
  'consultórios e clínicas odontológicas.\n\nEu cuido do projeto. Quem analisa e emite a licença é a Vigilância, e '
  'ninguém pode garantir a aprovação. O que eu entrego é um projeto que segue a norma e a regra da sua cidade.'),
 ('P4', 2, 'Esterilização: 3 opções', [
   ('Onde esterilizar os instrumentais, pela RDC 1002/2025', 'capa'),
   ('A norma dá três opções de estrutura (art. 25).', 'número 3 grande'),
   ('1. Bancada exclusiva dentro do consultório, com área suja e área limpa separadas.', 'esquema ilustrativo da bancada'),
   ('2. Uma sala única e exclusiva: 0,50 m² por equipamento, no mínimo 4,80 m² e 1,30 m de largura, com climatização.', 'esquema ilustrativo da sala'),
   ('3. Duas salas: uma de recepção e limpeza e outra de preparo e esterilização, cada uma com pelo menos 4,80 m².', 'esquema ilustrativo das duas salas'),
   ('Em todas, o fluxo vai da área suja para a limpa (art. 29). E o lavatório de mãos não entra no processamento (art. 25, §2º).', 'seta suja → limpa')],
  'Esterilização é um dos pontos que mais mudam o layout. A RDC 1002/2025 aceita três estruturas: bancada exclusiva '
  'no consultório, uma sala exclusiva ou duas salas (art. 25).\n\nA bancada no consultório não vale para '
  'consultório coletivo nem para centro cirúrgico (art. 26). No próximo post, os detalhes da bancada.'),
 ('P5', 2, 'A barreira de 50 cm', [
   ('A barreira de 50 cm da bancada de esterilização', 'capa com a medida em destaque'),
   ('Se o processamento fica dentro do consultório, ele precisa de bancada exclusiva (art. 25, I).', 'texto'),
   ('Área suja e área limpa separadas por uma barreira de no mínimo 50 cm de altura.', 'esquema ilustrativo com cota de 50 cm'),
   ('A cuba precisa de 30 cm livres em pelo menos um dos lados.', 'cota de 30 cm'),
   ('A área limpa precisa de bancada de pelo menos 1,00 m.', 'cota de 1,00 m'),
   ('Essa opção não vale para consultório coletivo nem para centro cirúrgico odontológico (art. 26).', 'nota em caixa')],
  'A barreira de 50 cm é uma das medidas mais citadas da RDC 1002/2025. Ela separa a área suja da área limpa quando '
  'a esterilização é feita em bancada dentro do consultório.\n\nAlém da barreira, a cuba precisa de 30 cm livres em '
  'um dos lados, e a área limpa, de pelo menos 1,00 m de bancada. Vale medir a sua antes de comprar móvel novo.'),
 ('P6', 2, 'Terceiriza a esterilização?', [
   ('Terceirizo a esterilização. Ainda preciso de bancada?', 'capa em formato de pergunta'),
   ('Precisa. Mesmo terceirizando com um serviço licenciado, a norma pede bancada exclusiva para a limpeza prévia (art. 32).', 'resposta curta em destaque'),
   ('Essa bancada tem cuba e 30 cm livres em pelo menos um lado.', 'esquema ilustrativo'),
   ('E quem faz desinfecção química por imersão precisa de uma sala exclusiva para isso (art. 33).', 'nota'),
   ('Antes de decidir terceirizar, confira o espaço da limpeza prévia na planta.', 'assinatura')],
  'Uma dúvida comum: se a esterilização é terceirizada, o consultório fica livre da bancada? Pela RDC 1002/2025, '
  'não. A limpeza prévia continua no consultório e pede bancada exclusiva, com cuba e 30 cm livres em um lado '
  '(art. 32).'),
 ('P7', 3, 'Áreas mínimas do consultório', [
   ('Qual a área mínima do consultório odontológico?', 'capa'),
   ('Atendimento sem anestesia: 7,5 m² (art. 14, I).', 'linha de tabela'),
   ('Consultório individual classe I: 9 m², com dimensão mínima de 2,20 m (art. 14, II e III).', 'linha de tabela'),
   ('Classe II, com sedação endovenosa: 12 m² e 3,00 m. A recuperação pode ser na própria cadeira (art. 14, IV e §4º).', 'linha de tabela'),
   ('Consultório coletivo: 9,0 m² por box e 2,50 m, com divisórias de no mínimo 2,0 m de altura (art. 14, V).', 'linha de tabela'),
   ('Todos com lavatório só para as mãos, torneira sem contato das mãos e bancada de apoio.', 'nota'),
   ('Se o seu tem menos que isso e não dá para mudar no imóvel, a Vigilância analisa o caso.', 'assinatura')],
  'A RDC 1002/2025 fixou área e dimensão mínimas para cada tipo de atendimento (art. 14). O consultório individual '
  'mais comum, o classe I, pede 9 m² e 2,20 m de dimensão mínima.\n\nSe a mudança for inviável no imóvel, a '
  'Vigilância analisa caso a caso. O diagnóstico mostra o que dá para ajustar.'),
 ('P8', 3, 'Funciono há anos sem licença', [
   ('Funciono há anos sem licença. A norma vale para mim?', 'capa em formato de pergunta'),
   ('Vale. O consultório que não estava regularizado quando a norma saiu é tratado como estabelecimento novo (art. 13, parágrafo único).', 'resposta em destaque'),
   ('Não importa há quanto tempo ele funciona.', 'texto'),
   ('Estabelecimento novo precisa atender à norma por completo (art. 182, §1º).', 'texto'),
   ('O primeiro passo é saber o que falta. Por isso eu começo pelo diagnóstico da planta.', 'assinatura')],
  'O tempo de funcionamento não conta para a RDC 1002/2025. Se o consultório não estava regularizado na Vigilância '
  'quando a norma foi publicada, ele é tratado como estabelecimento novo (art. 13, parágrafo único) e precisa '
  'atender à norma por completo (art. 182, §1º).'),
 ('P9', 3, 'Raio-X no consultório', [
   ('Raio-X intraoral no consultório: o que a RDC 1002 diz', 'capa'),
   ('O raio-X intraoral fixo pode ficar no consultório individual se quem opera ficar a pelo menos 2,0 m do cabeçote e do paciente (art. 15).', 'esquema ilustrativo com raio de 2,0 m'),
   ('A distância é dispensada se o disparador ficar fora da sala ou se o levantamento radiométrico permitir.', 'texto'),
   ('Um equipamento fixo por consultório individual, e nenhum em sala com mais de um equipo (art. 15, §4º e §5º).', 'texto'),
   ('Só com raio-X intraoral, em consultório individual ou centro cirúrgico odontológico, não precisa aprovar projeto de blindagem (art. 16).', 'nota em caixa')],
  'O raio-X intraoral pode ficar no consultório, com algumas condições. A mais lembrada é a distância de 2,0 m entre '
  'quem opera e o cabeçote. Ela é dispensada se o disparador ficar fora da sala ou se o levantamento radiométrico '
  'permitir (art. 15).'),
 ('P10', 4, 'Recepção, sanitários e acabamentos', [
   ('Recepção, sanitário e DML: o que a norma pede', 'capa'),
   ('Recepção e espera, sanitário e depósito de material de limpeza (DML) em ambientes separados (art. 17).', 'texto'),
   ('Consultório individual classe I que não funciona como clínica pode juntar sanitário e DML, com armário com chave (art. 17, parágrafo único).', 'texto'),
   ('Até 2 consultórios: um sanitário acessível pela NBR 9050 basta (art. 18). Com 3 ou mais: sanitários separados para pacientes e funcionários (art. 19).', 'texto'),
   ('Piso, paredes, teto e bancadas das áreas de atendimento lisos, impermeáveis e laváveis (art. 22).', 'texto')],
  'Além da sala de atendimento, a RDC 1002/2025 olha para a recepção, os sanitários, o DML (depósito de material de '
  'limpeza) e os acabamentos. Em prédio de vários andares, o sanitário acessível fica dentro da clínica ou no '
  'mesmo andar (art. 21).'),
 ('P11', 4, 'Do envio da planta ao protocolo', [
   ('Como funciona: do envio da planta ao protocolo', 'capa'),
   ('1. Você manda a planta e conta a cidade e a situação do consultório.', 'passo 1'),
   ('2. Diagnóstico: eu aponto o que precisa mudar e em que ordem.', 'passo 2'),
   ('3. Proposta por escrito, com o prazo do meu trabalho e o valor.', 'passo 3'),
   ('4. Eu elaboro o PBA, o memorial e o RRT.', 'passo 4'),
   ('5. Protocolo e acompanhamento até a primeira resposta da Vigilância.', 'passo 5'),
   ('São dois prazos: o meu, que fica na proposta, e o da Vigilância, que varia por cidade.', 'nota em caixa')],
  'Todo o atendimento é remoto. O diagnóstico é contratado à parte, com valor combinado por escrito. Se a Vigilância '
  'apontar exigências, a resposta é um serviço à parte, também com valor em proposta.'),
 ('P12', 4, 'Já tenho PBA aprovado', [
   ('Já tenho PBA aprovado. Preciso de outro?', 'capa em formato de pergunta'),
   ('Talvez não.', 'resposta curta, grande'),
   ('A estrutura precisa estar adequada à RDC 1002/2025, mesmo sem reforma (Perguntas & Respostas da Anvisa, 3.2.1 e 3.3.13).', 'texto'),
   ('Mas a Vigilância local pode dispensar um PBA novo, principalmente em ajustes pequenos e de baixo risco, caso a caso.', 'texto'),
   ('O diagnóstico compara o seu consultório com a norma e diz se o caso pede projeto novo ou só ajustes.', 'assinatura')],
  'Ter um PBA aprovado antes da RDC 1002/2025 não encerra o assunto: a estrutura precisa estar adequada à norma. '
  'Mas nem sempre isso significa um projeto novo. A Anvisa informa que a Vigilância local pode dispensar a análise '
  'em adequações pequenas e de baixo risco, caso a caso.'),
]

# (código, semana, título, duração, [(tempo, fala, texto na tela)], legenda)
REELS = [
 ('R1', 1, 'O prazo da RDC 1002 terminou', '30-40 s', [
   ('0-3 s', 'O prazo para os consultórios odontológicos se adequarem à RDC 1002 terminou.', 'Prazo da RDC 1002: terminou em dez/2026'),
   ('3-15 s', 'A norma saiu em 16 de dezembro de 2025 e deu 360 dias para a adequação. Vale também para quem já tinha licença, inclusive na estrutura física.', 'Art. 182'),
   ('15-28 s', 'Isso não quer dizer fechar o consultório. Quer dizer saber o que falta: área, esterilização, sanitário. Se algo for inviável no imóvel, a Vigilância analisa caso a caso.', 'Primeiro: saber o que falta'),
   ('28-38 s', 'Se quiser, me manda a planta e a cidade pelo WhatsApp. O link está na bio.', 'Link na bio')],
  'O prazo de adequação da RDC 1002/2025 terminou em dezembro de 2026 (art. 182). O primeiro passo é saber o que falta '
  'no seu consultório.'),
 ('R2', 2, 'A barreira de 50 cm na prática', '20-30 s', [
   ('0-3 s', '(trena na mão) Cinquenta centímetros. Essa é a altura mínima da barreira na bancada de esterilização.', '50 cm'),
   ('3-15 s', 'Se você esteriliza dentro do consultório, a RDC 1002 pede área suja e área limpa separadas por essa barreira. E a cuba precisa de 30 cm livres de um lado.', 'Art. 25 e 26'),
   ('15-25 s', 'Antes de trocar o móvel, mede a sua bancada. E se tiver dúvida, me manda a foto e a planta.', 'Mede antes de comprar')],
  'Se a esterilização fica dentro do consultório, a RDC 1002/2025 pede bancada exclusiva com barreira de 50 cm entre '
  'a área suja e a limpa (art. 25 e 26).'),
 ('R3', 3, 'Vai alugar sala para consultório?', '30-45 s', [
   ('0-3 s', 'Vai alugar uma sala para abrir o consultório? Confere três coisas antes de assinar.', 'Antes de assinar o aluguel'),
   ('3-15 s', 'Primeira: a área. O consultório individual classe I pede 9 metros quadrados e 2,20 de dimensão mínima.', '9 m² e 2,20 m'),
   ('15-27 s', 'Segunda: onde vai a esterilização. Na bancada do consultório ou em sala própria, cada opção pede um espaço.', 'Esterilização'),
   ('27-37 s', 'Terceira: sanitário acessível, dentro da clínica ou no mesmo andar.', 'Sanitário acessível'),
   ('37-45 s', 'Se me mandar a planta da sala, eu digo o que precisa mudar antes de você assinar.', 'Link na bio')],
  'Revisar a planta antes de assinar o aluguel ou começar a obra evita gastar duas vezes. As medidas são da RDC '
  '1002/2025 (art. 14, 18, 21 e 25).'),
 ('R4', 4, 'O que eu preciso para começar', '20-30 s', [
   ('0-3 s', 'O que eu preciso para olhar o seu consultório.', 'Para começar'),
   ('3-15 s', 'A planta, mesmo que seja antiga ou um desenho com as medidas. A cidade, porque a regra da Vigilância muda de uma para outra. E a situação: abrir, reformar ou adequar.', 'Planta + cidade + situação'),
   ('15-25 s', 'Fotos ajudam. Manda tudo pelo WhatsApp, o link está na bio.', 'Link na bio')],
  'O atendimento é todo remoto. Com a planta, a cidade e a situação, eu consigo dizer o que precisa mudar.'),
]

PROIBIDO = ['garantimos', 'garantia de', 'aprovação em', 'aprovado em', 'sem burocracia', '100%', 'grátis', 'gratuito', 'urgente', 'últimas vagas']

def legenda(texto):
    return f'{texto}\n\n{CTA}\n\n{AVISO}\n\n{TAGS}'

def checar():
    e = []
    if len(PERFIL['nome']) > 30: e.append(f'nome com {len(PERFIL["nome"])} (máx. 30)')
    if len(PERFIL['bio']) > 150: e.append(f'bio com {len(PERFIL["bio"])} (máx. 150)')
    if len(TAGS.split()) > 5: e.append('mais de 5 hashtags')
    textos = [PERFIL['bio']]
    for c, s, t, slides, leg in POSTS:
        if not 2 <= len(slides) <= 20: e.append(f'{c}: {len(slides)} slides')
        e += [f'{c} slide {i}: {len(x)} caracteres (máx. 180)' for i, (x, _) in enumerate(slides, 1) if len(x) > 180]
        if len(legenda(leg)) > 2200: e.append(f'{c}: legenda com {len(legenda(leg))} (máx. 2.200)')
        textos += [x for x, _ in slides] + [leg]
    for c, s, t, d, cenas, leg in REELS:
        textos += [f for _, f, _ in cenas] + [n for _, _, n in cenas] + [leg]
    for x in textos + [CTA, AVISO]:
        e += [f'termo proibido "{w}": {x[:60]}' for w in PROIBIDO if w in x.lower()]
    if len(POSTS) != 12 or len(REELS) != 4: e.append('esperado 12 posts e 4 Reels')
    return e

def main():
    e = checar()
    if e: raise SystemExit('\n'.join(e))
    p = PERFIL
    out = ['# Instagram: plano de 4 semanas (RDC 1002/2025, odontologia)', '',
           'Gerado por `tools/instagram/gerar.py`. Edite o script, não este arquivo.', '',
           '## Perfil', '', f'- **Nome** ({len(p["nome"])}/30): {p["nome"]}',
           f'- **Bio** ({len(p["bio"])}/150):', '', '```', p['bio'], '```', '',
           f'- **Categoria:** {p["categoria"]}', f'- **Link:** {p["link"]}', f'- **Botão:** {p["botao"]}',
           '- **Destaques:** ' + '; '.join(p['destaques']), '- **Fixados:** ' + ', '.join(p['fixados']), '',
           '## Calendário', '', '| Semana | Posts | Reel |', '|---|---|---|']
    for s in range(1, 5):
        out.append(f'| {s} | ' + ', '.join(f'{c} {t}' for c, w, t, _, _ in POSTS if w == s) + ' | '
                   + ', '.join(f'{c} {t}' for c, w, t, *_ in REELS if w == s) + ' |')
    out += ['', 'Sugestão: 3 carrosséis por semana (seg, qua, sex) e o Reel no meio da semana. Ajuste ao horário em que o seu público mais vê, pelo Insights.', '', '## Carrosséis', '']
    for c, s, t, slides, leg in POSTS:
        out += [f'### {c}. {t} (semana {s})', '']
        out += [f'{i}. {x}  \n   _Visual: {v}_' for i, (x, v) in enumerate(slides, 1)]
        out += ['', f'**Legenda** ({len(legenda(leg))}/2.200 caracteres):', '', '```', legenda(leg), '```', '']
    out += ['## Reels', '']
    for c, s, t, d, cenas, leg in REELS:
        out += [f'### {c}. {t} (semana {s}, {d})', '', '| Tempo | Fala | Texto na tela |', '|---|---|---|']
        out += [f'| {a} | {f} | {n} |' for a, f, n in cenas]
        out += ['', f'**Legenda** ({len(legenda(leg))}/2.200):', '', '```', legenda(leg), '```', '']
    (AQUI / 'plano.md').write_text('\n'.join(out), encoding='utf-8')
    print('ok: plano.md')

if __name__ == '__main__':
    main()
