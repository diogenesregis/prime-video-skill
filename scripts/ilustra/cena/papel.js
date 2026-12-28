// Pecas de papel: folha que pode ser recortada, tira que dobra e vira (frente de um jeito, verso de outro) e o pe escuro da legenda.
// Tudo em px da tela: x pra direita, y pra baixo. Nao muda de um video pro outro.
import { THREE, W, H, TX, mix, mat, chapa, poe, poeSombra, degrade } from './motor.js';
const rad = Math.PI / 180;
export const L4 = (a, b, k) => a.map((v, i) => mix(v, b[i], k));   // [x, y, largura, giro] de um lugar pro outro
// camera em px com perspectiva de verdade, pra tira que vira no ar
export const CAM = (() => { const D = 3200, c = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / D) / rad, W / H, 10, 9000); c.position.set(W / 2, -H / 2, D); c.updateMatrixWorld(); return c; })();

// ---------- folha com recortes: cada furo mostra o que esta atras, com a sombra da espessura do papel ----------
const NF = 8;
const VSP = `uniform vec2 jit, tam; varying vec2 vUv, sp; void main(){ vUv = uv; sp = vec2(uv.x, 1.0 - uv.y) * tam; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0); p.xy += jit * p.w; gl_Position = p; }`;
const FSP = `uniform sampler2D map; uniform float alfa, luz, fl; uniform vec4 fu[${NF}]; varying vec2 vUv, sp;
void main(){ vec4 t = texture2D(map, vUv); t.rgb *= luz; float a = 1.0, s = 0.0;
  for (int i = 0; i < ${NF}; i++) { vec4 f = fu[i]; if (f.z <= 0.0) continue; vec2 d = abs(sp - f.xy) - f.zw; float m = max(d.x, d.y); a *= clamp(m * .55 + .5, 0.0, 1.0);
    if (m < 0.0) { vec2 q = sp - (f.xy - f.zw); s = max(s, .62 * exp(-min(q.y, q.x * 1.6) / 11.0)); }
    t.rgb = mix(t.rgb, vec3(.62, .82, 1.0) * t.a, m > 0.0 ? exp(-m / 7.0) * fl * .9 : 0.0); }
  gl_FragColor = (t * a + vec4(0.0, .03, .09, 1.0) * s * (1.0 - a)) * alfa; }`;
