# -*- coding: utf-8 -*-
"""Audio: voz (limpa pelo Magnific quando houver audio/limpa/) a 1,2x com fades de 30 ms em cada emenda e o mesmo nivel em
toda frase (+-3 dB); trilha do projeto abaixando sob a voz (15-18 LU abaixo) e subindo no gancho e no fim; efeitos sonoros
de sfx.json. Saida: _render/mix.wav + voz.wav, trilha.wav, efeitos.wav.
Uso: python src/audio.py --so-voz  (1a passada: so a voz, para tipos.py e sfx.py)  |  python src/audio.py  (mix final)"""
import json, os, subprocess, sys, re
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP, FPS, SR, le_audio as le, grava_audio as grava
import projeto as P

edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))
TOTAL = edl['total'] / FPS
N = int(round(TOTAL * SR))


def lufs(path):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', o)
    tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)
    return float(m[-1]) if m else None, float(tp[-1]) if tp else None


def rampa(n, sobe=True):
    r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))
    return r if sobe else r[::-1]


def voz():
    v = np.zeros(N, np.float32)
    f = int(0.03 * SR)
    ativo = np.zeros(N, bool)
    pedacos = []
    # voz limpa ("limpar fala" do Magnific, so os trechos usados: src/limpa_prepara.py) ou o audio cru do take
    limpa = mapa = None
    if P.VOZ_LIMPA and os.path.exists(f'{E}/audio/limpa/mapa.json') and os.path.exists(f'{E}/audio/limpa/voz_limpa.flac'):
        limpa = le(f'{E}/audio/limpa/voz_limpa.flac')
        mapa = {m['bloco']: m for m in json.load(open(f'{E}/audio/limpa/mapa.json', encoding='utf-8'))}
    for a in edl['auds']:
        dur = a['quadros'] / FPS
        vel = a.get('vel', 1.0)
        if mapa is not None:
            m = mapa[a['bloco']]
            assert abs(m['fonte0'] - max(0.0, a['ini'] - 0.12)) < 1e-3, ('mapa da voz limpa desatualizado: rode limpa_prepara.py de novo', a['bloco'])
            i0 = int(round((m['pos'] + a['ini'] - m['fonte0']) * SR))
            trecho = limpa[i0:i0 + int(round((dur * vel + 0.05) * SR))]
        else:
            trecho = le(f'{E}/audio/{a["clipe"]}_48k.wav', a['ini'], a['ini'] + dur * vel + 0.05)
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                                          '-af', f'atempo={vel}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                         input=np.asarray(trecho, np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
        n = int(round(dur * SR))
        x = np.pad(x, (0, max(0, n - len(x))))[:n]
        pedacos.append((a, x))
    # mesmo nivel em toda frase (o take C0010 e as frases mais baixas): RMS so nos trechos de fala, +-3 dB no maximo
    def rms_fala(x):
        q = x[:len(x) // 480 * 480].reshape(-1, 480)
        e = np.sqrt((q ** 2).mean(1))
        lim = np.percentile(e, 70) * 0.25
        return float(np.sqrt((e[e > lim] ** 2).mean()))
    niveis = [20 * np.log10(rms_fala(x) + 1e-9) for _, x in pedacos]
    alvo = float(np.median(niveis))
    ultimo = {}   # fala que fecha um trecho (vem cartela ou o fim depois): a cauda some devagar, sem "cortar" a palavra
    blocos = edl['blocos']
    for i, bl in enumerate(blocos):
        if bl['tipo'] == 'fala':
            prox = blocos[i + 1] if i + 1 < len(blocos) else None
            ultimo[bl['id']] = prox is None or prox['tipo'] in ('card', 'fim')
    for (a, x), nv in zip(pedacos, niveis):
        lim = getattr(P, 'NIVEL_MAX', 3)   # quem fala com muita variacao de volume pede mais que +-3 dB
        g = float(np.clip(alvo - nv, -lim, lim))
        x = x * 10 ** (g / 20)
        x[:f] *= rampa(f)
        fo = int(0.15 * SR) if ultimo.get(a['bloco']) else f
        x[-fo:] *= rampa(fo, False)
        i0 = int(round(a['tl'] / FPS * SR))
        n = len(x)
        v[i0:i0 + n] += x[:N - i0]
        ativo[i0:i0 + n] = True
        print('  %-4s %s ganho %+.1f dB' % (a['bloco'], a['clipe'], g))
    return v, ativo


def trilha():
    """trilha do banco gratis (v3: Dominion), com atraso para a batida cair no 1o corte"""
    mu = edl['musica']
    m = le(f'{E}/{mu["arquivo"]}', canais=2)
    m = m[int(round(mu.get('offset', 0) * SR)):]
    m = np.concatenate([np.zeros((int(round(mu.get('atraso', 0) * SR)), 2), np.float32), m])
    out = m[:N]
    return np.pad(out, ((0, max(0, N - len(out))), (0, 0)))


def efeitos():
    """v3: efeitos sonoros de CapCut (banco gratis): whoosh nos cortes e tipografias, pop nas palavras grandes, impacto
    grave no "meses" (so grave, cai em cima da fala), ding no logo. Picos alinhados ao momento (sfx.json, src/sfx.py)."""
    if not os.path.exists(f'{E}/sfx.json'):
        return np.zeros((N, 2), np.float32)
    ev = json.load(open(f'{E}/sfx.json', encoding='utf-8'))
    out = np.zeros((N, 2), np.float32)
    cache = {}
    for e in ev:
        if e['som'] not in cache:
            x = le(f'{E}/audio/sfx/{e["som"]}.mp3')
            if e['som'] == 'impacto':
                x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                                                  '-af', 'lowpass=f=190,lowpass=f=190', '-f', 'f32le', '-'], input=x.tobytes(),
                                                 capture_output=True, check=True).stdout, np.float32)
            x = x / (np.abs(x).max() + 1e-9)
            h = 480
            n = len(x) // h
            env = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1))
            q = int(np.argmax(env))
            if e['som'] == 'impacto':   # o grave cresce devagar (pico 0,4 s depois): na palavra cai o ataque, senao ele soa antes dela
                q = int(np.argmax(env > env.max() * 10 ** (-10 / 20)))
            cache[e['som']] = (x, q * h)
        x, pico = cache[e['som']]
        x = x * 10 ** (e['db'] / 20)
        if e.get('dur'):
            n = int(e['dur'] * SR)
            x = x[:pico + n].copy()
            f = min(len(x), int(0.25 * SR))
            x[-f:] *= rampa(f, False)
        i0 = int(round(e['t'] * SR)) - pico
        a, b = max(0, i0), min(N, i0 + len(x))
        if b > a:
            out[a:b] += x[a - i0:b - i0, None]
    return out


