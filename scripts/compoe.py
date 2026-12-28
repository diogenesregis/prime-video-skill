# -*- coding: utf-8 -*-
"""Composicao final (padrao Prime): le _render/base.mov quadro a quadro, aplica o filtro elegante, o zoom lento e as
transicoes, e desenha o titulo do gancho, o lower third, as placas de lugar, as cartelas de pergunta (entrevista), as
tipografias em tela cheia, a legenda com a palavra falada em azul e o encerramento; codifica com o mix.
Uso: python src/compoe.py saida.mp4  |  python src/compoe.py --png q1,q2,... verify/frames.jpg"""
import json, os, subprocess, sys, re, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from comum import E, TMP, FPS
from linha import CARDS
import projeto as P
import filtro as FI   # filtro elegante (pedido do Diogenes no suporte: "usei o original" nao serve)
import cv2


class RT:   # retoque de objeto na cena: nenhum por padrao (o do Bierley, tomada/persiana/fachada, esta em scripts/extras)
    @staticmethod
    def aplica(idx, fr):
        return fr


NOME, CARGO = P.NOME, P.CARGO   # lower third na 1a aparicao de quem fala (None = sem)

W, H = 1080, 1920
edl = json.load(open(f'{E}/edl.json', encoding='utf-8'))
PAL = json.load(open(f'{E}/palavras.json', encoding='utf-8'))
BLOCOS = edl['blocos']
TOTAL = edl['total']
F = f'{E}/fonts'
AZUL_A, AZUL_B = (143, 193, 255), (58, 134, 240)   # degrade do destaque (claro -> azul Prime iluminado)
AZUL_CLARO = (150, 186, 228)                        # #96BAE4 da paleta
NAVY = (6, 33, 63)

_fc = {}


def inter(peso, tam):
    k = ('i', peso, tam)
    if k not in _fc:
        f = ImageFont.truetype(f'{F}/InterTight-VariableFont_wght.ttf', tam)
        f.set_variation_by_axes([peso])
        _fc[k] = f
    return _fc[k]


def sync(tam, bold=True):
    k = ('s', bold, tam)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{F}/Syncopate-{"Bold" if bold else "Regular"}.ttf', tam)
    return _fc[k]


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


# ---------- texto ----------
def largura(txt, fnt, track=0):
    if not track:
        return fnt.getlength(txt)
    return sum(fnt.getlength(c) for c in txt) + track * (len(txt) - 1)


def desenha_track(d, xy, txt, fnt, fill, track):
    x, y = xy
    for c in txt:
        d.text((x, y), c, font=fnt, fill=fill)
        x += fnt.getlength(c) + track


def linha_rica(txt, tam, leve=300, forte=700):
    """'*palavra*' = destaque (Inter Bold em degrade azul). Devolve RGBA da linha."""
    partes = re.split(r'(\*[^*]+\*)', txt)
    segs = [(p.strip('*'), p.startswith('*')) for p in partes if p]
    asc = inter(forte, tam).getmetrics()[0]
    desc = inter(forte, tam).getmetrics()[1]
    w = int(sum(inter(forte if b else leve, tam).getlength(s) for s, b in segs)) + 8
    h = asc + desc + 8
    branco = Image.new('L', (w, h), 0)
    azul = Image.new('L', (w, h), 0)
    db, da = ImageDraw.Draw(branco), ImageDraw.Draw(azul)
    x = 0
    for s, b in segs:
        f = inter(forte if b else leve, tam)
        (da if b else db).text((x, 4), s, font=f, fill=255)
        x += f.getlength(s)
    rgba = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    rgba.putalpha(branco)
    # degrade vertical no destaque
    g = np.linspace(0, 1, h)[:, None]
    cor = (np.array(AZUL_A)[None, None, :] * (1 - g[..., None]) + np.array(AZUL_B)[None, None, :] * g[..., None])
    cor = np.broadcast_to(cor, (h, w, 3)).astype(np.uint8)
    az = Image.fromarray(np.dstack([cor, np.array(azul)]))
    rgba = Image.alpha_composite(rgba, az)
    return rgba


def sombra(img, raio=10, forca=0.6, dy=3):
    """sombra suave atras de um RGBA (para ler em fundo claro)"""
    a = np.array(img.split()[-1], np.float32) / 255
    pad = raio * 3
    big = Image.new('L', (img.width + 2 * pad, img.height + 2 * pad), 0)
    big.paste(Image.fromarray((a * 255).astype(np.uint8)), (pad, pad + dy))
    big = big.filter(ImageFilter.GaussianBlur(raio))
    s = Image.new('RGBA', big.size, (0, 0, 0, 0))
    s.putalpha(big.point(lambda v: int(v * forca)))
    s.alpha_composite(img, (pad, pad))
    return s, pad


# ---------- composicao em numpy ----------
def cola(fr, rgba, x, y, alfa=1.0):
    """fr: HxWx3 float32 0-1; rgba PIL"""
    if alfa <= 0:
        return
    a = np.asarray(rgba, np.float32) / 255
    h, w = a.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] * alfa
    fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - al) + sub[..., :3] * al


