// Núcleo: tempo -> quadro. 3D com desfoque de lente e de movimento reais (média de subquadros) + camadas 2D.
import * as T from './lib/three.module.js'
export { T }
export const W = 1920, H = 1080, FPS = 30
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k
export const E = {
  l: k => k, i: k => k * k * k, o: k => 1 - (1 - k) ** 3, io: k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2,
  s: k => k * k * (3 - 2 * k), x: k => k <= 0 ? 0 : 2 ** (10 * k - 10), ox: k => k >= 1 ? 1 : 1 - 2 ** (-10 * k),
  xio: k => k <= 0 ? 0 : k >= 1 ? 1 : k < .5 ? 2 ** (20 * k - 10) / 2 : (2 - 2 ** (-20 * k + 10)) / 2,
  b: k => 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2
}
export const r = (t, a, b, e = 's') => E[e](clamp((t - a) / (b - a)))          // rampa 0..1
export const v = (t, a, b, x, y, e = 's') => lerp(x, y, r(t, a, b, e))
/** Trilha de câmera/valores: [[tempo, [n...], curva de chegada]] */
export function trilha(t, ks) {
  if (t <= ks[0][0]) return ks[0][1]
  for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) { const k = r(t, ks[i - 1][0], ks[i][0], ks[i][2] || 's'); return ks[i][1].map((y, j) => lerp(ks[i - 1][1][j], y, k)) }
  return ks[ks.length - 1][1]
}
export const rnd = s => { let a = s >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let x = Math.imul(a ^ a >>> 15, 1 | a); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296 } }
export const tela = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')] }