if __name__ == '__main__':
    v, ativo = voz()
    # nivel de entrada da compressao sempre igual (-20 LUFS) e sem estourar de novo o pico que o adeclip refez acima de 0 dBFS
    v = v * (0.5 / (np.abs(v).max() + 1e-9))
    grava(f'{TMP}/voz_crua.wav', v)
    l0, _ = lufs(f'{TMP}/voz_crua.wav')
    v = v * min(10 ** ((-20 - l0) / 20), 0.97 / (np.abs(v).max() + 1e-9))
    grava(f'{TMP}/voz_crua.wav', v)
    # voz: passa-alta, compressao leve, depois normaliza (2 passadas) para -16 LUFS
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/voz_crua.wav', '-af',
                    'highpass=f=80,lowpass=f=15500,acompressor=threshold=-24dB:ratio=2.5:attack=6:release=140:makeup=1',
                    f'{TMP}/voz_comp.wav'], check=True)
    o = subprocess.run(['ffmpeg', '-nostats', '-i', f'{TMP}/voz_comp.wav', '-af', 'loudnorm=I=-16:TP=-2:LRA=9:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/voz_comp.wav', '-af',
                    f"loudnorm=I=-16:TP=-2:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
                    f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
                    '-ar', '48000', f'{TMP}/voz.wav'], check=True)
    if '--so-voz' in sys.argv:   # 1a passada: so a voz (as tipografias e os efeitos se alinham nela)
        print('voz.wav pronta')
        sys.exit(0)
    vz = le(f'{TMP}/voz.wav')[:N]
    vz = np.pad(vz, (0, N - len(vz)))
    # trilha: EQ fixo tirando 2,6 kHz (faixa da voz) e envelope: baixa sob a voz, sobe nos cards/abertura/fim
    m = trilha()
    grava(f'{TMP}/trilha_crua.wav', m)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/trilha_crua.wav', '-af',
                    'equalizer=f=2600:t=q:w=1.1:g=-4.5', f'{TMP}/trilha_eq.wav'], check=True)
    m = le(f'{TMP}/trilha_eq.wav', canais=2)[:N]
    m = np.pad(m, ((0, max(0, N - len(m))), (0, 0)))
    BAIXO = float(os.environ.get('TRILHA_BAIXO', '-15.5'))   # dB sob a voz
    ALTO = BAIXO + 7.0                                      # nos cards / abertura / fim
    env = np.full(N, ALTO, np.float32)
    # regioes de voz com rampas: desce 250 ms antes, sobe 200 ms depois
    idx = np.flatnonzero(np.diff(np.concatenate([[0], ativo.astype(np.int8), [0]])))
    for s, e in zip(idx[0::2], idx[1::2]):
        env[s:e] = BAIXO
        r1 = int(0.25 * SR)
        a = max(0, s - r1)
        env[a:s] = np.minimum(env[a:s], ALTO + (BAIXO - ALTO) * rampa(s - a))
        r2 = int(0.20 * SR)
        b = min(N, e + r2)
        env[e:b] = np.minimum(env[e:b], BAIXO + (ALTO - BAIXO) * rampa(b - e))
    g = 10 ** (env / 20)
    # entrada de 40 ms e saida de 2,5 s no fim
    g[:int(0.04 * SR)] *= rampa(int(0.04 * SR))
    fo = int(2.5 * SR)
    g[-fo:] *= rampa(fo, False)
    # a trilha chega normalizada: referencia -16 LUFS
    lm, _ = None, None
    grava(f'{TMP}/_m.wav', m)
    lm, _ = lufs(f'{TMP}/_m.wav')
    m = m * (10 ** ((-16 - lm) / 20)) * g[:, None]
    grava(f'{TMP}/trilha.wav', m)
    fx = efeitos()
    grava(f'{TMP}/efeitos.wav', fx)
    mix = m + vz[:, None] + fx
    grava(f'{TMP}/mix_crua.wav', mix)
    # master: limitador e -14 LUFS / -1 dBTP
    o = subprocess.run(['ffmpeg', '-nostats', '-i', f'{TMP}/mix_crua.wav', '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/mix_crua.wav', '-af',
                    f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
                    f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.89:level=false,aresample=48000",
                    '-ar', '48000', '-c:a', 'pcm_s24le', f'{TMP}/mix.wav'], check=True)
    # medicoes: voz x trilha so nos trechos de fala
    sel = ativo
    grava(f'{TMP}/_v.wav', vz[sel])
    grava(f'{TMP}/_t.wav', m[sel])
    lv, _ = lufs(f'{TMP}/_v.wav')
    lt, _ = lufs(f'{TMP}/_t.wav')
    li, tp = lufs(f'{TMP}/mix.wav')
    print('sob a fala: voz %.1f LUFS, trilha %.1f LUFS -> trilha %.1f LU abaixo' % (lv, lt, lv - lt))
    print('mix final: %.1f LUFS integrado, pico %.1f dBFS, %.2f s' % (li, tp, TOTAL))
