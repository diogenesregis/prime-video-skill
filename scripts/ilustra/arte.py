# -*- coding: utf-8 -*-
"""EXEMPLO (troque pela arte do seu video): gera em ilustra/tex as texturas que o cena.js usa. Aqui e tudo desenhado, pra rodar sem
baixar nada; num video de verdade as pecas principais vem do banco do Magnific (references/ilustracao.md).
Uso: python ilustra/arte.py [fundo lista prateleira ...]     (sem nada = tudo)"""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from papel import AZUL, NAVY, TEX, TINTA, duotom, escreve, fundo_azul, inter, letra_de_mao, papel, rasgo, reticula, roseta, ruido, salva

MED = {}   # retangulos que a cena precisa saber, em px da arte


def fundo():
    fundo_azul(); roseta()


def lista():
    """folha de caderno com a borda de baixo rasgada; a tira do cafe e copiada dela mesma, entao encaixa no furo sem diferenca"""
    W, H, M = 1300, 1740, 60; yy = np.arange(H)[:, None]
    a = papel(H, W); linhas = [480 + 170 * i for i in range(6)]
    for y in linhas:
        a = a * (1 - .42 * np.exp(-((yy - y) / 1.6) ** 2)[..., None] * (1 - np.array([130, 170, 215]) / 255)).astype(np.float32)
    f = letra_de_mao(132); itens = [('Compras', 190, 250, letra_de_mao(160), -1.0)] + [(p, 200, y - 20, f, g) for p, y, g in zip(('leite', 'pão francês', 'café', 'ovos', 'arroz', 'banana'), linhas, (.4, -.3, .2, -.4, .3, -.2))]
    m = escreve((W, H), [(x, y, t, c, .92, g) for t, x, y, c, g in itens]); m *= np.clip(.86 + .16 * ruido(H, W, 18, 3, 9), 0, 1)
    a = a * (1 - m[..., None]) + np.array([24, 44, 92], np.float32) / 255 * m[..., None]
    corpo = np.zeros((H, W), np.float32); corpo[M:H - 170, M:W - M] = 1
    tudo = rasgo(corpo, 16, 13, 46); fibra = np.clip(tudo - cv2.GaussianBlur(corpo, (0, 0), 1.2), 0, 1)[..., None]
    reto = np.ones((H, W), np.float32); reto[:H - 240] = 0; alfa = np.maximum(corpo, tudo * cv2.GaussianBlur(reto, (0, 0), 1))   # so a borda de baixo e rasgada
    a = a * (1 - fibra) + np.array([.985, .98, .965], np.float32) * fibra
    salva('lista', a, alfa)
    r = MED['cafe'] = [150, 696, 1090, 864]
    salva('cafe_mao', a[r[1]:r[3], r[0]:r[2]])
    w, h = r[2] - r[0], r[3] - r[1]; im = Image.new('RGB', (w, h), (250, 252, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 26, h), fill=AZUL); d.text((72, h // 2 + 2), 'CAFÉ', font=inter(700, 92), fill=NAVY, anchor='lm'); d.text((w - 46, h // 2 + 2), 'R$ 18,90', font=inter(700, 104), fill=AZUL, anchor='rm')
    b = np.asarray(im, np.float32) / 255 * (1 + .010 * ruido(h, w, 60, 4, 7)[..., None])
    salva('cafe_etiqueta', b)


def prateleira():
    """tres tabuas impressas em reticula, cada uma com o trilho da etiqueta: duas ja no lugar e a vaga da que vai chegar. Todo texto
    aparece inteiro no quadro (nada cortado pela borda)"""
    W, H = 2480, 2240; veio = cv2.blur(ruido(H, W, 9, 2, 21), (601, 1)); veio = (veio - veio.min()) / np.ptp(veio)
    g = np.clip(.42 + .34 * veio + .05 * ruido(H, W, 300, 3, 4), .05, 1); a = duotom(g, 15); w, h = 1640, 293; ys = [373, 1120, 1867]
    for cy in ys:
        t0, t1 = cy - 205, cy + 205; a[t0 - 170:t0 - 146] = np.array([.80, .90, 1.0]); a[t0 - 146:t0 - 128] *= .55
        a[t0:t1] = np.array([.055, .20, .40]) * (1 + .03 * ruido(t1 - t0, W, 80, 3, 8)[..., None]); a[t0:t0 + 10] = a[t1 - 10:t1] = np.array([.62, .80, .98]); a[t1:t1 + 26] *= .6
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); x0 = W // 2 - w // 2
    for cy, nome, preco in ((ys[0], 'PÃO', 'R$ 9,90'), (ys[2], 'LEITE', 'R$ 5,49')):
        y0 = cy - h // 2; d.rectangle((x0 + 6, y0 + 16, x0 + w + 6, y0 + h + 16), fill=(4, 22, 48)); d.rectangle((x0, y0, x0 + w, y0 + h), fill=(238, 243, 250)); d.rectangle((x0, y0, x0 + 45, y0 + h), fill=AZUL)
        d.text((x0 + 126, cy + 3), nome, font=inter(700, 160), fill=NAVY, anchor='lm'); d.text((x0 + w - 80, cy + 3), preco, font=inter(700, 181), fill=AZUL, anchor='rm')
    d.rectangle((x0, ys[1] - h // 2, x0 + w, ys[1] + h // 2), fill=(5, 26, 56))
    salva('prateleira', np.asarray(im, np.float32) / 255); MED['vaga'] = [W // 2, ys[1], w]; MED['tam'] = [W, H]


if __name__ == '__main__':
    j = os.path.join(TEX, 'medidas.json')
    if os.path.exists(j):
        MED.update(json.load(open(j, encoding='utf-8')))
    for q in sys.argv[1:] or ('fundo', 'lista', 'prateleira'):
        globals()[q]()
    json.dump(MED, open(j, 'w', encoding='utf-8'), indent=1)