# ---------- legendas ----------
CURTAS = {'a', 'o', 'e', 'de', 'da', 'do', 'em', 'com', 'que', 'um', 'uma', 'para', 'no', 'na', 'os', 'as', 'nos', 'das',
          'dos', 'ao', 'à', 'se', 'por', 'pelo', 'pela', 'eu', 'ela', 'ele', 'é', 'mais', 'essa', 'esse', 'me', 'te', 'lhe',
          'eles', 'elas', 'você', 'só', 'nessa', 'nesse', 'toda', 'todo', 'já', 'como', 'algumas', 'alguns', 'muito',
          'dentro', 'quem', 'quando', 'sua', 'seu', 'meu', 'minha', 'não', 'também', 'desses', 'dessas', 'desse',
          'dessa', 'deste', 'desta', 'esses', 'essas', 'este', 'esta', 'aquele', 'aquela', 'alguma', 'algum',
          'própria', 'próprio', 'nossa', 'nosso', 'nossas', 'nossos'}
ANTES_BOM = {'que', 'para', 'com', 'e', 'como', 'porque', 'mas', 'ou', 'quando', 'onde'}
ANTES_RUIM = {'de', 'da', 'do', 'das', 'dos', 'em', 'no', 'na'}
LEG_TAM = 46
LEG_MAX = 780


def cabe(palavras, com_pena=False):
    """quebra em ate 2 linhas <= LEG_MAX; devolve linhas ou None (com_pena: (linhas, pena))"""
    f = inter(600, LEG_TAM)
    txt = ' '.join(palavras)
    if f.getlength(txt) <= 700 and len(palavras) <= 7:
        return ([txt], 0) if com_pena else [txt]
    melhor = None
    for k in range(1, len(palavras)):
        a, b = ' '.join(palavras[:k]), ' '.join(palavras[k:])
        if f.getlength(a) > LEG_MAX or f.getlength(b) > LEG_MAX:
            continue
        ult = re.sub(r'[^\wáéíóúâêôãõç]', '', palavras[k - 1].lower())
        pena = abs(f.getlength(a) - f.getlength(b)) / 100
        if ult in CURTAS:
            pena += 6
        if palavras[k - 1][-1] in ',.?':
            pena -= 4
        prox = re.sub(r'[^\wáéíóúâêôãõç]', '', palavras[k].lower())
        if prox in ANTES_BOM:
            pena -= 1.5
        if prox in ANTES_RUIM and palavras[k - 1][-1] not in ',.?':
            pena += 3
        if melhor is None or pena < melhor[0]:
            melhor = (pena, [a, b])
    if com_pena:
        return (melhor[1], melhor[0]) if melhor else (None, 99)
    return melhor[1] if melhor else None


def _limpa(p):
    return re.sub(r'[^\wáéíóúâêôãõçà]', '', p.lower())


def _divide(ws):
    """parte uma oracao longa em pedacos que cabem (sem terminar em palavra curta)"""
    if cabe([w[0] for w in ws]) and ws[-1][2] - ws[0][1] <= 4.4:
        return [ws]
    melhor = None
    for k in range(2, len(ws) - 1):
        a, b = ws[:k], ws[k:]
        pena = abs((a[-1][2] - a[0][1]) - (b[-1][2] - b[0][1]))
        if _limpa(a[-1][0]) in CURTAS:
            pena += 5
        if a[-1][0][-1] == ',':
            pena -= 1.5
        if _limpa(b[0][0]) in ANTES_BOM:
            pena -= 1.0
        if _limpa(b[0][0]) in ANTES_RUIM:
            pena += 3
        if not cabe([w[0] for w in a]):
            pena += 50
        if melhor is None or pena < melhor[0]:
            melhor = (pena, k)
    k = melhor[1] if melhor else len(ws) // 2
    return _divide(ws[:k]) + _divide(ws[k:])


def janelas_tipo():
    return [acha_tipo(T)[2:] for T in TIPOS]


def janelas_tokens():
    """(t0, t1, palavras da tipografia): so essas saem da legenda (o resto da frase fica na legenda, antes)"""
    out = []
    for T in TIPOS:
        _, _, t0, t1 = acha_tipo(T)
        toks = {_norm(tok.strip('*').replace('|', '')) for ln in T['linhas'] for tok in ln.split()}
        out.append((t0, t1, toks))
    return out


def inicio_bloco(w):
    """inicio (s) do bloco a que a palavra pertence (pelo palavras.json, nao pelo tempo: o Whisper pode adiantar a palavra)"""
    for b in BLOCOS:
        if b['id'] in PAL and any(x is w or (x[0] == w[0] and abs(x[1] - w[1]) < 1e-6) for x in PAL[b['id']]):
            return b['ini'] / FPS
    return 0.0


QUEBRA = {id(PAL[b][i]) for b, ii in getattr(P, 'QUEBRAS', {}).items() if b in PAL for i in ii}   # palavra que sempre comeca legenda nova


