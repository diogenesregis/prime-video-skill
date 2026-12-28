# -*- coding: utf-8 -*-
"""Whisper em cada bloco de fala (tempo de palavra mais firme que no take inteiro) contra o texto esperado (verbatim).
Mostra se algum corte comeu palavra e grava as palavras no tempo do VIDEO -> palavras.json.
Uso: python src/palavras.py                     todos os blocos (python com Whisper)
     python src/palavras.py --marcas s7 s10     cria src/tempos_palavras.json com os tempos de agora destes blocos, pra corrigir no espectrograma
     python src/palavras.py --so-marcas s7 s10  aplica a tabela corrigida nestes blocos, sem rodar o Whisper de novo"""
import json, os, re, subprocess, sys, difflib, unicodedata, wave
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, FPS, transcreve
import projeto as P

ESPERADO = {f['id']: f['texto'] for f in json.load(open(f'{E}/frases.json', encoding='utf-8'))}
ESPERADO.update(P.ESPERADO)


# inicio de cada palavra lido no espectrograma (tempo da FONTE), por bloco: manda no Whisper, que puxa pra dentro da pausa a palavra
# que vem depois dela (ja deu 0,6 s) e faz letreiro e legenda entrarem antes da voz
_M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tempos_palavras.json')
MARCAS = json.load(open(_M, encoding='utf-8')) if os.path.exists(_M) else {}


def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in w if unicodedata.category(c) != 'Mn'))


def no_som(tempos, esp, wav):
    """O Whisper adianta a palavra que vem depois da pausa da virgula (ate 0,4 s) e a legenda trocava antes da hora.
    Aqui ela passa a comecar quando a voz volta de verdade; dentro da frase corrida vale o tempo do Whisper."""
    with wave.open(wav) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = np.concatenate([x[:1], x[1:] - .9 * x[:-1]])          # realca o "s" e o "f", que senao parecem silencio
    h = sr // 100; n = (len(x) - 2 * h) // h
    e = np.array([20 * np.log10(np.sqrt((x[i * h:(i + 2) * h] ** 2).mean()) + 1e-6) for i in range(n)])
    mudo = e < np.percentile(e, 95) - 33
    vaos, i = [], 0
    while i < n:                                              # silencios de 0,18 s ou mais (menos que isso e consoante fechada)
        j = i
        while j < n and mudo[j]: j += 1
        if j - i >= 18 and j < n: vaos.append((i / 100, j / 100))
        i = max(j, i + 1)
    t = [list(q) for q in tempos]
    for z in range(1, len(esp)):
        minimo = .04 + .018 * len(norm(esp[z - 1]))
        if esp[z - 1][-1] in ',.;:!?':
            v = [g for g in vaos if g[0] > t[z - 1][0] + minimo and t[z][0] - .1 < g[1] < t[z][0] + .75]
            if v:
                if v[0][1] - t[z][0] > .1: print('       %-14s a voz volta %+.2f s depois' % (esp[z], v[0][1] - t[z][0]))
                t[z - 1][1] = max(t[z - 1][0] + minimo, v[0][0]); t[z][0] = v[0][1]
        if t[z][0] < t[z - 1][0] + minimo: t[z][0] = t[z - 1][0] + minimo
        t[z][1] = max(t[z][1], t[z][0] + .05)
    return [tuple(q) for q in t]


def na_marca(marcas, esp, wav, dur):
    """comeco = marca; fim = quando a voz some por 0,12 s, ou o comeco da palavra seguinte"""
    with wave.open(wav) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = np.concatenate([x[:1], x[1:] - .9 * x[:-1]]); h = sr // 100; n = (len(x) - 2 * h) // h
    e = np.array([20 * np.log10(np.sqrt((x[i * h:(i + 2) * h] ** 2).mean()) + 1e-6) for i in range(n)])
    mudo = e < np.percentile(e, 95) - 30
    out = []
    for k, a in enumerate(marcas):
        prox = marcas[k + 1] if k + 1 < len(marcas) else dur
        i, f = int((a + .04 + .018 * len(norm(esp[k]))) * 100), prox
        while i + 12 <= n and i / 100 < prox:
            if mudo[i:i + 12].all():
                f = i / 100; break
            i += 1
        out.append((a, max(a + .05, min(f, prox))))
    return out


