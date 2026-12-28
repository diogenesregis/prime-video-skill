# -*- coding: utf-8 -*-
"""Trata a voz do take inteiro sem gastar credito: refaz o pico estourado (adeclip) e, no Mac, tira ruido e um pouco do eco com o
isolador de voz da Apple (o mesmo do Final Cut). O original fica em audio/<take>_48k_crua.wav e o resultado em
audio/<take>_48k.wav, em 32 bits (o pico refeito passa de 0 dBFS: em 24 bits ele cortaria de novo). Rode antes do frases.py.
Uso: python src/trata_voz.py C0011 [mistura do isolador, 0 a 100; padrao 50]   (100 limpa mais, mas a voz pode ficar metalica)"""
import os, shutil, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import E, TMP, MAC, SR, le_audio, grava_audio, energia_db
from frases import wav48

DECLIP = 'volume=-8dB,adeclip=window=55:overlap=75:arorder=12:threshold=4:hsize=1000:method=save,volume=8dB'


def piso(x):
    e = energia_db(x, sr=SR); return float(np.percentile(e, 8)), float(np.percentile(e, 95))


def atraso(x, y):
    """amostras que y vem depois de x (o isolador devolve o som atrasado): correlacao no trecho mais forte"""
    n = min(len(x), len(y), 20 * SR); e = np.convolve(np.abs(x[:len(x) // 480 * 480]).reshape(-1, 480).mean(1), np.ones(max(1, n // 480)), 'valid')
    i = int(np.argmax(e)) * 480; a, b = x[i:i + n], y[i:i + n]; m = 2 ** int(np.ceil(np.log2(2 * n)))
    c = np.fft.irfft(np.fft.rfft(b, m) * np.conj(np.fft.rfft(a, m)), m); k = int(np.argmax(np.abs(c[:SR // 2])))
    return k


def isola(ent, mistura):
    exe = f'{TMP}/isola_voz'
    if not os.path.exists(exe):
        subprocess.run(['swiftc', '-O', '-suppress-warnings', '-o', exe, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extras', 'isola_voz.swift')], check=True)
    sai = f'{TMP}/_voz_iso.wav'
    subprocess.run([exe, ent, sai, str(mistura)], check=True, stdout=subprocess.DEVNULL)
    return le_audio(sai)


if __name__ == '__main__':
    take, mist = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 50
    arq, crua = f'{E}/audio/{take}_48k.wav', f'{E}/audio/{take}_48k_crua.wav'
    if not os.path.exists(crua):
        os.replace(wav48(take), crua)
    x = le_audio(crua); n = len(x); est = int((np.abs(x) > .985).sum())
    print('%s: %.1f s | amostras estouradas %d | pausa %.0f dB, voz %.0f dB' % (take, n / SR, est, *piso(x)))
    y = x
    if est > 20:
        d = f'{TMP}/_voz_declip.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', crua, '-af', 'pan=mono|c0=c0,' + DECLIP, '-c:a', 'pcm_f32le', d], check=True)
        y = le_audio(d)[:n]; y = np.pad(y, (0, n - len(y)))
    if mist > 0 and MAC and shutil.which('swiftc'):
        ent = f'{TMP}/_voz_ent.wav'; grava_audio(ent, y * 10 ** (-6 / 20), codec='pcm_f32le')
        z = isola(ent, mist); k = atraso(y, z); z = z[k:k + n]; z = np.pad(z, (0, n - len(z)))
        tmp = f'{TMP}/_voz_z.wav'; grava_audio(tmp, z, codec='pcm_f32le')
        y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', tmp, '-af', 'volume=6dB,highshelf=f=8500:g=2', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                         capture_output=True, check=True).stdout, np.float32)[:n]
        print('isolador da Apple a %d%%, atraso de %d amostras tirado' % (mist, k))
    elif mist > 0:
        print('sem o isolador da Apple (so existe no Mac): se ainda tiver eco ou ruido, use o "limpar fala" do Magnific (src/limpa_prepara.py; diga o custo antes)')
    grava_audio(arq, np.stack([y, y], 1), codec='pcm_f32le')
    print('pronto: pausa %.0f dB, voz %.0f dB -> %s (original em %s)' % (*piso(y), os.path.basename(arq), os.path.basename(crua)))
