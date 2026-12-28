# -*- coding: utf-8 -*-
"""Teste da skill do comeco ao fim, so com material inventado: voz do proprio sistema e video de teste do ffmpeg, numa pasta com
espaco e acento (como o OneDrive). Segue o fluxo do SKILL.md, com fala gaguejada, voz estourada, tela borrada e ilustracao.
Uso: python tests/teste_sintetico.py [pasta temporaria]      (no Mac, com o python que tem o mlx-whisper; WHISPER_MODELO=small e o bastante)"""
import hashlib, json, os, platform, shutil, subprocess, sys, tempfile, time
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PY = sys.executable; SR = 48000
BASE = os.path.join(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(), 'João Ação é teste')
CLI = os.path.join(BASE, 'Identidade Visual Clientes', 'PRIME TECNOLOGIA'); MES = os.path.join(CLI, 'AUDIOVISUAL', '2026', 'NOVEMBRO'); PROJ = os.path.join(BASE, 'PRIME TESTE Ç'); ED = os.path.join(PROJ, 'edit')
os.environ.update(PRIME_CLIENTE=CLI, WHISPER_MODELO=os.environ.get('WHISPER_MODELO', 'small'))
for d in ('ROTEIRO 9', 'B - Rolls'):
    os.makedirs(os.path.join(MES, d), exist_ok=True)


def run(*c, cwd=None, falha=False, mostra=True):
    """falha=True: este passo TEM que parar com erro (trava da skill)"""
    t = time.time(); r = subprocess.run([str(x) for x in c], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace'); s = (r.stdout + r.stderr).strip()
    print('>> %-34s %5.1f s' % (' '.join(os.path.basename(str(x)) for x in c[1:4])[:34] if c[0] == PY else c[0], time.time() - t), flush=True)
    if mostra or bool(r.returncode) != falha:
        print('\n'.join('     ' + x for x in s.splitlines()[-(12 if bool(r.returncode) == falha else 60):]), flush=True)
    if bool(r.returncode) != falha:
        sys.exit('FALHOU: ' + ' '.join(map(str, c)))
    return s


def ff(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)


# ---------- voz do sistema, frase por frase, com o tempo de cada uma conhecido ----------
FR = ['O seu cartório atende muita gente.', 'Na lista, anote o café.', 'A etiqueta vira e vai pra prateleira com o preço.', 'A Prime atende rápido.', 'Fale com a nossa equipe.']
def voz(i, txt):
    o = os.path.join(BASE, f'f{i}.wav')
    if platform.system() == 'Darwin':
        subprocess.run(['say', '-v', 'Luciana', '-o', o + '.aiff', txt], check=True); ff('-i', o + '.aiff', o)
    else:
        ps = os.path.join(BASE, 'f.ps1'); open(ps, 'w', encoding='utf-8-sig').write(f"Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SetOutputToWaveFile('{o}'); $s.Speak('{txt}'); $s.Dispose()")
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps], check=True)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', o, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    k = np.flatnonzero(np.abs(x) > .02 * np.abs(x).max()); return x[max(0, k[0] - 240):k[-1] + 2400]


ps, t, F = [np.zeros(SR, np.float32)], 1.0, []
for i, f in enumerate(FR):
    x = voz(i, f); x = x / np.abs(x).max() * .8
    if i == 3:   # gaguejo: os primeiros 0,34 s da frase, uma pausa curta e a frase inteira de novo
        g = np.concatenate([x[:int(.34 * SR)], np.zeros(int(.10 * SR), np.float32)]); ps.append(g); GAGO, t = t, t + len(g) / SR
    F.append((f's{i + 1}', 'C0099', round(t, 3), round(t + len(x) / SR, 3), f)); ps += [x, np.zeros(int(.7 * SR), np.float32)]; t += len(x) / SR + .7
x = np.concatenate(ps); x = x + np.random.default_rng(1).normal(0, 8e-4, len(x)).astype(np.float32); x = np.clip(x * 1.6, -1, 1)   # estoura de proposito
arq = os.path.join(BASE, 'fala.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', arq], input=x.tobytes(), check=True)
# ---------- take e B-roll "Sony deitado" ----------
CV = ['-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p']
ff('-f', 'lavfi', '-i', f'testsrc2=size=3840x2160:rate=30000/1001:duration={t:.2f}', '-i', arq, '-shortest', *CV, '-c:a', 'pcm_s16le', os.path.join(MES, 'ROTEIRO 9', 'C0099.MP4'))
from PIL import Image, ImageDraw   # B-roll: "tela" cheia de linhas e blocos, com a camera balancando (o borra_tela.py segue os pontos)
im = Image.new('RGB', (3900, 2220), (225, 230, 238)); d = ImageDraw.Draw(im); g = np.random.default_rng(3)
for y in range(20, 2200, 62):
    x0 = 20
    while x0 < 3800:
        w = int(g.integers(30, 260)); c = int(g.integers(20, 150)); d.rectangle((x0, y, x0 + w, y + 30), fill=(c, c + 20, c + 60)); x0 += w + int(g.integers(14, 50))
