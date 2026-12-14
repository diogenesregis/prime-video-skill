# -*- coding: utf-8 -*-
"""Retoques pedidos pelo cliente (02/12), aplicados quadro a quadro na composicao (antes de qualquer grafico):
 - tomada caida na parede atras do Bierley: entrevista (enquadramentos L, M, C) e o plano dele ao telefone (C0002);
 - persiana manchada atras dele no C0050;
 - fachada (C0067, ja estabilizada por estabiliza.py): o resto da placa da outra empresa no alto e as placas de ramal
   das outras empresas (BORBA e COMPANY). O reflexo das placas no vidro da porta sai inteiro (sobrava "COMPANY"
   espelhado e um fio azul da BORBA). A placa da Prime fica na parede.
Cada buraco e preenchido com o proprio quadro: o fundo liso vem da borda (push-pull, sem costura) e a textura vem de um
pedaco de parede do mesmo quadro (grao vivo, nada congelado).
prepara(): forma da tomada na mediana de cada enquadramento (entrevista no tripe), doador de textura de cada uma e o
rastro do alto da fachada (outro plano: mesmo com a camera travada ele anda +-10 px) -> TMP/retoque/
aplica(f, fr): corrige o quadro f de base.mov (float RGB 0-1, como no compoe.py), no lugar.
Indices 8 e 24 = pecas da fachada na edl atual (se a linha do tempo mudar, conferir)."""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from linha import E, TMP, FPS

W, H = 1080, 1920
RET = f'{TMP}/retoque'
os.makedirs(RET, exist_ok=True)
edl = json.load(open(f'{E}/edl.json'))
PECAS = edl['pecas']
PECA_DE = np.zeros(edl['total'], int)
for _i, _p in enumerate(PECAS):
    PECA_DE[_p['tl']:_p['tl'] + _p['quadros']] = _i

# tomada: caixa aproximada (x0, x1, y0, y1) em cada enquadramento; a forma exata sai da mediana em prepara()
TOMADA = {'int-M': (245, 320, 505, 600), 'int-L': (295, 355, 598, 670), 'int-C': (160, 260, 450, 570),
          'fone': (262, 342, 560, 655)}


def poli(pts, dx=0, dy=0):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts, np.float64) + [dx, dy]).astype(np.int32)], 1)
    return m


