"""Passada final de revisão, obrigatória antes de entregar. Procura, quadro a quadro:
 1) ELEMENTO CORTANDO: texto, cartão, ícone ou aparelho visível encostando/saindo da borda (mede o DOM do motor a cada 0,1 s).
 2) FALTA ANIMAÇÃO: trecho em que a recriação fica parada (>1 s) enquanto a referência se mexe.
 3) CÂMERA DIFERENTE: zoom e pan da referência (camera.json) comparados com rigor: mesmo sentido E intensidade entre 0,5x e 2x.
 4) FOLHAS DE REVISÃO: para CADA segundo, 6 quadros da referência em cima e 6 da recriação embaixo, para o revisor multimodal olhar detalhe por detalhe.
Uso: python revisar.py JOB   (precisa de JOB/spec.json, JOB/ref.mp4 ou --ref, JOB/recriacao.mp4 ou --rec, e JOB/camera/camera.json da referência)
Saída: JOB/revisao/REVISAO.md (lista de problemas por segundo, com tipo) e JOB/revisao/folhas/sNN.jpg"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
job = Path(sys.argv[1]).resolve(); a = sys.argv[2:]
arg = lambda k, d: Path(a[a.index(k) + 1]).resolve() if k in a else d
ref, rec = arg('--ref', job / 'ref.mp4'), arg('--rec', job / 'recriacao.mp4')
motor = arg('--motor', Path(__file__).resolve().parents[1] / 'motor-base')
out = job / 'revisao'; (out / 'folhas').mkdir(parents=True, exist_ok=True)
spec = json.loads((job / 'spec.json').read_text(encoding='utf-8')); D = spec['duration']; prob = []

# 1) elementos cortando (DOM do motor)
from playwright.sync_api import sync_playwright
for s in spec['scenes']:
    for c in [s]:
        for k in ('src', 'src0'):
            if k in c and '://' not in c[k] and (job / c[k]).exists(): c[k] = (job / c[k]).as_uri()
JS = """() => { const R = []; const vis = e => { for (let x = e; x && x.id !== 'st'; x = x.parentElement) { const c = getComputedStyle(x); if (c.display === 'none' || +c.opacity < .6 || c.visibility === 'hidden') return false; } return true; };
  document.querySelectorAll('.wd,.glass,.icon,.nota,.ph,.win,.cd,.pw,.bl,.b1,.b2,.tp,.big,.pl1,.pl2,.papel').forEach(e => { if (!vis(e)) return; const r = e.getBoundingClientRect();
    if (r.width < 4 || r.width * r.height > 1920 * 1080 * .55) return; const cut = r.left < -2 || r.top < -2 || r.right > 1922 || r.bottom > 1082; const near = r.left < 30 || r.right > 1890 || r.top < 20 || r.bottom > 1060;
    if ((cut || near) && r.right > 0 && r.left < 1920 && r.bottom > 0 && r.top < 1080) R.push([e.className.split(' ')[0], (e.textContent || '').trim().slice(0, 30), Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom), cut]); }); return R; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME', r'C:\Program Files\Google\Chrome\Application\chrome.exe'), args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}); pg.add_init_script('window.SPEC=' + json.dumps(spec))
    pg.goto((motor / 'engine.html').as_uri()); pg.wait_for_function('window.__ready===true', timeout=60000)
    visto = {}
    for i in range(int(D * 10)):
        t = i / 10; sc = next((s for s in spec['scenes'] if s['t0'] <= t < s['t1']), None)
        if not sc or t - sc['t0'] < .35 or sc['t1'] - t < .25: continue  # transições ficam fora
        pg.evaluate(f'renderAt({t})')
        for cl, tx, x0, y0, x1, y1, cut in pg.evaluate(JS):
            k = (cl, tx, cut)
            if k in visto and t - visto[k][1] <= .11: visto[k][1] = t; continue
            visto[k] = [t, t, x0, y0, x1, y1]
    b.close()
for (cl, tx, cut), (t0, t1, x0, y0, x1, y1) in visto.items():
    if t1 - t0 >= .2: prob.append((t0, 'ELEMENTO CORTANDO' if cut else 'ENCOSTADO NA BORDA', f'{cl} "{tx}" em x{x0}–{x1} y{y0}–{y1}, de {t0:.1f} a {t1:.1f}s'))

# 2) falta animação: recriação parada enquanto a referência mexe
def mov(p):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-vf', 'fps=10,scale=96:54', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'])
    F = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96).astype(float); return np.r_[0, np.abs(np.diff(F, axis=0)).mean((1, 2))]
