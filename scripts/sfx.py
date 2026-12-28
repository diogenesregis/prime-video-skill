# -*- coding: utf-8 -*-
"""v3: momentos dos efeitos sonoros (pico do som no instante): whoosh rapido em cada corte de B-roll, whoosh de cinema na
entrada de cada tipografia, pop na palavra grande em azul e no titulo do gancho, impacto grave na batida principal (projeto.BATIDA), ding no logo.
Niveis em dBFS de pico. Saida: sfx.json (lido pelo audio.py). Rodar depois do tipos.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, FPS
import projeto as P
import compoe as CP

CP.prepara()
ev = []
for c in CP.CTX['cortes_br']:
    ev.append(dict(som='whoosh_rapido', t=round(c / FPS, 3), db=-22))
for i, T in enumerate(CP.CTX['tipos']):
    ev.append(dict(som='whoosh_cine', t=round(T['t0'] + 0.05, 3), db=-27, dur=0.9))
    grandes = [it for it in T['itens'] if it['im'].height > 150]
    if grandes and i != P.BATIDA:   # na tipografia da batida quem bate e o impacto
        ev.append(dict(som='pop', t=round(grandes[0]['t'] + 2 / FPS, 3), db=-24))
if any(b['tipo'] == 'hook' for b in CP.BLOCOS):
    ev.append(dict(som='pop', t=round(15 / FPS, 3), db=-24))                 # palavra em azul no titulo do gancho
if CP.CTX.get('t_batida') is not None:
    ev.append(dict(som='impacto', t=round(CP.CTX['t_batida'], 3), db=-13, dur=1.2))
for bloco, gatilho, som, db in getattr(P, 'SONS', []):   # som que ilustra uma palavra (ex.: obturador em "foto")
    w = [w for w in CP.PAL[bloco] if CP._norm(w[0]).startswith(CP._norm(gatilho))][0]
    ev.append(dict(som=som, t=round(w[1] + 0.02, 3), db=db, dur=0.6))
arte = [p for p in CP.edl['pecas'] if p['tipo'] == 'arte']
sons = next((f for f in (f'{E}/ilustra/sons.json', f'{E}/ilustra_sons.json') if os.path.exists(f)), None)
if arte and sons:   # sons da ilustracao (a propria cena manda, no ilustra.py render): tempo contado do 1o quadro dela
    for e in json.load(open(sons, encoding='utf-8')):
        ev.append(dict(e, t=round(arte[0]['tl'] / FPS + e['t'], 3)))
fim = [b for b in CP.BLOCOS if b['tipo'] == 'fim'][0]
ev.append(dict(som='ding', t=round((fim['ini'] + 14) / FPS, 3), db=-20))
ev.sort(key=lambda e: e['t'])
faltam = sorted({e['som'] for e in ev if not os.path.exists(f"{E}/audio/sfx/{e['som']}.mp3")})
if faltam:
    sys.exit('falta em audio/sfx: %s (papel, rasga, obturador e tecla: python src/ilustra.py sons | outros: src/magnific.py efeito)' % ', '.join(faltam))
json.dump(ev, open(f'{E}/sfx.json', 'w', encoding='utf-8'), indent=1)
for e in ev:
    print('%6.2f s  %-14s %d dB' % (e['t'], e['som'], e['db']))
