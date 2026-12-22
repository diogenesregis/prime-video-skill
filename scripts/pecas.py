# -*- coding: utf-8 -*-
"""Renderiza cada peca da linha do tempo em 1080x1920 (ProRes LT em _render/pecas), ja em pe, enquadrada e com a cor
(cor de documentario + LUT de src/cor.py). Junta tudo em _render/base.mov (sem audio).
Uso: python src/pecas.py [--so-mudou edl_antigo.json]"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP, FPS
from linha import fonte
import projeto as P

os.makedirs(f'{TMP}/pecas', exist_ok=True)
edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))

# cor de documentario (a mesma do Bierley); a LUT de cada plano (cor.py) entra por cima
COR = "eq=contrast=1.08:saturation=0.87:gamma=0.965,colorbalance=rs=-0.04:bs=0.05:rm=-0.015:bm=0.02,curves=m='0/0.015 0.5/0.49 1/0.985'"
COR_BANCO = "eq=contrast=1.03:saturation=0.92,colorbalance=rs=-0.02:bs=0.03"


def geo(p):
    if p['tipo'] == 'int':
        c = P.ENQ[p['enq']]
        return P.GIRO_FALA + (f',crop={c[0]}:{c[1]}:{c[2]}:{c[3]}' if c else '')
    g = P.GIRO_BROLL if p['tipo'] == 'br' else ''
    if p.get('recorte'):
        w, h, x, y = p['recorte']
        g = (g + ',' if g else '') + f'crop={w}:{h}:{x}:{y}'
    return g or 'null'


def filtro(p, i=None):
    g = geo(p)
    if p['tipo'] == 'int':
        cor = COR
        lut = f'luts/int_{p["clipe"]}.cube'   # relativo a _render (o ffmpeg roda la dentro): "C:" quebra o filtro no Windows
        if os.path.exists(os.path.join(TMP, lut)):
            cor += f',lut3d=file={lut}:interp=tetrahedral'
    else:
        cor = COR if p['tipo'] == 'br' else COR_BANCO
        lut = f'luts/{i:03d}.cube' if i is not None else None
        if lut and os.path.exists(os.path.join(TMP, lut)):
            cor = f'lut3d=file={lut}:interp=tetrahedral'
        if p['tipo'] == 'stock':   # banco a 23,976/25: cada quadro uma vez a 29,97 (sem quadro repetido)
            g = 'setpts=N/(30000/1001)/TB,' + g
    if p.get('vel', 1.0) != 1.0:
        g = f"setpts=(PTS-STARTPTS)/{p['vel']},fps=30000/1001," + g
    return (f'{g},scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,format=gbrp10le,{cor},'
            f'scale=in_color_matrix=bt709:out_color_matrix=bt709,format=yuv422p10le')


def faz(i, p):
    out = f'{TMP}/pecas/{i:03d}.mov'
    n = p['quadros']
    comum = ['-c:v', 'prores_ks', '-profile:v', '1', '-vendor', 'apl0', '-pix_fmt', 'yuv422p10le',
             '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-an', out]
    if p['tipo'] in ('card', 'fim'):
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=black:s=1080x1920:r=30000/1001',
               '-frames:v', str(n), '-r', '30000/1001'] + comum
    else:
        ent = int(p['ent'] * FPS + 1e-6) / FPS   # entrada exata em quadros: floor (round repete quadro)
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{ent:.4f}', '-i', fonte(p['clipe']), '-frames:v', str(n),
               '-vf', filtro(p, i), '-fps_mode', 'passthrough'] + comum
    subprocess.run(cmd, check=True, cwd=TMP)
    q = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                        'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip()
    return i, p['bloco'], p['tipo'], p['clipe'], n, int((q.split() or ['0'])[0])


def igual(p, o):
    return all(p.get(k) == o.get(k) for k in ('tipo', 'clipe', 'ent', 'quadros', 'enq', 'vel', 'recorte'))


if __name__ == '__main__':
    pecas = edl['pecas']
    todas = list(enumerate(pecas))
    if '--so-mudou' in sys.argv:
        ant = json.load(open(sys.argv[sys.argv.index('--so-mudou') + 1], encoding='utf-8'))['pecas']
        todas = [(i, p) for i, p in todas if not (i < len(ant) and igual(p, ant[i]) and os.path.exists(f'{TMP}/pecas/{i:03d}.mov'))]
        print('renderizando de novo', len(todas), 'de', len(pecas))
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda a: faz(*a), todas))
    for r in res:
        print('%03d %-6s %-6s %-7s %4d quadros (saiu %d)' % r)
    ruins = [r for r in res if r[4] != r[5]]
    if ruins:
        sys.exit('QUADROS ERRADOS: %s' % ruins)
    with open(f'{TMP}/pecas/lista.txt', 'w', encoding='utf-8') as f:   # o ffmpeg le a lista em UTF-8
        for i in range(len(pecas)):
            f.write("file '%s'\n" % f'{TMP}/pecas/{i:03d}.mov'.replace('\\', '/'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/pecas/lista.txt', '-c', 'copy', f'{TMP}/base.mov'], check=True)
    q = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets',
                        '-of', 'csv=p=0', f'{TMP}/base.mov'], capture_output=True, text=True).stdout.strip()
    print('base.mov', q, 'quadros; esperado', edl['total'])
