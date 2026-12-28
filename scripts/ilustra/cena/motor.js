// Motor 2,5D: colagem de papel em WebGL. Cada quadro e a media de N sub-quadros (borrao de movimento de verdade) desenhados em 2x.
// Nao muda de um video pro outro: a cena fica em cena.js. No rascunho (?ss=1&n=2) sai rapido e sem acabamento.
import * as THREE from './lib/three.module.js';
export { THREE };
const PQ = new URLSearchParams(location.search);
export const W = 1080, H = 1920, FPS = 30000 / 1001, SS = +(PQ.get('ss') || 2);
THREE.ColorManagement.enabled = false;
const canvas = document.getElementById('gl');
export const R = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, premultipliedAlpha: true, alpha: false });
R.outputColorSpace = THREE.LinearSRGBColorSpace; R.autoClear = false; R.setPixelRatio(1); R.setSize(W, H, false);
export const jit = { value: new THREE.Vector2() };

// ---------- tempo ----------
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const pr = (t, a, b) => cl((t - a) / (b - a));
export const mix = (a, b, k) => a + (b - a) * k;
export const E = {
  lin: (x) => x, o3: (x) => 1 - (1 - x) ** 3, o4: (x) => 1 - (1 - x) ** 4, i2: (x) => x * x, i3: (x) => x ** 3,
  io: (x) => (x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), ios: (x) => .5 - .5 * Math.cos(Math.PI * x),
  oe: (x) => (x >= 1 ? 1 : 1 - 2 ** (-10 * x)), back: (x, s = 1.5) => 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2,
};
export const an = (t, a, b, e = E.o3) => e(pr(t, a, b));
// quadros-chave: [[tempo, valor, curva ate aqui], ...]
export const kf = (t, ks) => { if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) return mix(ks[i - 1][1], ks[i][1], (ks[i][2] || E.io)(pr(t, ks[i - 1][0], ks[i][0]))); return ks[ks.length - 1][1]; };
export const mola = (t, t0, amp, f = 3, dec = 5) => (t < t0 ? 0 : amp * Math.exp(-dec * (t - t0)) * Math.sin(2 * Math.PI * f * (t - t0)));

// ---------- texturas ----------
const ld = new THREE.TextureLoader();
export const TX = {};
const prep = (tx) => { tx.colorSpace = THREE.NoColorSpace; tx.premultiplyAlpha = true; tx.generateMipmaps = true; tx.minFilter = THREE.LinearMipmapLinearFilter; tx.magFilter = THREE.LinearFilter; tx.anisotropy = 8; tx.needsUpdate = true; return tx; };
export const carrega = (nomes, base) => Promise.all(nomes.map((n) => new Promise((ok, no) => ld.load(`${base}/${n}.png`, (tx) => { prep(tx); tx.razao = tx.image.width / tx.image.height; TX[n] = tx; ok(); }, undefined, () => no(new Error('nao carregou ' + n))))));
// sombra suave a partir do contorno da peca
export function sombraDe(n, borra, folga = .18) {
  const im = TX[n].image, k = 420 / Math.max(im.width, im.height), w = im.width * k, h = im.height * k, px = w * folga, py = h * folga, c = document.createElement('canvas');
  c.width = Math.ceil(w + 2 * px); c.height = Math.ceil(h + 2 * py); const g = c.getContext('2d'); g.filter = `blur(${borra * k}px)`; g.drawImage(im, px, py, w, h); g.filter = 'none'; g.globalCompositeOperation = 'source-in'; g.fillStyle = '#00102a'; g.fillRect(0, 0, c.width, c.height);
  const tx = prep(new THREE.CanvasTexture(c)); tx.fx = c.width / w; tx.fy = c.height / h; return (TX['s_' + n] = tx);
}
export function degrade(nome, w, h, pinta) { const c = document.createElement('canvas'); c.width = w; c.height = h; pinta(c.getContext('2d'), w, h); const tx = prep(new THREE.CanvasTexture(c)); tx.razao = w / h; return (TX[nome] = tx); }

