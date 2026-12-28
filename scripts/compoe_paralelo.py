# -*- coding: utf-8 -*-
"""Render final em pedacos, 2 ao mesmo tempo (compoe.py --faixa), emenda sem recomprimir, poe o som e confere os planos.
Uso: python src/compoe_paralelo.py saida.mp4 [quantos ao mesmo tempo]   tudo
     python src/compoe_paralelo.py saida.mp4 --so 1290-1510,20-40       refaz so os pedacos que tocam esses quadros
     python src/compoe_paralelo.py saida.mp4 --junta                    so emenda o que ja existe (ex.: mudou o som)"""
import glob, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, TMP, PARALELO
AQUI, DIR, TAM = os.path.dirname(os.path.abspath(__file__)), f'{TMP}/partes', 174


def existentes():
    return sorted((int(os.path.basename(p)[:5]), int(os.path.basename(p)[6:11]), p) for p in glob.glob(f'{DIR}/[0-9]*_[0-9]*.mp4'))


def divide(a, b):
    n = max(1, round((b - a) / TAM)); c = [a + round((b - a) * k / n) for k in range(n + 1)]
    return list(zip(c, c[1:]))


def rende(q):
    a, b = q; fim = f'{DIR}/{a:05d}_{b:05d}.mp4'; tmp = f'{DIR}/_fazendo_{a:05d}_{b:05d}.mp4'
    env = dict(os.environ, OPENBLAS_NUM_THREADS='2', VECLIB_MAXIMUM_THREADS='2')
    if subprocess.run([sys.executable, f'{AQUI}/compoe.py', tmp, '--faixa', str(a), str(b)], env=env, stdout=subprocess.DEVNULL).returncode:
        raise SystemExit(f'falhou o pedaco {a}-{b}')
    os.replace(tmp, fim)


if __name__ == '__main__':
    saida = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else PARALELO
    total = json.load(open(f'{E}/edl.json', encoding='utf-8'))['total']; t0 = time.time(); os.makedirs(DIR, exist_ok=True)
    fazer = []
    if '--so' in sys.argv:
        for r in sys.argv[sys.argv.index('--so') + 1].split(','):
            a, b = map(int, r.split('-'))
            for x, y, p in existentes():
                if x < b and y > a:
                    os.remove(p)
        q = 0   # todo buraco e refeito: o dos pedacos tirados agora e o que sobrou de uma rodada interrompida
        for a, b, _ in existentes() + [(total, total, '')]:
            if a > q:
                fazer += divide(q, a)
            q = max(q, b)
    elif '--junta' not in sys.argv:
        for *_, p in existentes():
            os.remove(p)
        fazer = divide(0, total)
    with ThreadPoolExecutor(n) as ex:
        list(ex.map(rende, fazer))
    pts, q = existentes(), 0
    for a, b, p in pts:
        if a != q:
            sys.exit(f'buraco nos pedacos: falta {q}-{a}')
        q = b
    if q != total:
        sys.exit(f'pedacos vao ate {q}, esperado {total}')
    with open(f'{TMP}/faixas.txt', 'w', encoding='utf-8') as f:
        f.writelines("file '%s'\n" % p.replace('\\', '/') for *_, p in pts)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/faixas.txt', '-i', os.environ.get('MIX', f'{TMP}/mix.wav'),
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', saida], check=True)
    q = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', saida], capture_output=True, text=True).stdout.strip()
    from confere_planos import confere
    ruins = confere(saida)
    print('ok', saida, q, 'quadros; esperado', total, '; %d pedacos feitos; %.0f s' % (len(fazer), time.time() - t0))
    print('\n'.join('PLANO FORA DO LUGAR: ' + x for x in ruins) if ruins else 'planos no lugar: ok')
    sys.exit(bool(ruins))
