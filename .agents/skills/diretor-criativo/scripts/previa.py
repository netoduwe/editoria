"""Prévia antes de animar: renderiza no motor de verdade 3 quadros por plano (entrada, meio, saída) numa folha de storyboard
e uma prévia animada leve (12 fps, meia resolução) para aprovar composição, câmera e transições.
Uso: python previa.py PASTA_JOB [--motor CAMINHO/motor-base]
Precisa de JOB/spec.json (gerado pelo montar_spec.py da skill reconstruir-video) e, opcionalmente, JOB/voz.mp4 ou JOB/ref.mp4 para o áudio."""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

job = Path(sys.argv[1]).resolve(); a = sys.argv[2:]
motor = Path(a[a.index('--motor') + 1]) if '--motor' in a else Path(__file__).resolve().parents[2] / 'reconstruir-video' / 'motor-base'
spec = json.loads((job / 'spec.json').read_text(encoding='utf-8')); out = job / 'previa'; out.mkdir(exist_ok=True)
ts = []
for s in spec['scenes']:
    d = s['t1'] - s['t0']; ts += [round(s['t0'] + min(.3, d * .2), 2), round(s['t0'] + d / 2, 2), round(s['t1'] - min(.2, d * .1), 2)]
env = dict(os.environ, CHROME=os.environ.get('CHROME', r'C:\Program Files\Google\Chrome\Application\chrome.exe'))
subprocess.run([sys.executable, str(motor / 'render.py'), str(job / 'spec.json'), str(out / 'x.mp4'), '--stills', ','.join(map(str, ts))], check=True, env=env)
W, H, col = 480, 270, 3
F = Image.new('RGB', (col * W, len(spec['scenes']) * (H + 26)), (18, 18, 18)); d = ImageDraw.Draw(F)
for i, s in enumerate(spec['scenes']):
    y = i * (H + 26); txt = ' '.join(w[0] for w in s.get('w', []))[:70]
    d.text((8, y + 6), f"PLANO {i + 1:02d} · {s['t0']:.2f}–{s['t1']:.2f}s · {s['type']} · {txt}", fill=(255, 220, 90))
    for k in range(3):
        p = out / f'still_{ts[i * 3 + k]}.jpg'
        if p.exists(): F.paste(Image.open(p).resize((W, H)), (k * W, y + 26)); p.unlink()
F.save(out / 'storyboard.jpg', quality=88)
spec2 = dict(spec, fps=12)
audio = next((str(job / n) for n in ('voz.mp4', 'ref.mp4') if (job / n).exists()), None)
(job / 'spec_previa.json').write_text(json.dumps(spec2, ensure_ascii=False), encoding='utf-8')
cmd = [sys.executable, str(motor / 'render.py'), str(job / 'spec_previa.json'), str(out / 'previa_12fps.mp4')] + (['--audio', audio] if audio else [])
subprocess.run(cmd, check=True, env=env); (job / 'spec_previa.json').unlink()
print('storyboard:', out / 'storyboard.jpg', '| prévia:', out / 'previa_12fps.mp4')
