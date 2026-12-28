# -*- coding: utf-8 -*-
"""Prepara e testa o computador para a skill prime-video (Windows e Mac). Rode com o python que vai editar:
    python scripts/prepara_pc.py              o que todo video precisa
    python scripts/prepara_pc.py --ilustra    e mais o que a ilustracao em papel precisa (Node.js, playwright-core e um Chrome ou Edge)
Confere o ffmpeg (prores_ks, libx264, lut3d, loudnorm, atempo), instala as bibliotecas que faltam, testa o Whisper (baixa o
modelo na 1a vez, ~3 GB), as fontes e a chave do Magnific. Termina em TUDO PRONTO; se algo faltar, diz o que fazer."""
import os, sys, shutil, subprocess, importlib, importlib.util, tempfile, platform
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
MAC = platform.system() == 'Darwin'
AQUI = os.path.dirname(os.path.abspath(__file__))
SK = os.path.dirname(AQUI)
falhas = []

# 1) ffmpeg
if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
    falhas.append('ffmpeg: instale (Windows: winget install Gyan.FFmpeg | Mac: brew install ffmpeg) e abra o terminal de novo')
else:
    enc = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], capture_output=True, text=True).stdout
    fil = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
    for nome, txt in (('prores_ks', enc), ('libx264', enc), ('lut3d', fil), ('loudnorm', fil), ('atempo', fil), ('freezedetect', fil)):
        if nome not in txt:
            falhas.append(f'ffmpeg sem {nome}: instale a versao completa (Windows: winget install Gyan.FFmpeg)')
    print('ffmpeg ok' if not falhas else 'ffmpeg incompleto')

# 2) bibliotecas
libs = {'numpy': 'numpy', 'scipy': 'scipy', 'PIL': 'pillow', 'cv2': 'opencv-python', 'keyring': 'keyring'}
if not MAC:
    libs['faster_whisper'] = 'faster-whisper'
faltam = [pip for mod, pip in libs.items() if importlib.util.find_spec(mod) is None]
if faltam:
    print('instalando:', ' '.join(faltam))
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet'] + faltam)
importlib.invalidate_caches()
for mod, pip in libs.items():
    if importlib.util.find_spec(mod) is None:
        falhas.append(f'biblioteca {pip} nao instalou: python -m pip install {pip}')
if MAC and importlib.util.find_spec('mlx_whisper') is None:
    print('aviso (Mac): o Whisper rapido fica num ambiente proprio (~/whisper-venv com mlx-whisper); veja references/instalacao.md')

# 3) Whisper (o mesmo caminho dos scripts: comum.transcreve)
if not falhas and (not MAC or importlib.util.find_spec('mlx_whisper') is not None):
    sys.path.insert(0, AQUI)
    import comum
    tmp = os.path.join(tempfile.mkdtemp(prefix='prime_'), 'teste.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=frequency=440:duration=2', '-ar', '16000', tmp], check=True)
    try:
        comum.transcreve(tmp)
        print('Whisper ok (modelo %s)' % os.environ.get('WHISPER_MODELO', 'large-v3'))
    except Exception as e:
        falhas.append(f'Whisper falhou: {str(e)[:200]}')

# 4) fontes da skill (Inter Tight variavel e Syncopate)
try:
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(SK, 'assets', 'fontes', 'InterTight-VariableFont_wght.ttf'), 46)
    f.set_variation_by_axes([600])
    ImageFont.truetype(os.path.join(SK, 'assets', 'fontes', 'Syncopate-Bold.ttf'), 30)
    ImageDraw.Draw(Image.new('RGB', (400, 80))).text((5, 5), 'Ação, cartório', font=f)
    print('fontes ok')
except Exception as e:
    falhas.append(f'fontes: {e}')

# 5) chave do Magnific (so avisa: banco gratis e "limpar fala" precisam dela)
try:
    sys.path.insert(0, AQUI)
    import comum
    comum.chave_magnific()
    print('chave do Magnific ok')
except SystemExit:
    print('aviso: sem a chave do Magnific. Rode voce mesmo no terminal: python -m keyring set magnific-api-key prime')

# 6) ilustracao em papel (so com --ilustra): Node.js + playwright-core numa pasta propria; usa o Chrome ou o Edge que ja esta no computador
if '--ilustra' in sys.argv:
    casa = os.path.join(os.path.expanduser('~'), '.prime-video')
    node, npm = shutil.which('node'), shutil.which('npm')   # no Windows o npm e npm.cmd: precisa do caminho inteiro
    if not node or not npm:
        falhas.append('Node.js: instale (Windows: winget install OpenJS.NodeJS.LTS | Mac: brew install node) e abra o terminal de novo')
    else:
        if not os.path.exists(os.path.join(casa, 'node_modules', 'playwright-core')):
            print('instalando: playwright-core em', casa)
            os.makedirs(casa, exist_ok=True)
            subprocess.run([npm, 'install', '--silent', '--no-audit', '--no-fund', '--prefix', casa, 'playwright-core@1'])
        r = subprocess.run([node, os.path.join(AQUI, 'ilustra', 'render.js'), 'teste'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        print('ilustracao:', (r.stdout or r.stderr).strip()[:400])
        if r.returncode:
            falhas.append('ilustracao: ' + (r.stdout or r.stderr).strip()[:300])
        elif 'swiftshader' in r.stdout.lower():
            print('aviso: sem placa de video no navegador, a ilustracao desenha bem mais devagar (use --rascunho pra testar)')

if falhas:
    print('\nFALTA:')
    for x in falhas:
        print(' -', x)
    sys.exit(1)
print('\nTUDO PRONTO')
