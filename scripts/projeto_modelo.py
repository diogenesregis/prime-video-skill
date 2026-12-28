# -*- coding: utf-8 -*-
"""PROJETO: todas as decisoes criativas de UM video da Prime ficam aqui (o resto de src/ e motor e nao muda).
O projeto_novo.py copia este arquivo como src/projeto.py. O exemplo preenchido e o Reels do SUPORTE (dez/2026): monologo de 2
takes, sem cartela. O comeco segue a regra de 28/12/2026: SEM INTRODUCAO, o 1o quadro ja e a pessoa falando.
No fim do arquivo ha o esqueleto da entrevista do Bierley (com cartelas) e o do bloco com ilustracao.
Tempos sempre em segundos do arquivo-FONTE (o take), nunca do video final."""
from comum import pasta_cliente

ENTREGA = 'SUPORTE'   # nome curto nos arquivos de entrega: PRIME - <ENTREGA> - REELS.mp4 / CAPA (REELS).png / LEGENDA.txt

# ---------------- material ----------------
# pasta do mes: Identidade Visual Clientes/PRIME TECNOLOGIA/AUDIOVISUAL/<ano>/<MES>, achada no OneDrive deste computador
# (se ela estiver em outro lugar, escreva o caminho inteiro: PASTA = r'...')
PASTA = pasta_cliente('AUDIOVISUAL/2026/NOVEMBRO')
TAKES = {'C0010': 'ROTEIRO 3/C0010.MP4', 'C0011': 'ROTEIRO 3/C0011.MP4'}   # quem fala (caminho relativo a PASTA)
BROLLS = 'B - Rolls'                                                        # B-rolls da sede (C0025...C0068)
STOCK = {}   # banco do Magnific: {'nome': 'stock/ID.mp4'} (relativo a edit/)

# camera Sony a6500: grava em pe mas salva DEITADO e sem metadado. Fala: transpose=1; B-roll: transpose=2 (conferir no 1o quadro)
GIRO_FALA, GIRO_BROLL = 'transpose=1', 'transpose=2'
# rosto de quem fala no quadro ja girado (2160x3840) e os 3 enquadramentos (L = inteiro). Medir com src/rosto.py
ROSTO_FONTE = (1200, 1440)
ENQ = {'L': None, 'M': (1728, 3072, 336, 426), 'C': (1350, 2400, 525, 600)}   # (largura, altura, x, y) no quadro girado

VEL = 1.2            # fala 1,2x (padrao aprovado): audio com atempo, imagem dele junto; B-roll fica 1x
PRE, POS = 0.08, 0.18   # folga antes do ataque e depois do fim medido de cada frase (pausa final ~0,22 s a 1,2x)

# ---------------- frases (src/frases.py mede inicio/fim na energia) ----------------
# (id, take, inicio_whisper, fim_whisper, texto EXATO do que foi dito); o take bom de cada frase e escolhido aqui
FRASES = [
    ('s1', 'C0011', 0.98, 5.64, 'É isso que acontece por aqui quando o seu cartório precisa acionar o nosso suporte.'),
    ('s2', 'C0011', 6.60, 11.74, 'Diferentemente de muitos sistemas por aí, na Prime o atendimento é humanizado do começo ao fim.'),
    ('s3', 'C0011', 12.52, 17.78, 'Assim que você abre o chamado, a nossa primeira preocupação é entender o que está acontecendo.'),
    ('s4', 'C0011', 18.58, 22.92, 'E como conhecemos a rotina de um cartório, você não precisa explicar tudo do zero.'),
    ('s5', 'C0011', 23.38, 28.46, 'Muitas vezes, só pela descrição, nossa equipe já consegue identificar onde está o problema.'),
    ('s6', 'C0011', 28.46, 34.74, 'Na maioria dos casos, orientamos como resolver e a própria equipe do cartório consegue fazer isso.'),
    ('s7', 'C0011', 35.32, 43.32, 'Mas, quando necessário, o nosso time entra em ação, acessamos o sistema remotamente e ajudamos a resolver o problema.'),
    ('s8', 'C0011', 44.22, 47.04, 'Tudo de forma rápida e sem complicação.'),
    ('s9', 'C0011', 47.64, 49.42, 'E o suporte não para por aí.'),
    ('s10', 'C0011', 49.78, 55.74, 'Também temos um canal com várias videoaulas para ensinar você a aproveitar melhor os recursos do nosso sistema.'),
    ('s11', 'C0010', 61.22, 65.72, 'Aqui, você não fica meses esperando na fila para conseguir atendimento.'),
    ('s12a', 'C0011', 61.86, 65.30, 'Agora que você já sabe como funciona o nosso suporte,'),
    ('s12b', 'C0010', 70.40, 76.64, 'compartilhe esse vídeo com aquele amigo que abriu um chamado há três meses e ainda está esperando uma solução.'),
]
# ajustes medidos a mao no perfil de energia (ruido antes da 1a palavra, respiro, estalo de boca)
FIXO = {('s1', 'ini'): 1.40, ('s5', 'fim'): 28.70, ('s6', 'ini'): 29.60,
        ('s12a', 'fim'): 65.47, ('s12b', 'ini'): 70.88, ('s12b', 'fim'): 76.63}