def legendas():
    """oracoes (quebra em , . ?) empacotadas em legendas de ate 2 linhas e ~4,4 s; nada de legenda durante a tipografia
    (o texto ja esta na tela); fala do telefone sempre separada"""
    jan = janelas_tokens()
    caps, atual = [], []
    for b in BLOCOS:
        if b['tipo'] == 'fala':
            atual.append(b)
        else:
            if atual:
                caps.append(atual)
            atual = [b] if b['tipo'] == 'fone' else []
            if b['tipo'] == 'fone':
                caps.append(atual)
                atual = []
    if atual:
        caps.append(atual)
    trechos = []   # (palavras, limite final)
    for cap in caps:
        fim_cap = (cap[-1]['ini'] + cap[-1]['n']) / FPS
        run = []
        for w in [w for b in cap for w in PAL[b['id']]]:
            dentro = [j for j in jan if j[0] - 0.3 <= w[1] < j[1] and _norm(w[0]) in j[2]]
            if dentro:
                if run:
                    trechos.append((run, dentro[0][0]))
                    run = []
                continue
            run.append(w)
        if run:
            trechos.append((run, fim_cap))
    out = []
    for ws, limite in trechos:
        oracoes, o = [], []
        for w in ws:
            if id(w) in QUEBRA and o:
                oracoes.append(o)
                o = []
            o.append(w)
            if w[0][-1] in ',.?':
                oracoes.append(o)
                o = []
        if o:
            oracoes.append(o)
        pedacos = [p for oc in oracoes for p in _divide(oc)]
        grupos = []
        for p in pedacos:
            if grupos and id(p[0]) not in QUEBRA:
                ant = grupos[-1]
                # nao emenda frase nova numa legenda que ja terminou em ponto (so pergunta curta, tipo "Uma frase?")
                fim_frase = ant[-1][0][-1] == '.' or (ant[-1][0][-1] == '?' and len(ant) > 3)
                tent = ant + p
                ln, pena = cabe([w[0] for w in tent], True)
                if not fim_frase and ln and pena < 2 and tent[-1][2] - tent[0][1] <= 4.4:
                    grupos[-1] = tent
                    continue
            grupos.append(list(p))
        for k, gr in enumerate(grupos):
            ini = gr[0][1] - 2 / FPS
            ini = max(ini, inicio_bloco(gr[0]))   # nada de legenda nova no ultimo quadro do plano anterior
            if k + 1 < len(grupos):
                prox = grupos[k + 1][0][1] - 2 / FPS
                fim = prox if prox - gr[-1][2] < 0.7 else gr[-1][2] + 0.3
            else:
                fim = min(limite, gr[-1][2] + 0.35)
            out.append(dict(ini=ini, fim=min(fim, limite), linhas=cabe([x[0] for x in gr]),
                            ws=[(x[0], x[1], x[2]) for x in gr]))
    return out


def img_legenda(linhas, destaque=-1):
    """v3: palavra que esta sendo falada em azul (legenda de CapCut), mesma fonte e mesmo lugar (nada pula)"""
    f = inter(600, LEG_TAM)
    lh = int(LEG_TAM * 1.22)
    w = int(max(f.getlength(l) for l in linhas)) + 20
    h = lh * len(linhas) + 16
    im = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    k = 0
    for i, l in enumerate(linhas):
        lw = f.getlength(l)
        x = (w - lw) / 2
        for j, pal in enumerate(l.split(' ')):
            cor = AZUL_A + (255,) if k == destaque else (255, 255, 255, 255)
            d.text((x, 4 + i * lh), pal, font=f, fill=cor, stroke_width=2, stroke_fill=(0, 0, 0, 255))
            x += f.getlength(pal + ' ')
            k += 1
    s, pad = sombra(im, raio=9, forca=0.55, dy=3)
    return s, pad


# ---------- fundos das cartelas ----------
def quadro_base(idx):
    # ja com o retoque; o nome leva a data do base.mov (cache velho de outra montagem nunca e reaproveitado)
    out = f'{TMP}/q3_{int(os.path.getmtime(f"{TMP}/base.mov"))}_{idx}.png'
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/base.mov', '-vf',
                        f"select='eq(n\\,{idx})',scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",
                        '-frames:v', '1', out], check=True)
        a = np.asarray(Image.open(out).convert('RGB'), np.float32) / 255
        a = RT.aplica(idx, a.copy())
        Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)
    return Image.open(out).convert('RGB')


def fundo_escuro(img):
    """desfoca, escurece e puxa para o azul-marinho da Prime; maior que a tela para o empurrao lento"""
    p = img.resize((270, 480), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9))
    p = p.resize((int(W * 1.08), int(H * 1.08)), Image.BICUBIC)
    a = np.asarray(p, np.float32) / 255
    a = a * 0.30 + np.array(NAVY, np.float32)[None, None] / 255 * 0.35
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    cy, cx = a.shape[0] * 0.42, a.shape[1] * 0.5
    r = np.sqrt(((yy - cy) / a.shape[0]) ** 2 + ((xx - cx) / a.shape[1]) ** 2)
    a = a * (1 - 0.55 * np.clip(r / 0.6, 0, 1) ** 1.6)[..., None]
    # brilho azul suave (luz do feed da Prime), embaixo a direita
    gl = np.exp(-(((yy - a.shape[0] * 0.78) / (a.shape[0] * 0.28)) ** 2 + ((xx - a.shape[1] * 0.85) / (a.shape[1] * 0.45)) ** 2))
    a = a + gl[..., None] * np.array([0.0, 0.16, 0.42])[None, None] * 0.55
    return np.clip(a, 0, 1).astype(np.float32)


def empurra(bg, t):
    """bg float maior que a tela; t 0-1 -> recorte central com zoom lento 1.00 -> 1.035"""
    z = 1.0 + 0.035 * t
    hh, ww = bg.shape[:2]
    cw, ch = int(round(ww / 1.08 / z)), int(round(hh / 1.08 / z))
    x0, y0 = (ww - cw) // 2, (hh - ch) // 2
    crop = Image.fromarray((bg[y0:y0 + ch, x0:x0 + cw] * 255).astype(np.uint8))
    return np.asarray(crop.resize((W, H), Image.BILINEAR), np.float32) / 255


