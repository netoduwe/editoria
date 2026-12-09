"""palavras.json + plano.json -> spec.json (16:9, 30 fps). Cada cena começa na sua "frase" e vai até a próxima.
Uso: python montar_spec.py PASTA_JOB"""
import json, re, sys, unicodedata
from pathlib import Path

job = Path(sys.argv[1])
P = json.load(open(job / 'palavras.json', encoding='utf-8')); plano = json.load(open(job / 'plano.json', encoding='utf-8'))
fix = plano.get('correcoes', {}); D = plano.get('duracao', P['duracao'])
W = [(fix.get(w, w), s) for w, s, _ in P['palavras']]
norm = lambda x: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', x.lower()).encode('ascii', 'ignore').decode())
N = [norm(w) for w, _ in W]
HL = {norm(k): v for k, v in plano.get('destaques', {}).items()}   # palavra -> "laranja" | "serif" | "risca"

def achar(frase, de=0):
    a = [norm(x) for x in frase.split() if norm(x)]
    for i in range(de, len(N)):
        if N[i:i + len(a)] == a: return i
    sys.exit(f'Frase não encontrada: "{frase}". Copie de palavras.json.')

idx = [achar(c['frase']) for c in plano['cenas']]
if idx != sorted(idx): sys.exit('As cenas do plano precisam estar na ordem da fala.')
ini = [0.0] + [round(W[i][1] - .08, 2) for i in idx[1:]]
cenas = []
for k, c in enumerate(plano['cenas']):
    t0, t1 = ini[k], (ini[k + 1] if k + 1 < len(idx) else D)
    s = {x: y for x, y in c.items() if x != 'frase'}
    s.update(type=c.get('tipo', 'titulo'), t0=t0, t1=t1)
    s['w'] = [[w, max(round(st - .05, 2), t0), HL.get(norm(w), '')] for w, st in W if t0 - .05 <= st < t1 - .05]
    if isinstance(s.get('quebra'), str):
        q = norm(s['quebra'].split()[0]); s['quebra'] = next(i for i, w in enumerate(s['w']) if norm(w[0]) == q)
    for n in s.get('notas', []): n['t'] = max(t0, round(W[achar(n['frase'], idx[k])][1] - .05, 2))
    cenas.append(s)
cam = json.load(open(job / 'camera' / 'camera.json')) if (job / 'camera' / 'camera.json').exists() else None
json.dump({'duration': D, 'fps': 30, 'scenes': cenas, 'camera': cam}, open(job / 'spec.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for c in cenas: print(f"{c['t0']:6.2f}-{c['t1']:6.2f} {c['type']:8} {' '.join(w[0] for w in c['w'])[:80]}")
