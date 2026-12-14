# -*- coding: utf-8 -*-
"""Trava a camera da fachada (C0067 foi feita na mao e passeia 30-45 px em 1-2 s; o cliente pediu a fachada sem tremer).
Rastreia a fachada (pontos fora do vidro da porta, onde passam carros) e calcula, para cada quadro, a transformacao
(translacao + giro + escala) ate o quadro de referencia da peca. Depois renderiza a peca com o recorte acompanhando
esse movimento, em subpixel, a partir do 4K: a fachada fica parada como num tripe.
Uso: estabiliza.py i [i ...]  (indices das pecas; ja grava TMP/pecas/NNN.mov)"""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from linha import E, TMP, FPS, fonte

SW, SH = 2160, 3840          # quadro da Sony ja girado (transpose=2)
W, H = 1080, 1920
REF = {'C0067': 0.5}         # referencia: quadro do meio da peca (o enquadramento que foi conferido na grade)


def decodifica(p, fmt, escala=1):
    """gera os quadros da peca (mesma entrada exata do pecas.py), girados, em fmt (gray ou rgb48le)"""
    k = int(p['ent'] * FPS + 1e-6)
    w, h = SW // escala, SH // escala
    vf = 'transpose=2' + (f',scale={w}:{h}:flags=area' if escala != 1 else '')
    vf += ',scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=' + fmt
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{k / FPS:.4f}', '-i', fonte(p['clipe']), '-frames:v', str(p['quadros']),
           '-vf', vf, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-']
    bpp = {'gray': 1, 'rgb48le': 6}[fmt]
    dec = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    sz = w * h * bpp
    while True:
        raw = dec.stdout.read(sz)
        if len(raw) < sz:
            break
        if fmt == 'gray':
            yield np.frombuffer(raw, np.uint8).reshape(h, w)
        else:
            yield np.frombuffer(raw, np.uint16).reshape(h, w, 3)
    dec.wait()


def rastreia(p):
    """lista de matrizes 2x3 (coordenadas 4K): quadro k -> quadro de referencia"""
    g = list(decodifica(p, 'gray', escala=2))
    n = len(g)
    r = int(n * REF.get(p['clipe'], 0.5))
    x0, y0 = p['recorte'][2] // 2, p['recorte'][3] // 2
    mask = np.zeros_like(g[r])
    mask[y0 - 40:y0 + p['recorte'][1] // 2, max(0, x0 - 40):500] = 255      # parede da esquerda (placas, respiro) e placa
    mask[y0 - 40:860, max(0, x0 - 40):x0 + p['recorte'][0] // 2] = 255       # letreiro e marquise
    pts = cv2.goodFeaturesToTrack(g[r], 600, 0.01, 12, mask=mask, blockSize=9)
    Ms, erros = [], []
    for k in range(n):
        if k == r:
            Ms.append(np.array([[1, 0, 0], [0, 1, 0]], np.float64)); erros.append(0.0)
            continue
        nk, st, _ = cv2.calcOpticalFlowPyrLK(g[r], g[k], pts, None, winSize=(41, 41), maxLevel=4,
                                             criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 50, 0.01))
        ok = st.ravel() == 1
        A, inl = cv2.estimateAffinePartial2D(nk[ok], pts[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0, maxIters=4000)
        res = cv2.transform(nk[ok][inl.ravel() == 1], A) - pts[ok][inl.ravel() == 1]
        erros.append(float(np.sqrt((res ** 2).sum(-1)).mean()))
        A[:, 2] *= 2                       # meia resolucao -> 4K
        Ms.append(A)
    return Ms, r, erros


def renderiza(i, p, Ms):
    w, h, cx, cy = p['recorte']
    s = w / W
    lut = f'{TMP}/luts/{i:03d}.cube'
    out = f'{TMP}/pecas/{i:03d}_est.mov'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}',
                            '-r', '30000/1001', '-i', '-', '-vf',
                            f'format=gbrp10le,lut3d=file={lut}:interp=tetrahedral,'
                            'scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv422p10le',
                            '-c:v', 'prores_ks', '-profile:v', '1', '-vendor', 'apl0', '-pix_fmt', 'yuv422p10le',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                            '-an', out], stdin=subprocess.PIPE)
    for k, fr in enumerate(decodifica(p, 'rgb48le')):
        # saida (u,v) -> ponto no quadro de referencia (recorte) -> ponto no quadro k (inversa de k->ref)
        A = np.vstack([Ms[k], [0, 0, 1]])
        Ainv = np.linalg.inv(A)
        Sref = np.array([[s, 0, cx], [0, s, cy], [0, 0, 1]])
        M = (Ainv @ Sref)[:2]
        # reduz antes (sem serrilhado) e desloca em subpixel com lanczos
        pequeno = cv2.resize(fr, (round(SW / s), round(SH / s)), interpolation=cv2.INTER_AREA)
        fx, fy = pequeno.shape[1] / SW, pequeno.shape[0] / SH
        Mp = np.diag([fx, fy]) @ M
        q = cv2.warpAffine(pequeno, Mp, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
        enc.stdin.write(np.ascontiguousarray(q).tobytes())
    enc.stdin.close()
    enc.wait()
    q = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                        'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip()
    assert int(q) == p['quadros'], (i, q, p['quadros'])
    os.replace(out, f'{TMP}/pecas/{i:03d}.mov')
    return int(q)


def faz(i, p):
    Ms, r, erros = rastreia(p)
    mov = [(float(M[0, 2]), float(M[1, 2]), float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), float(np.hypot(M[0, 0], M[1, 0])))
           for M in Ms]
    json.dump(dict(ref=r, mov=mov, erro=erros), open(f'{TMP}/retoque/estab_{i:03d}.json', 'w'))
    q = renderiza(i, p, Ms)
    m = np.array(mov)
    print('%03d %s ref %d | desloc. ate %.1f x %.1f px (4K), giro ate %.2f graus, escala %.4f-%.4f | erro do rastreio %.2f px | %d quadros'
          % (i, p['clipe'], r, np.abs(m[:, 0]).max(), np.abs(m[:, 1]).max(), np.abs(m[:, 2]).max(), m[:, 3].min(), m[:, 3].max(),
             max(erros), q))


if __name__ == '__main__':
    edl = json.load(open(f'{E}/edl.json'))
    for a in sys.argv[1:]:
        i = int(a)
        faz(i, edl['pecas'][i])
