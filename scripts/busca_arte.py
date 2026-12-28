# -*- coding: utf-8 -*-
"""Busca vetores, fotos e fundos no banco do Magnific (busca nao gasta credito) e monta folha de miniaturas com o id.
Uso: python src/busca_arte.py vector|photo pasta "termo 1" "termo 2" ...   -> pasta/<termo>.jpg"""
import io, json, os, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import chave_magnific, fonte_qa
from PIL import Image, ImageDraw
API, K = 'https://api.magnific.com/v1', chave_magnific()
def pega(url, h=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=h or {'User-Agent': 'Mozilla/5.0'}), timeout=60) as f:
        return f.read()
def busca(tipo, termo, pasta, pag=1):
    q = {'term': termo, 'page': pag, 'limit': 30, 'order': 'relevance', f'filters[content_type][{tipo}]': 1, 'filters[ai-generated][excluded]': 1}
    j = json.loads(pega(f'{API}/resources?' + urllib.parse.urlencode(q), {'x-magnific-api-key': K, 'Accept-Language': 'en-US'}))
    itens = j.get('data', [])[:30]
    def mini(it):
        try:
            im = Image.open(io.BytesIO(pega(it['image']['source']['url']))).convert('RGB'); im.thumbnail((300, 270)); return im
        except Exception: return None
    with ThreadPoolExecutor(10) as ex: ims = list(ex.map(mini, itens))
    S = Image.new('RGB', (1800, 5 * 290), (30, 30, 30)); d = ImageDraw.Draw(S); f = fonte_qa(16)
    for k, (it, im) in enumerate(zip(itens, ims)):
        x, y = (k % 6) * 300, (k // 6) * 290
        if im: S.paste(im, (x + (300 - im.width) // 2, y))
        prem = 'P' if 'premium' in json.dumps(it.get('licenses', '')) else ''
        d.text((x + 4, y + 271), f"{it['id']} {prem}", font=f, fill=(255, 230, 0))
    s = re.sub(r'[^a-z0-9]+', '_', termo.lower())[:44] + (f'_{pag}' if pag > 1 else '')
    S.save(f'{pasta}/{s}.jpg', quality=82); return f'{pasta}/{s}.jpg', len(itens)
if __name__ == '__main__':
    tipo, pasta, termos = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(pasta, exist_ok=True)
    with ThreadPoolExecutor(5) as ex:
        for r in ex.map(lambda t: busca(tipo, t, pasta), termos): print(*r)
