# -*- coding: utf-8 -*-
"""Uma LUT por plano para o video inteiro ter o MESMO TOM do documentario do Bierley (aprovado): a referencia sao quadros
da entrevista dele no video final (verify/ref_bierley.npy, sem a faixa da legenda). Ele (C0010/C0011) recebe a cor de
documentario (COR) e depois uma LUT por take; cada B-roll recebe a sua. Casa media e desvio de luminancia e o tom (a/b)
em Lab, com forca parcial, e comprime os altos. Saida: TMP/luts/NNN.cube (peca) e TMP/luts/int_<take>.cube"""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP, FPS
from linha import fonte
import projeto as P
from pecas import COR, geo

os.makedirs(f'{TMP}/luts', exist_ok=True)
edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))
w, h = 270, 480


def quadros(p, com_cor=False, n=3):
    src = fonte(p['clipe'])
    dur = p['quadros'] / FPS
    out = []
    for k in range(n):
        t = p['ent'] + dur * (k + 0.5) / n
        vf = (f"{geo(p)},scale={w}:{h}:flags=area:in_color_matrix=bt709:out_color_matrix=bt709,format=gbrp"
              + (f',{COR}' if com_cor else '') + ',format=rgb24')
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-vf', vf,
                              '-f', 'rawvideo', '-'], capture_output=True).stdout
        if len(raw) == w * h * 3:
            out.append(np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32) / 255)
    return out


# ---- sRGB <-> Lab (D65) ----
M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
MI = np.linalg.inv(M)
WP = np.array([0.95047, 1.0, 1.08883])


def rgb2lab(rgb):
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    xyz = c @ M.T / WP
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def lab2rgb(lab):
    fy = (lab[..., 0] + 16) / 116
    fx = fy + lab[..., 1] / 500
    fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * WP
    c = xyz @ MI.T
    c = np.clip(c, 0, None)
    return np.clip(np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055), 0, 1)


def stats(fr):
    lab = rgb2lab(np.concatenate([f.reshape(-1, 3) for f in fr]))
    L, a, b = lab[:, 0], lab[:, 1], lab[:, 2]
    return dict(mL=float(L.mean()), sL=float(L.std()), ma=float(a.mean()), mb=float(b.mean()),
                C=float(np.sqrt(a ** 2 + b ** 2).mean()), p98=float(np.percentile(L, 98)))


def joelho(L, k=76.0, wd=28.0):  # k: onde comeca a compressao dos altos
    x = np.maximum(L - k, 0)
    return np.where(L > k, k + x / (1 + x / wd), L)


# ele (entrevista): a sala dele e clara (camisa e parede brancas) e a do Bierley e escura (camisa azul); casar a media inteira
# deixaria tudo cinza. Entao so o JEITO da cor (tom, contraste, saturacao) vem do Bierley, com a exposicao puxada so em parte.
PERFIL = dict(forca_L=None, razao=(0.82, 1.2), ab=0.75, joelho=76.0)
PERFIL_INT = dict(forca_L=0.30, razao=(0.90, 1.05), ab=0.60, joelho=86.0)


def transforma(lab, s, r, perfil=None):
    P = perfil or PERFIL
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    razao = np.clip(r['sL'] / s['sL'], *P['razao'])
    forca = P['forca_L'] if P['forca_L'] is not None else (0.8 if s['mL'] > r['mL'] else 0.45)  # clarear plano escuro com cuidado
    mL = s['mL'] + forca * (r['mL'] - s['mL'])
    L2 = mL + (L - s['mL']) * razao
    o = mL - s['mL'] * razao                        # onde o preto (L=0) iria parar
    L2 = L2 - o * (1 - L / 100.0) ** 2              # ancora o preto no preto
    L2 = joelho(L2, k=P['joelho'])
    a2 = a + P['ab'] * (r['ma'] - s['ma'])
    b2 = b + P['ab'] * (r['mb'] - s['mb'])
    sat = np.clip(r['C'] / max(s['C'], 1e-3), 0.8, 1.12)
    return np.stack([np.clip(L2, 0, 100), a2 * sat, b2 * sat], -1)


def clareia(lab, gama):
    """levanta a exposicao de um plano escuro demais (projeto.CLAREIA), sem mexer no preto nem no branco"""
    if gama != 1.0:
        lab[..., 0] = 100 * (np.clip(lab[..., 0], 0, 100) / 100) ** (1 / gama)
    return lab


