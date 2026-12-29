// Matematica pequena usada por todo o motor. Tudo depende so do tempo: o mesmo quadro sai sempre igual.
export const prende = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const mix = (a, b, k) => a + (b - a) * k;
export const suave = k => { k = prende(k); return k * k * k * (k * (k * 6 - 15) + 10); };
// sai rapido, passa um pouco do ponto e assenta: tira a cara de robo
export const mola = k => { k = prende(k); return 1 - Math.exp(-6.2 * k) * Math.cos(7.4 * k) * (1 - k * k * k); };
export const passo = (t, de, dur) => suave((t - de) / dur);
export const salto = (t, de, dur = .45) => t < de ? 0 : mola((t - de) / dur);
export const onda = (t, f, fase = 0) => Math.sin(t * f * Math.PI * 2 + fase);
// balanco organico: tres ondas sem periodo comum
export const vento = (t, s = 0) => (Math.sin(t * 1.31 + s * 7.1) + Math.sin(t * 2.17 + s * 3.7) * .5 + Math.sin(t * .73 + s * 11.3)) / 2.5;
export function dado(semente) { let s = semente >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }

// mistura duas poses (numeros, listas de numeros e subobjetos)
export function funde(a, b, k) {
  if (b === undefined) return a; if (a === undefined) return b;
  if (typeof b === 'number') return mix(a, b, k);
  if (Array.isArray(b)) return b.map((v, i) => mix(a[i], v, k));
  if (typeof b === 'object') { const r = { ...a }; for (const c in b) r[c] = funde(a[c], b[c], k); return r; }
  return k > .5 ? b : a;
}

// caminho de camera: passa por todos os pontos com velocidade continua e nunca para nas pontas
export function trilho(chaves, t) {
  const n = chaves.length; if (n === 1) return chaves[0];
  let i = 0; while (i < n - 2 && t > chaves[i + 1].em) i++;
  const A = chaves[i], B = chaves[i + 1], h = B.em - A.em || 1e-6, r = {};
  const inc = (c, j, d) => { const p = chaves[j], q = chaves[j + 1]; return (q[c][d] - p[c][d]) / (q.em - p.em || 1e-6); };
  const vel = (c, j, d) => j === 0 ? inc(c, 0, d) : j === n - 1 ? inc(c, n - 2, d) : (inc(c, j - 1, d) + inc(c, j, d)) / 2;
  const u = (t - A.em) / h;
  for (const c of ['pos', 'alvo', 'lente']) r[c] = A[c].map((a, d) => {
    const b = B[c][d], va = vel(c, i, d), vb = vel(c, i + 1, d);
    if (u < 0) return a + va * h * u * .5; if (u > 1) return b + vb * h * (u - 1) * .5;
    const u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * a + (u3 - 2 * u2 + u) * h * va + (3 * u2 - 2 * u3) * b + (u3 - u2) * h * vb;
  });
  return r;
}