def cabecalho(fr, k):
    """linha fina + PRIME TECNOLOGIA (como nos posts do feed)"""
    L = int(360 * ease(k / 8))
    if L > 0:
        fr[300:302, 80:80 + L] = fr[300:302, 80:80 + L] * 0.4 + 0.6
    lab = CACHE.get('label')
    if lab is None:
        f = sync(19)
        w = int(largura('PRIME TECNOLOGIA', f, 4)) + 4
        im = Image.new('RGBA', (w, 30), (255, 255, 255, 0))
        desenha_track(ImageDraw.Draw(im), (0, 2), 'PRIME TECNOLOGIA', f, (255, 255, 255, 210), 4)
        CACHE['label'] = lab = im
    cola(fr, lab, 1000 - lab.width, 286, ease((k - 2) / 8))


CACHE = {}


def linhas_texto(linhas, tam, entra, k, fr, x, y0, lh, sombra_forte=False):
    for i, l in enumerate(linhas):
        key = ('l', l, tam, sombra_forte)
        if key not in CACHE:
            im = linha_rica(l, tam)
            CACHE[key] = sombra(im, raio=14 if sombra_forte else 10, forca=0.75 if sombra_forte else 0.5, dy=3)
        im, pad = CACHE[key]
        t = ease((k - entra[i]) / 7)
        if t <= 0:
            continue
        cola(fr, im, x - pad, int(y0 + i * lh + (1 - t) * 28) - pad, t)


def card(bloco, k):
    cid = bloco['id']
    if cid not in CACHE:
        prox = BLOCOS[[b['id'] for b in BLOCOS].index(cid) + 1]
        CACHE[cid] = fundo_escuro(quadro_base(prox['ini']))
    fr = empurra(CACHE[cid], k / max(1, bloco['n'] - 1))
    cabecalho(fr, k)
    linhas = CARDS[cid]
    tam, lh = 74, 90
    y0 = 860 - len(linhas) * lh // 2
    linhas_texto(linhas, tam, [3 + 4 * i for i in range(len(linhas))], k, fr, 80, y0, lh)
    return fr


def gradiente_topo(fr, forca=0.86, ate=1200):
    g = (forca * (1 - np.linspace(0, 1, ate) ** 1.4))[:, None, None]
    fr[:ate] *= (1 - g)


def hook(fr, k, n):
    # titulo da capa no alto (mesmo desenho do gancho do Bierley); sai nos ultimos 6 quadros, antes da voz
    sai = 1 - ease((k - (n - 7)) / 6)
    gradiente_topo(fr, forca=0.86 * sai)
    ls = P.GANCHO
    if sai <= 0:
        return
    tmp = fr.copy()
    linhas_texto(ls, 76, [5 + 5 * i for i in range(len(ls))], k, tmp, 80, 300, 92, sombra_forte=True)
    fr[:] = fr * (1 - sai) + tmp * sai


def sombra_inferior(fr, alfa):
    """faixa escura suave, mais forte a esquerda, atras do lower third / super (fachada branca, camisa azul)"""
    if 'sombra_inf' not in CACHE:
        yy, xx = np.mgrid[0:300, 0:W]
        v = np.exp(-((yy - 150) / 105.0) ** 2) * np.clip(1.15 - xx / 900.0, 0, 1) ** 1.2
        CACHE['sombra_inf'] = (0.62 * v)[..., None].astype(np.float32)
    g = CACHE['sombra_inf'] * alfa
    fr[1080:1380] *= (1 - g)


def lower_third(fr, k):
    sai = 1 - ease((k - getattr(P, 'LT_FIM', 160)) / 14)
    if sai <= 0 or not NOME:
        return
    sombra_inferior(fr, ease(k / 6) * sai)
    L = int(320 * ease((k - 2) / 8))
    if L > 0:
        fr[1236:1238, 80:80 + L] = fr[1236:1238, 80:80 + L] * 0.15 + np.array(AZUL_CLARO, np.float32) / 255 * 0.85
    if 'lt' not in CACHE:
        f = sync(30)
        w = int(largura(NOME.upper(), f, 3)) + 6
        a = Image.new('RGBA', (w, 44), (255, 255, 255, 0))
        desenha_track(ImageDraw.Draw(a), (0, 2), NOME.upper(), f, (255, 255, 255, 255), 3)
        b = Image.new('RGBA', (900, 50), (255, 255, 255, 0))
        ImageDraw.Draw(b).text((0, 2), CARGO, font=inter(450, 32), fill=(255, 255, 255, 235))
        CACHE['lt'] = (sombra(a, 10, 0.6), sombra(b, 10, 0.6))
    (a, pa), (b, pb) = CACHE['lt']
    t1, t2 = ease((k - 4) / 7), ease((k - 7) / 7)
    cola(fr, a, 80 - pa, int(1182 + (1 - t1) * 14) - pa, t1 * sai)
    cola(fr, b, 80 - pb, int(1250 + (1 - t2) * 14) - pb, t2 * sai)


def super_lugar(fr, k, txt, y=1190):
    """super de lugar e ano: placa azul-marinho translucida com Syncopate branca (le em fachada branca e em camisa azul)"""
    key = ('sup', txt)
    if key not in CACHE:
        f = sync(26)
        tw = int(largura(txt, f, 4))
        pw, ph = tw + 40, 58
        a = Image.new('RGBA', (pw, ph), NAVY + (215,))
        d = ImageDraw.Draw(a)
        d.rectangle([0, 0, 3, ph], fill=AZUL_CLARO + (255,))
        desenha_track(d, (22, 13), txt, f, (255, 255, 255, 255), 4)
        CACHE[key] = a
    a = CACHE[key]
    t = ease((k - 2) / 7)
    w = int(a.width * ease(k / 8))
    if w > 4:
        cola(fr, a.crop((0, 0, w, a.height)), 80, int(y + (1 - t) * 10), min(1.0, 0.25 + t))