# ---------------- linha do tempo ----------------
# bloco de fala: a=('frase:<id>') usa a frase medida com as folgas; ou a=(take, inicio, fim) a mao.
# vis = [(ate_tempo_da_fonte, visual), ...]: o visual vale ate aquele instante da fonte; o ultimo vai ate o fim (99).
# visual: ('int', 'L'|'M'|'C') = ele falando | ('br', clipe, entrada, recorte, centro) = B-roll | ('stock', nome, entrada, recorte)
#         ('arte', 'ilustra', 0) = ilustracao (um video so, que segue de um bloco pro outro). recorte = (largura, altura, x, y) na fonte
#         em pe; centro = (x, y) do video que fica parado no zoom lento, pra objeto que encosta na borda. Os dois sao opcionais.
# REGRAS: o 1o bloco abre com ('int', ...), a pessoa ja falando; toda emenda entre frases troca o visual (nunca pulo no mesmo plano).
BLOCOS = [
    dict(id='s1', a='frase:s1', vis=[(3.00, ('int', 'M')), (99, ('br', 'C0032', 8.0))]),   # ele fala no 1o quadro; a sala do suporte entra em "quando o seu cartorio..."
    dict(id='s2', a='frase:s2', vis=[(99, ('int', 'L'))]),
    dict(id='s3', a='frase:s3', vis=[(14.32, ('br', 'C0029', 3.0)), (99, ('int', 'C'))]),
    dict(id='s4', a='frase:s4', vis=[(21.05, ('br', 'C0055', 21.0)), (99, ('int', 'M'))]),   # placas de cartorios clientes
    dict(id='s5', a='frase:s5', vis=[(25.42, ('int', 'L')), (99, ('br', 'C0053', 12.0))]),
    dict(id='s6', a='frase:s6', vis=[(31.98, ('int', 'C')), (99, ('int', 'L'))]),
    dict(id='s7', a='frase:s7', vis=[(36.92, ('int', 'M')), (38.70, ('br', 'C0038', 18.0)), (41.28, ('br', 'C0039', 0.3)), (99, ('int', 'C'))]),
    dict(id='s8', a='frase:s8', vis=[(99, ('int', 'L'))]),
    dict(id='s9', a='frase:s9', vis=[(99, ('int', 'M'))]),
    dict(id='s10', a='frase:s10', vis=[(52.10, ('br', 'C0042', 3.0)), (99, ('int', 'L'))]),
    dict(id='s11', a='frase:s11', vis=[(99, ('int', 'C'))]),
    # ele olhava pra cima e hesitava ("Agora... que"): vira tipografia e a pausa da hesitacao sai por baixo
    dict(id='s12a1', a=('C0011', 62.10, 62.86), vis=[(99, ('int', 'L'))]),
    dict(id='s12a2', a=('C0011', 62.92, 65.65), vis=[(99, ('int', 'L'))]),
    dict(id='s12b', a=('C0010', 70.80, 76.77), vis=[(72.50, ('int', 'M')), (99, ('int', 'C'))]),
    dict(id='fim', tipo='fim', dur=5.0),
]
ESPERADO = {'s12a1': 'Agora', 's12a2': 'que você já sabe como funciona o nosso suporte,'}   # texto de bloco que divide uma frase

# ---------------- graficos ----------------
CAPA = dict(take='C0011', tempo=60.9,   # quadro da capa: boca fechada, olhando pra camera (src/capa.py)
            linhas=['O seu cartório', 'nunca mais vai ficar', '*sem retorno.*'])   # texto do campo CAPA do card, em ate 3 linhas; *x* = azul
