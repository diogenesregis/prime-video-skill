# -*- coding: utf-8 -*-
"""Ilustracao em colagem de papel que explica um trecho da fala (pasta edit/ilustra; o passo a passo esta em references/ilustracao.md).
Uso: python src/ilustra.py tempos               depois do palavras.py: quando cada palavra e dita, contado do 1o quadro da ilustracao
     python src/ilustra.py ver [0.5,1.2,3]      quadros soltos -> verify/ilustra.jpg   (sem tempos: um a cada meio segundo)
     python src/ilustra.py render [--rascunho]  _render/ilustra.mov, em 2 partes ao mesmo tempo, e ilustra/sons.json (o sfx.py le)
     python src/ilustra.py sons                 baixa do banco gratis e corta os sons de papel, gaveta, tecla, telefone e obturador
Antes: python ilustra/arte.py gera as texturas. Depois: python src/pecas.py encaixa no video."""
import glob, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, TMP, FPS, PARALELO, fonte_qa
IL = f'{E}/ilustra'
# nome: (id no banco, comeco, duracao, quanto leva pra sumir, passa-alta)
KIT = {'papel': (505, .30, .62, .20, 120), 'rasga': (942, .56, .36, .10, 150), 'gaveta_abre': (4974, .72, .62, .20, 90),
       'gaveta_fecha': (4988, 1.12, .60, .28, 60), 'tecla': (3039, .02, .26, .12, 150), 'fone': (665, .30, .42, .15, 120), 'obturador': (614, 0, .6, .12, 60)}


def node(*a, espera=True, **amb):
    if not shutil.which('node'):
        sys.exit('falta o Node.js: na pasta da skill, rode  python scripts/prepara_pc.py --ilustra')
    p = subprocess.Popen(['node', f'{IL}/render.js', *map(str, a)], env={**os.environ, **amb})
    if espera and p.wait():
        sys.exit('a ilustracao parou (veja a mensagem acima)')
    return p


def trecho():
    """(quadro da linha do tempo em que ela comeca, quantos quadros dura), ou (None, None) se o projeto ainda nao usa 'arte'"""
    if not os.path.exists(f'{E}/edl.json'):
        return None, None
    ps = [p for p in json.load(open(f'{E}/edl.json', encoding='utf-8'))['pecas'] if p['tipo'] == 'arte']
    return (ps[0]['tl'], sum(p['quadros'] for p in ps)) if ps else (None, None)


def tempos():
    tl, n = trecho()
    if tl is None:
        print('nenhum bloco usa (\'arte\', \'ilustra\', 0): a cena fica com os tempos dela'); return None
    if not os.path.exists(f'{E}/palavras.json'):
        sys.exit('rode antes: python src/palavras.py')
    ps = [[b, w[0], round(w[1] - tl / FPS, 3), round(w[2] - tl / FPS, 3)] for b, ws in json.load(open(f'{E}/palavras.json', encoding='utf-8')).items() for w in ws]
    ps = sorted((p for p in ps if -.05 <= p[2] <= n / FPS), key=lambda p: p[2])
    json.dump(dict(quadros=n, fim=round(n / FPS, 3), palavras=ps), open(f'{IL}/cena/tempos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return ps


def dados():
    f = f'{TMP}/_ilustra.json'; node('dados', f); return json.load(open(f, encoding='utf-8'))


def ver(ts):
    from PIL import Image, ImageDraw
    d = f'{TMP}/ilustra_ver'; shutil.rmtree(d, ignore_errors=True)
    if not ts:
        fim = (trecho()[1] or 0) / FPS or dados()['fim'] or 6; ts = [round(.02 + .5 * i, 2) for i in range(int(fim / .5) + 1) if .02 + .5 * i < fim]
    node('ver', d, ','.join('%.3f' % t for t in ts)); fs = sorted(glob.glob(f'{d}/*.jpg')); c = min(6, len(fs)); w, h = 360, 640
    S = Image.new('RGB', (c * w, -(-len(fs) // c) * h)); dr = ImageDraw.Draw(S); f = fonte_qa(20)
    for i, x in enumerate(fs):
        p = (i % c * w, i // c * h); S.paste(Image.open(x).resize((w, h), Image.LANCZOS), p); dr.text((p[0] + 8, p[1] + 6), os.path.basename(x)[1:-4], font=f, fill=(255, 230, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    os.makedirs(f'{E}/verify', exist_ok=True); S.save(f'{E}/verify/ilustra.jpg', quality=88); print('verify/ilustra.jpg', len(fs), 'quadros')


def render(rasc):
    d = dados(); n = trecho()[1] or int(d['fim'] * FPS); amb = {'PRIME_RASCUNHO': '1'} if rasc else {}
    print('%d quadros (%.2f s), desenhados com %s%s' % (n, n / FPS, d['placa'], ' | RASCUNHO' if rasc else ''), flush=True)
    corte = [round(n * i / PARALELO) for i in range(PARALELO + 1)]; partes = [(f'{TMP}/ilustra_{i}.mov', a, b) for i, (a, b) in enumerate(zip(corte, corte[1:])) if b > a]
    ps = [node('video', f, a, b, espera=False, **amb) for f, a, b in partes]
    if any([p.wait() for p in ps]):
        sys.exit('uma parte da ilustracao falhou (veja a mensagem acima)')
    with open(f'{TMP}/ilustra.txt', 'w', encoding='utf-8') as g:
        g.writelines("file '%s'\n" % f.replace('\\', '/') for f, *_ in partes)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/ilustra.txt', '-c', 'copy', f'{TMP}/ilustra.mov'], check=True)
    q = int((subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f'{TMP}/ilustra.mov'],
                            capture_output=True, text=True).stdout.strip().strip(',') or '0'))
    if q != n:
        sys.exit(f'QUADROS ERRADOS: sairam {q}, eram {n}')
    for f, *_ in partes:
        os.remove(f)
    json.dump(d['sons'], open(f'{IL}/sons.json', 'w', encoding='utf-8'), indent=1); print('_render/ilustra.mov ok, %d sons em ilustra/sons.json' % len(d['sons']))


def sons():
    os.makedirs(f'{E}/audio/sfx', exist_ok=True)
    for nome, (i, ini, dur, some, hp) in KIT.items():
        out = f'{E}/audio/sfx/{nome}.mp3'
        if os.path.exists(out):
            continue
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'magnific.py'), 'baixa-efeito', str(i)], cwd=E, check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ini), '-t', str(dur), '-i', f'{E}/audio/sfx/{i}.mp3', '-af',
                        f'highpass=f={hp},afade=t=in:d=0.006,afade=t=out:st={dur - some}:d={some},aresample=48000', '-b:a', '256k', out], check=True); print(nome, 'ok')


if __name__ == '__main__':
    cmd, resto = (sys.argv[1:] or [''])[0], sys.argv[2:]
    if cmd == 'sons':
        sons()
    elif cmd in ('tempos', 'ver', 'render'):
        ps = tempos()
        if cmd == 'tempos':
            print('\n'.join('%-6s %-18s %6.2f' % (b, w, t) for b, w, t, _ in ps or []))
        elif not os.path.exists(f'{IL}/tex/medidas.json') and not glob.glob(f'{IL}/tex/*.png'):
            sys.exit('sem texturas em ilustra/tex: rode antes  python ilustra/arte.py')
        elif cmd == 'ver':
            ver([float(x) for x in resto[0].split(',')] if resto else None)
        else:
            render('--rascunho' in resto)
    else:
        print(__doc__)