im.save(os.path.join(BASE, 'tela.png'))
ff('-loop', 1, '-framerate', '30000/1001', '-i', os.path.join(BASE, 'tela.png'), '-t', 6, '-vf', "crop=3840:2160:30+18*sin(t*2):30+12*cos(t*3)", *CV, os.path.join(MES, 'B - Rolls', 'C0201.MP4'))
# ---------- projeto novo ----------
run(PY, os.path.join(SK, 'scripts', 'projeto_novo.py'), PROJ)
for n in ('whoosh_rapido', 'whoosh_cine', 'pop', 'impacto', 'ding', 'papel', 'rasga', 'tecla'):   # sem a chave do Magnific: sons de teste
    if not os.path.exists(f'{ED}/audio/sfx/{n}.mp3'):
        ff('-f', 'lavfi', '-i', 'sine=frequency=600:duration=0.6', f'{ED}/audio/sfx/{n}.mp3')
if not os.path.exists(f'{ED}/audio/musica/3380.mp3'):
    ff('-f', 'lavfi', '-i', 'sine=frequency=220:duration=40', '-ac', '2', f'{ED}/audio/musica/3380.mp3')
if not os.path.exists(f'{ED}/fonts/logo_branco.png'):   # a copia publica nao leva o logo do cliente
    Image.new('RGBA', (524, 215), (255, 255, 255, 255)).save(f'{ED}/fonts/logo_branco.png')
