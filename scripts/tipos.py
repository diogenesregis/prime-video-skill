# -*- coding: utf-8 -*-
"""Tempo de cada palavra das tipografias (compoe.TIPOS): palavra do Whisper por bloco (palavras.json) presa no ataque de
silaba mais perto na voz do video (subida >= 6 dB), gravada no tempo da FONTE (vale para qualquer velocidade).
Saida: tipos_fonte.json. Rodar depois do audio.py (usa TMP/voz.wav)."""
import json, os, re, subprocess, sys, unicodedata
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP, FPS

SR = 16000


def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in w if unicodedata.category(c) != 'Mn'))


x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{TMP}/voz.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True).stdout, np.float32)
n = len(x) // 160
db = 20 * np.log10(np.sqrt(np.mean(x[:n * 160].reshape(n, 160) ** 2, axis=1)) + 1e-9)
dbs = np.convolve(db, np.ones(3) / 3, 'same')


def ataques(a, b):
    out = []
    for i in range(max(1, int(a * 100)), min(n - 7, int(b * 100))):
        if dbs[i] <= dbs[i - 1] and dbs[i] <= dbs[i + 1]:
            pico = dbs[i + 1:i + 7].max()
            if pico - dbs[i] >= 6 and pico > -26:
                alvo = dbs[i] + (pico - dbs[i]) / 2
                j = i + 1
                while j < i + 7 and dbs[j] < alvo:
                    j += 1
                out.append(j * 0.01)
    return sorted(set(out))


edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))
PAL = json.load(open(f'{E}/palavras.json', encoding='utf-8'))
import projeto as P
_M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tempos_palavras.json')
MARCAS = json.load(open(_M, encoding='utf-8')) if os.path.exists(_M) else {}   # lidas no espectrograma: ja sao o ataque


class CP:
    TIPOS = P.TIPOS
res = []
for T in CP.TIPOS:
    toks = [norm(t.strip('*').replace('|', '')) for ln in T['linhas'] for t in ln.split()]
    ws = [w + [bid] for bid in T['blocos'] for w in PAL[bid]]
    nw = [norm(w[0]) for w in ws]
    ini = next(i for i in range(len(nw) - len(toks) + 1) if nw[i:i + len(toks)] == toks)
    sel = ws[ini:ini + len(toks)]
    at = ataques(sel[0][1] - 0.4, sel[-1][2] + 0.3)
    final, ult = [], 0
    for w in sel:
        cand = [t for t in at if abs(t - w[1]) <= 0.10 and t > ult + 0.05]   # so prende se o ataque estiver a 100 ms
        if w[3] in MARCAS:
            cand = []
        t = min(cand, key=lambda t: abs(t - w[1])) if cand else w[1]
        final.append(t)
        ult = t
    def p_src(t, bid):
        b = [x for x in edl['blocos'] if x['id'] == bid][0]
        return round(b['a'][1] + (t - b['ini'] / FPS) * b['vel'], 3)
    fb = [x for x in edl['blocos'] if x['id'] == sel[-1][3]][0]['a'][2] + 0.049   # o Whisper as vezes poe o fim da ultima palavra depois do bloco
    res.append(dict(inicio=[p_src(t, w[3]) for t, w in zip(final, sel)], fim=min(p_src(sel[-1][2], sel[-1][3]), fb)))
    print(' / '.join(T['linhas']))
    print('   whisper :', [round(w[1], 2) for w in sel])
    print('   ataque  :', [round(t, 2) for t in final], 'fim %.2f' % sel[-1][2])
json.dump(res, open(f'{E}/tipos_fonte.json', 'w', encoding='utf-8'), indent=1)