export class Folha {
  constructor(nome, ordem = 0) {
    const tx = TX[nome]; this.w = tx.image.width; this.h = tx.image.height; this.fu = Array.from({ length: NF }, () => new THREE.Vector4()); this.fl = { value: 0 };
    this.m = chapa(tx, { fs: FSP, un: { fu: { value: this.fu }, fl: this.fl, tam: { value: new THREE.Vector2(this.w, this.h) } }, ordem: ordem + 1 }); this.m.material.vertexShader = VSP; this.s = chapa(TX['s_' + nome], { ordem }); this.f = null;
  }
  em(cena) { cena.add(this.s, this.m); return this; }
  // furo i no retangulo [x0, y0, x1, y1] em px da ARTE (o mesmo de onde a tira foi copiada)
  fura(i, r, aberto) { if (aberto) this.fu[i].set((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, (r[2] - r[0]) / 2 - 3, (r[3] - r[1]) / 2 - 3); else this.fu[i].set(0, 0, 0, 0); }
  // f = { e: px da tela por px da arte, sx, sy: ponto da arte que fica em xs, ys da tela, rot: graus }
  poe(f, { alfa = 1, sombra = .6, dx = 10, dy = 24, brilho = 0 } = {}) { this.f = f; const [x, y] = this.pos(this.w / 2, this.h / 2); poe(this.m, x, y, this.w * f.e, f.rot || 0, alfa, this.h * f.e); poeSombra(this.s, this.m, dx, dy, sombra); this.fl.value = brilho; }
  pos(X, Y) { const f = this.f, a = (f.rot || 0) * rad, dx = (X - f.sx) * f.e, dy = (Y - f.sy) * f.e; return [f.xs + dx * Math.cos(a) - dy * Math.sin(a), f.ys + dx * Math.sin(a) + dy * Math.cos(a)]; }
  // onde esta agora um pedaco da folha: [x, y, largura, giro], pra tira sair exatamente de cima do furo dela
  lugar(r) { const [x, y] = this.pos((r[0] + r[2]) / 2, (r[1] + r[3]) / 2); return [x, y, (r[2] - r[0]) * this.f.e, this.f.rot || 0]; }
}

// ---------- tira: dobra, vira e recebe uma faixa de luz ----------
const VST = `uniform vec2 jit; uniform float dob, cur, fase; varying vec2 vUv; varying float sh; void main(){ vUv = uv; vec3 q = position; float x = q.x * 2.0; q.z += dob * (x * x - .33) + dob * .55 * sin(x * 2.6 + fase); sh = cur * (2.0 * x + 1.43 * cos(x * 2.6 + fase)); vec4 p = projectionMatrix * modelViewMatrix * vec4(q, 1.0); p.xy += jit * p.w; gl_Position = p; }`;
const FST = `uniform sampler2D map; uniform float alfa, luz, lado, brilho, vx; varying vec2 vUv; varying float sh; void main(){ vec4 t = texture2D(map, vUv); t.rgb *= clamp(luz + sh * 1.5 * lado, .45, 1.12); t.rgb = mix(t.rgb, vec3(.60, .80, 1.0) * t.a, exp(-pow((vUv.x - vx) / .10, 2.0)) * brilho * .75); gl_FragColor = t * alfa; }`;
const GT = new THREE.PlaneGeometry(1, 1, 40, 1);
export class Tira {
  constructor(frente, verso, ordem = 5) {
    const mk = (n) => { const m = new THREE.Mesh(GT, mat(TX[n], { fs: FST, lado: THREE.FrontSide, un: { dob: { value: 0 }, cur: { value: 0 }, fase: { value: 0 }, lado: { value: 1 }, brilho: { value: 0 }, vx: { value: -1 } } })); m.material.vertexShader = VST; m.frustumCulled = false; m.renderOrder = ordem; return m; };
    this.a = mk(frente); this.b = mk(verso); this.b.rotation.x = Math.PI; this.razao = TX[frente].razao; this.giro = new THREE.Group(); this.giro.add(this.a, this.b); this.g = new THREE.Group(); this.g.add(this.giro); this.s = chapa(TX['s_' + frente], { ordem: ordem - 1 });
  }
  em(cena) { cena.add(this.s, this.g); return this; }
  // q = [x, y, largura, giro]; z = altura na frente do papel; vira 0 a 1; dobra 0 a ~0,12; sombra 0 (encostada) a 1 (no ar); luz em vx (0 a 1)
  poe(q, { z = 0, vira = 0, dobra = 0, fase = 0, sombra = 1, luz = 1, brilho = 0, vx = -1, v = true } = {}) {
    this.g.visible = this.s.visible = v; if (!v) return; const [x, y, w, r] = q, h = w / this.razao, c = Math.cos(Math.PI * vira), l = (.62 + .38 * Math.abs(c) ** .7) * luz, t = this.s.material.uniforms.map.value;
    this.g.position.set(x, -y, z); this.g.rotation.z = -r * rad; this.giro.rotation.x = Math.PI * vira; this.giro.scale.set(w, h, 1);
    for (const [m, s] of [[this.a, 1], [this.b, -1]]) { const u = m.material.uniforms; u.dob.value = dobra * w * s; u.cur.value = dobra * s; u.fase.value = fase; u.luz.value = l; u.lado.value = s; u.brilho.value = brilho; u.vx.value = vx; }
    this.s.position.set(x + 4 + 8 * sombra, -(y + 6 + 22 * sombra), z - 1); this.s.rotation.z = this.g.rotation.z; this.s.scale.set(w * t.fx * 1.01, h * t.fy * Math.max(.12, Math.abs(c)) * 1.02, 1); this.s.material.uniforms.alfa.value = .30 + .28 * sombra;
  }
}
// pe escuro em degrade: a legenda (y 1290 a 1500) sempre le. Nada escrito atras dela
export function fazPe(cena) { degrade('pe', 8, 512, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); [[0, 0], [.12, .10], [.25, .52], [.36, .74], [.50, .86], [1, .93]].forEach(([a, v]) => q.addColorStop(a, `rgba(0,20,48,${v})`)); g.fillStyle = q; g.fillRect(0, 0, w, h); }); const m = chapa(TX.pe, { ordem: 90 }); cena.add(m); poe(m, W / 2, 1560, W + 10, 0, 1, 730); return m; }
