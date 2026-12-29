// Uma funcao por cena do roteiro (o nome e o "id" do projeto.json).
// c.w('palavra') devolve o instante em que ela e dita: prenda gestos, camera e sons nele e a cena se ajusta a qualquer voz.
const k = (em, pos, alvo, fov = 37) => ({ em, pos, alvo, lente: [fov] });
const emPe = {};
const apoiada = { quadril: .62, qz: -.22, peE: [-.12, 0, .14], peD: [.12, 0, .14], maoE: [-.25, .5, .04], maoD: [.25, .5, .04], punho: .15 };
const costas = [-.13, .8, -.25];

export default {
  meia(c) {
    const { heroi, CARAS: R, pecas: P } = c, pega = c.w('pegar', .3), trava = c.w('travou', .8), lomb = c.w('lombar', .65);
    const m = c.poe(P.meia(), .24, 0, .82, .5), raios = c.poe(P.dor());
    const pose = t => c.atua(t, [
      [-9, { ...R.calma, x: -.28, z: .3, giro: .8, maoE: [-.27, .62, .05] }],
      [c.de + .1, { ...R.foco, cabX: .42, maoD: [.27, .72, .28] }, .5],
      [pega - .3, { quadril: .53, qz: -.17, inclina: 1.28, cabX: .05, maoD: [.1, .24, .5], maoE: [-.25, .44, .12], peD: [.12, 0, .12], punho: [.3, .05] }, .95],
      [lomb - .1, { maoD: [.09, .15, .55], inclina: 1.36 }, .4],
      [trava, { ...R.susto, inclina: .74, quadril: .6, qz: -.1, cabX: -.42, cabY: -.5, maoE: costas, maoD: [.5, .92, .3], punho: [.5, 0] }, .42],
      [trava + .55, { ...R.dor, inclina: .86, cabX: -.12, maoD: [.36, .62, .42], punho: [.6, .9] }, .5]]);
    return { cenario: 'quarto', lente: .03,
      camera: [k(c.de, [1.35, 1.12, 4.7], [-.05, .92, .2]), k(pega, [1.0, .95, 4.25], [0, .72, .35]), k(trava - .08, [.8, 1.0, 4.1], [0, .74, .35]), k(trava + .3, [.5, 1.2, 4.0], [-.1, .92, .25]), k(c.ate, [.25, 1.25, 3.7], [-.12, .96, .25])],
      tremor: t => t > trava ? .03 * Math.exp(-(t - trava) * 6) : 0,
      quadro(t, fala) { heroi.poe(pose(t), t, fala * .15); raios.poe(heroi.noMundo('lombar'), t, c.salto(t, trava, .3), c.cam); },
      sons: [[pega - .1, 'ar', .8], [trava, 'travou'], [trava + .5, 'passo', .6]] };
  },

  pergunta(c) {
    const { heroi, CARAS: R, pecas: P } = c, a = c.w('aconteceu', .3), v = c.w('você', .7);
    return { cenario: 'quarto', lente: .02,
      camera: [k(c.de, [.15, 1.5, 3.35], [-.18, 1.08, .25]), k(c.ate, [-.05, 1.45, 2.95], [-.18, 1.12, .25])],
      quadro(t, fala) {
        heroi.poe(c.atua(t, [[-9, { ...R.dor, x: -.28, z: .3, giro: .42, inclina: .42, quadril: .61, qz: -.05, maoE: costas, maoD: [.34, .7, .3], punho: [.5, .5] }],
          [c.de + .05, { ...R.medo, cabY: -.42, cabX: -.22 }, .4], [a, { cabZ: .12, maoD: [.36, .98, .42], punho: [.5, .1] }, .5], [v, { ...R.duvida, cabZ: -.1, cabX: -.3, maoD: [.22, 1.02, .58], punho: [.5, .35] }, .45]]), t, fala);
      }, sons: [[v, 'pop', .5]] };
  },

  medo(c) {
    const { heroi, CARAS: R, pecas: P } = c, passa = c.w('passa', .3), mas = c.w('mas', .5), medo = c.w('medo', .6), fica = c.w('fica', .75);
    c.poe(P.meia(), .3, 0, 1.15, 2.2);
    return { cenario: 'quarto', lente: .03, clima: t => ({ luz: 1 - .5 * c.passo(t, mas, .9), frio: .7 * c.passo(t, mas, .9) }),
      camera: [k(c.de, [.75, 1.25, 4.4], [.12, .86, -.5]), k(mas, [.55, 1.2, 4.0], [.12, .87, -.5]), k(c.ate, [.38, 1.05, 3.2], [.12, .88, -.5])],
      quadro(t, fala) {
        heroi.poe(c.atua(t, [[-9, { ...apoiada, ...R.cansada, x: .1, z: -.5, giro: .55, inclina: .32, cabX: .1 }],
          [passa - .25, { ...R.alivio, inclina: -.04, cabX: -.12, maoE: [-.36, .53, -.04], maoD: [.36, .53, -.04] }, .7],
          [mas, { ...R.duvida, cabX: .08, inclina: .12, maoE: [-.22, .55, .1], maoD: [.22, .55, .1] }, .5],
          [medo, { ...R.medo, inclina: .4, lado: .05, cabX: -.1, cabY: .32, maoE: [.08, .78, .2], maoD: [-.08, .72, .22], punho: .55, peE: [-.05, 0, .1], peD: [.05, 0, .1] }, .6],
          [fica + .35, { cabY: -.28, cabX: .02 }, .8]]), t, fala * .3);
      }, sons: [[passa, 'plim', .5]] };
  },

  levanta(c) {
    const { heroi, CARAS: R, pecas: P } = c, l = c.w('levanta', .15), d = c.w('devagar', .6), raios = c.poe(P.dor(7));
    return { cenario: 'quarto', lente: .028,
      camera: [k(c.de, [-1.35, 1.2, 3.9], [.05, .82, -.4]), k(c.ate, [-.75, 1.22, 3.5], [.02, .98, -.25])],
      quadro(t, fala) {
        heroi.poe(c.atua(t, [[-9, { ...apoiada, ...R.cansada, x: .1, z: -.5, giro: -.35, inclina: .3 }],
          [l - .1, { ...R.dor, inclina: .95, qz: -.12, cabX: -.35, maoE: [-.2, .56, .16], maoD: [.2, .56, .16], punho: .5 }, .6],
          [d, { ...R.cansada, quadril: .61, qz: -.05, inclina: .55, cabX: -.18, maoE: costas, maoD: [.3, .55, .2], peE: [-.12, 0, .08], peD: [.12, 0, .08] }, 1.1]]), t, fala * .3);
        raios.poe(heroi.noMundo('lombar'), t, .55 * c.passo(t, l, .3) * (1 - .6 * c.passo(t, d + .5, .5)), c.cam);
      }, sons: [[d + .5, 'passo', .5]] };
  },

  peso(c) {
    const { heroi, CARAS: R, pecas: P } = c, ev = c.w('evita', .02), p = c.w('peso', .2), pe = c.w('pensa', .4), du = c.w('duas', .5), ab = c.w('abaixar', .85);
    const g = c.poe(P.galao(), .42, 0, .62, .3), q = ['#F6C445', '#F2664B'].map((cor, i) => c.poe(P.letreiro('?', cor, i ? .5 : .36), i ? .38 : -.5, i ? 2.12 : 2.02, .3)), m = c.poe(P.meia(), -.72, 0, .75, .9);
    return { cenario: 'sala', lente: .026,
      camera: [k(c.de, [.5, 1.12, 4.5], [.05, .84, .3]), k(p + .3, [.25, 1.15, 4.2], [0, .92, .3]), k(ab, [-.25, 1.2, 4.05], [-.08, 1.06, .3]), k(c.ate, [-.35, 1.2, 3.85], [-.1, 1.06, .3])],
      quadro(t, fala) {
        heroi.poe(c.atua(t, [[-9, { ...R.foco, x: -.22, z: .3, giro: .75, inclina: .5, quadril: .6, qz: -.06, maoE: [-.08, .56, .42], maoD: [.22, .56, .46], cabX: .1 }],
          [p - .2, { ...R.medo, giro: .35, inclina: -.1, quadril: .64, qz: -.03, cabX: -.05, cabY: .25, maoE: [-.24, 1.0, .3], maoD: [.24, 1.0, .32], punho: 0 }, .5],
          [pe - .1, { ...R.duvida, giro: .1, inclina: .02, cabX: -.16, cabY: .1, cabZ: .14, maoE: [-.2, .78, .16], maoD: [.05, 1.04, .33], punho: [.75, .7], rosto: { px: .6, py: -.7 } }, .55],
          [du + .1, { cabZ: -.12, cabY: -.3, rosto: { px: -.6, py: -.6 } }, .5],
          [ab - .35, { ...R.medo, giro: -.2, cabX: .36, cabY: -.3, inclina: .16, maoE: costas, rosto: { py: .7, px: -.4 } }, .6]]), t, fala * .3);
        g.rotation.z = .1 * c.onda(t, 2.4) * Math.exp(-Math.max(0, t - ev) * 3);
        q.forEach((o, i) => { const s = c.salto(t, i ? du + .12 : pe + .1, .5) * (1 - c.passo(t, ab, .35)); o.scale.setScalar(Math.max(.001, s)); o.rotation.z = (i ? -.14 : .16) + .07 * c.vento(t, 30 + i); o.position.y = (i ? 2.12 : 2.02) + .03 * c.vento(t, 34 + i); });
      }, sons: [[ev + .15, 'peso', .6], [pe + .1, 'pop', .8], [du + .12, 'pop']] };
  },

  recaida(c) {
    const { heroi, CARAS: R, pecas: P } = c, d = c.w('dói', .1), te = c.w('tenta', .5), ex = c.w('exercício', .65), so = c.w('solto', .75), raios = c.poe(P.dor());
    const cor = ['#7B62C9', '#5DB6E4', '#F2664B', '#2F8F6B', '#E0A21B', '#D9527A'], cards = cor.map((k, i) => c.poe(P.videozinho(k, P.POSES[i]), 0, 0, 0));
    return { cenario: 'sala', lente: .024,
      camera: [k(c.de, [.65, 1.2, 3.7], [-.05, .95, .3]), k(d + .3, [.42, 1.15, 3.3], [-.08, .95, .3]), k(te, [.1, 1.25, 4.1], [0, 1.08, .3]), k(c.ate, [-.4, 1.28, 4.5], [0, 1.12, .3])],
      tremor: t => t > d ? .016 * Math.exp(-(t - d) * 6) : 0,
      quadro(t, fala) {
        const tonta = c.passo(t, te, .4), v = Math.sin((t - te) * 5.2) * tonta;
        heroi.poe(c.atua(t, [[-9, { ...R.cansada, x: 0, z: .3, giro: .4, inclina: .2 }],
          [d - .05, { ...R.dor, giro: .6, inclina: .66, quadril: .6, qz: -.08, cabX: -.2, cabY: -.35, maoE: costas, maoD: [.34, .72, .36], punho: [.5, .7] }, .4],
          [te - .15, { ...R.duvida, giro: .05, inclina: .02, quadril: .62, qz: 0, cabX: -.08, cabY: 0, maoE: [-.46, 1.02, .1], maoD: [.46, 1.02, .1], punho: 0 }, .55],
          [ex, { ...R.cansada, lado: .3, maoE: [-.3, 1.3, .08], maoD: [.5, .7, .1], peE: [-.36, .16, .02] }, .5],
          [so + .05, { ...R.medo, lado: -.28, maoE: [-.52, .78, .1], maoD: [.3, 1.32, .08], peE: [-.12, 0, 0], peD: [.38, .18, .02], cabZ: .12 }, .5]]), t, fala * .3);
        heroi.obj.rotation.z = v * .025; raios.poe(heroi.noMundo('lombar'), t, c.salto(t, d, .3) * (1 - c.passo(t, te, .4)), c.cam);
        cards.forEach((o, i) => { const a = i / 6 * 6.283 + (t - te) * 1.05, s = c.salto(t, te - .1 + i * .11, .5); o.position.set(Math.cos(a) * .92, 1.32 + .3 * Math.sin(a * 2 + 1) + .05 * c.vento(t, 40 + i), .3 + Math.sin(a) * .62); o.rotation.set(0, Math.sin(a * 1.3) * .35, .14 * c.vento(t, 50 + i)); o.scale.setScalar(Math.max(.001, s * .92)); });
      }, sons: [[d, 'travou', .7], ...[0, 2, 4].map(i => [te - .1 + i * .11, 'pop', .6])] };
  },

  sequencia(c) {
    const { heroi, CARAS: R, pecas: P, cores } = c, sq = c.w('sequência', .4), si = c.w('simples', .5), pl = c.w('play', .75), ac = c.w('acompanhar', .85);
    const f = c.poe(P.celular(1.02, 1.86), .36, 1.02, -.12, -.2), cor = ['#7B62C9', '#5DB6E4', '#F2664B', '#2F8F6B', '#E0A21B'], cards = cor.map((k, i) => c.poe(P.videozinho(k, P.POSES[i]))); let ult = -1;
    const T0 = c.de + .15, chega = i => sq - .15 + i * .15, linhaY = i => 1.5 - i * .27;
    const desenha = t => (x, l, a) => {
      x.fillStyle = '#FFFDF8'; x.fillRect(0, 0, l, a);
      if (t < pl + .12) { x.fillStyle = '#33202A'; x.font = '800 64px Jakarta'; x.textAlign = 'center'; x.fillText('Sua sequência', l / 2, 128); for (let i = 0; i < 5; i++) { const y = 218 + i * a * .1455; x.fillStyle = '#F1E7DA'; x.beginPath(); x.roundRect(46, y, l - 92, a * .127, 30); x.fill(); const v = c.passo(t, chega(i) + .42, .25); if (v) { x.globalAlpha = v; x.fillStyle = cor[i]; x.beginPath(); x.roundRect(46, y, l - 92, a * .127, 30); x.fill(); P.picto(x, P.POSES[i], 158, y + a * .064, a * .092, '#fff'); x.fillStyle = 'rgba(255,255,255,.9)'; x.beginPath(); x.roundRect(268, y + a * .036, 280 - i % 2 * 50, 20, 10); x.fill(); x.fillStyle = 'rgba(255,255,255,.55)'; x.beginPath(); x.roundRect(268, y + a * .074, 190 + i % 2 * 40, 16, 8); x.fill(); x.globalAlpha = 1; } } }
      const v = c.passo(t, pl + .08, .3); if (v) { x.save(); x.beginPath(); x.arc(l / 2, a / 2, v * a * .62, 0, 7); x.clip(); x.fillStyle = cores.cor3; x.fillRect(0, 0, l, a); x.fillStyle = 'rgba(255,255,255,.14)'; x.beginPath(); x.arc(l / 2, a * .44, 270, 0, 7); x.fill(); P.picto(x, Math.floor((t - pl) / .62) % 2 ? 'gira' : 'alonga', l / 2, a * .45, 470, '#fff'); x.fillStyle = 'rgba(255,255,255,.35)'; x.beginPath(); x.roundRect(80, a - 150, l - 160, 16, 8); x.fill(); x.fillStyle = cores.cor2; x.beginPath(); x.roundRect(80, a - 150, (l - 160) * c.prende(.08 + (t - pl) * .2), 16, 8); x.fill(); x.restore(); }
      const b = c.passo(t, si, .3) * (1 - c.passo(t, pl + .1, .15)); if (b) { const e = 1 - .14 * Math.exp(-(((t - pl) / .07) ** 2)); x.fillStyle = 'rgba(51,32,42,.3)'; x.beginPath(); x.arc(l / 2, a / 2 + 14, 150 * b * e, 0, 7); x.fill(); x.fillStyle = cores.cor1; x.beginPath(); x.arc(l / 2, a / 2, 150 * b * e, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); const r = 66 * b * e; x.moveTo(l / 2 - r * .6, a / 2 - r); x.lineTo(l / 2 - r * .6, a / 2 + r); x.lineTo(l / 2 + r, a / 2); x.fill(); }
    };
    return { cenario: 'sala', lente: .018,
      camera: [k(c.de, [-.45, 1.3, 4.95], [0, 1.0, 0], 43), k(si, [-.15, 1.22, 4.75], [0, 1.0, 0], 42), k(pl, [.05, 1.2, 4.55], [.02, 1.0, 0], 41), k(c.ate, [.2, 1.2, 4.7], [0, 1.0, 0], 42)],
      quadro(t, fala) {
        const e = c.salto(t, T0, .7); f.position.y = 1.02 - 1.6 * (1 - e); f.scale.setScalar(.4 + .6 * e); f.rotation.y = -.2 + .03 * c.vento(t, 60); f.rotation.z = .1 * (1 - e);
        const n = Math.round(t * 30); if (n !== ult) { ult = n; f.refaz(desenha(t)); }
        cards.forEach((o, i) => { const v = c.passo(t, chega(i), .5), a = i / 5 * 6.283 + (t - c.de) * .9, de = [Math.cos(a) * .95, 1.55 + .28 * Math.sin(a * 2), .1 + Math.sin(a) * .4], ate = [.36 - .012, linhaY(i), .0]; o.position.set(...de.map((p, j) => c.mix(p, ate[j], v) + (j === 1 ? Math.sin(v * Math.PI) * .22 : 0) + (j === 2 ? Math.sin(v * Math.PI) * .35 : 0))); o.rotation.set(0, -.2 * v, (1 - v) * .16 * c.vento(t, 50 + i)); o.scale.setScalar(c.mix(.8, .55, v)); o.visible = v < .98; });
        const s = t > ac - .1 ? 1 : 0;
        heroi.poe(c.atua(t, [[-9, { ...R.duvida, x: -.52, z: .5, giro: .3, cabY: .3, cabX: -.15, maoE: [-.24, .62, .1], tamanho: 1 }],
          [T0 + .25, { ...R.susto, cabX: -.2, maoE: [-.32, .9, .2], maoD: [.3, .92, .22], punho: 0, rosto: { suor: 0, boca: .45, px: .4 } }, .5],
          [sq + .1, { ...R.feliz, giro: .35, cabX: -.12, maoE: [-.2, .84, .24], maoD: [.18, .86, .24], punho: .4, rosto: { px: .4 } }, .5],
          [pl - .35, { ...R.foco, giro: .85, inclina: .12, maoD: [.14, 1.06, .52], maoE: [-.27, .66, .02], punho: [.3, [.8]][0], rosto: { sorriso: .7 } }, .4],
          [pl + .3, { ...R.feliz, giro: .1, inclina: 0, cabY: .1, maoE: [-.36, 1.36, .04], maoD: [.36, 1.36, .04], punho: .05 }, .5],
          [ac + .05, { ...R.riso, lado: -.22, maoE: [-.6, 1.02, .06], maoD: [.16, 1.42, .06] }, .55]]), t, fala * .5);
      }, sons: [[T0, 'ar', .8], ...[0, 1, 2, 3, 4].map(i => [chega(i) + .42, 'toque', .55]), [pl, 'plim']] };
  },

  marca(c) {
    const { heroi, CARAS: R, pecas: P, marca, logo } = c, em = c.w(marca.nome.split(' ')[0], .3) - .08, L = placaMarca(c, 1.5); c.poe(L, 0, 2.55, -.3); const cf = c.poe(P.confete());
    return { cenario: 'fora', lente: .016,
      camera: [k(c.de, [.4, .85, 5.5], [0, 1.32, 0]), k(c.ate, [-.1, 1.0, 5.0], [0, 1.36, 0])],
      quadro(t, fala) { L.scale.setScalar(Math.max(.001, c.salto(t, em, .6))); L.rotation.z = .05 * (1 - c.salto(t, em, .9)); cf.poe(t - em, 0, 1.3, .2);
        heroi.poe(c.atua(t, [[-9, { ...R.feliz, z: .4, maoE: [-.24, .7, .2], maoD: [.24, .7, .2] }], [em, { ...R.riso, quadril: .66, cabX: -.12, maoE: [-.42, 1.34, .06], maoD: [.42, 1.34, .06], punho: 0 }, .5], [em + .9, { ...R.feliz, maoE: [-.5, 1.12, .1], maoD: [.5, 1.12, .1] }, .8]]), t, fala * .4);
        heroi.obj.position.y = .1 * Math.max(0, Math.sin(Math.PI * c.prende((t - em) / .5))); }, sons: [[em, 'brilho']] };
  },

  rotina(c) {
    const { heroi, CARAS: R, pecas: P, cores } = c, ci = c.w('cinco', .1), se = c.w('sete', .2), le = c.w('leves', .4), tr = c.w('três', .55), sm = c.w('semana', .85);
    const cor = ['#7B62C9', '#5DB6E4', '#F2664B', '#2F8F6B', '#E0A21B', '#D9527A', '#3E6FC4'], bol = cor.map((k, i) => { const o = P.cartao(.3, .3, (x, w) => { x.fillStyle = k; x.fillRect(0, 0, w, w); P.picto(x, P.POSES[i % 6], w / 2, w / 2, w * .72, '#fff'); }, { px: 300, fundo: k }); return c.poe(o); });
    const marcaEm = [tr + .05, tr + (sm - tr) * .5, sm], dias = [0, 2, 4], cal = c.poe(P.cartao(1.42, .56, () => {}, { px: 1100 }), 0, 2.4, .1); let ult = -1;
    const pinta = t => (x, w, h) => { ['S', 'T', 'Q', 'Q', 'S', 'S', 'D'].forEach((d, i) => { const cx = 92 + i * 152.6; x.fillStyle = '#33202A'; x.textAlign = 'center'; x.font = '800 74px Jakarta'; x.fillText(d, cx, 122); x.fillStyle = '#EFE4D3'; x.beginPath(); x.roundRect(cx - 60, 172, 120, 190, 28); x.fill(); const j = dias.indexOf(i); if (j < 0) return; const v = c.salto(t, marcaEm[j], .4); if (v <= 0) return; x.save(); x.translate(cx, 267); x.scale(v, v); x.fillStyle = cores.cor3; x.beginPath(); x.roundRect(-60, -95, 120, 190, 28); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 20; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(-30, 4); x.lineTo(-8, 30); x.lineTo(34, -28); x.stroke(); x.restore(); }); };
    const bate = .66;
    return { cenario: 'fora', lente: .016,
      camera: [k(c.de, [-.75, .85, 5.4], [0, 1.24, .1]), k(tr, [-.1, .95, 5.2], [0, 1.26, .1]), k(c.ate, [.45, 1.02, 5.0], [0, 1.28, .1])],
      quadro(t, fala) {
        const some = c.passo(t, tr - .3, .35); bol.forEach((o, i) => { const u = i / 6, a = Math.PI * (1 - u), s = c.salto(t, i < 5 ? ci - .1 + i * .07 : se + (i - 5) * .12, .45) * (1 - some); o.position.set(Math.cos(a) * .82, 1.5 + Math.sin(a) * .74 + .02 * c.vento(t, 70 + i), .1); o.rotation.z = .07 * c.vento(t, 80 + i); o.scale.setScalar(Math.max(.001, s)); });
        const e = c.salto(t, tr - .15, .6); cal.scale.setScalar(Math.max(.001, e)); cal.position.y = 2.32 + .4 * (1 - e) + .015 * c.vento(t, 90); cal.rotation.z = .02 * c.vento(t, 91); const n = Math.round(t * 30); if (n !== ult) { ult = n; cal.refaz(pinta(t)); }
        const g = [[-9, { ...R.feliz, z: .4, maoE: [-.5, .94, .1], maoD: [.5, .94, .1], punho: .05 }]]; for (let i = 0, a = c.de + .1; a < c.ate; a += bate, i++) g.push([a, i % 2 ? { lado: -.3, maoE: [-.56, .7, .08], maoD: [-.02, 1.42, .08], peE: [-.2, 0, 0], peD: [.2, 0, 0], quadril: .6 } : { lado: .3, maoE: [.02, 1.42, .08], maoD: [.56, .7, .08], peE: [-.2, 0, 0], peD: [.2, 0, 0], quadril: .6 }, .66]); g.push([sm + .05, { ...R.riso, lado: 0, quadril: .65, maoE: [-.4, 1.2, .08], maoD: [.4, 1.2, .08] }, .5]);
        heroi.poe(c.atua(t, g), t, fala * .4);
      }, sons: [...[0, 2, 4].map(i => [ci - .1 + i * .07, 'pop', .5]), ...marcaEm.map(t => [t, 'certo'])] };
  },

  cama(c) {
    const { heroi, CARAS: R } = c;
    return { cenario: 'quarto', lente: .024, camera: [k(c.de, [-2.0, 1.85, 1.35], [.38, .72, -1.15], 42), k(c.ate, [-1.75, 1.75, 1.3], [.4, .74, -1.15], 42)],
      quadro(t, fala) { const u = .5 - .5 * Math.cos((t - c.de) * 3.4);
        heroi.poe({ ...c.NEUTRO, ...R.alivio, rosto: { ...R.feliz.rosto, dente: 0, boca: 0 }, x: .05, z: -1.12, y: .5, giro: -Math.PI / 2, reto: 1, inclina: -1.5, segue: 1, cabX: .6, cabY: .3, quadril: .16, peInc: -.5, peE: [-.1, c.mix(.02, .22, u), c.mix(.42, .3, u)], peD: [.1, .02, .44], maoE: [-.17, c.mix(.4, .47, u), c.mix(.14, .18, u)], maoD: [.17, .12, -.05], punho: .3 }, t, fala * .3); }, sons: [[c.de, 'toque', .5]] };
  },
  cadeira(c) {
    const { heroi, CARAS: R, pecas: P } = c; c.poe(P.cadeira(), -.02, 0, .1, .85);
    return { cenario: 'sala', lente: .024, camera: [k(c.de, [.35, 1.2, 4.1], [.05, .9, .1]), k(c.ate, [.1, 1.18, 3.85], [.05, .92, .1])],
      quadro(t, fala) { const u = Math.sin((t - c.de) * 4.2); heroi.poe(c.atua(t, [[-9, { ...R.feliz, x: 0, z: .12, giro: .85, cabY: -.45, quadril: .6, qz: 0, peE: [-.13, 0, .4], peD: [.13, 0, .4], maoE: [-.5, 1.0, .1], maoD: [.5, 1.0, .1], punho: 0 }], [c.de, { maoE: [-.4, 1.5, 0], maoD: [.4, 1.5, 0] }, .5]], {}), t, fala * .4); heroi.obj.rotation.z = u * .02; }, sons: [[c.de, 'toque', .5]] };
  },
  tapete(c) {
    const { heroi, CARAS: R, pecas: P } = c, sem = c.w('sem', .7), ap = c.w('aparelho', .8); c.poe(P.tapetinho(), 0, 0, .45, -.12);
    const cois = [[P.haltere(), .62, .95, 1, 0], [P.haltere('#C9503B'), .4, 1.25, 1, .5], [P.kettlebell(), -.68, 1.0, -1, 0]].map(([o, x, z, l, r]) => ({ o: c.poe(o, x, 0, z, r), x, z, l }));
    return { cenario: 'sala', lente: .024, camera: [k(c.de, [-.9, 1.15, 4.4], [0, .6, .4]), k(sem, [-.35, 1.12, 4.1], [0, .62, .4]), k(c.ate, [-.1, 1.1, 3.95], [0, .64, .4])],
      quadro(t, fala) {
        const u = Math.sin((t - c.de) * 4) * (1 - c.passo(t, sem - .3, .3));
        heroi.poe(c.atua(t, [[-9, { ...R.feliz, x: -.1, z: .45, giro: 1.15, quadril: .17, qz: -.2, inclina: .3, segue: .2, peInc: -.9, peE: [-.15, .04, .44], peD: [.15, .04, .46], maoE: [-.2, .32, .3], maoD: [.2, .32, .32], punho: .1, cabY: -.6 }],
          [sem - .3, { ...R.duvida, giro: .7, cabY: -.45, inclina: 0, maoE: [-.4, .72, .25], maoD: [.4, .72, .25], punho: 0 }, .5], [ap, { ...R.riso, maoE: [-.6, .78, .12], maoD: [.6, .78, .12], cabX: -.1 }, .45]]), t, fala * .4);
        heroi.obj.rotation.x = u * .02; cois.forEach(({ o, x, l }, i) => { const v = c.passo(t, ap - .1 + i * .05, .65); o.position.x = x + l * v * 1.9; o.children && (o.rotation.z = -l * v * (i === 2 ? .5 : 0)); });
      }, sons: [[c.de, 'toque', .5], [ap, 'pano', 1.2]] };
  },

  volta(c) {
    const { heroi, CARAS: R, pecas: P } = c, me = c.w('mexer', .4), co = c.w('confiança', .75), m = P.meia(); c.poe(m, .24, 0, .82, .5); const cf = c.poe(P.confete(60)), pega = me + .05;
    return { cenario: 'quarto', lente: .026,
      camera: [k(c.de, [1.1, 1.05, 4.5], [0, .82, .3]), k(pega + .1, [.65, .95, 4.15], [.02, .76, .35]), k(co, [.1, 1.12, 4.1], [-.08, 1.05, .3]), k(c.ate, [-.15, 1.18, 3.75], [-.1, 1.1, .3])],
      quadro(t, fala) {
        heroi.poe(c.atua(t, [[-9, { ...R.calma, x: -.28, z: .3, giro: .8, cabX: .3 }], [c.de + .15, { ...R.feliz, quadril: .5, qz: -.17, inclina: 1.3, cabX: -.05, maoD: [.09, .17, .55], maoE: [-.3, .5, -.05], peD: [.12, 0, .12], punho: [.2, .1] }, me - c.de - .05],
          [pega, { punho: [.2, .95] }, .15], [pega + .18, { ...R.riso, giro: .05, quadril: .65, qz: 0, inclina: -.06, cabX: -.12, maoD: [.38, 1.32, .12], maoE: [-.27, .7, .02], peD: [.1, 0, 0] }, .75], [co, { ...R.feliz, maoE: [-.4, 1.2, .08], punho: [.9, .95], cabZ: .08 }, .5]]), t, fala * .4);
        if (t > pega + .06) c.segura(m, 'D', [0, -.13, .035], [0, 1.2, 0]); else { m.position.set(.24, 0, .82); m.rotation.set(0, .5, 0); } cf.poe(t - co, -.05, 1.35, .3);
      }, sons: [[pega, 'toque', .7], [co, 'brilho']] };
  },

  convite(c) {
    const { heroi, CARAS: R } = c, o = c.w('conta', .4), q = c.w('fez', .8);
    return { cenario: 'quarto', lente: .022, camera: [k(c.de, [-.35, 1.32, 3.25], [-.05, 1.15, .3]), k(c.ate, [.05, 1.35, 2.75], [-.02, 1.2, .3])],
      quadro(t, fala) { heroi.poe(c.atua(t, [[-9, { ...R.calma, x: -.08, z: .3, giro: -.1, maoD: [.26, .7, .2] }], [c.de + .08, { ...R.feliz, cabZ: .1, maoD: [.3, 1.18, .36], punho: [.3, .1] }, .45], [o, { cabZ: -.08, lado: -.08, maoE: [-.12, .92, .32], maoD: [.16, .95, .32], punho: .25 }, .5], [q - .05, { ...R.riso, giro: .3, lado: .12, cabZ: .1, maoD: [.62, 1.14, .24], maoE: [-.26, .72, .1], punho: 0 }, .45]]), t, fala); }, sons: [[q, 'pop', .6]] };
  },

  acao(c) {
    const { heroi, CARAS: R, pecas: P, marca, cores } = c, st = c.w('sete', .15), ng = c.w('gostou', .38), di = c.w('dinheiro', .5), tq = c.w('toque', .68), ho = c.w('hoje', .9);
    const placa = c.poe(placaMarca(c, 1.5), 0, 2.55, -.55), selo = c.poe(P.letreiro(marca.garantia || '7 dias', cores.cor2, .46), 0, 2.42, -.2), seta = c.poe(P.seta(cores.cor1), 0, .3, 1.35), cf = c.poe(P.confete(60, undefined, 5));
    return { cenario: 'palco', lente: .018,
      camera: [k(c.de, [.55, 1.35, 5.5], [0, 1.4, 0]), k(di, [.05, 1.3, 5.25], [0, 1.38, 0]), k(tq, [-.2, 1.25, 5.5], [0, 1.25, 0]), k(c.ate, [-.05, 1.22, 5.3], [0, 1.25, 0])],
      quadro(t, fala) {
        const s = c.salto(t, st, .5) * (1 - c.passo(t, ng - .1, .3)), v = c.salto(t, c.de + .02, .6) * (1 - .0 * s); placa.scale.setScalar(Math.max(.001, v * (1 - c.passo(t, st - .12, .25) + c.passo(t, ng - .05, .4)))); placa.rotation.z = .012 * c.vento(t, 95); selo.scale.setScalar(Math.max(.001, s * 1.25)); selo.rotation.z = -.05 + .03 * c.vento(t, 96);
        const e = c.salto(t, tq, .5); seta.visible = e > 0; seta.scale.setScalar(Math.max(.001, e * .8)); seta.position.y = .3 + .07 * Math.cos((t - tq) * 7.4); cf.poe(t - ho, 0, 1.4, .3);
        heroi.poe(c.atua(t, [[-9, { ...R.feliz, y: .12, z: .15, maoE: [-.24, .72, .2], maoD: [.24, .72, .2] }], [c.de + .1, { cabX: -.1, maoE: [-.42, 1.24, .05], maoD: [.42, 1.24, .05], punho: 0 }, .5], [st + .5, { ...R.riso, maoE: [-.34, .9, .24], maoD: [.34, .9, .24] }, .5],
          [ng - .15, { ...R.duvida, cabZ: .16, quadril: .635, maoE: [-.48, .92, .26], maoD: [.48, .92, .26], punho: 0 }, .4], [di - .1, { ...R.calma, cabZ: -.06, maoE: [-.12, .82, .34], maoD: [.14, .86, .36], punho: .15 }, .5],
          [tq - .08, { ...R.feliz, cabZ: .06, cabX: .1, inclina: .12, maoE: [-.27, .66, .12], maoD: [.2, .5, .46], punho: [.2, .55] }, .4], [ho - .1, { ...R.riso, cabX: -.08, inclina: 0, maoE: [-.44, 1.26, .06], maoD: [.44, 1.26, .06], punho: 0 }, .5]]), t, fala * .7);
      }, sons: [[c.de + .05, 'ar', .7], [st, 'plim'], [di, 'toque', .6], [tq, 'pop'], [ho, 'brilho']] };
  },
};

// placa com o logo da marca ou, sem logo, com o nome escrito
function placaMarca({ pecas: P, marca, logo, cores }, larg) {
  return P.cartao(larg, larg * .52, (x, w, h) => {
    if (logo) { const e = Math.min(w * .82 / logo.width, h * .9 / logo.height); x.drawImage(logo, (w - logo.width * e) / 2, (h - logo.height * e) / 2, logo.width * e, logo.height * e); return; }
    const ps = marca.nome.split(' '), l = ps.length < 2 ? [marca.nome] : [ps.slice(0, Math.ceil(ps.length / 2)).join(' '), ps.slice(Math.ceil(ps.length / 2)).join(' ')]; x.textAlign = 'center'; x.fillStyle = cores.cor3;
    let tam = 170; x.font = `800 ${tam}px Jakarta`; tam *= Math.min(1, w * .84 / Math.max(...l.map(s => x.measureText(s).width))); x.font = `800 ${tam}px Jakarta`; l.forEach((s, i) => x.fillText(s, w / 2, h / 2 + tam * .34 + (i - (l.length - 1) / 2) * tam * 1.08)); x.fillStyle = cores.cor1; x.beginPath(); x.roundRect(w * .36, h * .87, w * .28, 13, 7); x.fill();
  });
}
