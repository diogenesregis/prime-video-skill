# -*- coding: utf-8 -*-
"""v3: "filtro elegante" por cima da cor (pedido 14/12: "usei o original", luz estranha em varios lugares).
Ombro suave nos altos (janela e camisa branca nao estouram), pretos levemente levantados, sombra puxada pro petroleo e
altos quentes, verde da planta mais oliva, vinheta, brilho suave nos altos (halation) e grao fino. No rosto dele, uma
luz suave centrada (janela de luz). Tudo em float 0-1, quadro HxWx3 RGB."""
import numpy as np
import cv2

H, W = 1920, 1080
_cache = {}


def _vinheta():
    if 'vin' not in _cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W * 0.5) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.60)) ** 2)
        _cache['vin'] = (1 - 0.55 * np.clip(r - 0.45, 0, 1) ** 1.4)[..., None].astype(np.float32)
    return _cache['vin']


def _luz_rosto(cx, cy, raio):
    k = ('luz', cx, cy, raio)
    if k not in _cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - cx) / raio) ** 2 + ((yy - cy) / (raio * 1.25)) ** 2)
        _cache[k] = (1 + 0.06 * np.exp(-d ** 2))[..., None].astype(np.float32)
    return _cache[k]


def ombro(x, k=0.72, teto=0.93):
    """compressao suave acima de k; o branco mais forte para em 'teto' (camisa e janela nao estouram)"""
    y = x.copy()
    m = x > k
    z = (x[m] - k) / (1 - k)
    y[m] = k + (teto - k) * (1 - np.exp(-1.6 * z)) / (1 - np.exp(-1.6))
    return y


def aplica(fr, f=0, rosto=None):
    """fr float32 HxWx3 (0-1). rosto = (cx, cy, raio) em pixels do quadro final, quando ele aparece."""
    x = np.clip(fr, 0, 1)
    if rosto is not None:
        x = x * _luz_rosto(*rosto)
    # luminancia e cor
    L = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # verde da planta mais oliva (tira croma do verde/ciano)
    sat = np.clip((x.max(-1) - x.min(-1)), 0, 1)
    verde = np.clip((x[..., 1] - np.maximum(x[..., 0], x[..., 2])) * 4, 0, 1) * sat
    x = x - (x - L[..., None]) * (0.35 * verde)[..., None]
    # cenario menos saturado, pele preservada (tons laranja/vermelho ficam)
    mx, mn = x.max(-1), x.min(-1)
    hue_pele = np.clip(1 - np.abs((x[..., 0] - x[..., 2]) / (mx - mn + 1e-4) - 0.75) / 0.5, 0, 1) * (x[..., 0] >= x[..., 1])
    fator = 0.80 + 0.17 * hue_pele
    x = L[..., None] + (x - L[..., None]) * fator[..., None]
    # sombras pro petroleo, altos quentes (split suave)
    s = np.clip(1 - L / 0.45, 0, 1)[..., None]
    a = np.clip((L - 0.55) / 0.45, 0, 1)[..., None]
    m = np.clip(1 - np.abs(L - 0.5) / 0.3, 0, 1)[..., None]   # meios (pele) um pouco mais quentes
    x = x + s * np.array([-0.026, 0.008, 0.030], np.float32) + a * np.array([0.026, 0.010, -0.020], np.float32) \
        + m * np.array([0.016, 0.004, -0.012], np.float32)
    # curva: contraste nos meios (S suave), preto levemente levantado e ombro nos altos
    x = np.clip(x * 0.95, 0, 1)
    sm = x * x * (3 - 2 * x)
    x = x + 0.34 * (sm - x)
    x = 0.02 + x * (1 - 0.02)
    x = ombro(np.clip(x, 0, 1), k=0.66)
    # halation: brilho quente dos altos
    alto = np.clip((x.mean(-1) - 0.70) / 0.30, 0, 1)
    pequeno = cv2.resize(alto, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    pequeno = cv2.GaussianBlur(pequeno, (0, 0), 9)
    glow = cv2.resize(pequeno, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    x = x + glow * np.array([0.035, 0.024, 0.014], np.float32)
    # vinheta
    x = x * _vinheta()
    # grao fino (muda a cada quadro, sempre igual no mesmo quadro)
    rng = np.random.default_rng(1000 + f)
    g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    x = x + g * 0.010
    return np.clip(x, 0, 1).astype(np.float32)
