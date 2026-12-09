// Renderiza <projeto>/index.html quadro a quadro (Playwright + ffmpeg). 
// Uso (rodar dentro de templates/motion-3d/):
//   node render.mjs <projeto> [saida.mp4] [fps]      vídeo bruto (padrão <projeto>/out/raw.mp4, 30 fps)
//   node render.mjs <projeto> --stills 1,2.5          quadros soltos em <projeto>/out/still_<t>.jpg
//   node render.mjs <projeto> --sheet 0,1,2 [nome]    folha com a faixa segura desenhada (<projeto>/out/<nome>.jpg)
//   node render.mjs <projeto> --cues                  exporta <projeto>/out/cues.json (eventos de áudio)
//   node render.mjs <projeto> --audit [passo]         texto fora da faixa segura, quadro a quadro
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import os from 'node:os';

const [proj, ...args] = process.argv.slice(2);
if (!proj || !fs.existsSync(path.join(proj, 'index.html'))) { console.error('Uso: node render.mjs <projeto> [...]'); process.exit(1); }
const OUT = path.join(proj, 'out'); fs.mkdirSync(OUT, { recursive: true });

// servidor estático da pasta motion-3d (o projeto importa ../_base/...)
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.svg': 'image/svg+xml', '.json': 'application/json' };
const ROOT = process.cwd();
const server = http.createServer((q, r) => {
  const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(ROOT)) { r.writeHead(403); r.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(d); } });
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const PORT = server.address().port;
const pwDir = path.join(os.homedir(), 'AppData/Local/ms-playwright');
const chromeExe = process.env.CHROME || (fs.existsSync(pwDir) && fs.readdirSync(pwDir).filter(d => /^chromium-\d+$/.test(d)).sort().reverse()
  .map(d => path.join(pwDir, d, 'chrome-win64/chrome.exe')).find(fs.existsSync));

const browser = await chromium.launch({ executablePath: chromeExe, args: ['--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', e => console.error('PAGE ERROR:', e.message));
page.on('console', m => { if (m.type() === 'error') console.error('CONSOLE:', m.text()); });
await page.goto(`http://127.0.0.1:${PORT}/${proj}/index.html`);
await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });

async function shot(t) { await page.evaluate(t => renderAt(t), t); return page.screenshot({ type: 'jpeg', quality: 90 }); }

