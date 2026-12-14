# -*- coding: utf-8 -*-
"""Re-transcreve a voz final (_render/voz.wav, sem trilha) e compara com as legendas: toda palavra falada tem que estar
na legenda OU numa tipografia, e a legenda entra perto da palavra. Uso: python src/confere_fala.py"""
import json, os, re, subprocess, sys, unicodedata, difflib
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP, transcreve


def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9 ]', ' ', t).split()


subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/voz.wav', '-ac', '1', '-ar', '16000', f'{TMP}/_voz16.wav'], check=True)
ws, _ = transcreve(f'{TMP}/_voz16.wav')
legs = json.load(open(f'{E}/legendas.json', encoding='utf-8'))
txt_leg = norm(' '.join(' '.join(l['linhas']) for l in legs))
txt_voz = norm(' '.join(w for w, _, _ in ws))
sm = difflib.SequenceMatcher(None, txt_leg, txt_voz, autojunk=False)
print('semelhanca legenda x fala do video: %.3f (o que esta so na tipografia aparece como insert)' % sm.ratio())
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != 'equal':
        print('  %-8s legenda: %-40s | falado: %s' % (tag, ' '.join(txt_leg[i1:i2]), ' '.join(txt_voz[j1:j2])))
difs = []
for l in legs:
    p = norm(l['linhas'][0])[0]
    c = [t for w, t, _ in ws if norm(w) and norm(w)[0] == p and abs(t - l['ini']) < 1.5]
    if c:
        difs.append(l['ini'] - min(c, key=lambda x: abs(x - l['ini'])))
if difs:
    print('legenda entra em media %.2f s antes da palavra (pior %.2f / %.2f)' % (-sum(difs) / len(difs), min(difs), max(difs)))
print('obs: "e ai" no fim, em silencio, e alucinacao do Whisper; confira so o que estiver em trecho de fala')
