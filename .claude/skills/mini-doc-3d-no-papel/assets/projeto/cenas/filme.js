// EXEMPLO: "O Brasil queimou café". Troque por seu roteiro; as peças e as cenas servem de molde.
import { T, W, H, S, Z, K, N, PRETO, TINTA, CLARO, TAU, clamp, lerp, r, v, trilha, rnd, tela, tex, mat, w, fim, fala, gigante, cena, papel, so, extra, orb, cartao, pretoSobre, vinheta, miniatura } from './base.js'
const M = (g, m, p = [0, 0, 0]) => { const x = new T.Mesh(g, m); x.position.set(...p); x.castShadow = x.receiveShadow = true; return x }
const torno = (ps, m) => M(new T.LatheGeometry(new T.CatmullRomCurve3(ps.map(([x, y]) => new T.Vector3(x, y, 0)), false, 'catmullrom', .2).getPoints(140).map(p => new T.Vector2(Math.max(0, p.x), p.y)), 160), m)

/** Protagonista: xícara com pires. Origem no centro da superfície do café. */
function xicara() {
  const g = new T.Group(), lou = new T.MeshPhysicalMaterial({ color: '#f4efe6', roughness: .22, clearcoat: 1, clearcoatRoughness: .08, side: T.DoubleSide }), fil = mat('#c68a2c', 1, .25)
  g.add(torno([[0, -3.1], [1.5, -3.1], [1.6, -2.95], [2.3, -2.2], [2.95, -.9], [3.2, .5], [3.3, .62], [3.12, .6], [2.98, .1], [2.7, -1.1], [2, -2.3], [0, -2.7]], lou), torno([[0, -3.2], [2.2, -3.2], [3.4, -3.0], [5.1, -2.45], [5.35, -2.42], [5.2, -2.62], [3.5, -3.3], [2, -3.5], [0, -3.5]], lou))
  const aro = M(new T.TorusGeometry(3.26, .045, 12, 160), fil, [0, .6, 0]), ar2 = M(new T.TorusGeometry(5.3, .045, 12, 160), fil, [0, -2.41, 0]); aro.rotation.x = ar2.rotation.x = Math.PI / 2; g.add(aro, ar2)
  g.add(M(new T.TubeGeometry(new T.CatmullRomCurve3([[2.9, -.15], [4.0, .15], [4.75, -.35], [4.6, -1.35], [3.6, -1.95], [2.35, -2.0]].map(p => new T.Vector3(...p, 0))), 80, .27, 20), lou))
  const [c, h] = tela(1400, 1400), q = rnd(5), d = h.createRadialGradient(700, 700, 0, 700, 700, 700); d.addColorStop(0, '#1d0c05'); d.addColorStop(.72, '#2a1207'); d.addColorStop(.9, '#5b2c10'); d.addColorStop(1, '#b0712f'); h.fillStyle = d; h.fillRect(0, 0, 1400, 1400)
  for (let i = 0; i < 420; i++) { const a = q() * TAU, R = 700 * (1 - q() ** 2 * .3), l = 2 + q() * 9; h.strokeStyle = `rgba(214,150,80,${.1 + q() * .45})`; h.lineWidth = 1.6; h.beginPath(); h.arc(700 + Math.cos(a) * R, 700 + Math.sin(a) * R, l, 0, TAU); h.stroke() }
  const caf = M(new T.CircleGeometry(2.99, 128), new T.MeshPhysicalMaterial({ map: tex(c), roughness: .12, clearcoat: 1, clearcoatRoughness: .04 })); caf.rotation.x = -Math.PI / 2; caf.castShadow = false; g.add(caf); g.rotation.y = -.55; return g
}
/** Saca de estopa: caixa arredondada, com trama e costura. poe() monta a pilha. */
function sacas(n) {
  const b = new T.BoxGeometry(2, 1, 2, 22, 12, 22), p = b.attributes.position, q = rnd(3); for (let i = 0; i < p.count; i++) { let [x, y, z] = [p.getX(i), p.getY(i) * 2, p.getZ(i)]; const m = (Math.abs(x) ** 5 + Math.abs(y) ** 3.2 + Math.abs(z) ** 5) ** (1 / 4.4) || 1, k = 1 / Math.max(m, .85), dob = 1 + .035 * Math.sin(x * 9 + z * 5) * Math.sin(z * 11 - x * 3); x *= k * dob; z *= k * dob; const pt = Math.max(0, Math.abs(x) - .72) * 3.2; p.setXYZ(i, x * 1.98 * (1 + pt * .05 * Math.abs(z)), y * k * .74 * (1 - .13 * x * x - .1 * z * z) - .07 * (1 - x * x), z * 1.25) } b.computeVertexNormals()
  const c = K.ruido(512, 512, [196, 152, 98], .3, 9, 2, 2), g = c.getContext('2d'); for (let i = 0; i < 512; i += 6) { g.fillStyle = `rgba(60,34,12,${.22 + q() * .25})`; g.fillRect(i, 0, 2, 512); g.fillRect(0, i, 512, 2) } const t = tex(c, [2, 1.4]); g.strokeStyle = '#3a2210'
  const m = new T.InstancedMesh(b, new T.MeshStandardMaterial({ map: t, bumpMap: t, bumpScale: 2.2, roughness: .95 }), n), o = new T.Object3D(), cor = new T.Color(); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; let k = 0
  for (let j = 0; j < 9; j++) for (let f = 0; f < 4; f++) for (let i = -7; i <= 7; i++) { const x = i * 3.86 + (j % 2) * 1.93 + (q() - .5) * .7, topo = 6.9 - Math.abs(x) * .24 + Math.sin(x * 1.3 + f * 2) * .9 + f * .4; if (j > topo || k >= n) continue; o.position.set(x + (q() - .5) * .3, j * 1.2 + .7, -f * 2.45 + (q() - .5) * .6 - j * .34); o.rotation.set((q() - .5) * .16, (q() - .5) * .42, (q() - .5) * .13); o.updateMatrix(); m.setMatrixAt(k, o.matrix); m.setColorAt(k++, cor.setHSL(.1, .16 + q() * .1, .5 + q() * .3)) }
  m.count = k; return m
}
/** Labaredas: planos com ruído animado, somados à luz. u.t = tempo */
function fogo(pos) {
  const g = new T.Group(), u = { t: { value: 0 }, f: { value: 1 } }
  for (const [x, y, z, l, h, s] of pos) { const m = new T.Mesh(new T.PlaneGeometry(l, h), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, uniforms: { ...u, s: { value: s } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 u;uniform float t,s,f;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float n(vec2 p){vec2 i=floor(p),q=fract(p);q=q*q*(3.-2.*q);return mix(mix(h(i),h(i+vec2(1,0)),q.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),q.x),q.y);}
float b(vec2 p){float a=.5,x=0.;for(int i=0;i<5;i++){x+=a*n(p);p=p*2.05+3.7;a*=.5;}return x;}
void main(){vec2 p=vec2((u.x-.5)*2.,u.y);p.x+=(b(vec2(u.x*3.+s,u.y*2.-t*1.7))-.5)*.9*u.y;float c=b(vec2(p.x*2.6+s*7.,p.y*2.4-t*2.6));float w=1.-smoothstep(.15,1.,abs(p.x)*(1.+p.y*1.5));float a=w*smoothstep(0.,.12,u.y)*clamp(c*1.9-p.y*1.15,0.,1.)*f;a=smoothstep(.12,.75,a);gl_FragColor=vec4(vec3(2.6,.62,.07)*a*a+vec3(1.1,.75,.3)*pow(a,6.),a*.85);}` })); m.position.set(x, y + h / 2, z); g.add(m) }
  g.u = u; return g
}
function brasas(n) {
  const m = new T.InstancedMesh(new T.IcosahedronGeometry(1, 0), new T.MeshBasicMaterial({ color: new T.Color(7, 2.1, .35) }), n), o = new T.Object3D(), q = rnd(21), d = Array.from({ length: n }, () => [q() * 34 - 17, q() * 18, q() * 14 - 8, 2.5 + q() * 4, q() * TAU, .02 + q() * .045]); m.frustumCulled = false
  m.poe = t => { d.forEach(([x, y, z, s, a, e], i) => { const Y = (y + t * s) % 18; o.position.set(x + Math.sin(a + t * 1.7) * 1.1 + t * .8, Y, z); o.scale.setScalar(e * (1 - Y / 20)); o.updateMatrix(); m.setMatrixAt(i, o.matrix) }); m.instanceMatrix.needsUpdate = true }; return m
}
function graosCafe(n) {
  const b = new T.SphereGeometry(1, 36, 24), p = b.attributes.position; for (let i = 0; i < p.count; i++) { let [x, y, z] = [p.getX(i), p.getY(i), p.getZ(i)]; y = y > 0 ? y * .52 - .34 * Math.exp(-((z + .1 * Math.sin(x * 3)) ** 2) / .012) * (1 - x * x * .8) : y * .72; p.setXYZ(i, x * .92, y, z * .68) } b.computeVertexNormals()
  const m = new T.InstancedMesh(b, new T.MeshPhysicalMaterial({ color: '#5a2c12', roughness: .42, clearcoat: .5, clearcoatRoughness: .35 }), n), o = new T.Object3D(), q = rnd(8), d = Array.from({ length: n }, () => [q() * 30 - 15, q() * 26, q() * 14 - 9, q() * 6, q() * 6, q() * 3 - 1.5, .55 + q() * .5]); m.frustumCulled = false; m.castShadow = true
  m.poe = (t, vel) => { d.forEach(([x, y, z, a, b, c, s], i) => { o.position.set(x, 13 - (y + vel) % 26, z); o.rotation.set(a + t * c, b + t * c * .7, a); o.scale.setScalar(s); o.updateMatrix(); m.setMatrixAt(i, o.matrix) }); m.instanceMatrix.needsUpdate = true }; return m
}

export async function filme() {
  const xic = extra(xicara()), pilha = extra(sacas(760)), chamas = extra(fogo([[-12, 5.5, -3, 9, 11, 1], [-6, 7.6, -4, 10, 13, 2], [0, 8.6, -5, 12, 14, 3], [7, 7.4, -4, 10, 13, 4], [13, 5, -3, 9, 11, 5], [-9, 0, 2.2, 6, 6, 6], [10, 0, 2.2, 7, 7, 7], [3.5, 4, 1, 4, 5, 8]])), bra = extra(brasas(260)), cafe = extra(graosCafe(60))
  const chao = extra(M(new T.PlaneGeometry(200, 200), mat('#1a120c', .1, .7))); chao.rotation.x = -Math.PI / 2; const fl = extra(new T.Group()), luzes = [[-9, 11, 5], [8, 10, 6], [0, 3, 9]].map(p => { const l = new T.PointLight('#ffa257', 0, 60, 1.6); l.position.set(...p); fl.add(l); return l })
  // tempos tirados da voz: mude o texto e as cenas acompanham
  const a = fim(0) - .02, b = w(2, 0) - .12, c = w(3, 0) - .14, d = w(4, 0) - .16, Fm = fim(4) + .5
  const luzPapel = { com: [xic], sombra: -3.5, amb: .72, sol: 2.0, raio: 3.5, luzpos: [-15, 30, -13] }, mesa = t => { so(luzPapel); return { cena: S, n: 14, luz: Z.sol, lente: .3, brilho: .15, limiar: 1.4 } }
  // 1. protagonista no papel, uma frase de cada lado
  const texto1 = (g, t) => { fala(g, t, 0, 0, 'O Brasil já|queimou café', 318, 540, TINTA, { tam: 84, sai: a - .12 }); fala(g, t, 0, 5, 'de propósito.', 1602, 540, TINTA, { tam: 84, sai: a - .12 }) }
  const cam0 = [33, 68, 0, .95], camF = t => trilha(t, [[0, cam0], [a - .1, [30.5, 66, 0, .95], 'l'], [a + .36, [.9, 84, .16, 0], 'i']])
  cena('xicara', 0, a + .36, { mov: t => t > a + .1 ? 14 : t > a - .05 ? 6 : 1, baixo: (g, t) => papel(g, t), tres: t => { const [e, el, y, z] = camF(t); return { ...mesa(t), cam: orb(e, el, 0, 0, y, z, 30) } }, cima: (g, t) => { texto1(g, t); pretoSobre(g, r(t, a + .22, a + .36), '8,3,1') } })
  // 2. dentro do café: a pilha queimando, número gigante atrás do 3D
  const A2 = a + .36, noite = t => { so({ com: [pilha, chamas, bra, chao, fl], env: 'noite', amb: .32, sol: .5, cor: '#8fa3d8', luzpos: [-18, 26, -14], raio: 1, larg: 26 }); chamas.u.t.value = t; bra.poe(t); luzes.forEach((l, i) => l.intensity = 78 * (1 + .22 * Math.sin(t * 13 + i * 2) + .14 * Math.sin(t * 29 + i))); return { cena: S, n: 14, luz: Z.sol, lente: .12, brilho: .75, limiar: 1.0, vinheta: .6, exp: 1.05 } }
  cena('fogueira', A2, b, {
    fundo: PRETO, mov: t => t < A2 + .2 || t > b - .16 ? 6 : 1,
    baixo: (g, t) => { const k = r(t, A2, A2 + .5, 'o'), h = g.createRadialGradient(960, 700, 60, 960, 700, 1150); h.addColorStop(0, `rgba(190,62,10,${.62 * k})`); h.addColorStop(1, 'rgba(12,4,2,0)'); g.fillStyle = h; g.fillRect(0, 0, W, H); const q = r(t, w(1, 4) - .1, w(1, 4) + .3, 'o'); if (q > 0) { const x = Math.round(lerp(10, 78, r(t, w(1, 4) - .1, fim(1, 6), "o"))); gigante(g, String(x), 960, v(t, w(1, 4), b, 392, 376, 'l') + (1 - q) * 260, 600, CLARO, { alfa: q }) } },
    tres: t => ({ ...noite(t), cam: trilha(t, [[A2, [0, 24, 9, 0, 2, -3, 42, 0]], [A2 + .55, [0, 5.6, 29, 0, 9.6, 0, 40, 0], 'o'], [b - .2, [0, 5.0, 26.6, 0, 9.4, 0, 40, 0], 'l'], [b, [0, 4, 9, 0, 6, 0, 46, .1], 'i']]) }),
    cima: (g, t) => { pretoSobre(g, 1 - r(t, A2, A2 + .14), '8,3,1'); fala(g, t, 1, 0, 'E não foi pouco:', 960, 150, CLARO, { tam: 84, sai: w(1, 4) - .27, sombra: 'rgba(0,0,0,.7)' }); fala(g, t, 1, 7, 'milhões de sacas.', 960, 930, CLARO, { tam: 128, sombra: 'rgba(0,0,0,.85)', sai: b - .16 }) }
  })
  // 3. cartão vermelho: o preço cai junto com os grãos
  const q0 = w(2, 7) - .1, q1 = w(2, 9), linha = [[250, 360], [470, 300], [690, 385], [900, 330], [1090, 400], [1290, 800], [1470, 760], [1700, 960]]
  cena('preco', b, c, {
    mov: t => t < b + .14 || t > q1 - .05 ? 6 : 1,
    baixo: (g, t) => { cartao(g); const cai = r(t, q1 + .1, q1 + .5, 'i'); gigante(g, '1929', 960, 560 + v(t, b, c, 0, -14, 'l') + cai * 900, 760 * v(t, b, b + .3, 1.35, 1, 'o'), '#7d0509', { alfa: .85 }); const k = trilha(t, [[b + .3, [0]], [q0, [.52], 'io'], [q1 + .3, [1], 'io']])[0]; if (k > 0) { let tot = 0; const ls = linha.slice(1).map(([x, y], i) => { const l = Math.hypot(x - linha[i][0], y - linha[i][1]); tot += l; return l }); g.save(); g.lineWidth = 17; g.lineJoin = g.lineCap = 'round'; g.strokeStyle = CLARO; g.shadowColor = 'rgba(60,0,0,.6)'; g.shadowBlur = 30; g.shadowOffsetY = 14; g.beginPath(); g.moveTo(...linha[0]); let f = tot * k, p = linha[0]; for (let i = 0; i < ls.length && f > 0; i++) { const u = Math.min(1, f / ls[i]); p = [lerp(linha[i][0], linha[i + 1][0], u), lerp(linha[i][1], linha[i + 1][1], u)]; g.lineTo(...p); f -= ls[i] } g.stroke(); g.fillStyle = CLARO; g.beginPath(); g.arc(...p, 25, 0, TAU); g.fill(); g.restore() } },
    tres: t => { so({ com: [cafe], env: 'claro', amb: .8, sol: 2.6, luzpos: [-12, 20, 14], raio: 1 }); cafe.poe(t, (t - b) * 3.5 + r(t, q1 - .1, c + .3, 'i') * 26); return { cena: S, cam: [0, 0, 24, 0, 0, 0, 40, 0], n: 14, luz: Z.sol, lente: .5, foco: 25, brilho: .15, limiar: 1.4 } },
    cima: (g, t) => { fala(g, t, 2, 0, 'Depois da crise', 960, 150, CLARO, { tam: 96, sai: q0 - .1 }); fala(g, t, 2, 7, 'o preço|despencou.', 480, 640, CLARO, { tam: 128, sai: c - .14, sombra: 'rgba(60,0,0,.5)' }) }
  })
  // 4. arquivo: gaveta, pasta e a ordem carimbada (documento ilustrativo)
  const [vz] = tela(400, 400), Q = K.arquivo({ retrato: vz, foto2: vz }, { orgao: 'CAFÉ', nome: 'ESTOQUE DO PAÍS', anos: '1931 - 1944', selo: 'QUEIMAR', gaveta: 'CAFÉ', aba: 'ESTOQUE' }), SA = new T.Scene(); SA.add(Q.g); SA.environment = K.env.noite; SA.environmentIntensity = .55
  const foco = new T.SpotLight('#fff0e0', 105, 60, .6, 1, 1.5); foco.position.set(3, 9, 17); foco.target.position.set(0, 1, 3); foco.castShadow = true; foco.shadow.mapSize.set(2048, 2048); foco.shadow.bias = -.0008; foco.shadow.radius = 5; foco.userData.raio = .7; const calor = new T.PointLight('#ff6a18', 0, 30, 1.5); calor.position.set(0, -1.5, 7.5); SA.add(foco, foco.target, calor, new T.HemisphereLight('#a5abd0', '#1a1512', 1.1)); const flA = fogo([[-1.5, -2.6, 5.6, 4, 5.5, 2], [1.4, -2.6, 5.7, 4, 6, 4], [0, -2.6, 5.9, 5, 5, 7]]); SA.add(flA)
  const f0 = w(3, 4) - .05
  cena('arquivo', c, d + .02, {
    fundo: '#040406', mov: t => t < c + .16 ? 5 : 1,
    tres: t => { const sai = r(t, c + .02, c + .7, 'o'), lev = r(t, c + .5, f0 + .1, 'io'), k = r(t, f0, d); Q.gv.position.z = 4.2 * sai; Q.gv.children[Q.gv.children.length - 1].position.y = lerp(-.9, 1.9, r(sai, .4, 1)); Q.F.position.set(0, lerp(-1.7, 3.7, lev) + (1 - r(sai, .5, 1)) * -1.6, lerp(3.75, 5.2, lev)); Q.F.visible = sai > .05; flA.u.t.value = t; flA.u.f.value = lerp(0, 1.5, k); flA.position.y = v(t, f0, d, .2, 2.6); calor.intensity = 160 * k * (1 + .3 * Math.sin(t * 23)); foco.intensity = lerp(105, 60, k)
      return { cena: SA, cam: trilha(t, [[c, [0, 2.6, 21, 0, .6, 0, 38, 0]], [c + .8, [0, 3.4, 16.5, 0, 1.6, 3, 38, 0], 'o'], [f0 + .2, [0, 4.4, 14.6, 0, 3.6, 5, 38, 0], 'io'], [d, [0, 4.5, 13.4, 0, 3.9, 5, 38, 0], 'l']]), n: 16, luz: foco, lente: .08, brilho: .6, limiar: 1.1, vinheta: .7, exp: 1.05 } },
    cima: (g, t) => { fala(g, t, 3, 0, 'A ordem|do governo?', 330, 540, CLARO, { tam: 92, sai: f0 - .19, sombra: 'rgba(0,0,0,.8)' }); fala(g, t, 3, 4, 'Tacar fogo', 330, 540, CLARO, { tam: 96, sombra: 'rgba(0,0,0,.8)' }); fala(g, t, 3, 6, 'no estoque.', 1590, 540, CLARO, { tam: 96, sombra: 'rgba(0,0,0,.8)' }); const k = r(t, d - .14, d + .02, 'i'); pretoSobre(g, k, '255,214,150') }
  })
  // 5. volta ao começo: o último quadro tem a mesma câmera do primeiro
  cena('gole', d + .02, Fm, { mov: t => t < d + .2 ? 5 : 1, baixo: (g, t) => papel(g, t - Fm), tres: t => { const [e, el, y, z] = trilha(t, [[d, [17, 80, 0, .3]], [d + .6, [30, 70, 0, .95], 'o'], [Fm, cam0, 's']]); return { ...mesa(t), cam: orb(e, el, 0, 0, y, z, 30) } }, cima: (g, t) => { fala(g, t, 4, 0, 'Pensa nisso', 318, 540, TINTA, { tam: 96, sai: Fm - .15 }); fala(g, t, 4, 2, 'no próximo|gole.', 1602, 540, TINTA, { tam: 96, sai: Fm - .15 }); pretoSobre(g, 1 - r(t, d, d + .22), '255,214,150') } })
}
