# -*- coding: utf-8 -*-
"""Borra dado em tela filmada com a camera na mao (barra do navegador, nomes, numeros, enderecos). A tela e plana: acha a homografia quadro a quadro (pontos + fluxo optico, corrigido contra o quadro de referencia,
sem deriva) e leva a mascara junto. Sai um B-roll novo, ainda DEITADO como o original (o pecas.py gira igual aos outros).
Uso: python src/borra_tela.py ver <cfg>   -> tela retificada em verify/tela_<saida>.jpg, com regua, pra marcar as areas
     python src/borra_tela.py <cfg>       -> grava o clipe borrado e verify/tela_<saida>_conf.jpg
As telas da sede ja marcadas estao em telas_sede.py (c28, c30, c41, c45); tela nova entra em projeto.TELAS[<cfg>], do mesmo jeito:
dict(clipe, t0, dur, ref, saida, planos=[(quad, areas), ...]). Sai em _render/brolls/<saida>.MOV e entra no projeto como ('br', '<saida>', entrada)."""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, TMP, FPS
from linha import fonte
from telas_sede import TELAS as SEDE
import projeto as P

TELAS = dict(SEDE, **getattr(P, 'TELAS', {}))

LW, LH = 1600, 900
W4, H4 = 2160, 3840


def grava_jpg(arq, im):   # o cv2.imwrite nao grava em pasta com acento no Windows
    with open(arq, 'wb') as f:
        f.write(cv2.imencode('.jpg', im, [1, 90])[1].tobytes())


def quadros(clipe, t0, n):
    ent = int(t0 * FPS + 1e-6) / FPS
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{ent:.4f}', '-i', fonte(clipe), '-frames:v', str(n), '-vf',
                          f'{P.GIRO_BROLL},scale=in_color_matrix=bt709:out_range=pc,format=bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    sz = W4 * H4 * 3
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz:
            break
        yield np.frombuffer(b, np.uint8).reshape(H4, W4, 3)
    p.wait()


