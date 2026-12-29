// Personagem 3D feito por codigo: tubos macios que dobram, rosto desenhado em canvas, traco escuro em volta.
import * as T from 'three';
import { mix, prende, suave, salto, mola, funde, vento, dado } from './util.js';
import { material, traco, contorna, junta } from './materia.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);

// Tubo que se deforma a cada quadro. Secoes = {p, rx, rz}; "lado" fixa a largura.
class Tubo {
  constructor(nSec, nVolta, mat, grosso = .011) {
    this.S = nSec + 6; this.N = nVolta; const nv = this.S * nVolta;
    const g = this.g = new T.BufferGeometry();
    this.pos = new Float32Array(nv * 3); this.cor = new Float32Array(nv * 3).fill(1);
    g.setAttribute('position', new T.BufferAttribute(this.pos, 3)); g.setAttribute('color', new T.BufferAttribute(this.cor, 3));
    const ix = []; for (let s = 0; s < this.S - 1; s++) for (let n = 0; n < nVolta; n++) {
      const a = s * nVolta + n, b = s * nVolta + (n + 1) % nVolta, c = a + nVolta, d = b + nVolta; ix.push(a, c, b, b, c, d);
    }
    g.setIndex(ix); this.malha = new T.Mesh(g, mat); this.malha.castShadow = this.malha.receiveShadow = true; this.malha.frustumCulled = false;
    this.obj = new T.Group(); this.obj.add(this.malha); const c = new T.Mesh(g, traco(grosso)); c.frustumCulled = false; this.obj.add(c);
  }
  pinta(lista) { const c = new T.Color(); for (let s = 0; s < this.S; s++) { c.set(lista(prende((s - 3) / (this.S - 7)))); for (let n = 0; n < this.N; n++) c.toArray(this.cor, (s * this.N + n) * 3); } this.g.attributes.color.needsUpdate = true; }
  molda(sec, lado) {
    const n = sec.length, todas = [], tan = i => V().subVectors(sec[Math.min(n - 1, i + 1)].p, sec[Math.max(0, i - 1)].p).normalize();
    const tampa = (i, s) => { const t = tan(i).multiplyScalar(s), q = sec[i], r = Math.min(q.rx, q.rz); return [[.97, .02], [.72, .7], [.3, .95]].map(([a, b]) => ({ p: q.p.clone().addScaledVector(t, b * r), rx: q.rx * a, rz: q.rz * a, t: tan(i) })); };
    todas.push(...tampa(0, -1).reverse()); sec.forEach((q, i) => todas.push({ ...q, t: tan(i) })); todas.push(...tampa(n - 1, 1));
    let x = lado.clone(); let k = 0;
    for (const q of todas) {
      x.addScaledVector(q.t, -x.dot(q.t)).normalize(); const z = V().crossVectors(x, q.t);
      for (let m = 0; m < this.N; m++) { const a = m / this.N * Math.PI * 2, c = Math.cos(a) * q.rx, s = Math.sin(a) * q.rz; this.pos[k++] = q.p.x + x.x * c + z.x * s; this.pos[k++] = q.p.y + x.y * c + z.y * s; this.pos[k++] = q.p.z + x.z * c + z.z * s; }
    }
    this.g.attributes.position.needsUpdate = true; this.g.computeVertexNormals();
  }
}