NOME, CARGO = None, None   # lower third (ex.: 'Bierley Souza', 'Sócio-administrador da Prime Tecnologia'); so nome confirmado
LT_PLANO = 0               # em qual aparicao dele o nome entra: 0 = na 1a; 1 = na 2a, quando a 1a dura menos de 2 s
LT_FIM = 160               # quadro em que o nome comeca a sair (menos, se uma tipografia vier logo depois)
SUPERS = []                # placa de lugar ou de norma: [(bloco, 'palavra que dispara', 'GOIÂNIA · 2001', y)]
CARDS = {}                 # so em ENTREVISTA: {'q2': ['E nesses anos todos,', 'o que você *mais ouvia*', 'dos cartórios?']}
QUEBRAS = {}               # quebra de legenda a mao: {'s7': [6]} = a 7a palavra do bloco (conta do zero) abre legenda nova
# tipografia em tela cheia (so o FOCO da frase; "|" = silaba que entra no ritmo da fala). 3-4 por minuto.
TIPOS = [
    dict(blocos=['s2'], linhas=['o atendimento é', '*hu|ma|ni|za|do*', 'do começo ao fim.'], tam=[72, 136, 72]),
    dict(blocos=['s8'], linhas=['tudo de forma', '*rá|pi|da*', 'e *sem com|pli|ca|ção.*'], tam=[72, 150, 82]),
    dict(blocos=['s11'], linhas=['Aqui, você não fica', '*me|ses*', 'esperando na fila'], tam=[72, 200, 72]),
    dict(blocos=['s12a1', 's12a2'], linhas=['Agora que você já sabe', 'como funciona o nosso', '*su|por|te,*'], tam=[72, 72, 150]),
]
BATIDA = 2              # indice da tipografia do golpe principal: flash + tremor + impacto grave, uma vez por video
BATIDA_PALAVRA = None   # palavra do golpe (ex.: 'não'); None = a 1a palavra de varias silabas dela

# ---------------- cor de um plano so ----------------
CLAREIA = {}            # {'nome do banco': 1.4}: gama, pra plano escuro demais no celular
NEUTRO = {}             # {'C0031': (-5.6, 12.0)}: soma em a e b (Lab) so nos claros sem cor, quando a camisa branca sai lilas ou amarela

# ---------------- audio ----------------
MUSICA = dict(arquivo='audio/musica/3380.mp3', atraso=0.0, offset=3.0)   # Dominion (banco gratis): ja comeca num bumbo, junto com a fala
VOZ_LIMPA = True        # usa audio/limpa/ (limpar fala do Magnific) se existir; sem ela, a voz do take
NIVEL_MAX = 3           # quanto cada frase pode subir ou descer pra ficar no mesmo nivel das outras (dB); 6 se ele varia muito
SONS = []               # som extra preso a uma palavra: [('s8', 'mensagem', 'pop', -24)] = (bloco, palavra, arquivo de audio/sfx, dBFS)
# fala com defeito (references/fala.md): LIMPEZA -> limpa_cliques.py | CONSERTOS -> conserta_fala.py, sempre coberto por outra imagem
LIMPEZA = {}            # {'C0011': dict(trocas=[(de, ate, de_onde_vem_o_som_de_sala, some)], apitos=[(Hz, de, ate)])}
CONSERTOS = {}          # {'C0011F': dict(take='C0011', pedacos=[(70.900, 71.080), (71.622, 76.420)])}

# ---------------- telas com dado (src/borra_tela.py) e ilustracao (src/ilustra.py) ----------------
TELAS = {}              # tela nova pra borrar; as da sede ja marcadas estao em src/telas_sede.py (c28, c30, c41, c45)
ARTE = {'ilustra': 'ilustra.mov'}   # sai em _render/ pelo  python src/ilustra.py render  (references/ilustracao.md)

# ================= esqueleto do documentario do Bierley (ENTREVISTA), para comparar =================
# Regra nova: a 1a pergunta nao vira cartela de abertura; a pessoa ja entra respondendo e a cartela vale da 2a pergunta em diante.
# BLOCOS = [
#     dict(id='c1a', a=('C0003', 26.805, 45.12), vis=[(32.45, ('int', 'M')), (36.30, ('br', 'C0030B', 1.0)), (38.62, ('br', 'C0047', 17.4)), (99, ('int', 'L'))]),
#     dict(id='q2', tipo='card'),        # cartela com a pergunta do entrevistador (estilo do feed)
#     dict(id='c2a', a=('C0003', 75.16, 78.75), vis=[(77.38, ('int', 'M')), (99, ('br', 'C0055', 11.0))]),
#     ...
#     dict(id='fim', tipo='fim', dur=5.0),
# ]
# CARDS = {'q2': ['E nesses anos todos,', 'o que você *mais ouvia*', 'dos cartórios?'], ...}
# NOME, CARGO = 'Bierley Souza', 'Sócio-administrador da Prime Tecnologia'
# SUPERS = [('c1b2', 'Goiânia', 'GOIÂNIA · 2001', 1190)]

# ================= trecho explicado por ILUSTRACAO, com a versao reserva sem ela (references/ilustracao.md) =================
# import os
# ILUSTRA = os.environ.get('ILUSTRA', '1') == '1'
# BLOCOS = [...] + ([
#     dict(id='s8', a='frase:s8', vis=[(99, ('arte', 'ilustra', 0))]),    # a mesma ilustracao segue de um bloco pro outro
#     dict(id='s9', a='frase:s9', vis=[(99, ('arte', 'ilustra', 0))]),
# ] if ILUSTRA else [
#     dict(id='s8', a='frase:s8', vis=[(99, ('br', 'C0053', 12.0))]),
#     dict(id='s9', a='frase:s9', vis=[(99, ('int', 'C'))]),
# ]) + [...]
