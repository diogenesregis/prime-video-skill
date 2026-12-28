# -*- coding: utf-8 -*-
"""REVISAO OBRIGATORIA antes de entregar (pedido dele, 2026-12-01). Uso: revisa.py video.mp4
Gera e imprime: pontas das falas (frase inteira + respiro), duracao das cartelas, tom de cada plano no video final,
quadros repetidos, nivel de audio, folha das emendas e varredura (1 quadro a cada 2 s). Depois: OLHAR as folhas."""
import json, os, subprocess, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP, FPS, fonte_qa
from linha import CARDS
import projeto as P
import cor as C

V = sys.argv[1]
edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))
PAL = json.load(open(f'{E}/palavras.json', encoding='utf-8'))
B = edl['blocos']
import compoe as CP
JAN = CP.janelas_tipo()   # tipografia em tela cheia: fundo desfocado de proposito (fora da conferencia de tom e de quadro repetido)
def na_tipo(q):
    return any(a <= q / FPS < b for a, b in JAN)
w, h = 216, 384
problemas = []

# quadros do video final em miniatura
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', V, '-vf', f'scale={w}:{h}:flags=area:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24',
                      '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
fr = []
while True:
    x = p.stdout.read(w * h * 3)
    if len(x) < w * h * 3:
        break
    fr.append(np.frombuffer(x, np.uint8).reshape(h, w, 3))
print('quadros', len(fr), '| esperado', edl['total'])
if len(fr) != edl['total']:
    problemas.append('numero de quadros diferente do esperado')

# 0) comeco: a pessoa ja falando no 1o quadro ("essa introducao diminui retencao", 28/12/2026)
p0, b0 = edl['pecas'][0], B[0]
voz0 = PAL[b0['id']][0][1] if b0['tipo'] == 'fala' and b0['id'] in PAL else None
print('\n== comeco: 1o plano %s, 1a palavra em %s' % (p0['tipo'], 'sem fala' if voz0 is None else '%.2f s' % voz0))
if p0['tipo'] != 'int' or voz0 is None or voz0 > 0.25:
    print('   <-- TEM INTRODUCAO')
    problemas.append('o video nao comeca com a pessoa falando: tire a introducao (1o plano dela, 1a palavra ate 0,25 s)')

# 1) pontas das falas: termina em frase inteira? respiro antes da cartela?
print('\n== pontas das falas')
for i, b in enumerate(B):
    if b['tipo'] not in ('fala', 'fone') or b['id'] not in PAL:
        continue
    ult = PAL[b['id']][-1]
    fim_bloco = (b['ini'] + b['n']) / FPS
    resp = fim_bloco - ult[2]
    prox = B[i + 1]['tipo'] if i + 1 < len(B) else '-'
    frase = ult[0][-1] in '.?!'
    # antes de cartela: respiro >= 0,22 s; antes do encerramento basta nao cortar a ultima silaba (ele nasce desfocando
    # o ultimo quadro em 0,6 s, entao o rosto nao fica parado calado)
    ok = (frase or prox == 'fala') and (prox != 'card' or resp >= 0.22) and (prox != 'fim' or resp >= 0.05)
    print('%-5s termina em "%s" | respiro %.2f s | depois: %s %s' % (b['id'], ult[0], resp, prox, '' if ok else '  <-- ABRUPTO'))
    if not ok:
        problemas.append(f"{b['id']}: fala termina em '{ult[0]}' com {resp:.2f} s antes de {prox}")

# 1a) cauda da ultima palavra: nos ultimos 40 ms do bloco a voz ja tem que ter morrido (senao soa "cortando")
_vz = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{TMP}/voz.wav', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
_vz = np.frombuffer(_vz, np.float32)
print('\n== cauda da ultima palavra de cada fala')
for i, b in enumerate(B):
    if b['tipo'] != 'fala':
        continue
    prox = B[i + 1] if i + 1 < len(B) else None
    if prox is not None and prox['tipo'] == 'fala' and prox['a'][0] == b['a'][0] and abs(prox['a'][1] - b['a'][2]) < 0.2:
        continue   # emenda dentro da mesma fala (o som continua)
    f1 = int((b['ini'] + b['n']) / FPS * 16000)
    nivel = 20 * np.log10(np.sqrt(np.mean(_vz[max(0, f1 - 640):f1] ** 2)) + 1e-9)
    if nivel > -38:
        print('%-6s termina com a voz a %.0f dB  <-- CORTANDO A CAUDA' % (b['id'], nivel))
        problemas.append(f"{b['id']}: fala termina com a voz ainda soando ({nivel:.0f} dB): estenda o fim ate a palavra morrer")