// ---------- material ----------
const VS = `uniform vec2 jit; varying vec2 vUv; void main(){ vUv = uv; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0); p.xy += jit * p.w; gl_Position = p; }`;
const FS = `uniform sampler2D map; uniform float alfa, luz, tint; uniform vec3 cor; uniform vec4 rec; varying vec2 vUv;
void main(){ vec4 t = texture2D(map, rec.xy + vUv * rec.zw); t.rgb *= luz; t.rgb = mix(t.rgb, cor * t.a, tint); gl_FragColor = t * alfa; }`;
export function mat(tx, o = {}) {
  const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: o.fs || FS, transparent: o.opaco ? false : true, depthTest: !!o.prof, depthWrite: !!(o.prof && (o.opaco || o.grava)), side: o.lado ?? THREE.DoubleSide,
    uniforms: { jit, map: { value: tx }, alfa: { value: 1 }, luz: { value: 1 }, tint: { value: 0 }, cor: { value: new THREE.Color(1, 1, 1) }, rec: { value: new THREE.Vector4(0, 0, 1, 1) }, ...(o.un || {}) } });
  m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = o.soma ? THREE.OneFactor : (o.opaco ? THREE.ZeroFactor : THREE.OneMinusSrcAlphaFactor); m.blendSrcAlpha = THREE.OneFactor; m.blendDstAlpha = THREE.OneMinusSrcAlphaFactor;
  return m;
}
const PL = new THREE.PlaneGeometry(1, 1);
export const chapa = (tx, o = {}) => { const m = new THREE.Mesh(o.geo || PL, mat(tx, o)); m.renderOrder = o.ordem || 0; m.frustumCulled = false; return m; };
// folha 2D em px de tela (x para a direita, y para baixo)
export const ORTO = new THREE.OrthographicCamera(0, W, 0, -H, -1000, 1000);
export function poe(m, x, y, larg, rot = 0, alfa = 1, alt) { m.visible = alfa > .002; m.position.set(x, -y, 0); m.rotation.z = -rot * Math.PI / 180; m.scale.set(larg, alt === undefined ? Math.abs(larg) / (m.material.uniforms.map.value.razao || 1) : alt, 1); m.material.uniforms.alfa.value = alfa; return m; }
export function poeSombra(s, m, dx, dy, alfa, cresce = 1) { const tx = s.material.uniforms.map.value; s.visible = m.visible && alfa > .002; s.position.set(m.position.x + dx, m.position.y - dy, 0); s.rotation.z = m.rotation.z; s.scale.set(m.scale.x * tx.fx * cresce, m.scale.y * tx.fy * cresce, 1); s.material.uniforms.alfa.value = alfa * m.material.uniforms.alfa.value; }

