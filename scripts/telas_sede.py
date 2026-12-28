# -*- coding: utf-8 -*-
"""B-rolls da sede que ja deram trabalho: os que nao usar e as telas com as areas ja marcadas pro borra_tela.py.
Se a tela aparece grande o bastante pra ler numero, nome ou endereco, o plano so entra borrado."""

# nao usar (motivo)
EVITAR = {
    'C0044': 'tela de uso interno no monitor',
    'C0027': 'a tampa do notebook fica cortada pelo quadro no clipe inteiro',
    'C0048': 'janela estourada',
    'C0050': 'persiana manchada: so com retoque (extras/retoque.py)',
    'C0064': 'fachada com a placa da outra empresa do predio', 'C0065': 'fachada com a placa da outra empresa do predio',
    'C0066': 'fachada com a placa da outra empresa do predio', 'C0068': 'fachada com a placa da outra empresa do predio',
    'C0067': 'fachada: so com extras/estabiliza.py e extras/retoque.py',
}

# mostram a tela do sistema: a versao borrada tem um B, um C... no nome (C0028B)
TELA = {'C0028', 'C0029', 'C0030', 'C0039', 'C0041', 'C0045'}

# python src/borra_tela.py <cfg>  ->  _render/brolls/<saida>.MOV, que entra no projeto.py como ('br', '<saida>', entrada).
# quad = cantos da tela [TE, TD, BD, BE] em px do 4K em pe, no instante ref; areas = (x0, y0, x1, y1, desfoque) na tela retificada 1600x900.
# Outro trecho do mesmo clipe: mude t0, dur e ref, remeca o quad e confira a folha verify/tela_<saida>_conf.jpg.
TELAS = {
    # tela de detalhes no notebook (cabecalho laranja)
    'c28': dict(clipe='C0028', t0=19.9, dur=3.4, ref=21.0, saida='C0028B', planos=[
        ([(477, 1425), (2107, 1278), (2025, 2617), (382, 2385)],
         [(0, 0, 1600, 124, 9), (920, 144, 1160, 174, 8), (1160, 138, 1580, 184, 10), (240, 256, 520, 290, 9), (1104, 259, 1317, 293, 9),
          (262, 340, 352, 363, 8), (530, 341, 614, 364, 8), (800, 343, 900, 381, 8), (1050, 345, 1206, 385, 8), (262, 419, 472, 457, 9),
          (622, 423, 792, 447, 9), (980, 425, 1064, 449, 9), (248, 521, 562, 547, 9), (630, 525, 924, 551, 8), (266, 705, 654, 735, 9),
          (0, 838, 270, 894, 9)])]),
    # formulario no notebook, por cima do ombro; de 8,0 a 12,4 s (em 3,77 s a camera da um tranco e a borda dos oculos desfocada aparece)
    'c30': dict(clipe='C0030', t0=8.0, dur=4.4, ref=9.0, saida='C0030B', planos=[
        ([(246, 1466), (1807, 1358), (1842, 2203), (311, 2393)],
         [(0, 0, 1600, 122, 9), (930, 134, 1590, 182, 11), (240, 194, 900, 262, 10), (412, 340, 468, 376, 11), (574, 342, 910, 380, 11),
          (356, 408, 520, 442, 10), (680, 408, 830, 440, 10), (330, 551, 424, 584, 10), (384, 504, 560, 536, 10), (1140, 462, 1240, 492, 10),
          (0, 822, 366, 866, 10)])]),
    # moca lendo a tela, por cima do ombro
    'c45': dict(clipe='C0045', t0=4.0, dur=5.0, ref=7.0, saida='C0045B', planos=[
        ([(515, 1549), (1427, 1466), (1444, 1981), (557, 2137)],
         [(0, 0, 1600, 100, 14), (268, 178, 960, 256, 13), (262, 260, 1500, 700, 8), (0, 812, 238, 850, 8)])]),
    # menu do sistema no monitor e, ao lado, um notebook aberto (borrado inteiro)
    'c41': dict(clipe='C0041', t0=19.9, dur=3.2, ref=20.0, saida='C0041B', planos=[
        ([(478, 1943), (1345, 1894), (1376, 2420), (506, 2547)],
         [(0, 0, 1600, 104, 14), (356, 234, 1122, 268, 13), (1176, 280, 1500, 440, 10)]),
        ([(0, 2306), (391, 2241), (490, 2720), (0, 2924)], [(0, 0, 1600, 900, 12)])]),
}