// ---------- 3D
export const R = new T.WebGLRenderer({ antialias: false, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' })
R.setPixelRatio(1); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.autoClear = false; R.localClippingEnabled = true; R.setClearColor(0, 0)
const RT = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthBuffer: false, ...o })
let rt, acc, b1, b2, b3, b4
function alvos(w, h) { for (const x of [rt, acc, b1, b2, b3, b4]) x?.dispose(); rt = RT(w, h, { samples: 4, depthBuffer: true }); acc = RT(w, h); b1 = RT(w >> 2, h >> 2); b2 = RT(w >> 2, h >> 2); b3 = RT(w >> 4, h >> 4); b4 = RT(w >> 4, h >> 4) }
alvos(W, H)
const qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), qm = new T.Mesh(new T.PlaneGeometry(2, 2)), qs = new T.Scene(); qs.add(qm); qm.frustumCulled = false
const VS = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}'
const sh = (fs, un, o = {}) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 u;' + fs, uniforms: Object.fromEntries(Object.entries(un).map(([k, x]) => [k, { value: x }])), depthTest: false, depthWrite: false, toneMapped: false, ...o })
const mSoma = sh('uniform sampler2D a;uniform float k;void main(){vec4 c=min(texture2D(a,u),vec4(40.));gl_FragColor=c*k;}', { a: null, k: 1 }, { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, transparent: true })
const mClaro = sh('uniform sampler2D a;uniform float l;void main(){vec3 c=texture2D(a,u).rgb;float m=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(l,l*2.5,m),1.);}', { a: null, l: 1 })
const mBor = sh('uniform sampler2D a;uniform vec2 d;void main(){vec4 s=vec4(0.);float w=0.;for(int i=-8;i<=8;i++){float g=exp(-float(i*i)/22.);s+=texture2D(a,u+d*float(i))*g;w+=g;}gl_FragColor=s/w;}', { a: null, d: new T.Vector2() })
const mFim = sh(`uniform sampler2D a,b,c;uniform float e,g,vi,vm;
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec4 p=texture2D(a,u);vec3 l=(texture2D(b,u).rgb*.6+texture2D(c,u).rgb*.4)*g;float al=clamp(p.a,0.,1.);
vec3 x=(al>.001?p.rgb/al:vec3(0.));x=aces((x+l*al)*e);x=pow(x,vec3(1./2.2));vec2 q=u-.5;x*=1.-vi*smoothstep(.15,.62,dot(q,q)*1.9);
vec3 lh=pow(aces(l*e),vec3(1./2.2));gl_FragColor=vec4(x*al+lh*(1.-al)*.6,al);}`, { a: null, b: null, c: null, e: 1, g: 0, vi: 0, vm: 0 }, { blending: T.NoBlending })
const passa = (m, alvo, un) => { for (const k in un) m.uniforms[k].value = un[k]; qm.material = m; R.setRenderTarget(alvo); R.render(qs, qc) }
export const cam = new T.PerspectiveCamera(40, W / H, .05, 400)
const HAL = (i, b) => { let f = 1, x = 0; while (i > 0) { f /= b; x += f * (i % b); i = Math.floor(i / b) } return x }
const v0 = new T.Vector3(), v1 = new T.Vector3(), v2 = new T.Vector3()
/** q(t) prepara a cena e devolve {cena, cam:[px,py,pz,tx,ty,tz,fov,rolagem], foco, lente, n, exp, brilho, vinheta, espelho:[grupo, chão], luz} */
export function render3d(q, t, k0 = 1, obt = .55) {
  let o = q(t); const n = Math.max(1, Math.round((o.n || 8) / k0)); R.setRenderTarget(acc); R.clear()
  for (let i = 0; i < n; i++) {
    if (n > 1 && o.mov !== false) o = q(t + ((i + .5) / n - .5) * obt / FPS)
    const [px, py, pz, tx, ty, tz, fov = 40, rol = 0] = o.cam, A = W / H
    cam.fov = fov; cam.aspect = A; cam.near = o.perto || .1; cam.far = o.longe || 300; cam.up.set(0, 1, 0); cam.position.set(px, py, pz); cam.lookAt(tx, ty, tz); cam.rotateZ(rol); cam.updateMatrixWorld()
    const d = o.foco ?? cam.position.distanceTo(v0.set(tx, ty, tz)), a = 2 * Math.PI * HAL(i + 1, 3), ra = Math.sqrt((i + .5) / n) * (o.lente || 0), ox = Math.cos(a) * ra, oy = Math.sin(a) * ra
    cam.updateProjectionMatrix(); const P = cam.projectionMatrix.elements
    cam.matrixWorld.extractBasis(v0, v1, v2); cam.position.addScaledVector(v0, ox).addScaledVector(v1, oy); cam.updateMatrixWorld()
    P[8] -= P[0] * ox / d; P[9] -= P[5] * oy / d
    if (n > 1) { P[8] += (HAL(i + 1, 2) - .5) * 2 / W; P[9] += (HAL(i + 1, 5) - .5) * 2 / H }
    cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
    if (o.luz) { const L = o.luz, b = L.userData.p ??= L.position.clone(), j = (L.userData.raio || 0) * Math.sqrt(HAL(i + 1, 7)), g = 2 * Math.PI * HAL(i + 1, 2); L.position.set(b.x + Math.cos(g) * j, b.y, b.z + Math.sin(g) * j) }
    R.setRenderTarget(rt); R.clear()
    if (o.espelho) {
      const [mundo, chao, some = []] = o.espelho; chao.visible = false; const vv = some.map(x => x.visible); some.forEach(x => x.visible = false); mundo.scale.y = -1
      R.render(o.cena, cam); R.clearDepth(); mundo.scale.y = 1; chao.visible = true; some.forEach((x, i) => x.visible = vv[i])
    }
    R.render(o.cena, cam); passa(mSoma, acc, { a: rt.texture, k: 1 / n })
  }
  const g = o.brilho || 0
  if (g) {
    passa(mClaro, b1, { a: acc.texture, l: o.limiar || 1.1 })
    const w = b1.width, h = b1.height
    passa(mBor, b2, { a: b1.texture, d: new T.Vector2(1.2 / w, 0) }); passa(mBor, b1, { a: b2.texture, d: new T.Vector2(0, 1.2 / h) })
    passa(mBor, b3, { a: b1.texture, d: new T.Vector2(.9 / b3.width, 0) }); passa(mBor, b4, { a: b3.texture, d: new T.Vector2(0, .9 / b3.height) })
  }
  R.setRenderTarget(null); R.clear(); passa(mFim, null, { a: acc.texture, b: b1.texture, c: b4.texture, e: o.exp || 1, g, vi: o.vinheta || 0 })
  return R.domElement
}
/** Vista de cima em um canvas próprio (sprites) */
export function sprite(q, lado = 900) {
  render3d(q, 0); const [c, g] = tela(lado, lado); g.imageSmoothingQuality = 'high'; g.drawImage(R.domElement, (W - H) / 2, 0, H, H, 0, 0, lado, lado); return c
}
/** Ambiente de reflexo a partir de painéis de luz: [cor, intensidade, largura, altura, pos] */
export function ambiente(fundo, paineis) {
  const s = new T.Scene(); s.add(new T.Mesh(new T.SphereGeometry(50, 24, 16), new T.MeshBasicMaterial({ color: fundo, side: T.BackSide })))
  for (const [c, k, w, h, p] of paineis) { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: T.DoubleSide })); m.position.set(...p); m.lookAt(0, 0, 0); s.add(m) }
  const p = new T.PMREMGenerator(R), e = p.fromScene(s, .02, .1, 100).texture; return e
}
export const tex = (c, rep, cor = true) => { const x = new T.CanvasTexture(c); if (cor) x.colorSpace = T.SRGBColorSpace; x.anisotropy = 16; if (rep) { x.wrapS = x.wrapT = T.RepeatWrapping; x.repeat.set(...rep) } return x }
export const mat = (cor, met = 0, rug = .6, o = {}) => new T.MeshStandardMaterial({ color: cor, metalness: met, roughness: rug, ...o })