def ret(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# fachada (coordenadas da peca estabilizada, quadro de referencia). alto: um buraco so, do texto ao vidro da placa de
# cima, com a borda de baixo no meio do caminho entre o vidro e a ponta do check (que e protegido pela cor).
FACHADA = {
    8: dict(alto=[(-30, -30), (640, -30), (640, 8), (585, 22), (385, 91), (298, 128), (-30, 120)],
            alto_molde=(28, 120, 30, 560),
            placas=[(ret(44, 1074, 130, 1235), (0, -165)), (ret(201, 1088, 273, 1237), (0, -165))],
            protege=[ret(130, 1084, 201, 1234), ret(273, 1116, 332, 1214)],
            reflexo=dict(y=(1104, 1256), faixa=(900, 1100), esq=(560, 600), dir=(700, 735), doador=(0, -215))),
    24: dict(alto=[(-30, -30), (640, -30), (640, 0), (585, 8), (380, 88), (310, 124), (-30, 118)],
             alto_molde=(28, 120, 30, 560),
             placas=[(ret(50, 1195, 143, 1369), (0, -180)), (ret(224, 1206, 305, 1370), (0, -180))],
             protege=[ret(143, 1203, 224, 1367), ret(305, 1234, 370, 1340)],
             reflexo=dict(y=(1214, 1374), faixa=(1000, 1205), esq=(635, 672), dir=(780, 815), doador=(0, -230))),
}


# ---------------- preenchimento ----------------
def preenche(val, conhecido):
    """push-pull: completa os pixels desconhecidos com uma interpolacao suave dos conhecidos (sem costura na borda)"""
    h, w = conhecido.shape
    if h <= 3 or w <= 3:
        s = conhecido.sum()
        media = (val * conhecido[..., None]).sum((0, 1)) / max(float(s), 1e-6)
        return val * conhecido[..., None] + media * (1 - conhecido[..., None])
    hd, wd = (h + 1) // 2, (w + 1) // 2
    vw = cv2.resize(val * conhecido[..., None], (wd, hd), interpolation=cv2.INTER_AREA)
    cw = cv2.resize(conhecido, (wd, hd), interpolation=cv2.INTER_AREA)
    vd = vw / np.maximum(cw, 1e-6)[..., None]
    cd = np.clip(cw * 4, 0, 1)
    fd = preenche(vd, cd)
    up = cv2.resize(fd, (w, h), interpolation=cv2.INTER_LINEAR)
    return val * conhecido[..., None] + up * (1 - conhecido[..., None])


def tapa(fr, buraco, valido=None, doador=None, protege=None, folga=40, pena=1.6, textura=1.0, extra=None):
    """fecha o buraco (mascara 0/1) do quadro fr no lugar. valido: pixels que podem servir de borda (parede).
    doador (dx, dy): de onde copiar a textura fina (mesmo quadro). protege: mascara que nunca e tocada.
    extra: mascara (0-1) somada ao alfa sem pena (ex.: restos de cor da tomada colados no cabelo)."""
    ys, xs = np.nonzero(buraco)
    if len(ys) == 0:
        return
    y0, y1 = max(0, ys.min() - folga), min(H, ys.max() + folga + 1)
    x0, x1 = max(0, xs.min() - folga), min(W, xs.max() + folga + 1)
    F = fr[y0:y1, x0:x1]
    b = buraco[y0:y1, x0:x1].astype(np.float32)
    bd = cv2.dilate(b, np.ones((7, 7), np.uint8))
    conhecido = (1 - bd)
    if valido is not None:
        conhecido = conhecido * valido[y0:y1, x0:x1]
    if protege is not None:
        conhecido = conhecido * (1 - protege[y0:y1, x0:x1])
    conhecido = conhecido.astype(np.float32)
    # borda sem ruido, so com parede (desfoque normalizado: o que esta no buraco nao vaza para a borda)
    Fb = cv2.GaussianBlur(F * conhecido[..., None], (0, 0), 2.0) / np.maximum(cv2.GaussianBlur(conhecido, (0, 0), 2.0), 1e-4)[..., None]
    conhecido = conhecido * (cv2.GaussianBlur(conhecido, (0, 0), 2.0) > 0.3)
    base = preenche(Fb, conhecido)
    base = cv2.GaussianBlur(base, (0, 0), 4.0)
    novo = base
    if doador is not None:
        dx, dy = doador
        Y0, Y1, X0, X1 = y0 + dy, y1 + dy, x0 + dx, x1 + dx
        assert Y0 >= 0 and Y1 <= H and X0 >= 0 and X1 <= W, ('doador fora do quadro', doador, (y0, y1, x0, x1))
        D = fr[Y0:Y1, X0:X1]
        hp = D - cv2.GaussianBlur(D, (0, 0), 3.0)
        novo = base + textura * hp
    a = cv2.GaussianBlur(cv2.dilate(b, np.ones((3, 3), np.uint8)), (0, 0), pena)
    if extra is not None:
        a = np.maximum(a, extra[y0:y1, x0:x1])
    if protege is not None:
        a = a * (1 - protege[y0:y1, x0:x1])
    a = a[..., None]
    fr[y0:y1, x0:x1] = F * (1 - a) + novo * a


# ---------------- leitura e rastreio ----------------
def le_quadros(idx):
    idx = sorted(set(int(i) for i in idx))
    expr = '+'.join(f'eq(n\\,{q})' for q in idx)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{TMP}/base.mov', '-vf',
                          f"select='{expr}',scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",
                          '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def _sub(r):
    _, _, _, (x, y) = cv2.minMaxLoc(r)

    def para(a, b, c):
        d = a - 2 * b + c
        return 0 if abs(d) < 1e-9 else 0.5 * (a - c) / d
    dx = para(r[y, x - 1], r[y, x], r[y, x + 1]) if 0 < x < r.shape[1] - 1 else 0
    dy = para(r[y - 1, x], r[y, x], r[y + 1, x]) if 0 < y < r.shape[0] - 1 else 0
    return x + dx, y + dy


def rastro(frames, ref, caixa, m=24):
    """deslocamento (dx, dy) de cada quadro em relacao ao de referencia, na caixa (y0, y1, x0, x1)"""
    y0, y1, x0, x1 = caixa
    g = [cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2GRAY).astype(np.float32) for f in frames]
    tpl = g[ref][y0:y1, x0:x1]
    out = []
    for f in g:
        ya, yb, xa, xb = max(0, y0 - m), min(H, y1 + m), max(0, x0 - m), min(W, x1 + m)
        x, y = _sub(cv2.matchTemplate(f[ya:yb, xa:xb], tpl, cv2.TM_CCOEFF_NORMED))
        out.append((x + xa - x0, y + ya - y0))
    return np.array(out)


