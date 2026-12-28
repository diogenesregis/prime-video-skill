// Desenha a cena (cena/) quadro a quadro num navegador sem janela. Quem chama e o src/ilustra.py; a mao:
//   node render.js ver <pasta> 0.5,1.2,3     node render.js video <saida.mov> <q0> <q1>     node render.js dados <saida.json>     node render.js teste
// TEX = pasta das texturas (padrao ./tex) | PRIME_RASCUNHO=1 = rapido e sem acabamento | PRIME_NAVEGADOR = caminho de um Chrome ou Edge
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os'), { spawn } = require('child_process');
const MAC = process.platform === 'darwin', WIN = process.platform === 'win32', CASA = os.homedir(), CENA = path.join(__dirname, 'cena'), TEX = path.resolve(process.env.TEX || path.join(__dirname, 'tex'));
const RASC = process.env.PRIME_RASCUNHO === '1';

function playwright() {
  for (const p of [process.env.PRIME_PLAYWRIGHT, path.join(CASA, '.prime-video', 'node_modules', 'playwright-core'), 'playwright-core', 'playwright']) {
    if (!p) continue; try { return require(p).chromium; } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }
  }
  console.log('FALTA o playwright-core: na pasta da skill, rode  python scripts/prepara_pc.py --ilustra'); process.exit(2);
}
// Chrome ou Edge que ja esta no computador; se nao houver, o Chrome que o Playwright baixou um dia
async function navegador() {
  const chromium = playwright(), args = ['--enable-gpu', '--ignore-gpu-blocklist', '--enable-webgl', '--enable-unsafe-swiftshader', ...(MAC ? ['--use-angle=metal', '--disable-gpu-sandbox'] : [])];
  const cache = process.env.PLAYWRIGHT_BROWSERS_PATH || (MAC ? path.join(CASA, 'Library/Caches/ms-playwright') : WIN ? path.join(process.env.LOCALAPPDATA || CASA, 'ms-playwright') : path.join(CASA, '.cache/ms-playwright'));
  const exes = ['chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', 'chrome-mac-x64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', 'chrome-mac/Chromium.app/Contents/MacOS/Chromium', 'chrome-win64/chrome.exe', 'chrome-win/chrome.exe', 'chrome-linux64/chrome', 'chrome-linux/chrome'];
  const baixados = (fs.existsSync(cache) ? fs.readdirSync(cache) : []).filter((d) => /^chromium-\d+$/.test(d)).sort().reverse().flatMap((d) => exes.map((x) => path.join(cache, d, x))).filter((x) => fs.existsSync(x));
  const erros = [];
  for (const o of [process.env.PRIME_NAVEGADOR && { executablePath: process.env.PRIME_NAVEGADOR }, { channel: 'chrome' }, { channel: 'msedge' }, ...baixados.map((executablePath) => ({ executablePath }))].filter(Boolean)) {
    try { return await chromium.launch({ ...o, headless: true, args }); } catch (e) { erros.push(`${o.channel || o.executablePath}: ${String(e.message || e).split('\n')[0]}`); }
  }
  console.log('nao abri nenhum navegador (instale o Google Chrome):\n  ' + erros.join('\n  ')); process.exit(3);
}
const tipo = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), t = u.startsWith('/tex/'), base = t ? TEX : CENA, f = path.normalize(path.join(base, t ? u.slice(5) : u === '/' ? 'index.html' : u));
  if (!f.startsWith(base + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': tipo[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
(async () => {
  const [modo, saida, a, b] = process.argv.slice(2), nav = await navegador(), pg = await nav.newPage({ viewport: { width: 540, height: 960 } });
  if (modo === 'teste') {
    const g = await pg.evaluate(() => { const c = document.createElement('canvas').getContext('webgl2'); if (!c) return null; const x = c.getExtension('WEBGL_debug_renderer_info'); return x ? c.getParameter(x.UNMASKED_RENDERER_WEBGL) : 'sem nome'; });
    console.log(g ? 'navegador ok, desenha com: ' + g : 'o navegador abriu, mas sem WebGL2'); await nav.close(); process.exit(g ? 0 : 4);
  }
  await new Promise((r) => srv.listen(0, '127.0.0.1', r));
  pg.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/tempos\.json|404|GPU stall|GL Driver Message/.test(m.text() + (m.location().url || ''))) console.log('[pagina]', m.text().slice(0, 700)); }); pg.on('pageerror', (e) => console.log('[erro]', String(e).slice(0, 700)));
  await pg.goto(`http://127.0.0.1:${srv.address().port}/${RASC ? '?ss=1&n=2' : ''}`); await pg.waitForFunction(() => window.__ready || window.__erro, null, { timeout: 180000 });
  const er = await pg.evaluate(() => window.__erro); if (er) { console.log('ERRO NA CENA', er); process.exit(1); }
  const pega = async (fn, x, o) => Buffer.from((await pg.evaluate(([f, x, o]) => window[f](x, o), [fn, x, o])).split(',')[1], 'base64');
  if (modo === 'dados') fs.writeFileSync(saida, JSON.stringify(await pg.evaluate(() => ({ sons: window.__sons || [], fim: window.__fim || null, placa: window.__placa || '?' })), null, 1));
  else if (modo === 'ver') { fs.mkdirSync(saida, { recursive: true }); for (const t of a.split(',')) fs.writeFileSync(path.join(saida, `t${(+t).toFixed(2).padStart(6, '0')}.jpg`), await pega('__frame', +t, { jpeg: true, n: RASC ? 2 : 4 })); }
  else {
    const q0 = +a, q1 = +b, ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'png', '-framerate', '30000/1001', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv422p10le', '-c:v', 'prores_ks', '-profile:v', '3', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', saida], { stdio: ['pipe', 'inherit', 'inherit'] }), t0 = Date.now();
    const fechou = new Promise((r) => ff.on('close', r));
    for (let q = q0; q < q1; q++) { if (!ff.stdin.write(await pega('__quadro', q, {}))) await new Promise((r) => ff.stdin.once('drain', r)); if ((q - q0) % 60 === 0) console.log(`quadro ${q} de ${q1}, ${((Date.now() - t0) / 1000).toFixed(0)} s`); }
    ff.stdin.end(); const c = await fechou; if (c) { console.log('o ffmpeg falhou', c); process.exit(1); }
  }
  await nav.close(); srv.close();
})().catch((e) => { console.log('FALHA', e); process.exit(1); });
