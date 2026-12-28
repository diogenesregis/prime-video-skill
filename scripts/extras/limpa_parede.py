# -*- coding: utf-8 -*-
"""Tira da borda do quadro um objeto desfocado em cima de parede lisa (aqui, a armacao dos oculos por cima do ombro no C0030; coordenadas dele).
A area vira parede: copia espelhada do pedaco limpo ao lado (com o grao de verdade), corrigida pela luz da parede. O limite de baixo e a
tampa do notebook, achada em cada quadro. Uso: python src/extras/limpa_parede.py entrada.mov saida.mov [medir]"""
import subprocess, sys
import numpy as np, cv2
W, H = 2160, 3840
X0, X1, Y0, PENA = 1440, 2000, 640, 90   # comeco da area (px do 4K em pe), fim, topo e transicao


def quadros(f):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'transpose=2', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def tampa(fr):
    """reta y = m x + b do alto da tampa (moldura escura logo abaixo da parede), medida na parte sem oculos"""
    xs = np.arange(700, 1420, 12); g = fr[800:1700, 700:1420].astype(np.float32).mean(2)[:, ::12]; g = cv2.GaussianBlur(g, (1, 5), 0)
    ys = np.array([800 + int(np.argmax(g[:, i] < 62)) if (g[:, i] < 62).any() else -1 for i in range(len(xs))]); ok = ys > 0
    m, b = np.polyfit(xs[ok], ys[ok], 1)
    for _ in range(3):
        r = np.abs(ys - (m * xs + b)); k = ok & (r < 6); m, b = np.polyfit(xs[k], ys[k], 1)
    return m, b


def main():
    ent, sai = sys.argv[1:3]; medir = 'medir' in sys.argv; enc = None; ant = None
    if not medir:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30000/1001', '-i', '-',
                                '-vf', 'transpose=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le', '-c:v', 'prores_ks', '-profile:v', '3', '-vendor', 'apl0',
                                '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', sai], stdin=subprocess.PIPE)
    for k, fr in enumerate(quadros(ent)):
        m, b = tampa(fr)
        if medir:
            y = m * 1400 + b; print('%.2f s  tampa y %.0f  %s' % (k * 1001 / 30000, y, '' if ant is None else '%+.1f' % (y - ant))); ant = y; continue
        n = X1 - X0; f = fr.astype(np.float32); yy, xx = np.mgrid[Y0:1700, X0 - n:X1].astype(np.float32); a = f[Y0:1700, X0 - n:X1]
        lim = m * xx + b - 24                                  # acima do fio claro da tampa
        limpo = (xx < X0) & (yy < lim - 6)
        A = np.stack([np.ones(limpo.sum()), xx[limpo] / 1000, yy[limpo] / 1000], 1)[::37]
        esp = a[:, :n][:, ::-1]                                # espelho do lado limpo
        novo = a.copy()
        for c in range(3):
            q = np.linalg.lstsq(A, a[..., c][limpo][::37], rcond=None)[0]; plano = q[0] + q[1] * xx / 1000 + q[2] * yy / 1000
            novo[:, n:, c] = esp[..., c] - plano[:, :n][:, ::-1] + plano[:, n:]
        al = np.clip((xx - X0) / PENA, 0, 1); al = al * al * (3 - 2 * al) * np.clip((lim - yy) / 5, 0, 1) * np.clip((yy - Y0) / 60, 0, 1)
        f[Y0:1700, X0 - n:X1] = a * (1 - al[..., None]) + novo * al[..., None]
        enc.stdin.write(np.clip(f + .5, 0, 255).astype(np.uint8).tobytes())
    if enc:
        enc.stdin.close(); enc.wait(); print('ok', k + 1, 'quadros')


if __name__ == '__main__':
    main()