s4 = F[3]; meio = lambda k: round((F[k][2] + F[k][3]) / 2, 2)
open(f'{ED}/src/projeto.py', 'a', encoding='utf-8').write(f'''
# ---------------- teste sintetico ----------------
import os
ENTREGA = 'TESTE'
TAKES = {{'C0099': 'ROTEIRO 9/C0099.MP4'}}
FRASES = {F!r}
FIXO = {{}}
BLOCOS = [
    dict(id='s1', a='frase:s1', vis=[({meio(0)}, ('int', 'M')), (99, ('br', 'C0201B', 0.2))]),
    dict(id='s2', a='frase:s2', vis=[(99, ('arte', 'ilustra', 0))]),
    dict(id='s3', a='frase:s3', vis=[(99, ('arte', 'ilustra', 0))]),
    dict(id='s4', a=('C0099F', 0.02, {s4[3] - s4[2] + .15:.3f}), vis=[(99, ('br', 'C0201', 3.0))]),
    dict(id='s5', a='frase:s5', vis=[(99, ('int', 'L'))]),
    dict(id='fim', tipo='fim', dur=1.5),
]
if os.environ.get('TESTE_BOCA'):
    BLOCOS[3]['vis'] = [(99, ('int', 'M'))]
if os.environ.get('TESTE_ABERTURA'):
    BLOCOS[0]['vis'] = [(99, ('br', 'C0201', 1.0))]
ESPERADO = {{}}
CONSERTOS = {{'C0099F': dict(take='C0099', pedacos=[({s4[2] - .03:.3f}, {meio(3)}), ({meio(3)}, {s4[3] + .16:.3f})])}}
LIMPEZA = {{'C0099': dict(trocas=[(0.30, 0.34, 0.60, .006)], apitos=[(3000, 0.10, 0.50)])}}
TELAS = {{'teste': dict(clipe='C0201', t0=1.0, dur=2.6, ref=1.5, saida='C0201B', planos=[([(300, 900), (1700, 900), (1700, 1900), (300, 1900)], [(100, 100, 900, 400, 12)])])}}
CAPA = dict(take='C0099', tempo=1.2, linhas=['Teste da skill', '*sem introdução.*'])
NOME, CARGO, LT_PLANO, LT_FIM = 'Fulano de Tal', 'Cargo de teste', 0, 30
TIPOS = [dict(blocos=['s5'], linhas=['Fale com a', 'nossa *e|qui|pe.*'], tam=[72, 120])]
BATIDA, QUEBRAS, SONS = 0, {{'s3': [4]}}, [('s4', 'Prime', 'pop', -24)]
CLAREIA, NEUTRO = {{'C0201': 1.1}}, {{'C0201': (-2.0, 2.0)}}
VOZ_LIMPA = False
''')
src = lambda *a, **k: run(PY, *a, cwd=ED, **k)
# ---------- voz ----------
sys.path.insert(0, f'{ED}/src'); import repete
src('src/transcreve.py', 'C0099'); src('src/trata_voz.py', 'C0099')
r = repete.mede(f'{ED}/audio/C0099_48k.wav'); print('     repeticao mais forte no take: %.2f em %.2f s (gaguejo de teste em %.2f s)' % (r[0][0], r[0][1], GAGO))
assert r[0][0] >= repete.LIMITE and abs(r[0][1] - GAGO) < .5, 'o detector nao achou o gaguejo de teste'
src('src/frases.py'); src('src/limpa_cliques.py'); src('src/conserta_fala.py')
# ---------- linha do tempo, imagem e ilustracao ----------
src('src/borra_tela.py', 'ver', 'teste'); src('src/borra_tela.py', 'teste')
os.environ['TESTE_BOCA'] = '1'; src('src/linha.py', falha=True); del os.environ['TESTE_BOCA']   # fala consertada com a boca na tela: tem que travar
src('src/linha.py'); src('src/palavras.py')
src('src/palavras.py', '--marcas', 's2', 's3'); a = json.load(open(f'{ED}/palavras.json', encoding='utf-8')); src('src/palavras.py', '--so-marcas', 's2', 's3'); b = json.load(open(f'{ED}/palavras.json', encoding='utf-8'))
assert all(abs(p[1] - q[1]) < .02 for k in ('s2', 's3') for p, q in zip(a[k], b[k])), 'a tabela de tempos mudou o comeco das palavras'
src('src/espectro.py', 'verify/e.jpg', 'bloco', 's2', 's4')
src('ilustra/arte.py'); src('src/ilustra.py', 'tempos'); src('src/ilustra.py', 'ver', '0.05,1,2,3'); src('src/ilustra.py', 'render', '--rascunho')
src('src/cor.py'); src('src/pecas.py')
# ---------- som, render e revisao ----------
src('src/audio.py', '--so-voz'); src('src/tipos.py'); src('src/sfx.py'); src('src/audio.py'); src('src/compoe.py', '--png', '10,60,120', 'verify/frames.jpg')
r = [x for x in repete.mede(f'{ED}/_render/voz.wav') if x[0] >= .9]; assert not r, f'o gaguejo de teste sobrou na voz pronta: {r}'
src('src/compoe_paralelo.py', '_render/teste.mp4'); src('src/compoe_paralelo.py', '_render/teste.mp4', '--so', '20-40'); src('src/compoe_paralelo.py', '_render/teste.mp4', '--junta')
s = src('src/revisa.py', '_render/teste.mp4'); assert 'TEM INTRODUCAO' not in s, 'a revisao viu introducao onde nao ha'
src('src/confere_fala.py'); src('src/capa.py'); src('src/folha_broll.py'); src('src/sonda.py', '2', 'C0201'); src('src/rosto.py', 'C0099', '1'); src('src/baixa_nuvem.py')
src('src/borra_texto.py', '_render/teste.mp4', '_render/bt.mp4', '0', '10', '600:800:100:200', '100')
q = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,width,height,nb_read_packets', '-of', 'csv=p=0', f'{ED}/_render/teste.mp4'], capture_output=True, text=True, check=True).stdout
total = json.load(open(f'{ED}/edl.json', encoding='utf-8'))['total']; print(q, 'esperado', total); assert f'h264,1080,1920,{total}' in q and 'aac' in q
# abertura com B-roll: a revisao tem que reclamar
os.environ['TESTE_ABERTURA'] = '1'; src('src/linha.py', mostra=False); s = subprocess.run([PY, 'src/revisa.py', '_render/teste.mp4'], cwd=ED, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout; del os.environ['TESTE_ABERTURA']; src('src/linha.py', mostra=False)
assert 'TEM INTRODUCAO' in s, 'a revisao deixou passar um video com introducao'
# atualizar o projeto nao pode mexer no que e do video
h = lambda: [hashlib.md5(open(f'{ED}/{f}', 'rb').read()).hexdigest() for f in ('src/projeto.py', 'ilustra/arte.py', 'ilustra/cena/cena.js', 'src/tempos_palavras.json')]
open(f'{ED}/ilustra/cena/cena.js', 'a', encoding='utf-8').write('// minha cena\n'); a = h(); run(PY, os.path.join(SK, 'scripts', 'projeto_novo.py'), PROJ, mostra=False); assert a == h(), 'o projeto_novo.py mexeu em arquivo do video'
for f in ('verify/e.jpg', 'verify/ilustra.jpg', 'verify/tela_C0201B.jpg', 'verify/tela_C0201B_conf.jpg', 'verify/frames.jpg', 'verify/rev_varredura.jpg', 'capa/_previa.jpg'):
    assert os.path.exists(f'{ED}/{f}'), 'faltou ' + f
print('projeto em', PROJ); print('TESTE OK')