def logo_branco():
    """logo branco da Prime: edit/fonts/logo_branco.png ou, se nao houver, o 'prime1 1.png' da pasta ID VISUAL do cliente
    (Identidade Visual Clientes/PRIME TECNOLOGIA/ID VISUAL), achado subindo a partir de projeto.PASTA"""
    f = f'{F}/logo_branco.png'
    if os.path.exists(f):
        return f
    d = P.PASTA
    for _ in range(6):
        c = os.path.join(d, 'ID VISUAL', 'prime1 1.png')
        if os.path.exists(c):
            return c
        d = os.path.dirname(d)
    raise SystemExit('logo da Prime nao achado: copie o logo branco (ID VISUAL/prime1 1.png do cliente) para edit/fonts/logo_branco.png')


def encerramento(k, n, ultimo):
    if 'fim' not in CACHE:
        CACHE['fim'] = (fundo_escuro(ultimo), np.asarray(ultimo, np.float32) / 255)
        logo = Image.open(logo_branco()).convert('RGBA')
        logo = logo.resize((460, int(logo.height * 460 / logo.width)), Image.LANCZOS)
        CACHE['logo'] = logo
        t1 = Image.new('RGBA', (1000, 140), (255, 255, 255, 0))
        d = ImageDraw.Draw(t1)
        f = inter(300, 44)
        for i, l in enumerate(['Tecnologia que entende', 'a rotina do cartório.']):
            d.text(((1000 - f.getlength(l)) / 2, 4 + i * 58), l, font=f, fill=(255, 255, 255, 255))
        CACHE['tag'] = t1
        t2 = Image.new('RGBA', (1000, 50), (255, 255, 255, 0))
        f2 = inter(500, 32)
        ImageDraw.Draw(t2).text(((1000 - f2.getlength('@primeparacartorios')) / 2, 4), '@primeparacartorios', font=f2,
                                fill=AZUL_CLARO + (255,))
        CACHE['arroba'] = t2
    bg, nitido = CACHE['fim']
    fr = empurra(bg, k / max(1, n - 1))
    if k < 18:  # o ultimo quadro do telefone desfoca e escurece devagar (respiro depois do "Boa tarde")
        u = ease(k / 18)
        fr = nitido * (1 - u) + fr * u
    logo = CACHE['logo']
    cola(fr, logo, (W - logo.width) // 2, int(760 + (1 - ease((k - 14) / 9)) * 20), ease((k - 14) / 9))
    cola(fr, CACHE['tag'], 40, int(1000 + (1 - ease((k - 20) / 9)) * 20), ease((k - 20) / 9))
    cola(fr, CACHE['arroba'], 40, int(1150 + (1 - ease((k - 24) / 9)) * 20), ease((k - 24) / 9))
    fim = n - 18
    if k > fim:
        fr = fr * (1 - ease((k - fim) / 18))
    return fr


# ---------- tipografia em tela cheia: o texto surge conforme ele fala ----------
# (bloco, inicio e fim no tempo da FONTE, linhas com *destaque*, tamanho por linha)
TIPOS = P.TIPOS   # so o FOCO da frase vai para a tela; "|" = silaba que entra no ritmo da fala


def _norm(p):
    return re.sub(r'[^\wáéíóúâêôãõçà]', '', p.lower())


def fonte_p_video(src, blocos):
    for bid in blocos:
        b = [x for x in BLOCOS if x['id'] == bid][0]
        a0, a1 = b['a'][1], b['a'][2]
        if a0 - 0.05 <= src <= a1 + 0.05:
            return b['ini'] / FPS + (src - a0) / b.get('vel', 1.0)
    raise SystemExit(f'tempo {src} fora dos blocos {blocos}')


def acha_tipo(T):
    """(tempo de cada palavra, fim da ultima, t0, t1) na linha do tempo atual. Os tempos de cada palavra foram conferidos
    no ataque da silaba e ficam em tipos_fonte.json no tempo da FONTE (assim valem com qualquer velocidade)."""
    i = TIPOS.index(T)
    tf = json.load(open(f'{E}/tipos_fonte.json', encoding='utf-8'))[i]
    tempos = [fonte_p_video(s, T['blocos']) for s in tf['inicio']]
    fim = fonte_p_video(tf['fim'], T['blocos'])
    ws = [w for bid in T['blocos'] for w in PAL[bid]]
    depois = [w[1] for w in ws if w[1] > fim - 0.05]
    prox = depois[0] if depois else fim + 0.6
    b0 = [x for x in BLOCOS if x['id'] == T['blocos'][0]][0]['ini'] / FPS
    t0 = max(tempos[0] - 0.08, b0)   # nunca antes do bloco (nao invade a cartela)
    corte = max([p['tl'] / FPS for p in edl['pecas'] if p['tl'] / FPS <= tempos[0] + 1e-6], default=b0)
    if tempos[0] - corte < 0.5:      # troca de plano logo antes da 1a palavra: ja entra desfocado no corte (nada de 2 ou 3 quadros nitidos)
        t0 = max(corte, b0)
    bN = [x for x in BLOCOS if x['id'] == T['blocos'][-1]][0]
    fim_b = (bN['ini'] + bN['n']) / FPS
    t1 = min(fim + 0.40, prox - 0.06, fim_b)   # nem depois do bloco (nao cobre o plano seguinte)
    if not depois and fim_b - t1 < 0.35:       # sobra curta: segura ate a troca (senao o rosto pisca calado por 2 ou 3 quadros)
        t1 = fim_b
    return tempos, fim, t0, t1


def ataques_voz():
    """inicios de silaba na voz do video (voz.wav): sobe 12 dB acima do fundo depois de >=40 ms baixo"""
    if 'ataques' in CACHE:
        return CACHE['ataques']
    sr = 16000
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{TMP}/voz.wav', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    hop = 160
    n = len(x) // hop
    db = 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9)
    at = []
    baixo = 0
    for i in range(1, n):
        if db[i] < -40:
            baixo += 1
        else:
            if baixo >= 4 and db[i] > -32:
                at.append(i * 0.01)
            if db[i] > -32:
                baixo = 0
    CACHE['ataques'] = np.array(at)
    return CACHE['ataques']