// ---------- texto
let P = [], PF = []; const TP = tela(W, 700)
export const dados = {}
export async function carrega(cfg) {
  await Promise.all(cfg.fontes.map(async ([n, u]) => { const f = new FontFace(n, `url(${u})`); await f.load(); document.fonts.add(f) }))
  P = await (await fetch(cfg.palavras)).json(); for (const p of P) (PF[p.f] ??= []).push(p)
  for (const [n, u] of cfg.imagens) { const i = new Image(); i.src = u; await i.decode(); dados[n] = i }
}
export const w = (f, i = 0) => PF[f][i].s, fim = (f, i) => (i == null ? PF[f][PF[f].length - 1] : PF[f][i]).e
/** Texto na voz: linhas = "texto|texto". f,i = frase e palavra inicial. al: l c r. Cada palavra entra clara e firma. */
export function fala(g, t, f, i, texto, x, y, cor = '#0b0708', o = {}) {
  const tam = o.tam || 100, lh = o.lh || 1.06, L = texto.split('|'), out = o.sai ? 1 - r(t, o.sai, o.sai + .15) : 1; if (out <= 0) return
  g.save(); g.font = `${o.peso || 400} ${tam}px Inter`; g.letterSpacing = `${-(o.ap || .052) * tam}px`; g.textBaseline = 'alphabetic'; g.fillStyle = g.strokeStyle = cor; g.lineWidth = tam * (o.traco ?? .018); g.lineJoin = 'round'
  if (o.sombra) { g.shadowColor = o.sombra; g.shadowBlur = tam * .25 }
  let n = i; L.forEach((l, li) => {
    const larg = g.measureText(l).width; let px = x - (o.al === 'l' ? 0 : o.al === 'r' ? larg : larg / 2); const py = y + (li - (L.length - 1) / 2) * tam * lh + tam * .35
    for (const p of l.split(' ')) {
      const m = p.match(/^(.*)~(\d+)$/), s = m ? m[1] : p, a = w(f, Math.min(n, PF[f].length - 1)) - .09; n += m ? +m[2] : 1
      const k = clamp((t - a) / .2), al = k <= 0 ? 0 : .25 + .75 * E.s(k)
      const A = al * out * (o.alfa ?? 1); if (A >= .999) { g.fillText(s, px, py); g.strokeText(s, px, py) }
      else if (A > 0) { const ls = g.letterSpacing; g.save(); g.globalAlpha = A; g.shadowColor = 'transparent'; const [c, h] = TP, m = tam * .3; h.reset(); h.font = g.font; h.letterSpacing = ls; h.fillStyle = h.strokeStyle = cor; h.lineWidth = g.lineWidth; h.lineJoin = 'round'; h.fillText(s, m, tam * 1.1); h.strokeText(s, m, tam * 1.1); g.drawImage(c, px - m, py - tam * 1.1); g.restore() }
      px += g.measureText(s + ' ').width
    }
  }); g.restore()
}
export function gigante(g, s, x, y, tam, cor, o = {}) { g.save(); g.font = `${tam}px ${o.fonte || 'Anton'}`; g.textAlign = o.al || 'center'; g.textBaseline = 'middle'; g.letterSpacing = `${(o.ap || 0) * tam}px`; g.fillStyle = cor; g.globalAlpha = o.alfa ?? 1; g.fillText(s, x, y); g.restore() }