if (args[0] === '--cues') {
  fs.writeFileSync(path.join(OUT, 'cues.json'), JSON.stringify(await page.evaluate(() => ({ cues: window.CUES, duration: window.DURATION, music: window.MUSIC || null })), null, 1));
} else if (args[0] === '--stills') {
  for (const t of args[1].split(',').map(Number)) fs.writeFileSync(path.join(OUT, `still_${t}.jpg`), await shot(t));
} else if (args[0] === '--sheet') {
  const ts = args[1].split(',').map(Number), name = args[2] || 'folha';
  const S = await page.evaluate(() => window.SAFE);
  const imgs = [];
  for (const t of ts) imgs.push([t, (await shot(t)).toString('base64')]);
  const cols = Math.min(ts.length, 6), W = 270, H = 480, k = W / 1080;
  const sheet = await browser.newPage({ viewport: { width: cols * (W + 8) + 8, height: 200 } });
  await sheet.setContent(`<body style="margin:0;background:#111;font:600 15px sans-serif;color:#ff0">
    <div style="display:flex;flex-wrap:wrap;gap:8px;padding:8px;width:${cols * (W + 8)}px">${imgs.map(([t, b]) => `
    <div style="position:relative;width:${W}px;height:${H + 22}px"><img src="data:image/jpeg;base64,${b}" style="width:${W}px;height:${H}px;display:block">
      <div style="position:absolute;left:${S.left * k}px;top:${S.top * k}px;width:${(S.right - S.left) * k}px;height:${(S.bottom - S.top) * k}px;outline:1px dashed rgba(0,255,120,.7)"></div>
      <div style="padding-top:3px">${t.toFixed(2)} s</div></div>`).join('')}</div></body>`);
  await sheet.screenshot({ path: path.join(OUT, `${name}.jpg`), type: 'jpeg', quality: 85, fullPage: true });
} else if (args[0] === '--audit') {
  const step = +(args[1] || 0.1), dur = await page.evaluate(() => window.DURATION), hits = {};
  for (let i = 0; i * step <= dur; i++) {
    const t = +(i * step).toFixed(3);
    const found = await page.evaluate(t => {
      renderAt(t);
      const S = window.SAFE, cv = document.createElement('canvas').getContext('2d'), out = [];
      const opacity = el => { let o = 1; for (let n = el; n && n.id !== 'root'; n = n.parentElement) { const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden') return 0; o *= +cs.opacity; } return o; };
      const clipOf = el => { let c = { l: 0, t: 0, r: 1080, b: 1920 };
        for (let n = el.parentElement; n && n.id !== 'root'; n = n.parentElement)
          if (getComputedStyle(n).overflow !== 'visible') { const q = n.getBoundingClientRect(); c = { l: Math.max(c.l, q.left), t: Math.max(c.t, q.top), r: Math.min(c.r, q.right), b: Math.min(c.b, q.bottom) }; }
        return c; };
      const cut = (r, c) => { const q = { left: Math.max(r.left, c.l), top: Math.max(r.top, c.t), right: Math.min(r.right, c.r), bottom: Math.min(r.bottom, c.b) }; return q.right - q.left > 2 && q.bottom - q.top > 2 ? q : null; };
      for (const e of [...document.querySelectorAll('#root *')].filter(e => !e.closest('[data-nosafe]') && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()))) {
        if (opacity(e) < 0.3) continue;
        const rg = document.createRange(); rg.selectNodeContents(e); const r = rg.getBoundingClientRect(); if (!r.width || !r.height) continue;
        const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize); cv.font = `${cs.fontStyle} ${cs.fontWeight} ${fs}px ${cs.fontFamily}`;
        const m = cv.measureText(e.textContent.trim()), A = m.fontBoundingBoxAscent, D = m.fontBoundingBoxDescent, k = r.height / (A + D);
        const q = cut({ left: r.left, right: r.right, top: r.top + (A - m.actualBoundingBoxAscent) * k, bottom: r.bottom - (D - m.actualBoundingBoxDescent) * k }, clipOf(e));
        if (!q) continue;
        const over = Math.max(S.left - q.left, q.right - S.right, S.top - q.top, q.bottom - S.bottom);
        if (over > 4) out.push([(e.id || e.closest('[id]')?.id || e.tagName) + ':' + e.textContent.trim().slice(0, 18), Math.round(over)]);
      }
      return out;
    }, t);
    for (const [key, over] of found) (hits[key] ||= []).push({ t, over });
  }
  const rows = [];
  for (const [key, list] of Object.entries(hits)) { let cur = null;
    for (const h of list) { if (cur && h.t - cur.end <= step * 1.5) { cur.end = h.t; cur.over = Math.max(cur.over, h.over); } else { cur = { key, start: h.t, end: h.t, over: h.over }; rows.push(cur); } } }
  rows.sort((a, b) => a.start - b.start);
  for (const r of rows) console.log(`${r.start.toFixed(1)}–${r.end.toFixed(1)}s  +${r.over}px  ${r.key}`);
  console.log(`${rows.length} intervalo(s) fora da faixa segura`);
} else {
  const out = args[0] || path.join(OUT, 'raw.mp4'), fps = +(args[1] || 30);
  const dur = await page.evaluate(() => window.DURATION);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(dur * fps), t0 = Date.now();
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => renderAt(t), i / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 120 === 0) console.error(`${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.error(`FIM ${out} em ${((Date.now() - t0) / 60000).toFixed(1)} min`);
}
await browser.close();
server.close();
