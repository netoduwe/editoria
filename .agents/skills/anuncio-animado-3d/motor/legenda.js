// Legenda palavra a palavra, nome dos depoimentos e passagem entre lugares.
import { prende, mola, suave } from './util.js';
export function legenda(x, t, linha, cfg, c) {
  const g = linha.legendas.find(g => t >= g.de && t < g.ate); x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.lineJoin = 'round';
  const ST = cfg.legenda || {}, Y = ST.y || 1392;
  if (g) {
    let tam = 74; x.font = `800 ${tam}px Jakarta`; const esp = 20; let ws = g.pal.map(p => x.measureText(p.p).width), tot = ws.reduce((a, b) => a + b, 0) + esp * (ws.length - 1); if (tot > 900) { tam *= 900 / tot; x.font = `800 ${tam}px Jakarta`; ws = g.pal.map(p => x.measureText(p.p).width); tot = ws.reduce((a, b) => a + b, 0) + esp * (ws.length - 1); }
    let px = 540 - tot / 2; const k = mola((t - g.de) / .22);
    x.save(); x.translate(540, Y); x.scale(.9 + .1 * k, .9 + .1 * k); x.translate(-540, -Y);
    g.pal.forEach((p, i) => { const dita = t >= p.de - .03, ativa = dita && (i === g.pal.length - 1 || t < g.pal[i + 1].de - .03); x.strokeStyle = 'rgba(43,22,28,.94)'; x.lineWidth = 17; x.strokeText(p.p, px, Y); x.fillStyle = ativa ? (ST.destaque || '#FFD54A') : '#FFFFFF'; x.fillText(p.p, px, Y); px += ws[i] + esp; }); x.restore();
  }
  if (c.tipo === 'depoimentos') { const d = c.trechos.find(d => t < d.ate) || c.trechos.at(-1), k = suave((t - d.de) / .25); x.globalAlpha = c.trechos.some(o => o.nome === d.nome && Math.abs(o.ate - d.de) < .02) ? 1 : k; x.font = '400 62px Serifa'; x.textAlign = 'center'; x.strokeStyle = 'rgba(25,14,18,.75)'; x.lineWidth = 9; x.strokeText(d.nome, 540, Y + 86); x.fillStyle = '#fff'; x.fillText(d.nome, 540, Y + 86); x.globalAlpha = 1; }
}
// tres faixas de tecido cruzam a tela e escondem a troca de lugar
export function passagem(x, t, linha, cfg) {
  const D = .56, co = [cfg.cores.cor3, cfg.cores.cor2, cfg.cores.cor1]; for (const { em, lado } of linha.passagens) { const k = (t - em + D / 2) / D; if (k <= 0 || k >= 1) continue; x.save(); if (lado < 0) { x.translate(1080, 0); x.scale(-1, 1); }
    co.forEach((c, i) => { const a = prende((k - i * .055) / .5), b = prende((k - .5 + (2 - i) * .055 - .055) / .5), f = -260 + 1660 * suave(a), tr = -320 + 1720 * suave(b); if (f <= tr) return; x.fillStyle = c; x.beginPath(); const on = y => Math.sin(y / 250 + k * 6 + i) * 46; x.moveTo(tr + on(0), -10); for (let y = 0; y <= 1930; y += 60) x.lineTo(tr + on(y), y); for (let y = 1930; y >= -10; y -= 60) x.lineTo(f + on(y) + 60, y); x.fill(); }); x.restore(); }
}
