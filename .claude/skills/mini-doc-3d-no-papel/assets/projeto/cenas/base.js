// Mundo e utilitários que toda cena usa. Nada aqui é de um assunto específico.
import * as N from '../motor/nucleo.js'
import * as K from '../motor/pecas.js'
export { N, K }
export const { T, W, H, clamp, lerp, r, v, trilha, rnd, tela, tex, mat, dados, w, fim, fala, gigante, cena, sprite, miniatura, E } = N
export const PRETO = '#050508', CREME = '#f3eee2', VERM = '#cf0d12', TINTA = '#0b0708', CLARO = '#f6f1e6', TAU = Math.PI * 2
export const S = new T.Scene(), Z = {}                                  // Z: guarda objetos partilhados entre cenas
let sol, contra, sombra, papelao, janela; const extras = []
export function prepara() {
  K.ambientes()
  sol = Z.sol = new T.DirectionalLight('#ffffff', 2.4); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -.0006; sol.shadow.normalBias = .03; sol.shadow.radius = 3; S.add(sol, sol.target)
  contra = new T.DirectionalLight('#ffd9a8', 0); contra.position.set(14, 8, -20); S.add(contra)
  sombra = new T.Mesh(new T.PlaneGeometry(400, 400), new T.ShadowMaterial({ opacity: .34, color: '#2a2018' })); sombra.rotation.x = -Math.PI / 2; sombra.receiveShadow = true; S.add(sombra)
  const [c, g] = tela(W + 200, H + 200), q = rnd(11); g.fillStyle = CREME; g.fillRect(0, 0, W + 200, H + 200)
  const gr = g.createRadialGradient(W * .5, H * .4, 100, W * .5, H * .5, W * .72); gr.addColorStop(0, 'rgba(255,252,243,.65)'); gr.addColorStop(1, 'rgba(222,212,192,.2)'); g.fillStyle = gr; g.fillRect(0, 0, W + 200, H + 200)
  for (let i = 0; i < 130; i++) { g.strokeStyle = `rgba(${q() > .5 ? '150,132,104' : '255,255,255'},${.08 + q() * .2})`; g.lineWidth = .7 + q() * 1.2; const x = q() * W, y = q() * H; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + q() * 14 - 7, y + q() * 14 - 7, x + q() * 26 - 13, y + q() * 26 - 13); g.stroke() }
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(140,120,92,${q() * .16})`; g.fillRect(q() * W, q() * H, 1.5 + q() * 2, 1.5 + q() * 2) } papelao = c
  const [d, h] = tela(W + 700, H + 300); h.filter = 'blur(38px)'; h.fillStyle = 'rgba(120,102,74,.085)'; h.translate(200, 0); h.transform(1, .1, -.42, 1, 260, -60); for (const [x, y, a, b] of [[-500, -300, 420, 1900], [260, -300, 70, 1900], [690, -300, 70, 1900], [1160, -300, 560, 1900], [-500, 360, 2600, 60], [-500, 860, 2600, 600]]) h.fillRect(x, y, a, b); janela = d
}
/** Papel creme com a sombra de janela andando devagar */
export function papel(g, t, forca = 1) { g.drawImage(papelao, -40 + Math.sin(t * .4) * 20, -40 + Math.cos(t * .33) * 16); g.globalAlpha = forca; g.drawImage(janela, -350 + Math.sin(t * .25) * 60, -120 + t * 6 % 40); g.globalAlpha = 1 }
/** Registra um objeto do mundo. Ele só aparece na cena que o citar em so({com:[...]}) */
export const extra = m => { m.visible = false; extras.push(m); S.add(m); return m }
/** Zera o mundo e liga só o que a cena usa. Chame em TODO tres: sem isso a cena anterior vaza.
 *  com: objetos · sombra: altura do chão de sombra (sem = desligado) · env: claro|estudio|metal|noite · amb, sol: intensidades
 *  cor, luzpos, alvo, raio: luz principal (raio = maciez da sombra) · larg: meia largura da área com sombra · contra: contraluz quente */
export function so(o) {
  for (const m of extras) m.visible = !!o.com?.includes(m)
  sombra.visible = o.sombra != null; if (sombra.visible) sombra.position.y = o.sombra
  S.environment = K.env[o.env || 'claro']; S.environmentIntensity = o.amb ?? .8; contra.intensity = o.contra || 0
  const p = o.luzpos || [-16, 34, -14]; sol.intensity = o.sol ?? 2.2; sol.color.set(o.cor || '#ffffff'); sol.userData.p = new T.Vector3(...p); sol.userData.raio = o.raio ?? 3; sol.position.set(...p); sol.target.position.set(...(o.alvo || [0, 0, 0]))
  const l = o.larg || 24, c = sol.shadow.camera; if (c.right !== l) { c.left = -l; c.right = l; c.top = l; c.bottom = -l; c.near = 1; c.far = 120; c.updateProjectionMatrix() }
}
/** Câmera em órbita: distância, elevação e azimute em graus, ponto olhado, abertura, rolagem */
export const orb = (d, el, az, tx = 0, ty = 0, tz = 0, fov = 30, rol = 0) => { const e = el * Math.PI / 180, a = az * Math.PI / 180; return [tx + d * Math.cos(e) * Math.sin(a), ty + d * Math.sin(e), tz + d * Math.cos(e) * Math.cos(a) + 1e-3, tx, ty, tz, fov, rol] }
export const circ = (g, x, y, R) => { g.beginPath(); g.arc(x, y, Math.max(0, R), 0, TAU) }
export const pilula = (g, x, y, a, b) => { g.beginPath(); g.roundRect(x, y, a, b, b / 2) }
/** Imagem centrada; alt = altura em pixels. o: {sombra, des, filtro, alfa, ax, ay} */
export function foto(g, im, cx, cy, alt, rot = 0, o = {}) { const h = alt, l = im.width * h / im.height; g.save(); g.translate(cx, cy); g.rotate(rot); if (o.filtro) g.filter = o.filtro; if (o.sombra) { g.shadowColor = o.sombra; g.shadowBlur = o.des ?? 40; g.shadowOffsetX = o.sx ?? 14; g.shadowOffsetY = o.sy ?? 14 } g.globalAlpha = o.alfa ?? 1; g.drawImage(im, -l * (o.ax ?? .5), -h * (o.ay ?? .5), l, h); g.restore() }
export const pretoSobre = (g, a, cor = '0,0,0') => { if (a > 0) { g.fillStyle = `rgba(${cor},${a})`; g.fillRect(0, 0, W, H) } }
export const vinheta = (g, a = .5) => { const d = g.createRadialGradient(W / 2, H / 2, H * .45, W / 2, H / 2, W * .62); d.addColorStop(0, 'rgba(0,0,0,0)'); d.addColorStop(1, `rgba(0,0,0,${a})`); g.fillStyle = d; g.fillRect(0, 0, W, H) }
/** Cartão vermelho com luz no meio */
export function cartao(g, cor = VERM) { g.fillStyle = cor; g.fillRect(0, 0, W, H); const d = g.createRadialGradient(960, 480, 100, 960, 540, 1150); d.addColorStop(0, 'rgba(255,60,40,.35)'); d.addColorStop(1, 'rgba(60,0,0,.55)'); g.fillStyle = d; g.fillRect(0, 0, W, H) }
/** Janela redonda: desenha(g) aparece só dentro do círculo */
export function lente(g, x, y, R, desenha, aro = 13) {
  if (R < 2) return; g.save(); g.shadowColor = 'rgba(40,25,10,.5)'; g.shadowBlur = 50; g.shadowOffsetY = 18; circ(g, x, y, R); g.fillStyle = '#eee'; g.fill(); g.restore()
  g.save(); circ(g, x, y, R); g.clip(); desenha(g); const d = g.createRadialGradient(x - R * .3, y - R * .4, R * .1, x, y, R); d.addColorStop(0, 'rgba(255,255,255,.18)'); d.addColorStop(.5, 'rgba(255,255,255,0)'); d.addColorStop(.86, 'rgba(0,0,0,.05)'); d.addColorStop(1, 'rgba(0,0,0,.45)'); g.fillStyle = d; g.fillRect(x - R, y - R, 2 * R, 2 * R); g.restore()
  g.save(); g.lineWidth = aro; g.strokeStyle = 'rgba(232,230,226,.96)'; circ(g, x, y, R); g.stroke(); g.restore()
}