def cinza(fr):
    return cv2.cvtColor(cv2.resize(fr, (W4 // 2, H4 // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)


LK = dict(winSize=(31, 31), maxLevel=4, criteria=(3, 40, 0.01))


def lk(a, b, pa, pb0=None):
    pb, st, _ = cv2.calcOpticalFlowPyrLK(a, b, pa, None if pb0 is None else pb0.copy(), flags=0 if pb0 is None else cv2.OPTFLOW_USE_INITIAL_FLOW, **LK)
    volta, st2, _ = cv2.calcOpticalFlowPyrLK(b, a, pb, pa.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **LK)
    ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm((volta - pa)[:, 0], axis=1) < 0.7)
    return pb, ok


def segue(gs, iref, quad):
    """homografia referencia -> cada quadro (coordenadas em meia resolucao)"""
    ref = gs[iref]
    m = np.zeros_like(ref)
    cv2.fillConvexPoly(m, np.int32(quad / 2), 255)
    p0 = cv2.goodFeaturesToTrack(ref, 900, 0.004, 7, mask=m)
    Hs = [None] * len(gs)
    Hs[iref] = np.eye(3)
    for passo in (1, -1):
        k = iref + passo
        while 0 <= k < len(gs):
            Ha = Hs[k - passo]
            pa = cv2.perspectiveTransform(p0, Ha).astype(np.float32)
            pb, ok = lk(gs[k - passo], gs[k], pa)
            if ok.sum() < 12:
                sys.exit(f'poucos pontos pra seguir a tela no quadro {k} (tela lisa, fora de foco ou tranco da camera): escolha outro trecho (t0, dur, ref) ou confira o quad')
            H, _ = cv2.findHomography(p0[ok], pb[ok], cv2.RANSAC, 1.5)
            for _ in range(2):   # corrige contra a referencia levada pro quadro (tira a deriva)
                rw = cv2.warpPerspective(ref, H, (ref.shape[1], ref.shape[0]))
                pr = cv2.perspectiveTransform(p0, H).astype(np.float32)
                pc, ok = lk(rw, gs[k], pr)
                H, inl = cv2.findHomography(p0[ok], pc[ok], cv2.RANSAC, 1.0)
            Hs[k] = H
            if k % 20 == 0:
                print('   quadro', k, 'pontos bons', int(inl.sum()), 'de', len(p0), flush=True)
            k += passo
    return Hs


def main():
    ver = sys.argv[1] == 'ver'
    c = TELAS[sys.argv[2] if ver else sys.argv[1]]
    os.makedirs(f'{E}/verify', exist_ok=True)
    planos = [(np.float32(q), a) for q, a in c['planos']]
    Rs = [cv2.getPerspectiveTransform(np.float32([[0, 0], [LW, 0], [LW, LH], [0, LH]]), q) for q, _ in planos]   # tela retificada -> 4K em pe (referencia)
    quad, R = planos[0][0], Rs[0]
    if ver:
        fr = next(quadros(c['clipe'], c['ref'], 1))
        t = cv2.warpPerspective(fr, np.linalg.inv(R), (LW, LH))
        for x in range(0, LW, 100):
            cv2.line(t, (x, 0), (x, LH), (0, 0, 255) if x % 500 == 0 else (200, 200, 0), 1)
            cv2.putText(t, str(x), (x + 2, 12), 0, 0.42, (0, 0, 255), 1)
        for y in range(0, LH, 50):
            cv2.line(t, (0, y), (LW, y), (0, 0, 255) if y % 250 == 0 else (200, 200, 0), 1)
            cv2.putText(t, str(y), (2, y + 12), 0, 0.42, (0, 0, 255), 1)
        grava_jpg(f'{E}/verify/tela_{c["saida"]}.jpg', t)
        print(f'{E}/verify/tela_{c["saida"]}.jpg')
        return
    n = int(round(c['dur'] * FPS))
    gs = [cinza(f) for f in quadros(c['clipe'], c['t0'], n)]
    n = len(gs)
    iref = int(c['ref'] * FPS + 1e-6) - int(c['t0'] * FPS + 1e-6)
    HP = [segue(gs, iref, q) for q, _ in planos]
    Hs = HP[0]
    D = np.diag([2.0, 2.0, 1.0])
    # uma mascara por sigma, na tela retificada, com borda suave
    masc = {}
    for ip, (_, areas) in enumerate(planos):
        for x0, y0, x1, y1, s in areas:
            m = masc.setdefault((ip, s), np.zeros((LH, LW), np.uint8))
            cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 255, -1)
    masc = {ks: cv2.GaussianBlur(m, (0, 0), 2.2) for ks, m in masc.items()}
    out = c.get('destino') or f'{TMP}/brolls/{c["saida"]}.MOV'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W4}x{H4}', '-r', '30000/1001', '-i', '-',
                            '-vf', 'transpose=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le', '-c:v', 'prores_ks', '-profile:v', '3',
                            '-vendor', 'apl0', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', out],
                           stdin=subprocess.PIPE)
    amostras = []
    for k, fr in enumerate(quadros(c['clipe'], c['t0'], n)):
        f = fr.astype(np.float32)
        for (ip, s), m in masc.items():
            T = D @ HP[ip][k] @ np.linalg.inv(D) @ Rs[ip]
            mm = cv2.warpPerspective(m, T, (W4, H4), flags=cv2.INTER_LINEAR)
            ys, xs = np.nonzero(mm)
            if not len(ys):
                continue
            y0, y1, x0, x1 = max(0, ys.min() - 60), min(H4, ys.max() + 60), max(0, xs.min() - 60), min(W4, xs.max() + 60)
            sub = f[y0:y1, x0:x1]
            bl = cv2.GaussianBlur(sub, (0, 0), s)
            a = (mm[y0:y1, x0:x1].astype(np.float32) / 255)[..., None]
            f[y0:y1, x0:x1] = sub * (1 - a) + bl * a
        o = np.clip(f + 0.5, 0, 255).astype(np.uint8)
        enc.stdin.write(o.tobytes())
        if k in (0, n // 4, n // 2, 3 * n // 4, n - 1):
            q = cv2.perspectiveTransform(quad[None], D @ Hs[k] @ np.linalg.inv(D))[0]
            x0, y0 = np.maximum(q.min(0) - 60, 0).astype(int)
            x1, y1 = np.minimum(q.max(0) + 60, [W4, H4]).astype(int)
            z = o[y0:y1, x0:x1]
            amostras.append(cv2.resize(z, (900, int(900 * z.shape[0] / z.shape[1])), interpolation=cv2.INTER_AREA))
    enc.stdin.close()
    enc.wait()
    h = max(a.shape[0] for a in amostras)
    fol = np.zeros((h * ((len(amostras) + 1) // 2), 1800, 3), np.uint8)
    for i, a in enumerate(amostras):
        fol[(i // 2) * h:(i // 2) * h + a.shape[0], (i % 2) * 900:(i % 2) * 900 + 900] = a
    grava_jpg(f'{E}/verify/tela_{c["saida"]}_conf.jpg', fol)
    mov = [cv2.perspectiveTransform(quad[None] / 2, H)[0].mean(0) * 2 for H in Hs]
    print(out, n, 'quadros; deslocamento da tela', np.round(np.ptp(mov, axis=0)), 'px do 4K')


if __name__ == '__main__':
    main()