mr, mv = mov(ref), mov(rec); n = min(len(mr), len(mv))
for i in range(0, n - 10, 5):
    if mr[i:i + 10].mean() > 1.5 and mv[i:i + 10].mean() < .35 * mr[i:i + 10].mean():
        prob.append((i / 10, 'FALTA ANIMAÇÃO', f'referência se move ({mr[i:i + 10].mean():.1f}) e a recriação quase parada ({mv[i:i + 10].mean():.1f}) em {i / 10:.1f}–{i / 10 + 1:.1f}s'))

# 3) câmera com rigor
cr = job / 'camera' / 'camera.json'
if cr.exists():
    subprocess.run([sys.executable, str(Path(__file__).parent / 'camera.py'), str(rec), str(out / 'camera_rec')], check=True, capture_output=True)
    def passos(p):
        J = json.load(open(p)); Q = [np.vstack([np.array(q).reshape(2, 3), [0, 0, 1]]) for q in J['quadros']]
        M = [b @ np.linalg.inv(a) for a, b in zip(Q, Q[1:])]; return np.array([np.hypot(m[0, 0], m[1, 0]) - 1 for m in M]) * 100, np.array([m[0, 2] for m in M]), np.array([m[1, 2] for m in M]), J['fps']
    zr, xr, yr, fps = passos(cr); zv, xv, yv, _ = passos(out / 'camera_rec' / 'camera.json'); w = int(fps / 2); ok = tot = 0
    bate = lambda r, v, lim: abs(r) < lim or (np.sign(r) == np.sign(v) and .5 <= abs(v) / abs(r) <= 2)
    for i in range(0, min(len(zr), len(zv)) - w, w):
        a_, b_, c_, d_, e_, f_ = zr[i:i + w].sum(), zv[i:i + w].sum(), xr[i:i + w].sum(), xv[i:i + w].sum(), yr[i:i + w].sum(), yv[i:i + w].sum()
        if abs(a_) < 3 and abs(c_) < 60 and abs(e_) < 60: continue
        tot += 1
        if bate(a_, b_, 3) and bate(c_, d_, 60) and bate(e_, f_, 60): ok += 1
        else: prob.append((i / fps, 'CÂMERA DIFERENTE', f'ref zoom {a_:+.0f}% pan {c_:+.0f}/{e_:+.0f}px · rec zoom {b_:+.0f}% pan {d_:+.0f}/{f_:+.0f}px'))
    cam = f'Câmera: {ok}/{tot} movimentos iguais (mesmo sentido e intensidade entre 0,5x e 2x).'
else: cam = 'Câmera: sem JOB/camera/camera.json — rode camera.py na referência.'

# 4) folhas por segundo
def quadro(p, t):
    img = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', str(p), '-frames:v', '1', '-vf', 'scale=320:180', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.frombytes('RGB', (320, 180), img) if len(img) == 320 * 180 * 3 else Image.new('RGB', (320, 180))
for sgd in range(int(D)):
    ts = [sgd + k / 6 for k in range(6)]; F = Image.new('RGB', (6 * 320, 2 * 180 + 22), (15, 15, 15)); d = ImageDraw.Draw(F)
    for j, t in enumerate(ts): F.paste(quadro(ref, t), (j * 320, 22)); F.paste(quadro(rec, t), (j * 320, 202))
    erros = [x for x in prob if sgd <= x[0] < sgd + 1]
    d.text((6, 5), f'{sgd}-{sgd + 1}s  em cima: referência  embaixo: recriação  ' + (' | '.join(sorted({e[1] for e in erros})) or 'sem alerta automático'), fill=(255, 210, 80))
    F.save(out / 'folhas' / f's{sgd:02d}.jpg', quality=82)
prob.sort(); tipos = {}
for p_ in prob: tipos[p_[1]] = tipos.get(p_[1], 0) + 1
md = ['# Revisão quadro a quadro', cam, '', '**Problemas automáticos:** ' + (', '.join(f'{k}: {v}' for k, v in tipos.items()) or 'nenhum'), '',
      '| s | tipo | detalhe |', '|---|---|---|', *[f'| {t:.1f} | {k} | {d_} |' for t, k, d_ in prob], '',
      '## Revisão humana/multimodal (obrigatória)', 'Abra **todas** as folhas em `folhas/` (uma por segundo) e anote, por segundo, o que falta: animação, detalhe de interface, texto, cor, tempo. Os alertas automáticos não substituem essa leitura.',
      '', '| s | o revisor viu | correção |', '|---|---|---|', *[f'| {k} |  |  |' for k in range(int(D))]]
(out / 'REVISAO.md').write_text('\n'.join(md), encoding='utf-8')
print(cam, '·', ', '.join(f'{k}: {v}' for k, v in tipos.items()), '->', out / 'REVISAO.md')