// articulacao de dois ossos com curva macia
function membro(a, alvo, l1, l2, polo) {
  const d = V().subVectors(alvo, a), tot = l1 + l2, dist = Math.max(.05, d.length()), est = Math.max(1, Math.min(1.12, dist / (tot * .995)));
  const D = Math.min(dist, tot * .995 * est); d.normalize(); l1 *= est; l2 *= est;
  const ca = prende((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1), h = l1 * Math.sqrt(1 - ca * ca), p = polo.clone().addScaledVector(d, -polo.dot(d)).normalize();
  const junta = a.clone().addScaledVector(d, l1 * ca).addScaledVector(p, h), fim = a.clone().addScaledVector(d, D);
  const ctrl = junta.clone().addScaledVector(V().addVectors(a, fim).multiplyScalar(.5).sub(junta), -.62);
  const em = u => V().addScaledVector(a, (1 - u) ** 2).addScaledVector(ctrl, 2 * u * (1 - u)).addScaledVector(fim, u * u);
  return { em, fim, junta, dir: V().subVectors(fim, em(.86)).normalize() };
}

// Pose neutra. Medidas em metros, no espaco do personagem: +z e a frente, +x a direita de quem ve de frente.
export const NEUTRO = {
  x: 0, z: 0, y: 0, giro: 0, quadril: .64, qz: 0, qx: 0, inclina: 0, lado: 0, reto: 0,
  cabX: 0, cabY: 0, cabZ: 0, segue: .3, maoE: [-.3, .6, .06], maoD: [.3, .6, .06], punho: .25, peE: [-.1, 0, 0], peD: [.1, 0, 0], peInc: 0, abre: .15,
  rosto: { olho: 1, px: 0, py: 0, sobra: 0, brava: 0, sorriso: .35, boca: 0, redondo: 0, cora: .3, suor: 0, dente: 0 },
};
const R = o => ({ rosto: { olho: 1, px: 0, py: 0, sobra: 0, brava: 0, sorriso: 0, boca: 0, redondo: 0, cora: .3, suor: 0, dente: 0, ...o } });
export const CARAS = {
  calma: R({ sorriso: .4 }), feliz: R({ sorriso: 1, boca: .55, olho: .95, sobra: .4, cora: .8, dente: 1 }), riso: R({ sorriso: 1, boca: .75, olho: 0, sobra: .5, cora: 1, dente: 1 }),
  susto: R({ sorriso: -.2, boca: 1, redondo: 1, olho: 1.32, sobra: 1, suor: 1, cora: 0 }), dor: R({ sorriso: -.9, boca: .5, olho: .12, brava: -1, sobra: .1, suor: 1, dente: 1, cora: .7 }),
  medo: R({ sorriso: -.6, olho: 1.1, brava: -.9, sobra: .5, suor: .8, cora: 0 }), triste: R({ sorriso: -.7, olho: .62, brava: -.8, py: .5 }), duvida: R({ sorriso: -.25, olho: .8, brava: .35, sobra: .1 }),
  cansada: R({ sorriso: -.5, olho: .45, brava: -.5, py: .25 }), foco: R({ sorriso: .2, olho: .85, brava: .2 }), alivio: R({ sorriso: .8, olho: 0, sobra: .4, cora: .7 }),
};
// cada parte chega num tempo: cabeca puxa, mao arrasta
const ATRASO = { cabX: -.05, cabY: -.06, rosto: -.04, maoE: .07, maoD: .05, punho: .1, inclina: 0, lado: .02, cabZ: .06 };

// pes e deslocamento nao balancam: pe que escorrega parece falso
const LISO = new Set(['x', 'z', 'y', 'peE', 'peD', 'peInc', 'reto', 'giro', 'segue']);
/** Le a lista [[tempo, pose, duracao?], ...] e devolve a pose no instante t. */
export function atua(t, chaves, base = NEUTRO) {
  const r = {};
  for (const c of new Set([...Object.keys(base), ...chaves.flatMap(k => Object.keys(k[1]))])) {
    let v = base[c]; const at = ATRASO[c] || 0;
    for (const [em, pose, dur = .55] of chaves) { if (pose[c] === undefined) continue; const k = (t - em - at) / dur; if (k > 0) v = funde(v, pose[c], c === 'rosto' ? prende(k * 2.6) : LISO.has(c) ? suave(k) : mola(k)); }
    r[c] = v;
  }
  return r;
}

export function criaBoneco(cfg = {}) {
  const c = { pele: '#E9A77C', cabelo: 'cachos', corCabelo: '#4A2A22', blusa: '#F2664B', listra: '#FFD9B8', calca: '#2F3E63', chinelo: '#F6C445', oculos: true, brinco: true, tamanho: 1, ...cfg };
  const G = new T.Group(); G.scale.setScalar(c.tamanho);
  const mP = material(c.pele, { rough: .62 }), mV = material('#ffffff', { rough: .92, vertexColors: true });
  const tronco = new Tubo(22, 24, mV), pes = [0, 1].map(() => new Tubo(16, 14, material(c.calca, { rough: .9 }))), bra = [0, 1].map(() => new Tubo(16, 12, mV)), pesc = new Tubo(4, 14, mP, .008);
  tronco.pinta(u => u < .24 ? c.calca : u > .93 ? c.listra : (u > .42 && u < .5) || (u > .58 && u < .66) ? c.listra : c.blusa);
  bra.forEach(b => b.pinta(u => u > .9 ? c.listra : c.blusa)); G.add(tronco.obj, pesc.obj, ...pes.map(p => p.obj), ...bra.map(b => b.obj));

  const maos = [-1, 1].map(s => {
    const m = new T.Group(), palma = new T.Mesh(new T.SphereGeometry(.056, 18, 14).scale(.92, 1.05, .62), mP); m.add(contorna(palma, .009)); m.dedos = [];
    for (let i = 0; i < 4; i++) { const eixo = new T.Group(); eixo.position.set((i - 1.5) * .024, .04, 0); const d = new T.Mesh(new T.CapsuleGeometry(.0135, .038 - Math.abs(i - 1.3) * .006, 4, 10).translate(0, .026, 0), mP); eixo.rotation.z = -(i - 1.5) * .16; eixo.add(contorna(d, .007)); m.add(eixo); m.dedos.push(eixo); }
    const dg = new T.Group(); dg.position.set(-s * .042, -.005, .012); dg.rotation.z = s * .95; dg.add(contorna(new T.Mesh(new T.CapsuleGeometry(.0155, .034, 4, 10).translate(0, .024, 0), mP), .007)); m.add(dg); m.dedao = dg;
    G.add(m); return m;
  });
  const chin = [0, 1].map(() => {
    const p = new T.Group(), f = new T.Mesh(new T.SphereGeometry(.08, 22, 16).scale(.9, .72, 1.55).translate(0, .045, .05), material(c.chinelo, { rough: .85 }));
    const pa = f.geometry.attributes.position; for (let i = 0; i < pa.count; i++) if (pa.getY(i) < .012) pa.setY(i, .012); f.geometry.computeVertexNormals();
    const s = new T.Mesh(new T.SphereGeometry(.084, 22, 10).scale(.95, .17, 1.58).translate(0, .012, .05), material('#FFF3E0', {})); p.add(contorna(f, .009), contorna(s, .008)); G.add(p); return p;
  });

  // cabeca
  const cab = new T.Group(); G.add(cab); const rr = .29;
  const cranio = new T.SphereGeometry(rr, 48, 36); { const a = cranio.attributes.position; for (let i = 0; i < a.count; i++) { const y = a.getY(i) / rr, k = y < 0 ? 1 + .06 * Math.sin(-y * Math.PI) : 1 - .04 * y; a.setXYZ(i, a.getX(i) * k * 1.02, a.getY(i) * .97, a.getZ(i) * k * .94); } cranio.computeVertexNormals(); }
  cab.add(contorna(new T.Mesh(cranio, mP), .012));
  for (const s of [-1, 1]) { cab.add(contorna(new T.Mesh(new T.SphereGeometry(.052, 16, 12).scale(.6, 1, .85).translate(s * .293, -.03, -.01), mP), .009)); if (c.brinco) cab.add(contorna(new T.Mesh(new T.SphereGeometry(.018, 12, 10).translate(s * .305, -.098, .01), material(c.chinelo, { rough: .3 })), .005)); }
  cab.add(new T.Mesh(new T.SphereGeometry(.03, 18, 14).scale(1.05, .85, .9).translate(0, -.045, .282), material(new T.Color(c.pele).offsetHSL(-.012, .08, -.045), { rough: .55 })));
  cab.add(cabeleira(c, rr));
  if (c.oculos) { const mo = material('#2B2233', { rough: .35 }); for (const s of [-1, 1]) { const o = new T.Mesh(new T.TorusGeometry(.083, .0095, 10, 40), mo); o.position.set(s * .098, .012, .272); o.rotation.y = s * .33; o.castShadow = true; cab.add(o); const h = new T.Mesh(new T.CapsuleGeometry(.006, .19, 4, 8).rotateX(Math.PI / 2), mo); h.position.set(s * .26, .02, .14); h.rotation.y = -s * .46; cab.add(h); } const p = new T.Mesh(new T.TorusGeometry(.021, .007, 8, 20, Math.PI), mo); p.position.set(0, .012, .305); cab.add(p); }
  const tela = document.createElement('canvas'); tela.width = tela.height = 1024; const x = tela.getContext('2d'); const tx = new T.CanvasTexture(tela); tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 8;
  const pg = new T.SphereGeometry(rr * 1.004, 40, 40, Math.PI / 2 - 1, 2, Math.PI / 2 - 1, 2); { const a = pg.attributes.position; for (let i = 0; i < a.count; i++) { const y = a.getY(i) / rr, k = y < 0 ? 1 + .06 * Math.sin(-y * Math.PI) : 1 - .04 * y; a.setXYZ(i, a.getX(i) * k * 1.02, a.getY(i) * .97, a.getZ(i) * k * .94); } pg.computeVertexNormals(); }
  const face = new T.Mesh(pg, new T.MeshStandardMaterial({ map: tx, transparent: true, roughness: .6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); face.renderOrder = 2; face.receiveShadow = true; cab.add(face);
  const ptos = { lombar: V(), peito: V(), topo: V() }; let ultimo = '';

  function poe(p, t = 0, fala = 0) {
    const resp = Math.sin(t * 2.1) * .006, bal = vento(t, 1);
    G.position.set(p.x, p.y, p.z); G.rotation.y = p.giro;
    const H = V(p.qx, p.quadril + resp, p.qz), L = .56, n = 22, sec = [], base = mix(.35, 1, p.reto), q = H.clone(); let dir = V(0, 1, 0);
    const perfil = u => { const a = [[0, .15], [.12, .182], [.3, .168], [.55, .158], [.78, .15], [.92, .105], [1, .07]]; let i = 0; while (i < a.length - 2 && u > a[i + 1][0]) i++; const k = prende((u - a[i][0]) / (a[i + 1][0] - a[i][0])); return mix(a[i][1], a[i + 1][1], k * k * (3 - 2 * k)); };
    q.y -= .06 * Math.cos(p.inclina * base); q.z -= .06 * Math.sin(p.inclina * base);
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1), f = mix(base, 1, prende(u * 1.25)), a = (p.inclina + bal * .012) * f, b = (p.lado + vento(t, 4) * .01) * f; dir = V(Math.sin(b), Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a));
      const r = perfil(u); sec.push({ p: q.clone(), rx: r * (1 + (u > .4 ? resp * 2 : 0)), rz: r * (.8 + .1 * Math.sin(Math.PI * prende(u * 1.6))) }); q.addScaledVector(dir, (L + .06) / (n - 1));
    }
    tronco.molda(sec, V(1, 0, 0)); const topo = sec[n - 1].p, dirT = dir.clone(), ladoT = V(1, 0, 0).addScaledVector(dirT, -dirT.x).normalize(), frenteT = V().crossVectors(ladoT, dirT);
    const cx = p.inclina * p.segue + p.cabX + vento(t, 2) * .02, cz = -p.lado * .5 + p.cabZ + vento(t, 3) * .02;
    cab.rotation.set(cx, p.cabY + vento(t, 5) * .025, cz, 'YXZ'); const cima = V(0, 1, 0).applyEuler(cab.rotation);
    const pn = topo.clone().addScaledVector(dirT, .05); cab.position.copy(pn).addScaledVector(cima, .235);
    pesc.molda([0, .33, .66, 1].map(u => ({ p: topo.clone().addScaledVector(dirT, -.03).lerp(cab.position.clone().addScaledVector(cima, -.18), u), rx: .062, rz: .062 })), V(1, 0, 0));
    [-1, 1].forEach((s, i) => {
      // braco
      const omb = sec[17].p.clone().addScaledVector(ladoT, s * .128), al = V(...(i ? p.maoD : p.maoE)); al.y += resp + vento(t, 8 + i) * .008; al.x += vento(t, 12 + i) * .006;
      const polo = V(s * (.55 + p.abre), -.45, -.7).applyAxisAngle(V(1, 0, 0), p.inclina * .6), m = membro(omb, al, .285, .285, polo), sb = []; for (let k = 0; k < 16; k++) { const u = k / 15 * .95; const r = mix(.062, .043, u); sb.push({ p: m.em(u), rx: r, rz: r }); } bra[i].molda(sb, frenteT);
      const M = maos[i]; M.position.copy(m.fim); const fy = m.dir, fx = V(s, .1, 0).applyAxisAngle(V(0, 1, 0), 0), z = V().crossVectors(fx.multiplyScalar(s), fy); if (z.lengthSq() < .05) z.set(0, 0, 1); z.normalize(); const xx = V().crossVectors(fy, z).normalize(); M.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(xx, fy, z));
      const cu = Array.isArray(p.punho) ? p.punho[i] : p.punho; M.dedos.forEach((d, k) => d.rotation.x = cu * 1.9 + .06 * Math.sin(t * 2 + k)); M.dedao.rotation.x = cu * .9;
      // perna
      const cx0 = V(p.qx + s * .088, 0, 0), an = p.inclina * base; cx0.y = H.y - .035 * Math.cos(an); cx0.z = H.z - .035 * Math.sin(an);
      const pe = V(...(i ? p.peD : p.peE)), torn = pe.clone().add(V(0, .085, 0)), l = membro(cx0, torn, .335, .335, V(s * .22, .12, 1)), sp = []; for (let k = 0; k < 16; k++) { const u = k / 15, r = mix(.088, .054, u); sp.push({ p: l.em(u), rx: r, rz: r }); } pes[i].molda(sp, V(1, 0, 0));
      chin[i].position.copy(l.fim).add(V(0, -.085, 0)); chin[i].rotation.set(p.peInc, s * .16, 0, 'YXZ');
    });
    ptos.lombar.copy(sec[6].p).addScaledVector(V().crossVectors(V(1, 0, 0), V().subVectors(sec[8].p, sec[4].p).normalize()), -.13); ptos.peito.copy(sec[14].p); ptos.topo.copy(cab.position).addScaledVector(cima, .3);
    const f = { ...p.rosto }; const pis = ((t + .7) % 3.1); if (f.olho > .3 && pis < .16) f.olho *= Math.abs(pis - .08) / .08; if (fala > 0) { f.boca = Math.max(f.boca * .35, fala); }
    const chave = Object.values(f).map(v => v.toFixed(2)).join(); if (chave !== ultimo) { ultimo = chave; desenha(x, f, c); tx.needsUpdate = true; }
    G.updateMatrixWorld(true);
  }
  return { obj: G, poe, cab, maos, noMundo: k => ptos[k].clone().applyMatrix4(G.matrixWorld), cfg: c };
}