def chave(p):
    if p['tipo'] == 'int':
        return 'int-' + p['enq']
    if p['tipo'] == 'fone':
        return 'fone'
    return None


def escolhe_doador(med, buraco, folga=40):
    """pedaco de parede lisa do mesmo tamanho, ao lado do buraco (o de menos detalhe dentro do quadro)"""
    ys, xs = np.nonzero(buraco)
    y0, y1, x0, x1 = ys.min() - folga, ys.max() + folga + 1, xs.min() - folga, xs.max() + folga + 1
    hh, ww = y1 - y0, x1 - x0
    lum = med.mean(2)
    detalhe = np.abs(lum - cv2.GaussianBlur(lum, (0, 0), 2.0))
    alvo = np.median(lum[y0:y1, x0:x1][buraco[y0:y1, x0:x1] == 0])
    melhor = None
    for d in (ww + 10, ww + 40, ww + 80):
        for dx, dy in ((-d, 0), (d, 0), (0, -int(d * hh / ww)), (0, int(d * hh / ww))):
            Y0, Y1, X0, X1 = y0 + dy, y1 + dy, x0 + dx, x1 + dx
            if Y0 < 0 or X0 < 0 or Y1 > H or X1 > W:
                continue
            nota = detalhe[Y0:Y1, X0:X1].mean() * 10 + abs(np.median(lum[Y0:Y1, X0:X1]) - alvo)
            nota += 1.0 * (np.abs(lum[Y0:Y1, X0:X1] - alvo) > 0.08).mean()     # cabelo, rosto, folha
            if melhor is None or nota < melhor[0]:
                melhor = (nota, (int(dx), int(dy)))
    return melhor[1]