def prepara_tipos():
    out = []
    for T in TIPOS:
        tempos, fim, t0, t1 = acha_tipo(T)
        toks = [tok for ln in T['linhas'] for tok in ln.split()]
        dest = []
        for ln in T['linhas']:
            dentro = False
            for tok in ln.split():
                if tok.startswith('*'):
                    dentro = True
                dest.append(dentro)
                if tok.endswith('*'):
                    dentro = False
        itens, k = [], 0
        alturas = [int(tam * 1.14) for tam in T['tam']]
        y = 880 - sum(alturas) // 2
        for li, ln in enumerate(T['linhas']):
            x = 80
            for tok in ln.split():
                sil = tok.strip('*').split('|')
                txt = ''.join(sil)
                f = inter(700 if dest[k] else 300, T['tam'][li])
                im = palavra_img(txt, f, dest[k])
                ini = tempos[k]
                fimp = tempos[k + 1] - 0.03 if k + 1 < len(tempos) else fim
                # cada silaba entra no seu pedaco do tempo da palavra (proporcional ao tamanho)
                tot = len(txt)
                corte, acum = [], 0
                for s in sil:
                    corte.append((ini + (fimp - ini) * acum / tot * 0.92, int(f.getlength(txt[:acum + len(s)])) + (6 if acum + len(s) == tot else 0)))
                    acum += len(s)
                itens.append(dict(im=im, x=x, y=y, t=ini, silabas=corte, txt=txt))
                x += f.getlength(txt + ' ')
                k += 1
            fim_x = x - f.getlength(' ')
            limite = 930 if y + alturas[li] > 950 and y < 1536 else 1000   # faixa dos icones do Reels: ate x 930
            if fim_x > limite:
                raise SystemExit('TIPOGRAFIA PASSA DA BORDA: "%s" vai ate x %d (limite %d). Quebre a linha ou diminua o tam.'
                                 % (ln, fim_x, limite))
            y += alturas[li]
        # tipografia que comeca colada num corte (ex.: logo depois da cartela) ja entra desfocada, sem mostrar o plano nitido
        no_corte = any(abs(t0 - p['tl'] / FPS) < .5 / FPS for p in edl['pecas'])
        out.append(dict(t0=t0, t1=t1, itens=itens, no_corte=no_corte))
    return out


def palavra_img(txt, f, forte):
    asc, desc = f.getmetrics()
    w = int(f.getlength(txt)) + 6
    h = asc + desc + 6
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((0, 3), txt, font=f, fill=255)
    if forte:
        g = np.linspace(0, 1, h)[:, None, None]
        cor = (np.array(AZUL_A)[None, None] * (1 - g) + np.array(AZUL_B)[None, None] * g)
        cor = np.broadcast_to(cor, (h, w, 3)).astype(np.uint8)
    else:
        cor = np.full((h, w, 3), 255, np.uint8)
    return Image.fromarray(np.dstack([cor, np.array(m)]))


def fundo_tipo(fr):
    """o proprio quadro desfocado, escurecido e puxado pro azul-marinho (como as cartelas, mas vivo)"""
    im = Image.fromarray((np.clip(fr, 0, 1) * 255).astype(np.uint8)).resize((135, 240), Image.BILINEAR)
    im = im.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    a = np.asarray(im, np.float32) / 255
    if 'vinheta' not in CACHE:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((yy - H * 0.45) / H) ** 2 + ((xx - W * 0.5) / W) ** 2)
        gl = np.exp(-(((yy - H * 0.78) / (H * 0.28)) ** 2 + ((xx - W * 0.85) / (W * 0.45)) ** 2))
        CACHE['vinheta'] = ((1 - 0.55 * np.clip(r / 0.6, 0, 1) ** 1.6)[..., None].astype(np.float32),
                            (gl[..., None] * np.array([0.0, 0.16, 0.42])[None, None] * 0.55).astype(np.float32))
    vin, gl = CACHE['vinheta']
    return np.clip((a * 0.30 + np.array(NAVY, np.float32) / 255 * 0.35) * vin + gl, 0, 1)


def back(t, o=1.9):
    """entrada com sobra (o texto passa um pouco e volta), como o "salto" do CapCut"""
    t = max(0.0, min(1.0, t))
    return 1 + (o + 1) * (t - 1) ** 3 + o * (t - 1) ** 2


