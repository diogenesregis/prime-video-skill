# -*- coding: utf-8 -*-
"""Whisper em cada bloco de fala (tempo de palavra mais firme que no take inteiro) contra o texto esperado (verbatim).
Mostra se algum corte comeu palavra e grava as palavras no tempo do VIDEO -> palavras.json. Uso: python src/palavras.py"""
import json, os, re, subprocess, sys, difflib, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, FPS, transcreve
import projeto as P

ESPERADO = {f['id']: f['texto'] for f in json.load(open(f'{E}/frases.json', encoding='utf-8'))}
ESPERADO.update(P.ESPERADO)


def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in w if unicodedata.category(c) != 'Mn'))


def main():
    edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))
    res = {}
    for b in edl['blocos']:
        if b['tipo'] != 'fala':
            continue
        clip, a0, a1 = b['a']
        vel = b.get('vel', 1.0)
        a1 = a0 + b['n'] / FPS * vel
        tmp = f'{E}/audio/_bloco.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a0:.4f}', '-to', f'{a1:.4f}', '-i', f'{E}/audio/{clip}_48k.wav',
                        '-ac', '1', '-ar', '16000', tmp], check=True)
        ws, _ = transcreve(tmp)
        esp = ESPERADO[b['id']].split()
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
        t0 = b['ini'] / FPS
        res[b['id']] = [[w, round(t0 + s / vel, 3), round(t0 + e / vel, 3)] for w, (s, e) in zip(esp, tempos)]
    json.dump(res, open(f'{E}/palavras.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
