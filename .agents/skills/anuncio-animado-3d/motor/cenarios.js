// Lugares. Cada um devolve { obj, luz } e pode ser trocado pelas cores do projeto.
import * as T from 'three';
import { material, TEX, caixa, contorna } from './materia.js';
import * as P from './pecas.js';
const chao = (tex, l = 9, p = 7) => { const m = P.M(new T.PlaneGeometry(l, p).rotateX(-Math.PI / 2), material('#fff', { tex, rough: .7 }), 0, 0, 1); m.castShadow = false; return m; };
const parede = (cor, l = 9, a = 4.2) => P.M(new T.PlaneGeometry(l, a), material('#fff', { tex: TEX.parede(cor), rough: .95 }), 0, a / 2, 0);
const tapete = (r, ...c) => P.M(new T.CylinderGeometry(r, r, .018, 90), [material(c[0]), material('#fff', { tex: TEX.tapete(...c), rough: .98 }), material(c[0])], 0, .01, 0);
function comodo(cor, rodape, madeira) {
  const g = new T.Group(), f = parede(cor); f.position.z = -2.1; const e = parede(cor); e.rotation.y = Math.PI / 2; e.position.set(-3.1, 2.1, 1.2); const d = parede(cor); d.rotation.y = -Math.PI / 2; d.position.set(3.1, 2.1, 1.2);
  g.add(chao(TEX.madeira(madeira, 9, [1.6, 1.3])), f, e, d, P.bloco(6.4, .16, .05, rodape, 0, .08, -2.07, .015)); for (const s of [-1, 1]) g.add(P.bloco(.05, .16, 6, rodape, s * 3.07, .08, .9, .015)); return g;
}
export const CENARIOS = {
  quarto(c) {
    const g = comodo(c.parede1, '#FFF6E6', '#C98B5A'), cama = P.cama(TEX.colcha(c.cor1, '#FFF3DC', c.cor2)); cama.position.set(.62, 0, -1.33);
    const criado = P.grupo(P.bloco(.5, .5, .42, '#A8683F', 0, .27, 0, .035), P.bloco(.42, .17, .02, '#C27F50', 0, .36, .212, .008), P.bloco(.42, .17, .02, '#C27F50', 0, .16, .212, .008)); for (const y of [.36, .16]) criado.add(P.M(new T.SphereGeometry(.022, 14, 12), material(c.cor2), 0, y, .235)); criado.position.set(2.16, 0, -1.72); const ab = P.abajur(c.cor2); ab.position.set(2.16, .52, -1.72);
    const j = P.janela('#FFF8EC', c.cor1); j.position.set(-1.05, 1.72, -2.09); const t = tapete(1.32, c.cor2, '#FFF3DC', c.cor1); t.position.set(-.15, .01, .55);
    const q1 = P.quadro(.52, .68, 'folha', [c.cor3, c.cor3]); q1.position.set(.42, 1.82, -2.07); const q2 = P.quadro(.42, .52, 'sol', [c.cor2, c.cor1, c.cor3]); q2.position.set(1.05, 1.95, -2.07); const v = P.vaso(1.05, 5); v.position.set(-2.15, 0, -1.55); g.add(cama, criado, ab, j, t, q1, q2, v); return { obj: g, luz: { dir: [-2.6, 4.6, 4.2], cor: '#FFE3BC', forca: 2.5, ceu: '#CFE4FF' } };
  },
  sala(c) {
    const g = comodo(c.parede2, '#FFF6E6', '#B97A4E'), s = P.sofa(c.cor3, c.cor2, '#FFF3DC'); s.position.set(.25, 0, -1.52); const v = P.vaso(1.35, 8); v.position.set(-1.62, 0, -1.55); const j = P.janela('#FFF8EC', c.cor3); j.position.set(1.62, 1.78, -2.09);
    const t = tapete(1.42, c.cor3, '#FFF3DC', c.cor2); t.position.set(0, .01, .45); const est = P.grupo(P.bloco(1.05, .05, .24, '#A8683F', 0, 0, 0, .012)); ['#F2664B', '#F6C445', '#2F8F6B', '#5DB6E4', '#7B62C9', '#FFF3DC'].forEach((k, i) => { const a = .2 + (i * 7 % 4) * .025; est.add(P.bloco(.05 + (i % 2) * .015, a, .16, k, -.42 + i * .075, .025 + a / 2, 0, .008)); }); const vz = P.vaso(.42, 12); vz.scale.setScalar(.62); vz.position.set(.32, .02, 0); est.add(vz); est.position.set(-.62, 1.72, -1.96);
    const q = P.quadro(.56, .72, 'sol', [c.cor1, c.cor2, c.cor3]); q.position.set(.42, 1.85, -2.07); const q2 = P.quadro(.36, .46, 'folha', ['#7A4B34', c.cor1]); q2.position.set(-1.45, 2.3, -2.07); g.add(s, v, j, t, est, q, q2); return { obj: g, luz: { dir: [2.7, 4.4, 4], cor: '#FFE6C4', forca: 2.45, ceu: '#D5E6FF' } };
  },
  fora() {
    const g = new T.Group(), ceu = new T.Mesh(new T.SphereGeometry(40, 40, 24), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, vertexShader: 'varying float y; void main(){ y=normalize(position).y; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying float y; void main(){ vec3 a=vec3(.62,.87,.95), b=vec3(.09,.40,.78); gl_FragColor=vec4(mix(a,b,smoothstep(-.02,.55,y)),1.); }' })); g.add(ceu);
    const gr = P.M(new T.CircleGeometry(30, 60).rotateX(-Math.PI / 2), material('#fff', { tex: TEX.grama(), rough: 1 })); gr.material.map.repeat.set(22, 22); gr.castShadow = false; g.add(gr);
    [[-5, -11, 6, 1.9, '#6DBB5C'], [5, -12, 7, 2.3, '#7BC767'], [0, -16, 10, 3, '#5CAA58'], [-10, -14, 6, 2.6, '#7BC767']].forEach(([x, z, r, a, k]) => { const m = P.M(new T.SphereGeometry(1, 48, 30), material(k, { rough: 1 }), x, -.2, z); m.scale.set(r, a, r * .6); g.add(m); });
    [[-2.3, -3.2, 1.05, 1], [2.5, -4, 1.2, 2], [-3.9, -5.6, 1.3, 3], [4.3, -6, 1.2, 4], [1.2, -7.5, 1, 5], [-1.3, -7, .9, 6]].forEach(([x, z, s, k]) => { const a = P.arvore(k, k % 2 ? '#4FA35A' : '#3F9560'); a.position.set(x, 0, z); a.scale.setScalar(s); g.add(a); });
    const nuv = [[-2.4, 5.1, -11, 1.4], [2.6, 6.4, -13, 1.8], [.4, 8.6, -15, 2], [-5, 7.6, -14, 1.7]].map(([x, y, z, s], i) => { const n = P.nuvem(i + 1); n.position.set(x, y, z); n.scale.setScalar(s); g.add(n); return n; });
    for (let i = 0; i < 46; i++) { const a = i * 2.4, r = 1.1 + (i * 37 % 50) / 14, x = Math.cos(a) * r, z = Math.sin(a) * r - .4; if (z > 1.6) continue; const f = P.grupo(P.cil(.006, .006, .13, '#4C9A4A', 0, .065), P.M(new T.SphereGeometry(.026, 12, 10).scale(1, .7, 1), material(['#FFFFFF', '#F6C445', '#F2664B'][i % 3]), 0, .135)); f.position.set(x, 0, z); g.add(f); }
    return { obj: g, luz: { dir: [-3, 5, 3.6], cor: '#FFF0CF', forca: 2.7, ceu: '#CFE8FF' }, vive: t => nuv.forEach((n, i) => n.position.x = [-2.4, 2.6, .4, -5][i] + t * .05 * (1 + i * .3) - 1.2) };
  },
  palco(c) {
    const g = new T.Group(), f = P.M(new T.PlaneGeometry(12, 7), material('#fff', { tex: TEX.parede(c.parede1), rough: .95 }), 0, 3.4, -1.7), ch = chao(null, 12, 7); ch.material.color.set(c.parede1).offsetHSL(0, .02, -.07); g.add(f, ch);
    [[1.62, c.cor2, -1.66], [1.36, '#FFF3DC', -1.63], [1.1, c.cor1, -1.6]].forEach(([r, k, z]) => { const m = P.M(new T.CylinderGeometry(r, r, .05, 90).rotateX(Math.PI / 2), material(k), 0, 1.25, z); g.add(m); }); const pd = P.M(new T.CylinderGeometry(1.02, 1.08, .12, 80), material('#FFF3DC'), 0, .06, .1); g.add(pd); const v = P.vaso(1.2, 3), w = P.vaso(1.05, 9); v.position.set(-1.38, 0, -.75); w.position.set(1.4, 0, -.7); g.add(v, w); return { obj: g, luz: { dir: [-2.4, 5, 4.6], cor: '#FFEBCB', forca: 2.5, ceu: '#D9E8FF' } };
  },
};