function cabeleira(c, r) {
  const g = new T.Group(), m = material(c.corCabelo, { rough: .85 }), rnd = dado(77), bolas = []; if (c.cabelo === 'careca') return g;
  const poe = (th, ph, tam, fora = 1) => { const d = V(Math.sin(th) * Math.sin(ph), Math.cos(th), Math.sin(th) * Math.cos(ph)); bolas.push(new T.SphereGeometry(tam, 16, 12).translate(d.x * r * fora, d.y * r * fora, d.z * r * .95 * fora)); };
  if (c.cabelo === 'cachos') { for (let i = 0; i < 95; i++) { const u = (i + .5) / 95, th = Math.acos(1 - u * 1.62), ph = i * 2.39996, frente = Math.cos(ph) > 0; if (frente && th > .66 + .32 * Math.abs(Math.sin(ph)) ** 3 * 2.2) continue; poe(th, ph, .066 + rnd() * .03, 1 + rnd() * .1); } }
  else { // calota lisa: "curto", "coque" ou "longo"
    const casca = new T.SphereGeometry(r * 1.07, 48, 32), a = casca.attributes.position; for (let i = 0; i < a.count; i++) { let X = a.getX(i), Y = a.getY(i), Z = a.getZ(i); const lim = Z > 0 ? .1 + Z * .34 + Math.abs(X) * -.35 : (c.cabelo === 'longo' ? -.29 : -.17); if (Y < lim) { const k = .86; X *= k; Z = Z > 0 ? Z * .62 : Z * k; Y = Math.max(Y, lim - .03); } a.setXYZ(i, X, Y, Z - .008); } casca.computeVertexNormals(); bolas.push(casca);
    if (c.cabelo === 'coque') bolas.push(new T.SphereGeometry(.125, 24, 18).translate(0, .36, -.07)); if (c.cabelo === 'longo') for (const s of [-1, 1]) for (let i = 0; i < 7; i++) bolas.push(new T.SphereGeometry(.085 - i * .003, 18, 14).translate(s * (.255 + Math.sin(i) * .01), .02 - i * .058, -.09));
  }
  g.add(contorna(new T.Mesh(junta(bolas), m), .012)); return g;
}

