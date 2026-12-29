// Nucleo: junta varias exposicoes por quadro. Isso da, de uma vez, sombra macia, foco de lente, borrao de movimento e borda lisa.
import * as T from 'three';
import { criaBoneco, atua, CARAS, NEUTRO } from './boneco.js';
import { CENARIOS } from './cenarios.js';
import * as pecas from './pecas.js';
import * as util from './util.js';
import { legenda, passagem } from './legenda.js';
const { prende, trilho, vento, dado } = util, Q = new URLSearchParams(location.search);
const L = +Q.get('l') || 1080, A = Math.round(L * 16 / 9), N = +Q.get('n') || 12;
const { linha, cfg } = await (await fetch('/dados')).json(); const FPS = linha.fps;
await Promise.all([['Jakarta', 'jakarta.ttf', '200 800'], ['Serifa', 'instrument-serif-italic.ttf', '400']].map(async ([n, a, w]) => { const f = new FontFace(n, `url(/motor/fontes/${a})`, { weight: w }); await f.load(); document.fonts.add(f); }));
const { default: CENAS } = await import('/projeto/cenas.js');
const imagem = src => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = src; }); const logo = cfg.marca.logo ? await imagem('/projeto/' + cfg.marca.logo) : null;

const gl = document.createElement('canvas'), R = new T.WebGLRenderer({ canvas: gl, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.setSize(L, A, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.NoToneMapping;
const rt = o => new T.WebGLRenderTarget(L, A, { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, ...o }), um = rt({ depthBuffer: true }), soma = rt({ type: T.FloatType, depthBuffer: false });
const cena = new T.Scene(); cena.background = new T.Color('#F3D9B8'); const cam = new T.PerspectiveCamera(32, L / A, .08, 90);
const sol = new T.DirectionalLight('#fff', 2.5), ceu = new T.DirectionalLight('#fff', 1.5), hemi = new T.HemisphereLight('#FFF4E2', '#E8C4A0', 1.15); for (const [l, m, r] of [[sol, 2048, 3.4], [ceu, 1024, 3.4]]) { l.castShadow = true; l.shadow.mapSize.set(m, m); Object.assign(l.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: .1, far: 16 }); l.shadow.bias = -.0006; l.shadow.normalBias = .018; cena.add(l, l.target); } cena.add(hemi);
const tri = new T.Mesh(new T.PlaneGeometry(2, 2)), cq = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), cs = new T.Scene(); tri.frustumCulled = false; cs.add(tri);
const vs = 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
const mSoma = new T.ShaderMaterial({ uniforms: { a: { value: null }, k: { value: 1 } }, vertexShader: vs, fragmentShader: 'uniform sampler2D a; uniform float k; varying vec2 u; void main(){ gl_FragColor=vec4(min(texture2D(a,u).rgb,vec3(6.))*k,1.); }', blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, depthTest: false, depthWrite: false, transparent: true });
const mFim = new T.ShaderMaterial({ uniforms: { a: { value: null }, t: { value: 0 }, luz: { value: 1 }, frio: { value: 0 }, passo: { value: new T.Vector2(1 / 1080, 1 / 1920) } }, vertexShader: vs, depthTest: false, depthWrite: false, fragmentShader: `uniform sampler2D a; uniform float t,luz,frio; uniform vec2 passo; varying vec2 u;
  float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233))+t*43.)*43758.5453); }
  void main(){ vec3 c=texture2D(a,u).rgb; vec3 g=vec3(0.); for(int i=0;i<12;i++){ float an=float(i)*2.4, r=sqrt(float(i)+.5)*9.; g+=max(texture2D(a,u+vec2(cos(an),sin(an))*r*passo).rgb-.92,0.); } c+=g/12.*.55;
  c*=luz*1.22; float l=dot(c,vec3(.3,.59,.11)); c=mix(c,vec3(l)*vec3(.72,.86,1.18),frio*.62); c=mix(vec3(l),c,1.0);
  c=c*(1.+c*.12)/(1.+c*.32); c=pow(max(c,0.),vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.22); vec2 q=(u-.5)*vec2(.8,1.); c*=1.-dot(q,q)*(.42+frio*.75); c+=(h(gl_FragCoord.xy)-.5)*.018; gl_FragColor=vec4(c,1.); }` });

// contexto de cada cena
const heroi = criaBoneco(cfg.personagem), lugares = {}, prontas = {}; cena.add(heroi.obj); const norma = s => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
function abre(c) {
  if (prontas[c.id]) return prontas[c.id]; const def = CENAS[c.id]; if (!def) throw Error(`cenas.js nao tem a cena "${c.id}"`);
  const pal = linha.palavras.filter(p => p.cena === c.id), grupo = new T.Group(); cena.add(grupo);
  const x = { ...util, T, pecas, CARAS, NEUTRO, de: c.de, ate: c.ate, dur: c.ate - c.de, cfg, cores: cfg.cores, marca: cfg.marca, logo, heroi, grupo, cam, fora: new Set(),
    /** instante em que a palavra e dita; se ela nao existir no roteiro, usa a fracao da cena */
    w: (txt, reserva = .5, fim = false) => { const a = norma(txt), p = pal.find(q => norma(q.p) === a) || pal.find(q => norma(q.p).startsWith(a)); if (!p) { x.fora.add(txt); return c.de + reserva * (c.ate - c.de); } return fim ? p.ate : p.de; },
    poe: (o, px = 0, y = 0, z = 0, ry = 0, s = 1) => { o.position.set(px, y, z); o.rotation.y = ry; o.scale.setScalar(s); grupo.add(o); return o; }, atua: (t, ch, b) => atua(t, ch, { ...NEUTRO, ...b }),
    boneco: o => { const b = criaBoneco({ ...cfg.personagem, ...o }); grupo.add(b.obj); return b; },
    segura: (o, mao, pos = [0, .06, .03], rot = [0, 0, 0]) => { const m = heroi.maos[mao === 'E' ? 0 : 1]; m.updateWorldMatrix(true, false); o.quaternion.setFromRotationMatrix(m.matrixWorld).multiply(new T.Quaternion().setFromEuler(new T.Euler(...rot))); o.position.set(...pos).applyMatrix4(m.matrixWorld); } };
  const feito = def(x); return prontas[c.id] = { ...feito, x, grupo };
}
const lugar = n => lugares[n] ||= (() => { const l = CENARIOS[n](cfg.cores); cena.add(l.obj); return l; })();
const emT = t => linha.cenas.find(c => t < c.ate) || linha.cenas.at(-1);
const fala = t => { const f = t * 60, i = Math.floor(f), e = linha.boca; return prende(((e[i] || 0) * (1 - f + i) + (e[i + 1] || 0) * (f - i))); };
const amostras = (() => { const r = [], g = 2.399963; for (let i = 0; i < N; i++) { const u = (i + .5) / N, d = Math.sqrt(u); r.push({ l: [Math.cos(i * g) * d, Math.sin(i * g) * d], j: [(i * .7548777 + .5) % 1 - .5, (i * .5698403 + .5) % 1 - .5], c: [Math.acos(1 - u * .86), i * g * 1.7], s: [Math.cos(i * 4.1) * Math.sqrt((i * .618 + .3) % 1), Math.sin(i * 4.1) * Math.sqrt((i * .618 + .3) % 1)] }); } return r; })();
function monta(c, t) { const p = abre(c), l = lugar(typeof p.cenario === 'function' ? p.cenario(t) : p.cenario); for (const k in lugares) lugares[k].obj.visible = lugares[k] === l; for (const k in prontas) prontas[k].grupo.visible = prontas[k] === p; heroi.obj.visible = p.semHeroi !== true; l.vive?.(t); const k = trilho(p.camera, t); const tr = p.tremor?.(t) || 0; cam.position.set(...k.pos).add(new T.Vector3(vento(t, 21) * .022 + util.onda(t, 13) * tr, vento(t, 22) * .018 + util.onda(t, 17, 1) * tr, 0)); cam.fov = k.lente[0]; cam.up.set(vento(t, 23) * .006, 1, 0); const alvo = new T.Vector3(...k.alvo); cam.lookAt(alvo); cam.updateMatrixWorld(); p.quadro(t, p.fala === false ? 0 : fala(t)); return { p, l, alvo, foco: p.foco?.(t) }; }
function tresD(c, t) {
  R.setRenderTarget(soma); R.setClearColor(0, 1); R.clear(); let ult;
  for (let i = 0; i < N; i++) {
    const a = amostras[i], m = ult = monta(c, t + ((i + .5) / N - .5) * .5 / FPS), z = m.l.luz;
    const f = m.foco ? new T.Vector3(...m.foco) : m.alvo, ab = (m.p.lente ?? .022), dir = new T.Vector3(a.l[0] * ab, a.l[1] * ab, 0).applyQuaternion(cam.quaternion), dist = f.clone().sub(cam.position).dot(new T.Vector3(0, 0, -1).applyQuaternion(cam.quaternion)); cam.position.add(dir); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const e = cam.projectionMatrix.elements; e[8] += -a.l[0] * ab * e[0] / dist + a.j[0] * 2 / L; e[9] += -a.l[1] * ab * e[5] / dist + a.j[1] * 2 / A; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const cx = m.alvo.x * .5, cz = -.2; sol.target.position.set(cx, .8, cz); sol.position.set(z.dir[0] + cx + a.s[0] * .34, z.dir[1] + a.s[1] * .34, z.dir[2] + cz); sol.color.set(z.cor); sol.intensity = z.forca;
    const st = Math.sin(a.c[0]); ceu.position.set(cx + st * Math.cos(a.c[1]) * 6, .8 + Math.cos(a.c[0]) * 6, cz + Math.abs(st * Math.sin(a.c[1])) * 6); ceu.target.position.set(cx, .8, cz); ceu.color.set(z.ceu); ceu.intensity = 1.55;
    R.setRenderTarget(um); R.render(cena, cam); mSoma.uniforms.a.value = um.texture; mSoma.uniforms.k.value = 1 / N; tri.material = mSoma; R.autoClear = false; R.setRenderTarget(soma); R.render(cs, cq); R.autoClear = true;
  }
  const g = ult.p.clima?.(t) || {}; mFim.uniforms.a.value = soma.texture; mFim.uniforms.t.value = Math.round(t * FPS) % 97 / 97; mFim.uniforms.luz.value = g.luz ?? 1; mFim.uniforms.frio.value = g.frio ?? 0; tri.material = mFim; R.setRenderTarget(null); R.render(cs, cq);
}
const tela = document.getElementById('tela'); tela.width = L; tela.height = A; const x2 = tela.getContext('2d');
async function quadro(n) {
  const t = (n + .5) / FPS, c = emT(t); x2.setTransform(1, 0, 0, 1, 0, 0);
  if (c.tipo === 'depoimentos') { const i = await imagem(`/trabalho/depo/${String(n - Math.round(c.de * FPS)).padStart(5, '0')}.jpg`); if (i) x2.drawImage(i, 0, 0, L, A); } else { tresD(c, t); x2.drawImage(gl, 0, 0); }
  x2.setTransform(L / 1080, 0, 0, L / 1080, 0, 0); passagem(x2, t, linha, cfg); legenda(x2, t, linha, cfg, c);
}
window.palco = { quadro, total: Math.round(linha.dur * FPS), jpeg: async (n, q = .95) => { await quadro(n); return tela.toDataURL('image/jpeg', q); },
  sons: () => linha.cenas.flatMap(c => c.tipo === 'depoimentos' ? [] : (abre(c).sons || []).map(([t, som, g = 1]) => ({ t, som, g }))),
  soltas: () => linha.cenas.flatMap(c => c.tipo === 'depoimentos' ? [] : [...abre(c).x.fora].map(p => `${c.id}: "${p}"`)),
  camera: t => { const c = emT(t); if (c.tipo) return null; const k = trilho(abre(c).camera, t); return [...k.pos, ...k.alvo, k.lente[0]]; } };
if (Q.has('q')) await quadro(+Q.get('q')); window.pronto = true;