// ---------- filme
const [CF, F] = tela(W, H), [CQ, Q] = tela(W, H); F.imageSmoothingQuality = Q.imageSmoothingQuality = 'high'
export const cenas = []
export const cena = (nome, a, b, o) => cenas.push({ nome, a, b, ...o })
let grao
function pintar(g, c, t, k) {
  g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none'; g.fillStyle = c.fundo || '#000'; g.fillRect(0, 0, W, H)
  c.baixo?.(g, t); if (c.tres) { const d = c.tres; const cv = render3d(d, t, k > 1 ? k : 1, k > 1 ? .7 / k : .55); g.drawImage(cv, 0, 0) } c.cima?.(g, t)
}
export function quadro(t) {
  const c = cenas.find(c => t >= c.a - 1e-6 && t < c.b - 1e-6) || cenas[cenas.length - 1], k = Math.round(c.mov?.(t) || 1)
  if (k <= 1) pintar(F, c, t, 1)
  else for (let i = 0; i < k; i++) { pintar(Q, c, clamp(t + ((i + .5) / k - .5) * .75 / FPS, c.a, c.b - 1e-4), k); F.globalCompositeOperation = 'source-over'; F.filter = 'none'; F.globalAlpha = 1 / (i + 1); F.drawImage(CQ, 0, 0) }
  F.globalAlpha = 1
  if (!grao) { const [a, b] = tela(480, 480), d = b.createImageData(480, 480), q = rnd(7); for (let i = 0; i < d.data.length; i += 4) { const x = 128 + (q() + q() - 1) * 90; d.data[i] = d.data[i + 1] = d.data[i + 2] = x; d.data[i + 3] = 255 } b.putImageData(d, 0, 0); grao = a }
  const q = rnd(Math.round(t * FPS) + 1), gx = q() * 480, gy = q() * 480; F.save(); F.globalCompositeOperation = 'overlay'; F.globalAlpha = .07; F.translate(-gx, -gy); F.fillStyle = F.createPattern(grao, 'repeat'); F.fillRect(0, 0, W + 480, H + 480); F.restore()
  return CF
}
export const jpeg = t => quadro(t).toDataURL('image/jpeg', .95)
/** Miniatura de outra cena, congelada (cache) */
const mini = {}
export function miniatura(t, larg = 640) { return mini[t] ??= (() => { const c = cenas.find(c => t >= c.a && t < c.b), [a, g] = tela(W, H), [b, h] = tela(larg, larg * H / W); pintar(g, c, t, 1); h.imageSmoothingQuality = 'high'; h.drawImage(a, 0, 0, larg, larg * H / W); return b })() }