def tipografia(fr, f, T):
    t = f / FPS
    k = (t - T['t0']) * FPS
    bg = fundo_tipo(fr)
    if k < 5 and not T.get('no_corte'):   # o quadro desfoca e escurece em 5 quadros
        u = ease(k / 5)
        bg = fr * (1 - u) + bg * u
    for it in T['itens']:
        sil = it['silabas']
        if len(sil) == 1:
            u = (t - it['t'] + 2 / FPS) * FPS / 5
            if u > 0:
                e = back(u)
                cola(bg, it['im'], int(it['x']), int(it['y'] + (1 - e) * 22), min(1.0, u * 1.6))
            continue
        # silaba por silaba: a parte ja dita fica firme, a silaba nova entra em 3 quadros
        visto = 0
        for (ts, larg) in sil:
            u = (t - ts + 1 / FPS) * FPS / 4
            if u <= 0:
                break
            e = back(u)
            pedaco = it['im'].crop((visto, 0, min(larg, it['im'].width), it['im'].height))
            cola(bg, pedaco, int(it['x'] + visto), int(it['y'] + (1 - e) * 16), min(1.0, u * 1.6))
            visto = larg
    return bg


CTX = {}


def prepara():
    legs = legendas()
    if '--faixa' not in sys.argv:
        json.dump(legs, open(f'{E}/legendas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    CTX['legs'] = legs
    CTX['leg_imgs'] = {}
    bl_de = np.zeros(TOTAL, int)
    for i, b in enumerate(BLOCOS):
        bl_de[b['ini']:b['ini'] + b['n']] = i
    CTX['bl_de'] = bl_de
    sup = []
    for bloco, gatilho, txt, ys in P.SUPERS:   # placa de lugar: entra na palavra-gatilho e fica ate o fim do bloco
        b = [x for x in BLOCOS if x['id'] == bloco][0]
        w = [w for w in PAL[bloco] if w[0].lower().startswith(gatilho.lower())][0]
        sup.append((int(w[1] * FPS) - 4, b['ini'] + b['n'], txt, ys))
    CTX['sup'] = sup
    fb = [x for x in BLOCOS if x['tipo'] == 'fala'][-1]
    CTX['fone_ultimo'] = fb['ini'] + fb['n'] - 1
    # lower third quando ele aparece pela 1a vez (depois do B-roll do comeco do s1)
    ints = [p for p in edl['pecas'] if p['tipo'] == 'int']
    CTX['lt0'] = ints[min(getattr(P, 'LT_PLANO', 0), len(ints) - 1)]['tl']   # LT_PLANO: em qual aparicao dele o nome entra
    CTX['tipos'] = prepara_tipos()
    # v3: peca de cada quadro (zoom lento, luz no rosto, transicao com desfoque)
    pecas = edl['pecas']
    peca_de = np.full(TOTAL, -1, int)
    for i, p in enumerate(pecas):
        peca_de[p['tl']:p['tl'] + p['quadros']] = i
    CTX['peca_de'] = peca_de
    cortes = []
    for i in range(1, len(pecas)):
        a, b = pecas[i - 1], pecas[i]
        if b['tipo'] in ('br', 'stock') and a['tipo'] in ('br', 'int', 'stock') and b['bloco'] != 'hook':   # so na entrada do B-roll (volta pro rosto e corte seco)
            cortes.append(b['tl'])
    CTX['cortes_br'] = cortes
    CTX['t_batida'] = None
    if P.BATIDA is not None and P.BATIDA < len(CTX['tipos']):   # golpe principal: 1a palavra de varias silabas da tipografia
        alvo = getattr(P, 'BATIDA_PALAVRA', None)   # ou a palavra escolhida no projeto
        it = [it for it in CTX['tipos'][P.BATIDA]['itens'] if (_norm(it['txt']) == _norm(alvo) if alvo else len(it['silabas']) > 1)]
        CTX['t_batida'] = it[0]['t'] if it else None


def _rosto():
    """centro e raio do rosto de quem fala no quadro FINAL, por enquadramento (para a luz suave do filtro e o zoom)"""
    rx, ry = P.ROSTO_FONTE
    out = {}
    for k, c in P.ENQ.items():
        w, h, x, y = c if c else (2160, 3840, 0, 0)
        e = 1080 / w
        out[k] = (int((rx - x) * e), int((ry - y) * e), int(480 * e))
    return out


ROSTO = _rosto()


def mexe(fr, z, cx, cy, dx=0.0, dy=0.0, borra=0.0):
    """zoom z em torno de (cx, cy), deslocamento e desfoque (cv2, quadro float)"""
    if abs(z - 1) < 1e-4 and not dx and not dy and borra < 0.3:
        return fr
    M = np.float32([[z, 0, (1 - z) * cx + dx], [0, z, (1 - z) * cy + dy]])
    out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if borra >= 0.3:
        out = cv2.GaussianBlur(out, (0, 0), borra)
    return out


def camera(f, fr):
    """filtro elegante, zoom lento em todo plano, transicao com desfoque na entrada do B-roll, tremor na batida principal."""
    i = CTX['peca_de'][f]
    p = edl['pecas'][i] if i >= 0 else None
    if p is not None and p['tipo'] == 'arte':   # ilustracao: ja vem pronta, sem filtro nem zoom
        return fr
    if p is None or p['tipo'] not in ('int', 'br', 'stock'):
        return FI.aplica(fr, f)
    rosto = ROSTO[p['enq']] if p['tipo'] == 'int' else None
    fr = FI.aplica(fr, f, rosto)
    k = f - p['tl']
    z = 1.0 + 0.035 * k / max(1, p['quadros'] - 1)
    cx, cy = (rosto[0], rosto[1]) if rosto else p.get('centro', (W / 2, H * 0.45))
    borra, extra = 0.0, 0.0
    for c in CTX['cortes_br']:
        d = f - c
        if -2 <= d <= 2:   # "zoom com desfoque" do CapCut: entra no corte e sai dele em 5 quadros
            extra = {-2: 0.03, -1: 0.07, 0: 0.08, 1: 0.04, 2: 0.015}[d]
            borra = {-2: 2.0, -1: 5.0, 0: 5.5, 1: 3.0, 2: 1.2}[d]
    dx = dy = 0.0
    km = (f / FPS - CTX['t_batida']) * FPS if CTX['t_batida'] is not None else -1
    if 0 <= km < 7:   # tremor curto na batida principal
        a = 1 - km / 7
        dx, dy = 11 * np.sin(km * 2.7) * a, 9 * np.cos(km * 3.3) * a
    return mexe(fr, z + extra, cx, cy, dx, dy, borra)


def desenha(f, fr):
    b = BLOCOS[CTX['bl_de'][f]]
    k = f - b['ini']
    if b['tipo'] not in ('card', 'fim'):
        fr = camera(f, fr)
    if b['tipo'] == 'card':
        return card(b, k)
    if b['tipo'] == 'fim':
        if 'ultimo' not in CTX:
            q = CTX['fone_ultimo']
            u = camera(q, np.asarray(quadro_base(q), np.float32) / 255)
            CTX['ultimo'] = Image.fromarray((np.clip(u, 0, 1) * 255 + 0.5).astype(np.uint8))
        return encerramento(k, b['n'], CTX['ultimo'])
    RT.aplica(f, fr)
    for T in CTX['tipos']:
        if T['t0'] <= f / FPS < T['t1']:
            out = tipografia(fr, f, T)
            km = (f / FPS - CTX['t_batida']) * FPS if CTX['t_batida'] is not None else -1
            if 0 <= km < 5:   # flash branco na batida principal
                out = out + (1 - out) * 0.42 * (1 - km / 5)
            return out
    if b['tipo'] == 'hook':
        hook(fr, k, b['n'])
    if 0 <= f - CTX['lt0'] < getattr(P, 'LT_FIM', 160) + 15:
        lower_third(fr, f - CTX['lt0'])
    for s0, s1, txt, ys in CTX['sup']:
        if s0 <= f < s1:
            super_lugar(fr, f - s0, txt, ys)
    t = f / FPS
    for li, lg in enumerate(CTX['legs']):
        if lg['ini'] <= t < lg['fim']:
            dest = -1
            for j, w in enumerate(lg['ws']):
                if w[1] - 1 / FPS <= t:
                    dest = j
            key = (li, dest)
            if key not in CTX['leg_imgs']:
                CTX['leg_imgs'][key] = img_legenda(lg['linhas'], dest)
            im, pad = CTX['leg_imgs'][key]
            ke = (t - lg['ini']) * FPS
            a = ease(ke / 4)
            base_y = 1490 - (im.height - 2 * pad)
            cola(fr, im, (W - im.width) // 2, int(base_y - pad + (1 - a) * 8), a)
    return fr


def faixa_video(saida, a, b):
    """quadros [a, b) do video final, sem som, no mesmo x264 do render inteiro"""
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, (a - 0.4) / FPS):.5f}', '-i', f'{TMP}/base.mov', '-frames:v', str(b - a), '-vf',
                            'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24',
                            '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30000/1001', '-i', '-',
                            '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-profile:v', 'high', '-level', '4.2', '-threads', '3',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', saida], stdin=subprocess.PIPE)
    for f in range(a, b):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            raise SystemExit(f'faltou o quadro {f}')
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        enc.stdin.write((np.clip(desenha(f, fr.copy()), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    dec.stdout.close()
    dec.wait()
    print('faixa', a, b, saida, flush=True)


def main():
    args = sys.argv[1:]
    prepara()
    if '--png' in args:
        qs = [int(x) for x in args[args.index('--png') + 1].split(',')]
        ims = []
        for q in qs:
            fr = np.asarray(quadro_base(q), np.float32) / 255
            fr = desenha(q, fr.copy())
            ims.append(Image.fromarray((np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((360, 640), Image.LANCZOS))
        folha = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims):
            folha.paste(im, (360 * i, 0))
        folha.save(args[args.index('--png') + 2] if len(args) > args.index('--png') + 2 else f'{E}/verify/frames.jpg', quality=88)
        return
    saida = args[0] if args and not args[0].startswith('--') else f'{E}/previa.mp4'
    if '--faixa' in args:   # um pedaco so da imagem, sem som (compoe_paralelo.py junta)
        return faixa_video(saida, *map(int, args[args.index('--faixa') + 1:args.index('--faixa') + 3]))
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{TMP}/base.mov', '-vf',
                            'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24',
                            '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30000/1001',
                            '-i', '-', '-i', os.environ.get('MIX', f'{TMP}/mix.wav'),
                            '-vf', 'scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-profile:v', 'high', '-level', '4.2',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                            '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                            '-movflags', '+faststart', saida], stdin=subprocess.PIPE)
    sz = W * H * 3
    for f in range(TOTAL):
        raw = dec.stdout.read(sz)
        if len(raw) < sz:
            print('faltou quadro', f)
            break
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        fr = desenha(f, fr.copy())
        enc.stdin.write((np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        if f % 300 == 0:
            print('quadro', f, flush=True)
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print('ok', saida)


if __name__ == '__main__':
    main()
