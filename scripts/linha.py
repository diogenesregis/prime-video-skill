# -*- coding: utf-8 -*-
"""Motor da linha do tempo (1080x1920, 29,97 qps): le src/projeto.py e frases.json e grava edl.json com blocos,
pecas de video (cada plano) e pecas de audio. Uso: python src/linha.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP, FPS
import projeto as P

CARDS = P.CARDS


def fonte(clipe):
    """arquivo de cada clipe: take de fala, banco (stock) ou B-roll da sede"""
    if clipe in P.TAKES:
        return os.path.join(P.PASTA, P.TAKES[clipe])
    if clipe in P.STOCK:
        return os.path.join(E, P.STOCK[clipe])
    return os.path.join(P.PASTA, P.BROLLS, f'{clipe}.MP4')


def _frases():
    f = f'{E}/frases.json'
    return {x['id']: x for x in json.load(open(f, encoding='utf-8'))} if os.path.exists(f) else {}


def faixa(b, FR):
    a = b['a']
    if isinstance(a, str) and a.startswith('frase:'):
        x = FR[a.split(':', 1)[1]]
        return (x['clipe'], round(x['ini'] - P.PRE, 3), round(x['fim'] + P.POS, 3))
    return tuple(a)


def card_base(cid):
    """tempo de ler duas vezes: 1,6 s + 0,22 s por palavra, entre 3 e 4,2 s"""
    n = len(' '.join(CARDS[cid]).replace('*', '').split())
    return max(3.0, min(4.2, 1.6 + 0.22 * n))


def nq(seg):
    return int(round(seg * FPS))


def monta():
    FR = _frases()
    t = 0
    out, pecas, auds = [], [], []
    for b in P.BLOCOS:
        b = dict(b)
        tipo = b.get('tipo', 'fala')
        b['tipo'] = tipo
        b['ini'] = t
        if tipo == 'fala':
            clip, a0, a1 = faixa(b, FR)
            b['a'] = (clip, a0, a1)
            n = nq((a1 - a0) / P.VEL)
            b['n'] = n
            b['vel'] = P.VEL
            auds.append(dict(bloco=b['id'], clipe=clip, ini=a0, quadros=n, tl=t, vel=P.VEL))
            ant, k0 = a0, 0
            for k, (ate, vis) in enumerate(b['vis']):
                k1 = n if k == len(b['vis']) - 1 else nq((ate - a0) / P.VEL)
                dur = k1 - k0
                if vis[0] == 'int':
                    pecas.append(dict(bloco=b['id'], tipo='int', clipe=clip, enq=vis[1], ent=ant, quadros=dur, tl=t + k0, vel=P.VEL))
                else:
                    pc = dict(bloco=b['id'], tipo=vis[0], clipe=vis[1], enq='L', ent=vis[2], quadros=dur, tl=t + k0)
                    if len(vis) > 3:
                        pc['recorte'] = list(vis[3])
                    pecas.append(pc)
                ant = a0 + k1 / FPS * P.VEL
                k0 = k1
        elif tipo == 'hook':
            n = nq(b['dur'])
            b['n'] = n
            k0 = 0
            for k, (ate, vis) in enumerate(b['vis']):
                k1 = n if k == len(b['vis']) - 1 else nq(ate)
                pc = dict(bloco=b['id'], tipo=vis[0], clipe=vis[1], enq='L', ent=vis[2], quadros=k1 - k0, tl=t + k0)
                if len(vis) > 3:
                    pc['recorte'] = list(vis[3])
                pecas.append(pc)
                k0 = k1
        else:   # card / fim: desenhados no compoe.py
            n = nq(card_base(b['id']) if tipo == 'card' else b['dur'])
            b['n'] = n
            pecas.append(dict(bloco=b['id'], tipo=tipo, clipe=None, enq=None, ent=0, quadros=n, tl=t))
        t += b['n']
        out.append(b)
    return out, pecas, auds, t


if __name__ == '__main__':
    blocos, pecas, auds, total = monta()
    for b in blocos:
        print('%-6s %-5s %7.2f  %5.2f s' % (b['id'], b['tipo'], b['ini'] / FPS, b['n'] / FPS))
    print('total %.2f s; trilha %s' % (total / FPS, P.MUSICA['arquivo']))
    for p in pecas:
        print('   %-6s %-5s %-6s %-2s ent %7.3f  %4d q  tl %.2f' % (p['bloco'], p['tipo'], p['clipe'], p['enq'] or '', p['ent'], p['quadros'], p['tl'] / FPS))
    json.dump(dict(blocos=blocos, pecas=pecas, auds=auds, total=total, musica=P.MUSICA, card_dur={}),
              open(f'{E}/edl.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