# 1aa) gaguejo e palavra repetida (o Whisper esconde): som quase igual duas vezes seguidas
import repete
print('\n== som repetido (gaguejo)')
for s_, a_, b_, p_, q_ in repete.mede(f'{TMP}/voz.wav', PAL)[:3]:
    print('%.2f  %.2f s x %.2f s | %s | %s' % (s_, a_, b_, p_, q_))
    if s_ >= repete.LIMITE:
        problemas.append(f'som repetido em {a_:.2f} s e {b_:.2f} s ({p_}): ouvir, pode ser gaguejo')

# 1b) entrada depois das cartelas: a fala tem que comecar logo (<= 0,2 s)
print('\n== entrada da fala depois das cartelas')
for i, b in enumerate(B):
    if b['tipo'] == 'card' and i + 1 < len(B) and B[i + 1]['id'] in PAL:
        nb = B[i + 1]
        atraso = PAL[nb['id']][0][1] - nb['ini'] / FPS
        print('%-5s -> %-5s fala comeca %.2f s depois do corte%s' % (b['id'], nb['id'], atraso, '' if atraso <= 0.25 else '  <-- RESPIRO LONGO'))
        if atraso > 0.25:
            problemas.append(f"{nb['id']}: fala comeca {atraso:.2f} s depois da cartela")

# 1c) historia: o que foi tirado entre dois trechos seguidos (ler: a ideia fica inteira? lista interrompida?)
print('\n== o que foi tirado entre trechos (ler como historia)')
WSRC = {}
for tk in P.TAKES:
    f = f'{E}/transcripts/{tk}.json'
    if os.path.exists(f):
        txt = json.load(open(f, encoding='utf-8'))
        WSRC[tk] = [(w[0], w[1]) for w in txt['palavras']] if 'palavras' in txt else \
            [(w['word'].strip(), w['start']) for s in txt['segments'] for w in s['words']]
for i in range(len(B) - 1):
    a, b2 = B[i], B[i + 1]
    if a['tipo'] == 'fala' and b2['tipo'] == 'fala' and a['a'][0] == b2['a'][0] and a['a'][0] in WSRC:
        wsrc = WSRC[a['a'][0]]
        fora = ' '.join(w for w, t in wsrc if a['a'][2] <= t < b2['a'][1] - 0.3)
        if fora:
            print('%s ...%s | TIRADO: %s | ...%s' % (a['id'], ' '.join(x[0] for x in PAL[a['id']][-4:]), fora[:160], ' '.join(x[0] for x in PAL[b2['id']][:4])))

# 2) cartelas
print('\n== cartelas')
for b in B:
    if b['tipo'] == 'card':
        n = len(' '.join(CARDS[b['id']]).replace('*', '').split())
        d = b['n'] / FPS
        print('%-3s %4.2f s (%d palavras)%s' % (b['id'], d, n, '' if d >= 3.0 else '  <-- CURTA'))
        if d < 3.0:
            problemas.append(f"cartela {b['id']} curta ({d:.2f} s)")

# 3) tom de cada plano no video final (quadro do meio)
print('\n== tom por plano (L, a, b no video final)')
tons = []
for pc in edl['pecas']:
    if pc['tipo'] in ('card', 'fim', 'arte'):   # ilustracao tem paleta propria
        continue
    q = pc['tl'] + pc['quadros'] // 2
    if q >= len(fr) or na_tipo(q):
        continue
    lab = C.rgb2lab(fr[q].astype(np.float32) / 255).reshape(-1, 3)
    tons.append((pc['bloco'], pc['clipe'], pc['tipo'], lab[:, 0].mean(), lab[:, 1].mean(), lab[:, 2].mean(), np.percentile(lab[:, 0], 98)))
Ls = np.array([t[3] for t in tons])
med = np.median(Ls)
for t in tons:
    marca = '  <-- FORA DO TOM' if (abs(t[3] - med) > 14 or t[6] > 92) and t[0] != 'hook' else ''   # gancho: degrade escuro do titulo
    print('%-5s %-7s %-6s L %5.1f a %5.1f b %5.1f altos %5.1f%s' % (t + (marca,)))
    if marca:
        problemas.append(f'{t[0]} {t[1]} fora do tom (L {t[3]:.0f}, altos {t[6]:.0f})')
print('espalhamento de L entre planos: desvio %.1f (mediana %.1f)' % (Ls.std(), med))