def prepara():
    """mediana de cada enquadramento e a forma da tomada (tudo que difere da parede lisa em volta); rastro da fachada"""
    out, doadores = {}, {}
    for k, (x0, x1, y0, y1) in TOMADA.items():
        ps = [p for p in PECAS if chave(p) == k]
        if not ps:      # enquadramento que saiu da edicao (ex.: o plano do telefone, tirado em 03/12)
            continue
        idx = []
        for p in ps:
            n = max(2, min(8, p['quadros'] // 15))
            idx += [p['tl'] + int((j + 0.5) * p['quadros'] / n) for j in range(n)]
        fr = le_quadros(idx[:40])
        med = np.median(fr, axis=0).astype(np.float32) / 255
        # parede lisa: quadratica ajustada no anel em volta da caixa
        e = 34
        Y0, Y1, X0, X1 = y0 - e, y1 + e, x0 - e, x1 + e
        reg = med[Y0:Y1, X0:X1]
        yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        anel = np.ones(reg.shape[:2], bool)
        anel[e - 12:-(e - 12), e - 12:-(e - 12)] = False
        lum = reg.mean(2)
        anel &= np.abs(lum - np.median(lum[anel])) < 0.06          # so parede (sem cabelo, sem folha)
        Aq = np.stack([np.ones_like(xx), xx, yy, xx * xx, yy * yy, xx * yy], -1)
        parede = np.zeros_like(reg)
        for c in range(3):
            coef, *_ = np.linalg.lstsq(Aq[anel], reg[..., c][anel], rcond=None)
            parede[..., c] = Aq @ coef
        dif = np.abs(reg - parede).max(2) > 0.02
        dif[:e - 18, :] = False; dif[-(e - 18):, :] = False; dif[:, :e - 18] = False; dif[:, -(e - 18):] = False
        n, lab, st, _ = cv2.connectedComponentsWithStats(dif.astype(np.uint8))
        maior = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        m = (lab == maior).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        m = cv2.dilate(m, np.ones((9, 9), np.uint8))
        buraco = np.zeros((H, W), np.uint8)
        buraco[Y0:Y1, X0:X1] = m
        if k == 'fone':   # o cabelo dele fica colado na tomada, a direita: la quem decide e a mascara do cabelo
            buraco[:, 353:] = 0
        out[k] = buraco
        doadores[k] = escolhe_doador(med, buraco)
        bb = np.nonzero(buraco)
        print('tomada %-6s %d quadros | buraco x %d-%d y %d-%d | textura de %s' % (k, len(fr), bb[1].min(), bb[1].max(),
                                                                              bb[0].min(), bb[0].max(), doadores[k]))
    np.savez_compressed(f'{RET}/tomadas.npz', **out)
    json.dump(doadores, open(f'{RET}/doadores.json', 'w'))
    for i, cfg in FACHADA.items():
        p = PECAS[i]
        ref = json.load(open(f'{RET}/estab_{i:03d}.json'))['ref']
        fr = le_quadros(range(p['tl'], p['tl'] + p['quadros']))
        alto = rastro(fr, ref, cfg['alto_molde'])
        np.save(f'{RET}/fachada_{i}_alto.npy', alto)
        print('fachada %d: alto anda dx %.1f..%.1f dy %.1f..%.1f' % (i, alto[:, 0].min(), alto[:, 0].max(), alto[:, 1].min(), alto[:, 1].max()))


_TOM = {}


def tomada(fr, k):
    if not _TOM:
        z = np.load(f'{RET}/tomadas.npz')
        _TOM.update({n: z[n] for n in z.files})
        _TOM['doadores'] = json.load(open(f'{RET}/doadores.json'))
    b = _TOM[k]
    doador = tuple(_TOM['doadores'][k])
    if k == 'fone':
        # cabelo colado a direita: o miolo escuro e protegido; o que sobra com cor de espelho de tomada (bege) sai
        X = np.arange(W)[None, :]
        Y = np.arange(H)[:, None]
        lum = fr.mean(2)
        zona = (X >= 338) & (X <= 356) & (Y >= 548) & (Y <= 684)
        cab = ((lum < 0.30) & (X >= 341)).astype(np.uint8)
        cab = cv2.dilate(cab, np.ones((3, 3), np.uint8))
        bege = (((fr[..., 0] + fr[..., 1]) / 2 - fr[..., 2]) > 0.022) & zona & (cab == 0)
        extra = cv2.GaussianBlur(bege.astype(np.float32), (0, 0), 0.8)
        cab_largo = cv2.dilate(cab, np.ones((7, 7), np.uint8))
        valido = (1 - cab_largo).astype(np.float32)
        protege = cv2.GaussianBlur(cab.astype(np.float32), (0, 0), 0.7)
        tapa(fr, b * (1 - cab), valido=valido, doador=doador, protege=protege, extra=extra)
        return
    tapa(fr, b, doador=doador)


# ---------------- persiana (C0050) ----------------
_PERS = {}


def persiana(fr):
    L = fr.mean(2)
    # trilho escuro da persiana (a camera sobe e desce): procura nas laterais, livres dele
    prof = np.concatenate([L[560:800, :120], L[560:800, 960:]], 1).mean(1)
    trilho = 560 + int(np.argmin(prof))
    Y0 = trilho - 38
    reg = fr[:Y0]
    u8 = (np.clip(reg, 0, 1) * 255).astype(np.uint8)
    hsv = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV).astype(np.float32)
    lum = reg.mean(axis=2)
    pers = ((lum > 0.40) & (hsv[..., 1] < 85)).astype(np.uint8)
    nao = cv2.dilate(1 - pers, np.ones((13, 13), np.uint8))
    m = cv2.GaussianBlur((1 - nao).astype(np.float32), (0, 0), 3)
    rampa = np.clip((Y0 - np.arange(Y0)) / 30.0, 0, 1)[:, None]      # sem degrau no fim da persiana
    m = m * rampa
    ycc = cv2.cvtColor(reg, cv2.COLOR_RGB2YCrCb)
    if 'alvo' not in _PERS:
        sel = m > 0.95
        px = ycc[sel]
        claro = px[np.argsort(px[:, 0])[-max(1, int(len(px) * 0.35)):]]
        _PERS['alvo'] = np.median(claro, axis=0)
    alvo = _PERS['alvo']

    def baixa(c, s):
        return cv2.GaussianBlur(c * m, (0, 0), s) / (cv2.GaussianBlur(m, (0, 0), s) + 1e-4)
    Yc, Cr, Cb = ycc[..., 0], ycc[..., 1], ycc[..., 2]
    Yn = Yc - baixa(Yc, 9) + (0.3 * baixa(Yc, 40) + 0.7 * alvo[0])
    Crn = Cr - baixa(Cr, 3) + alvo[1]
    Cbn = Cb - baixa(Cb, 3) + alvo[2]
    novo = cv2.cvtColor(np.dstack([Yn, Crn, Cbn]).astype(np.float32), cv2.COLOR_YCrCb2RGB)
    fr[:Y0] = np.clip(reg * (1 - m[..., None]) + novo * m[..., None], 0, 1)


# ---------------- fachada ----------------
_FAC = {}


def fachada(fr, i, k):
    cfg = FACHADA[i]
    if i not in _FAC:
        _FAC[i] = np.load(f'{RET}/fachada_{i}_alto.npy')
    dx, dy = _FAC[i][min(k, len(_FAC[i]) - 1)]
    lum = fr.mean(2)
    # alto: texto e vidro da placa de cima (anda junto com o rastro do alto); o check verde da Prime nunca e tocado
    verde = ((fr[..., 1] - fr[..., 0] > 0.08) & (fr[..., 1] - fr[..., 2] > 0.04)).astype(np.uint8)
    verde[320:] = 0
    prot = cv2.dilate(verde, np.ones((9, 9), np.uint8)).astype(np.float32)
    escuro = (lum < 0.45).astype(np.float32)              # letras da Prime (cinza-azulado) tambem nao servem de borda
    valido = (lum > 0.55).astype(np.float32) * (1 - escuro)
    tapa(fr, poli(cfg['alto'], dx, dy), valido=valido, protege=prot)
    # placas de ramal das outras empresas (parede, estavel depois da estabilizacao)
    pr = np.zeros((H, W), np.float32)
    for q in cfg['protege']:
        pr = np.maximum(pr, poli(q))
    for q, doador in cfg['placas']:
        tapa(fr, poli(q), doador=doador, protege=pr)
    # reflexo das placas no vidro da porta: sai o grupo inteiro, de batente a batente. A porta fica recuada e anda uns
    # 6 px em relacao a parede, entao os batentes sao achados em cada quadro (escuros, numa faixa de vidro limpo acima);
    # fora das colunas do vidro nada e tocado nem serve de borda
    r = cfg['reflexo']
    ya, yb = r['faixa']
    col = lum[ya:yb].mean(0)
    e0, e1 = r['esq']
    d0, d1 = r['dir']
    x0 = e0 + int(np.argmax(col[e0:e1] > 0.22))
    x1 = d1 - 1 - int(np.argmax(col[d0:d1][::-1] > 0.22))
    batente = np.ones((H, W), np.float32)
    batente[:, x0:x1 + 1] = 0
    y0, y1 = r['y']
    tapa(fr, poli(ret(x0, y0, x1, y1)), valido=1 - batente, doador=r['doador'], protege=batente)
    # a quina do batente (3 colunas de cada lado) ainda pega um fio do reflexo: cada coluna e refeita so na vertical,
    # entre o que ela mostra logo acima e logo abaixo -> a quina continua reta e nitida
    ys = np.arange(y0, y1 + 1)
    t = ((ys - y0) / float(y1 - y0))[:, None, None]
    a = np.clip(np.minimum(ys - y0, y1 - ys) / 4.0, 0, 1)[:, None, None]
    for xa, xb in ((x0 - 3, x0 + 2), (x1 - 1, x1 + 4)):
        cima = fr[y0 - 10:y0 - 2, xa:xb].mean(0)
        baixo = fr[y1 + 2:y1 + 10, xa:xb].mean(0)
        rampa = cima[None] + (baixo - cima)[None] * t
        fr[y0:y1 + 1, xa:xb] = fr[y0:y1 + 1, xa:xb] * (1 - a) + rampa * a


def aplica(f, fr):
    if f >= len(PECA_DE):
        return fr
    i = int(PECA_DE[f])
    p = PECAS[i]
    k = chave(p)
    if k is not None:
        tomada(fr, k)
    elif p['tipo'] == 'br' and p['clipe'] == 'C0050':
        persiana(fr)
    elif p['tipo'] == 'br' and p['clipe'] == 'C0067' and i in FACHADA:
        fachada(fr, i, f - p['tl'])
    return fr


if __name__ == '__main__':
    prepara()