// rosto: 1024 x 1024, linha dos olhos perto do meio
function desenha(x, f, c) {
  const esc = '#2B1A1E', pele = new T.Color(c.pele), sombra = '#' + pele.clone().offsetHSL(-.01, .05, -.1).getHexString(); x.clearRect(0, 0, 1024, 1024); x.lineCap = x.lineJoin = 'round';
  if (f.cora > .02) for (const s of [-1, 1]) { const g = x.createRadialGradient(512 + s * 262, 625, 5, 512 + s * 262, 625, 92); g.addColorStop(0, `rgba(240,84,70,${.42 * f.cora})`); g.addColorStop(1, 'rgba(240,84,70,0)'); x.fillStyle = g; x.fillRect(0, 500, 1024, 260); }
  for (const s of [-1, 1]) {
    const cx = 512 + s * 168, cy = 474, ab = prende(f.olho, 0, 1.35), w = 72 * (1 + Math.max(0, ab - 1) * .35), h = 88 * ab;
    if (ab < .1) { x.strokeStyle = esc; x.lineWidth = 19; x.beginPath(); const cur = f.sorriso > .1 ? -34 : 24; x.moveTo(cx - 62, cy + 14); x.quadraticCurveTo(cx, cy + 14 + cur, cx + 62, cy + 14); x.stroke(); if (f.sorriso < -.3) { x.lineWidth = 11; for (const k of [-1, 1]) { x.beginPath(); x.moveTo(cx + s * 78, cy + 8); x.lineTo(cx + s * 108, cy + 8 + k * 22); x.stroke(); } } }
    else { x.save(); x.beginPath(); x.ellipse(cx, cy, w, h, 0, 0, 7); x.fillStyle = '#FFFDF7'; x.fill(); x.clip(); const pr = 41 * (ab > 1.1 ? .62 : 1), px = cx + f.px * 30 - s * 7, py = cy + f.py * 34; x.fillStyle = '#3A2118'; x.beginPath(); x.ellipse(px, py, pr, pr * 1.12, 0, 0, 7); x.fill(); x.fillStyle = '#120B0C'; x.beginPath(); x.arc(px, py, pr * .62, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(px - pr * .32, py - pr * .42, pr * .33, 0, 7); x.arc(px + pr * .35, py + pr * .38, pr * .14, 0, 7); x.fill(); x.restore();
      x.strokeStyle = esc; x.lineWidth = 9; x.beginPath(); x.ellipse(cx, cy, w, h, 0, 0, 7); x.stroke(); x.lineWidth = 19; x.beginPath(); x.ellipse(cx, cy, w, h, 0, Math.PI * 1.08, Math.PI * 1.92); x.stroke(); }
    const by = cy - 182 - f.sobra * 24, inc = f.brava * 30; x.strokeStyle = c.corCabelo; x.lineWidth = 25; x.beginPath(); x.moveTo(cx - 64, by + (s < 0 ? -inc : inc) + 8); x.quadraticCurveTo(cx, by - 26, cx + 64, by + (s < 0 ? inc : -inc) + 8); x.stroke();
  }
  // boca
  const my = 716, w = mix(118 + Math.abs(f.sorriso) * 34, 66, f.redondo), cn = -f.sorriso * 44, ab = f.boca * mix(118, 165, f.redondo); x.strokeStyle = esc; x.lineWidth = 17;
  if (f.boca < .06) { x.beginPath(); x.moveTo(512 - w * .8, my + cn * .7); x.quadraticCurveTo(512, my - cn * 1.0, 512 + w * .8, my + cn * .7); x.stroke(); }
  else {
    const boca = new Path2D(); if (f.redondo > .5) boca.ellipse(512, my + 14, w, ab * .62, 0, 0, 7); else { const topo = my + cn * .15 - (f.sorriso < 0 ? ab * .45 : 0); boca.moveTo(512 - w, my + cn * .6); boca.quadraticCurveTo(512, topo + (f.sorriso < 0 ? 0 : 22), 512 + w, my + cn * .6); boca.bezierCurveTo(512 + w * .85, my + ab * (f.sorriso < 0 ? .75 : 1.25) + 12, 512 - w * .85, my + ab * (f.sorriso < 0 ? .75 : 1.25) + 12, 512 - w, my + cn * .6); }
    x.save(); x.fillStyle = '#5A1420'; x.fill(boca); x.clip(boca); x.fillStyle = '#EE7276'; x.beginPath(); x.ellipse(512, my + ab * 1.12 + 10, w * .62, ab * .55, 0, 0, 7); x.fill(); if (f.dente > .4) { x.fillStyle = '#FFFDF7'; x.beginPath(); x.roundRect(512 - w * .82, my - 70, w * 1.64, 70 + 14 + ab * .22, 16); x.fill(); } x.restore(); x.stroke(boca);
  }
  if (f.suor > .05) { x.globalAlpha = prende(f.suor); x.fillStyle = '#8FD8F5'; x.strokeStyle = esc; x.lineWidth = 8; for (const [a, b, e] of [[884, 330, 1], [140, 420, .72]]) { x.beginPath(); x.moveTo(a, b - 62 * e); x.bezierCurveTo(a + 48 * e, b, a + 34 * e, b + 42 * e, a, b + 42 * e); x.bezierCurveTo(a - 34 * e, b + 42 * e, a - 48 * e, b, a, b - 62 * e); x.fill(); x.stroke(); } x.globalAlpha = 1; }
}