def neutraliza(lab, ab):
    """tira a dominante so dos claros sem cor (camisa branca lilas), sem tocar na pele nem nas sombras (projeto.NEUTRO)"""
    if ab:
        L, c = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2]); sm = lambda x: x * x * (3 - 2 * x)
        w = sm(np.clip((L - 38) / 27, 0, 1)) * (1 - sm(np.clip((c - 13) / 11, 0, 1)))
        lab[..., 1] += ab[0] * w; lab[..., 2] += ab[1] * w
    return lab


def grava_cube(path, s, r, N=33, perfil=None, gama=1.0, ab=None):
    g = np.linspace(0, 1, N)
    B, G, R = np.meshgrid(g, g, g, indexing='ij')   # R varia mais rapido
    rgb = np.stack([R, G, B], -1).reshape(-1, 3)
    out = lab2rgb(neutraliza(clareia(transforma(rgb2lab(rgb), s, r, perfil), gama), ab))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f'LUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        for v in out:
            f.write('%.6f %.6f %.6f\n' % tuple(v))


def referencia():
    """o JEITO da cor do documentario do Bierley (aprovado): media e desvio de L, tom a/b, croma e altos, medidos nos
    quadros da entrevista dele no video final (sem a faixa da legenda)"""
    return json.load(open(f'{E}/ref_cor_bierley.json', encoding='utf-8'))


if __name__ == '__main__':
    pecas = edl['pecas']
    ref = referencia()
    linhas = ['referencia (entrevista do Bierley no video aprovado): L %.1f +-%.1f | a %.1f b %.1f | croma %.1f | altos(p98) %.1f'
              % (ref['mL'], ref['sL'], ref['ma'], ref['mb'], ref['C'], ref['p98'])]
    # ele: cor de documentario + LUT por take (jeito da cor do Bierley)
    ref_int = []
    for take in sorted({p['clipe'] for p in pecas if p['tipo'] == 'int'}):
        fr = []
        for p in [p for p in pecas if p['tipo'] == 'int' and p['clipe'] == take]:
            fr += quadros(p, com_cor=True, n=1)
        s = stats(fr)
        grava_cube(f'{TMP}/luts/int_{take}.cube', s, ref, perfil=PERFIL_INT)
        graduados = [lab2rgb(transforma(rgb2lab(f), s, ref, PERFIL_INT)) for f in fr]
        d = stats(graduados)
        ref_int.extend(graduados)
        linhas.append('int %-6s antes L %5.1f +-%4.1f a %5.1f b %5.1f p98 %5.1f  ->  depois L %5.1f +-%4.1f a %5.1f b %5.1f p98 %5.1f'
                      % (take, s['mL'], s['sL'], s['ma'], s['mb'], s['p98'], d['mL'], d['sL'], d['ma'], d['mb'], d['p98']))
    ref = stats(ref_int)   # B-roll casa com ele ja graduado (mesmo criterio do documentario do Bierley)
    linhas.append('referencia dos B-rolls (ele graduado): L %.1f +-%.1f | a %.1f b %.1f | croma %.1f | altos(p98) %.1f'
                  % (ref['mL'], ref['sL'], ref['ma'], ref['mb'], ref['C'], ref['p98']))
    so = [int(x) for x in sys.argv[sys.argv.index('--so') + 1].split(',')] if '--so' in sys.argv else None
    for i, p in enumerate(pecas):
        if p['tipo'] not in ('br', 'stock') or (so is not None and i not in so):
            continue
        fr = quadros(p)
        s = stats(fr)
        gama = getattr(P, 'CLAREIA', {}).get(p['clipe'], 1.0)
        grava_cube(f'{TMP}/luts/{i:03d}.cube', s, ref, gama=gama, ab=getattr(P, 'NEUTRO', {}).get(p['clipe']))
        depois = stats([lab2rgb(clareia(transforma(rgb2lab(f), s, ref), gama)) for f in fr])
        linhas.append('%03d %-6s %-7s antes L %5.1f +-%4.1f a %5.1f b %5.1f p98 %5.1f  ->  depois L %5.1f +-%4.1f a %5.1f b %5.1f p98 %5.1f'
                      % (i, p['bloco'], p['clipe'], s['mL'], s['sL'], s['ma'], s['mb'], s['p98'],
                         depois['mL'], depois['sL'], depois['ma'], depois['mb'], depois['p98']))
    open(f'{E}/verify/cor_estatisticas.txt', 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
    print('\n'.join(linhas))
