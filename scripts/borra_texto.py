# -*- coding: utf-8 -*-
"""Tira a leitura de um texto impresso (ex.: ingles num video de banco) sem mexer no resto: acha a tinta fina sobre o papel
claro (fechamento morfologico) e troca so ela por um desfoque do papel, como se o foco fosse mais raso.
Uso: python src/borra_texto.py <entrada> <saida> <t0> <quadros> <w:h:x:y> <y minimo do texto no recorte>
Ex.: python src/borra_texto.py stock/123.mp4 stock/123_limpo.mp4 0 120 1214:2158:900:0 400"""
import subprocess, sys
import numpy as np, cv2

ent, sai, t0, n, crop, ymin = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], int(sys.argv[6])
w, h = [int(v) for v in crop.split(':')[:2]]
w, h = w // 2 * 2, h // 2 * 2
x, y = crop.split(':')[2:]
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', t0, '-i', ent, '-frames:v', str(n), '-vf',
                        f'crop={w}:{h}:{x}:{y},scale=in_color_matrix=bt709:out_range=pc,format=bgr24', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'],
                       stdout=subprocess.PIPE)
fps = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', ent],
                     capture_output=True, text=True).stdout.split()[0].strip(',')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', fps, '-i', '-',
                        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium',
                        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', sai], stdin=subprocess.PIPE)
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))
D = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
k = 0
while True:
    b = dec.stdout.read(w * h * 3)
    if len(b) < w * h * 3:
        break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32)
    g = cv2.GaussianBlur(f, (0, 0), 1.2).max(2)                        # canal mais claro: papel claro, dedo e tinta escuros
    fe = cv2.morphologyEx(g, cv2.MORPH_CLOSE, K)                       # papel sem a tinta (o dedo, grande, fica)
    papel = (fe > 95).astype(np.float32)
    tinta = ((fe - g > 7) & (papel > 0)).astype(np.uint8)
    tinta[:ymin] = 0
    m = cv2.GaussianBlur(cv2.dilate(tinta, D).astype(np.float32), (0, 0), 7) * papel
    # desfoque deitado e so do papel (o dedo nao vaza): a linha de texto continua la, a letra nao se le
    peso = cv2.GaussianBlur(papel, (0, 0), sigmaX=12, sigmaY=3.5) + 1e-3
    bl = cv2.GaussianBlur(f * papel[..., None], (0, 0), sigmaX=12, sigmaY=3.5) / peso[..., None]
    m = np.clip(m, 0, 1)[..., None]
    enc.stdin.write(np.clip(f * (1 - m) + bl * m + 0.5, 0, 255).astype(np.uint8).tobytes())
    k += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(sai, k, 'quadros', w, h, fps)