# 4) quadros repetidos
rep = []
for pc in edl['pecas']:
    if pc['tipo'] in ('card', 'fim'):
        continue
    for q in range(pc['tl'] + 1, pc['tl'] + pc['quadros']):
        if not na_tipo(q) and np.abs(fr[q].astype(np.int16) - fr[q - 1]).mean() < 0.25:
            rep.append((round(q / FPS, 2), pc['bloco'], pc['clipe']))
print('\n== quadros repetidos:', len(rep), rep[:10])
if rep:
    problemas.append(f'{len(rep)} quadros repetidos')

# 5) audio
o = subprocess.run(['ffmpeg', '-nostats', '-i', V, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('== audio: I', re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1], 'LUFS | pico', re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1], 'dBFS')

# 6) folhas: emendas e varredura
fnt = fonte_qa(14)
_an = {pc['tl'] + pc['quadros']: pc for pc in edl['pecas']}   # a ilustracao segue de um bloco pro outro: ali nao tem corte
cortes = sorted(set(pc['tl'] for pc in edl['pecas'] if pc['tl'] > 0 and not (pc['tipo'] == 'arte' and _an.get(pc['tl'], {}).get('tipo') == 'arte')))
for fi in range(0, len(cortes), 8):
    g = cortes[fi:fi + 8]
    folha = Image.new('RGB', (w * 4, (h + 18) * len(g)), (0, 0, 0))
    for r, c in enumerate(g):
        for j, q in enumerate((c - 2, c - 1, c, c + 1)):
            if 0 <= q < len(fr):
                folha.paste(Image.fromarray(fr[q]), (j * w, r * (h + 18) + 18))
        pc = [x for x in edl['pecas'] if x['tl'] == c][0]
        ImageDraw.Draw(folha).text((4, r * (h + 18) + 2), f'{c / FPS:6.2f}s -> {pc["bloco"]} {pc["tipo"]} {pc["clipe"]}', fill=(255, 220, 0), font=fnt)
    folha.save(f'{E}/verify/rev_emendas_{fi // 8 + 1}.jpg', quality=80)
qs = list(range(0, len(fr), int(round(2 * FPS))))
cols = 12
sw, sh = 135, 240
var = Image.new('RGB', (sw * cols, (sh + 16) * ((len(qs) + cols - 1) // cols)), (0, 0, 0))
for k, q in enumerate(qs):
    im = Image.fromarray(fr[q]).resize((sw, sh))
    x, y = (k % cols) * sw, (k // cols) * (sh + 16)
    var.paste(im, (x, y + 16))
    ImageDraw.Draw(var).text((x + 3, y + 1), f'{q / FPS:.0f}s', fill=(255, 220, 0), font=fnt)
var.save(f'{E}/verify/rev_varredura.jpg', quality=82)

# 7) quadro parado (freezedetect): so o fim (logo) pode ficar parado
o = subprocess.run(['ffmpeg', '-nostats', '-i', V, '-vf', 'freezedetect=n=0.002:d=0.4', '-map', '0:v', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
fz = re.findall(r'freeze_start: ([\d.]+)', o)
fim0 = [b for b in B if b['tipo'] == 'fim'][0]['ini'] / FPS
print('\n== freezedetect:', fz)
for t in fz:
    if float(t) < fim0 - 0.1 and not na_tipo(int(float(t) * FPS) + 1):   # tipografia: fundo desfocado quase parado de proposito
        problemas.append(f'quadro parado em {float(t):.2f} s')

# 8) area segura do Reels: folha com as zonas proibidas pintadas (texto nenhum ali)
seg = Image.new('RGB', (sw * cols, (sh + 16) * ((len(qs) + cols - 1) // cols)), (0, 0, 0))
for k, q in enumerate(qs):
    im = Image.fromarray(fr[q]).resize((sw, sh)).convert('RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle([0, int(1536 / 1920 * sh), sw, sh], fill=(255, 0, 0, 70))
    d.rectangle([int(930 / 1080 * sw), int(950 / 1920 * sh), sw, int(1536 / 1920 * sh)], fill=(255, 0, 0, 70))
    im = Image.alpha_composite(im, ov).convert('RGB')
    x, y = (k % cols) * sw, (k // cols) * (sh + 16)
    seg.paste(im, (x, y + 16))
    ImageDraw.Draw(seg).text((x + 3, y + 1), f'{q / FPS:.0f}s', fill=(255, 220, 0), font=fnt)
seg.save(f'{E}/verify/rev_area_segura.jpg', quality=82)

print('\n== PROBLEMAS:', len(problemas))
for x in problemas:
    print(' -', x)