def cria_marcas(edl, quais):
    """tempos de agora (no tempo da FONTE) como ponto de partida da tabela lida no espectrograma"""
    pal = json.load(open(f'{E}/palavras.json', encoding='utf-8')); m = dict(MARCAS)
    for b in edl['blocos']:
        if b['id'] in quais:
            m[b['id']] = [round(b['a'][1] + (w[1] - b['ini'] / FPS) * b.get('vel', 1.0), 3) for w in pal[b['id']]]
            print(b['id'], ' '.join('%s=%.2f' % (w[0], t) for w, t in zip(pal[b['id']], m[b['id']])))
    with open(_M, 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join(' %s: %s' % (json.dumps(k), json.dumps(v)) for k, v in m.items()) + '\n}\n')
    print('corrija em', _M)


def main():
    edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))
    quais = [x for x in sys.argv[1:] if not x.startswith('--')]
    if '--marcas' in sys.argv:
        return cria_marcas(edl, quais)
    so = '--so-marcas' in sys.argv
    res = json.load(open(f'{E}/palavras.json', encoding='utf-8')) if so else {}
    for b in edl['blocos']:
        if b['tipo'] != 'fala' or (so and b['id'] not in quais):
            continue
        clip, a0, a1 = b['a']
        vel = b.get('vel', 1.0)
        a1 = a0 + b['n'] / FPS * vel
        tmp = f'{E}/audio/_bloco.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a0:.4f}', '-to', f'{a1:.4f}', '-i', f'{E}/audio/{clip}_48k.wav',
                        '-ac', '1', '-ar', '16000', tmp], check=True)
        esp = ESPERADO[b['id']].split()
        m = MARCAS.get(b['id'])
        if so:
            if not (m and len(m) == len(esp) and a0 - .02 <= m[0] and m[-1] < a1):
                sys.exit('MARCAS de %s nao batem: %d tempos pra %d palavras, entre %.2f e %.2f s' % (b['id'], len(m or []), len(esp), a0, a1))
            t0 = b['ini'] / FPS
            res[b['id']] = [[w, round(t0 + s / vel, 3), round(t0 + e / vel, 3)] for w, (s, e) in zip(esp, na_marca([max(0.0, x - a0) for x in m], esp, tmp, b['n'] / FPS * vel))]
            print(b['id'], 'pela tabela')
            continue
        ws, _ = transcreve(tmp)
        A, B = [norm(w) for w in esp], [norm(w[0]) for w in ws]
        sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        tempos = [None] * len(esp)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    tempos[i1 + k] = (ws[j1 + k][1], ws[j1 + k][2])
        for i in range(len(esp)):   # quem ficou sem tempo: interpola entre os vizinhos
            if tempos[i] is None:
                ant = next((tempos[j][1] for j in range(i - 1, -1, -1) if tempos[j]), 0.0)
                pos = next((tempos[j][0] for j in range(i + 1, len(esp)) if tempos[j]), b['n'] / FPS)
                tempos[i] = (ant, max(ant + 0.05, pos))
        print('%-6s %.2f | %s' % (b['id'], sm.ratio(), ' '.join(w[0] for w in ws)))
        if sm.ratio() < 0.97:
            print('       ESPERADO:', ESPERADO[b['id']])
        if m and len(m) == len(esp) and a0 - .02 <= m[0] and m[-1] < a1:
            tempos = na_marca([max(0.0, x - a0) for x in m], esp, tmp, b['n'] / FPS * vel)
        else:
            if m:
                print('       MARCAS nao batem com o bloco', b['id'], '(texto ou corte mudou): vale o Whisper')
            tempos = no_som(tempos, esp, tmp)
        t0 = b['ini'] / FPS
        res[b['id']] = [[w, round(t0 + s / vel, 3), round(t0 + e / vel, 3)] for w, (s, e) in zip(esp, tempos)]
    json.dump(res, open(f'{E}/palavras.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
