// EXEMPLO (troque pela cena do seu video): a linha "café" sai da lista de papel, vira etiqueta de preco no ar e encaixa na prateleira.
// Um objeto so, que se transforma e mostra a consequencia; cada movimento cai na palavra. O passo a passo esta em references/ilustracao.md.
import { THREE, cl, pr, mix, E, an, kf, mola, TX, carrega, sombraDe, chapa, ORTO, poe, poeSombra, R, tempos, pronto, comeca } from './motor.js';
import { CAM, L4, Folha, Tira, fazPe } from './papel.js';

comeca(async () => {
  const T = await tempos(), D = await fetch('tex/medidas.json').then((r) => r.json());   // retangulos da arte (arte.py)
  const P = { lista: T('lista', .30), cafe: T('café', 1.70), vira: T('vira', 2.20), prateleira: T('prateleira', 3.35), preco: T('preço', 4.40), fim: T.fim || 6 };
  await carrega(['fundo', 'roseta', 'lista', 'prateleira', 'cafe_mao', 'cafe_etiqueta'], 'tex'); for (const [n, b] of [['lista', 40], ['prateleira', 40], ['cafe_mao', 22]]) sombraDe(n, b, .3);
  const cF = new THREE.Scene(), cL = new THREE.Scene(), cP = new THREE.Scene(), cT = new THREE.Scene(), cZ = new THREE.Scene();
  const fundo = chapa(TX.fundo), ros = chapa(TX.roseta, { ordem: 1 }); cF.add(fundo, ros);
  const lista = new Folha('lista').em(cL), prat = chapa(TX.prateleira, { ordem: 1 }), sPrat = chapa(TX.s_prateleira); cP.add(sPrat, prat); const tira = new Tira('cafe_mao', 'cafe_etiqueta').em(cT); fazPe(cZ);
  const [rx0, ry0, rx1, ry1] = D.cafe, meio = [(rx0 + rx1) / 2, (ry0 + ry1) / 2], CORTA = P.cafe + .10, POUSA = P.prateleira + .16;

  function desenha(t) {
    poe(fundo, 540, 960, 1080 * 1.03, 0, 1, 1920 * 1.03); poe(ros, 560, 640, 1500 + t * 14, 10 + t * 2.2, .20); R.render(cF, ORTO);
    // prateleira: chega antes da etiqueta e fica parada quando ela encosta
    const ch = an(t, P.vira + .10, P.vira + .80, E.o4), zoom = 1 + .035 * an(t, POUSA, P.fim, E.lin), pw = 1240 * zoom, px = 540 + (1 - ch) * 1500, py = 700, k = pw / prat.material.uniforms.map.value.image.width;
    prat.visible = sPrat.visible = ch > 0; if (ch > 0) { poe(prat, px, py, pw); poeSombra(sPrat, prat, 10, 26, .55); R.render(cP, ORTO); }
    const vaga = [px + (D.vaga[0] - D.tam[0] / 2) * k, py + (D.vaga[1] - D.tam[1] / 2) * k, D.vaga[2] * k, 0];
    // lista: inteira no 1o quadro, chega perto da linha, e recortada e cai
    const a = an(t, P.lista, P.cafe - .05, E.io), cai = an(t, P.vira + .02, P.vira + .62, E.i2), e = mix(.46, .72, a) * (1 + .05 * pr(t, 0, P.vira + .6));   // nunca para de todo: a camera segue chegando perto
    lista.fura(0, D.cafe, t >= CORTA);
    lista.poe({ e, sx: mix(lista.w / 2, meio[0], a), sy: mix(lista.h / 2, meio[1], a), xs: 540 - cai * 120, ys: mix(690, 660, a) + cai * 2100, rot: mix(-2.4, -.6, a) - cai * 11 }, { brilho: an(t, CORTA - .06, CORTA + .05) * (1 - an(t, CORTA + .10, CORTA + .45)) });
    if (cai < 1) R.render(cL, ORTO);
    // tira: sobe do proprio furo, vira etiqueta no ar e encaixa na vaga
    if (t >= CORTA) {
      const f = lista.f; lista.f = { ...f, xs: 540, ys: 660, rot: -.6 }; const de = lista.lugar(D.cafe); lista.f = f;
      const s = an(t, CORTA, CORTA + .46), bo = Math.sin(t * 2.1), v = an(t, P.vira, P.vira + .42, E.io), p = an(t, POUSA - .34, POUSA, E.io);
      let q = L4(de, [540, 560 + bo * 7, 760, 2 + bo * .8], s); q[1] -= Math.sin(Math.PI * v) * 46; q[2] *= 1 + .05 * Math.sin(Math.PI * v); q = L4(q, vaga, p); q[2] *= 1 + mola(t, POUSA, .035, 4, 7);
      tira.poe(q, { z: 40 * (1 - p), vira: v, dobra: (.10 * Math.sin(Math.PI * s) + .012 * bo + .05 * Math.sin(Math.PI * v)) * (1 - p), sombra: s * (1 - p), vx: mix(-.3, 1.3, pr(t, P.preco - .02, P.preco + .34)), brilho: t > P.preco - .02 && t < P.preco + .34 ? 1 : 0 });
      R.render(cT, CAM);
    }
    R.render(cZ, ORTO);
  }
  pronto(desenha, { fim: P.fim, sons: [
    { som: 'papel', t: P.lista, db: -28 }, { som: 'rasga', t: CORTA, db: -24 }, { som: 'whoosh_rapido', t: P.vira + .10, db: -28 }, { som: 'tecla', t: POUSA, db: -22 }, { som: 'pop', t: P.preco, db: -27 },
  ] });
});
