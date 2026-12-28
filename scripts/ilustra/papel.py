# -*- coding: utf-8 -*-
"""Ferramentas da arte em papel (motor, nao muda): reticula de impressao, borda rasgada, papel, duotom azul da Prime, roseta de papel
de seguranca, letra de mao, recorte de vetor em fundo branco. O arte.py do projeto usa isto pra gerar as texturas de ilustra/tex."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
AQUI = os.path.dirname(os.path.abspath(__file__))
TEX = os.environ.get('TEX') or os.path.join(AQUI, 'tex')
FONTES = os.path.join(os.path.dirname(AQUI), 'fonts')
AZUL, NAVY, CLARO, TINTA = (0, 80, 159), (6, 33, 63), (150, 186, 228), (9, 14, 24)


def le(f):
    """imagem -> RGB 0-1 (o PIL abre caminho com acento no Windows; o cv2.imread nao)"""
    return np.asarray(Image.open(f).convert('RGB'), np.float32) / 255


def cinza(a):
    return a @ np.array([.30, .59, .11], np.float32)


def salva(nome, rgb, a=None):
    """textura em ilustra/tex: rgb 0-1 (ou uma cor so, com a mascara a)"""
    if a is not None and np.ndim(rgb) == 1:
        rgb = np.broadcast_to(np.array(rgb, np.float32) / (255 if max(rgb) > 1 else 1), (*a.shape, 3))
    x = np.clip(rgb, 0, 1) * 255 + .5
    if a is not None:
        x = np.dstack([x, np.clip(a, 0, 1) * 255 + .5])
    os.makedirs(TEX, exist_ok=True)
    Image.fromarray(x.astype(np.uint8)).save(os.path.join(TEX, nome + '.png'), compress_level=1)
    print(nome, x.shape[1], x.shape[0], flush=True)


def inter(peso, tam):
    f = ImageFont.truetype(os.path.join(FONTES, 'InterTight-VariableFont_wght.ttf'), tam)
    f.set_variation_by_axes([peso])
    return f


def letra_de_mao(tam):
    """letra cursiva que ja vem no sistema (Mac: Snell Roundhand; Windows: Segoe Script). Outra: ponha o .ttf em fonts/mao.ttf"""
    for f in (os.path.join(FONTES, 'mao.ttf'), '/System/Library/Fonts/Supplemental/SnellRoundhand.ttc', 'C:/Windows/Fonts/segoesc.ttf',
              'C:/Windows/Fonts/Inkfree.ttf', 'C:/Windows/Fonts/comici.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    print('AVISO: sem letra cursiva neste computador, foi a Inter')
    return inter(300, tam)


def reticula(tinta, passo, ang=45.0, dureza=1.0):
    """tinta 0-1 (1 = cheio) -> cobertura 0-1 em pontos de impressao no angulo dado, borda de ~1 px. passo = distancia entre pontos em px"""
    h, w = tinta.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s, k = math.cos(math.radians(ang)), math.sin(math.radians(ang)), 2 * math.pi / passo
    p = (np.cos((x * c + y * s) * k) + np.cos((-x * s + y * c) * k)) / 4 + .5
    return np.clip((tinta - p) * passo * .55 * dureza + .5, 0, 1)


def ruido(h, w, esc, oit=4, semente=0):
    r = np.random.default_rng(semente); o = np.zeros((h, w), np.float32); a = 1.0; t = 0
    for i in range(oit):
        e = max(1.0, esc / 2 ** i); n = r.standard_normal((int(h / e) + 3, int(w / e) + 3)).astype(np.float32)
        o += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .5
    return o / t


def rasgo(mask, larg, amp, esc, semente=1):
    """papel rasgado em volta da figura: mascara 0-1 -> mascara maior, com borda irregular (o que sobra em volta e a fibra branca)"""
    h, w = mask.shape; k = 4
    m = cv2.resize(mask.astype(np.float32), (w // k, h // k), interpolation=cv2.INTER_AREA)
    d = cv2.distanceTransform((m < .5).astype(np.uint8), cv2.DIST_L2, 5) * k
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_LINEAR)
    return np.clip((larg + amp * ruido(h, w, esc, 4, semente) - d) / 1.6 + .5, 0, 1)


def niveis(g, p0, p1, gama=1.0):
    return np.clip((g - p0) / (p1 - p0), 0, 1) ** gama


def duotom(g, passo, esc=NAVY, claro=(118, 172, 232), fundo=.22):
    """foto em cinza 0-1 -> impressa em duas tintas: pontos marinho sobre azul-claro, com um resto de tom continuo por baixo.
    Deixa qualquer foto do banco com a cara da mesma colagem"""
    pt = reticula(np.clip(1 - g, 0, 1), passo)[..., None]
    base = np.array(claro, np.float32) / 255 * (1 - fundo + fundo * 1.25 * g[..., None])
    return base * (1 - pt) + np.array(esc, np.float32) / 255 * (.85 + .3 * g[..., None]) * pt


def papel(h, w, cor=(246, 240, 226), semente=5):
    """folha de papel com fibra e manchas bem leves"""
    g = 1 + .022 * ruido(h, w, 260, 5, semente) + .010 * ruido(h, w, 5, 2, semente + 1)
    return np.clip(np.array(cor, np.float32) / 255 * g[..., None], 0, 1)


def recorta_branco(a, lim=.965):
    """vetor ou foto do banco em fundo branco -> mascara da figura (so o branco ligado a borda sai; o branco de dentro fica)"""
    claro = (a.min(-1) > lim).astype(np.uint8); h, w = claro.shape
    m = cv2.copyMakeBorder(claro, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1); cv2.floodFill(m, None, (0, 0), 2)
    fora = (m[1:h + 1, 1:w + 1] == 2).astype(np.float32)
    return np.clip(1 - cv2.GaussianBlur(fora, (0, 0), 1.0) * 1.15, 0, 1)


def fundo_azul(nome='fundo', W=1620, H=2880):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip(1 - np.hypot((xx - W / 2) / (W * .78), (yy - H * .40) / (H * .62)), 0, 1)[..., None] ** 1.1
    b = np.array([0, 48, 104], np.float32) / 255 * (1 - k) + np.array([4, 98, 186], np.float32) / 255 * k
    b = b * (1 + .030 * ruido(H, W, 140, 6, 2)[..., None]) + .008 * np.random.default_rng(3).standard_normal((H, W, 1)).astype(np.float32)
    salva(nome, b)


def roseta(nome='roseta', n=2000, voltas=(18, 23), cor=(158, 204, 255)):
    """guilhoche (a rosacea do papel de seguranca), desenhado por conta: linhas finas que se cruzam"""
    im = np.zeros((n, n), np.uint8); t = np.linspace(0, 2 * math.pi, 6000)
    for j, v in enumerate(voltas):
        for f in np.linspace(0, 2 * math.pi / v, 7, endpoint=False):
            r = n * (.30 - .075 * j) * (1 + .42 * np.cos(v * (t + f)) * (.7 + .3 * np.cos(3 * t)))
            p = np.stack([n / 2 + r * np.cos(t), n / 2 + r * np.sin(t)], 1)
            cv2.polylines(im, [np.round(p * 16).astype(np.int32)], True, 255, 2, cv2.LINE_AA, 4)
    salva(nome, cor, im.astype(np.float32) / 255)


def escreve(tam_img, itens):
    """[(x, y, texto, fonte, tinta 0-1, giro)] -> mascara de tinta 0-1, com a base da letra em y"""
    w, h = tam_img; m = np.zeros((h, w), np.float32)
    for x, y, txt, f, forca, giro in itens:
        c = Image.new('L', (w, h), 0); ImageDraw.Draw(c).text((x, y), txt, font=f, fill=255, anchor='ls')
        if giro:
            c = c.rotate(giro, resample=Image.BICUBIC, center=(x, y))
        m = np.maximum(m, np.asarray(c, np.float32) / 255 * forca)
    return m
