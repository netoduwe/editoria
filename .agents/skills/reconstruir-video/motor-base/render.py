"""Renderiza engine.html a partir de um spec.json.
Uso: python render.py spec.json saida.mp4 [--stills 1,5,9] [--audio arquivo]
Tempo controlado por quadro (window.__T); vídeos dentro da cena são buscados por seek."""
import json, os, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

spec_p, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
args = sys.argv[3:]
spec = json.loads(spec_p.read_text(encoding='utf-8'))
base = spec_p.parent
for s in spec['scenes']:  # caminhos relativos ao spec -> file URL
    for c in [s, s.get('card') or {}]:
        for k in ('src', 'src0', 'img', 'pasta'):
            if k in c and '://' not in c[k] and (base / c[k]).exists():
                c[k] = (base / c[k]).resolve().as_uri()
fps = spec.get('fps', 30)
eng = (Path(__file__).parent / 'engine.html').resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME'), args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.on('pageerror', lambda e: print('PAGE ERROR', e))
    pg.add_init_script('window.SPEC=' + json.dumps(spec))
    pg.goto(eng); pg.wait_for_function('window.__ready===true', timeout=60000)
    if '--stills' in args:
        for t in args[args.index('--stills') + 1].split(','):
            pg.evaluate(f'renderAt({t})'); pg.screenshot(path=str(out.parent / f'still_{t}.jpg'), quality=85, type='jpeg')
        sys.exit()
    audio = args[args.index('--audio') + 1] if '--audio' in args else None
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-i', '-']
    if audio: cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    ff = subprocess.Popen(cmd + ['-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(fps), str(out)], stdin=subprocess.PIPE)
    n = round(spec['duration'] * fps)
    for i in range(n):
        pg.evaluate(f'renderAt({i / fps})')
        ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
        if i % 100 == 0: print(f'{i}/{n}', flush=True)
    ff.stdin.close(); ff.wait(); b.close()
print('ok', out)