// ---------- camera de um ponto de fuga com lente deslocada: a frente do objeto fica sempre reta e o de dentro aparece visto de cima (caixa, gaveta, estante) ----------
export class Camera {
  constructor() { this.c = new THREE.PerspectiveCamera(); this.c.matrixAutoUpdate = false; Object.assign(this, { cx: 0, cy: 0, s: 500, D: 5, sh: 1 }); }
  aplica() { const { cx, cy, s, D, sh } = this, n = .05, k = n / D; this.c.projectionMatrix.makePerspective(-W / 2 / s * k, W / 2 / s * k, (H / 2 / s - sh) * k, (-H / 2 / s - sh) * k, n, 60); this.c.projectionMatrixInverse.copy(this.c.projectionMatrix).invert(); this.c.matrix.makeTranslation(cx, cy + sh, D); this.c.matrixWorld.copy(this.c.matrix); this.c.matrixWorldInverse.copy(this.c.matrix).invert(); }
  proj(x, y, z = 0) { const k = this.D / (this.D - z); return [W / 2 + this.s * (x - this.cx) * k, H / 2 - this.s * ((y - this.cy - this.sh) * k + this.sh), this.s * k]; }
  desproj(xs, ys, z = 0) { const k = this.D / (this.D - z); return [this.cx + (xs - W / 2) / this.s / k, this.cy + this.sh + ((H / 2 - ys) / this.s - this.sh) / k, 1 / (this.s * k)]; }
}
// ---------- acumulacao ----------
const alvo = new THREE.WebGLRenderTarget(W * SS, H * SS, { type: THREE.UnsignedByteType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true, generateMipmaps: false });
const soma = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false });
const qv = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy * 2.0, 0.0, 1.0); }`;
const mS = new THREE.ShaderMaterial({ vertexShader: qv, fragmentShader: `uniform sampler2D map; uniform float k; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(map, vUv).rgb * k, 1.0); }`, uniforms: { map: { value: alvo.texture }, k: { value: 1 } }, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });
const mF = new THREE.ShaderMaterial({ vertexShader: qv, fragmentShader: `uniform sampler2D map; uniform float q; varying vec2 vUv; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main(){ vec3 c = texture2D(map, vUv).rgb; c += (h(gl_FragCoord.xy + q) - .5) / 255.0; gl_FragColor = vec4(c, 1.0); }`, uniforms: { map: { value: soma.texture }, q: { value: 0 } }, depthTest: false, depthWrite: false });
const cq = new THREE.Scene(), qd = new THREE.Mesh(PL, mS); qd.frustumCulled = false; cq.add(qd); const cc = new THREE.Camera();
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
export const alvoCena = alvo;
export function quadro(t, desenha, { n = 8, obt = .5, fps = FPS } = {}) {
  R.setRenderTarget(soma); R.setClearColor(0x000000, 1); R.clear(true, false, false);
  for (let i = 0; i < n; i++) {
    jit.value.set((halton(i + 1, 2) - .5) * 2 / W * .9, (halton(i + 1, 3) - .5) * 2 / H * .9);
    R.setRenderTarget(alvo); R.setScissorTest(false); R.setClearColor(0x003a7c, 1); R.clear(true, true, true);
    desenha(Math.max(0, t + (i / n - .5) * obt / fps));
    R.setRenderTarget(soma); R.setScissorTest(false); qd.material = mS; mS.uniforms.k.value = 1 / n; R.render(cq, cc);
  }
  R.setRenderTarget(null); qd.material = mF; mF.uniforms.q.value = (t * 977) % 91; R.render(cq, cc);
}
export const recorte = (x, y, w, h) => { alvo.scissorTest = true; alvo.scissor.set(Math.round(x * SS), Math.round((H - y - h) * SS), Math.round(w * SS), Math.round(h * SS)); R.setRenderTarget(alvo); };
export const semRecorte = () => { alvo.scissorTest = false; alvo.scissor.set(0, 0, W * SS, H * SS); R.setRenderTarget(alvo); };

// ---------- fala: tempo de cada palavra, contado do 1o quadro da ilustracao (python src/ilustra.py tempos) ----------
const limpo = (s) => s.normalize('NFD').replace(/[^\p{L}\p{N}]/gu, '').toLowerCase();
// const T = await tempos();  T('café', 2.0) = quando ele diz "café"; T('café', 2.0, 2) = a 2a vez. O numero so vale enquanto nao ha fala.
export async function tempos() {
  const r = await fetch('tempos.json').catch(() => ({ ok: false })), j = r.ok ? await r.json() : { palavras: [] };
  const T = (palavra, padrao, qual = 1) => { const a = j.palavras.filter((p) => limpo(p[1]) === limpo(palavra)); if (a[qual - 1]) return a[qual - 1][2]; if (r.ok) console.warn(`"${palavra}" (${qual}a vez) nao esta na fala: fica em ${padrao} s`); return padrao; };
  T.fim = j.fim; return T;
}
// ---------- saida: o render.js chama __frame e __quadro; sons = [{ som, t, db, dur }] no tempo da ilustracao ----------
export function pronto(desenha, { sons = [], fim = 6, obt = .5 } = {}) {
  window.__sons = sons; window.__fim = fim; const nq = +(PQ.get('n') || 8), g = R.getContext(), x = g.getExtension('WEBGL_debug_renderer_info'); window.__placa = x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : '?';
  window.__frame = async (t, o = {}) => { quadro(t, desenha, { n: o.n || nq, obt: typeof obt === 'function' ? obt(t) : obt }); const b = await new Promise((r) => canvas.toBlob(r, o.jpeg ? 'image/jpeg' : 'image/png', .92)); return await new Promise((r) => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); }); };
  window.__quadro = (q, o) => window.__frame(q / FPS, o); window.__ready = true; const q = PQ.get('t'); if (q) window.__frame(+q);
}
export const comeca = (monta) => monta().catch((e) => { window.__erro = String((e && e.stack) || e); });
