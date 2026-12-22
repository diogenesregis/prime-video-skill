# -*- coding: utf-8 -*-
"""Utilidades comuns (Windows e Mac): pastas do projeto, ffmpeg em numpy, Whisper local, chave do Magnific, fonte das
folhas de conferencia e download de arquivo "so online" do OneDrive."""
import os, sys, json, glob, subprocess, platform
import numpy as np

WIN = platform.system() == 'Windows'
MAC = platform.system() == 'Darwin'
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

# edit/ do projeto = pasta-mae de src/ ; os renders pesados ficam em edit/_render (pode apagar e refazer)
E = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.environ.get('PRIME_RENDER', os.path.join(E, '_render'))
os.makedirs(TMP, exist_ok=True)
FPS = 30000 / 1001
SR = 48000


def le_audio(path, ss=None, to=None, canais=1, sr=SR):
    cmd = ['ffmpeg', '-v', 'error']
    if ss is not None:
        cmd += ['-ss', f'{ss:.5f}']
    if to is not None:
        cmd += ['-to', f'{to:.5f}']
    cmd += ['-i', path, '-map', '0:a:0', '-ac', str(canais), '-ar', str(sr), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, canais) if canais > 1 else x.copy()


def grava_audio(path, x, sr=SR):
    x = np.asarray(x, np.float32)
    canais = 1 if x.ndim == 1 else x.shape[1]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', str(canais), '-i', '-',
                    '-c:a', 'pcm_s24le', path], input=x.tobytes(), check=True)


def energia_db(x, sr=16000, hop_s=0.01):
    """dB por janela de 10 ms (RMS)"""
    h = int(sr * hop_s)
    n = len(x) // h
    return 20 * np.log10(np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, axis=1)) + 1e-9)


_modelo = {}


def transcreve(wav, prompt=None, palavras=True):
    """Whisper local (gratis). Devolve [(palavra, inicio, fim), ...] e o texto. Mac: mlx-whisper; Windows: faster-whisper."""
    try:
        import mlx_whisper
        r = mlx_whisper.transcribe(wav, path_or_hf_repo='mlx-community/whisper-large-v3-mlx', language='pt',
                                   word_timestamps=palavras, condition_on_previous_text=False,
                                   **({'initial_prompt': prompt} if prompt else {}))
        ws = [(x['word'].strip(), float(x['start']), float(x['end'])) for s in r['segments'] for x in s.get('words', [])]
        return ws, r['text'].strip()
    except ImportError:
        pass
    from faster_whisper import WhisperModel
    # o som vai ja lido pelo ffmpeg: o faster-whisper 1.2.1 nao abre arquivo com o PyAV 19 (erro 'metadata_errors', 22/12/2026)
    som = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                       capture_output=True).stdout, np.float32)
    if not len(som):
        raise SystemExit(f'nao li o som de {wav}')
    modelo = os.environ.get('WHISPER_MODELO', 'large-v3')
    try:
        import ctranslate2
        placa = ctranslate2.get_cuda_device_count() > 0
    except Exception:
        placa = False
    for disp, tipo in ([('cuda', 'float16')] if placa and not _modelo.get('sem_placa') else []) + [('cpu', 'int8')]:
        try:
            if (disp, tipo) not in _modelo:
                _modelo[(disp, tipo)] = WhisperModel(modelo, device=disp, compute_type=tipo)
            segs, _ = _modelo[(disp, tipo)].transcribe(som, language='pt', word_timestamps=palavras, initial_prompt=prompt,
                                                       condition_on_previous_text=False, vad_filter=False)
            segs = list(segs)   # a transcricao acontece aqui: placa sem as bibliotecas da CUDA so falha neste ponto
            break
        except Exception as e:
            if disp == 'cpu':
                raise
            _modelo['sem_placa'] = True
            print('sem a placa de video, vai pelo processador:', str(e)[:120], file=sys.stderr)
    ws = [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in (s.words or [])]
    return ws, ' '.join(s.text.strip() for s in segs)


def chave_magnific():
    """chave da API do Magnific SEM gravar em arquivo: variavel MAGNIFIC_API_KEY, ou cofre do sistema
    (Windows: Gerenciador de Credenciais | Mac: Keychain), servico 'magnific-api-key'. Nunca imprimir."""
    k = os.environ.get('MAGNIFIC_API_KEY')
    if k:
        return k.strip()
    serv = os.environ.get('MAGNIFIC_SERVICO', 'magnific-api-key')
    try:
        import keyring
        for usuario in (os.environ.get('MAGNIFIC_USUARIO', 'prime'), 'cab', os.environ.get('USERNAME') or os.environ.get('USER') or ''):
            k = keyring.get_password(serv, usuario)
            if k:
                return k.strip()
    except Exception:
        pass
    if MAC:
        r = subprocess.run(['security', 'find-generic-password', '-s', serv, '-w'], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    raise SystemExit('chave do Magnific nao encontrada. Guarde uma vez com:  python -m keyring set magnific-api-key prime')


def fonte_qa(tam):
    """fonte das etiquetas das folhas de conferencia (nao aparece no video)"""
    from PIL import ImageFont
    for f in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def so_online(path):
    """True se o arquivo do OneDrive esta so na nuvem (nao baixado)"""
    try:
        if MAC:
            o = subprocess.run(['ls', '-lO', path], capture_output=True, text=True).stdout
            return 'dataless' in o
        if WIN:
            a = os.stat(path).st_file_attributes
            return bool(a & (0x400000 | 0x40000 | 0x1000))   # RECALL_ON_DATA_ACCESS | RECALL_ON_OPEN | OFFLINE
    except Exception:
        pass
    return False


def baixa_nuvem(paths, paralelo=4):
    """baixa do OneDrive os arquivos 'so online' lendo cada um inteiro (o ffprobe/ffmpeg trava esperando o download).
    Se um arquivo empacar mais de 10 min, avisa e segue."""
    from concurrent.futures import ThreadPoolExecutor
    faltam = [p for p in paths if so_online(p)]
    if not faltam:
        return []

    def le(p):
        try:
            with open(p, 'rb') as f:
                while f.read(64 << 20):
                    pass
            return p, True
        except Exception:
            return p, False
    with ThreadPoolExecutor(paralelo) as ex:
        res = list(ex.map(le, faltam))
    for p, ok in res:
        print(('baixou ' if ok else 'FALHOU ') + os.path.basename(p))
    return res
