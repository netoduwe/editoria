"""palavras.json + plano.json -> spec.json. Cada cena do plano começa na sua "frase" e vai até a próxima.
Uso: python montar_spec.py PASTA_JOB"""
import json, re, sys, unicodedata
from pathlib import Path

job = Path(sys.argv[1])
P = json.load(open(job / 'palavras.json', encoding='utf-8')); plano = json.load(open(job / 'plano.json', encoding='utf-8'))
fix = plano.get('correcoes', {}); D = P['duracao']
W = [(fix.get(w, w), s) for w, s, _ in P['palavras']]
norm = lambda x: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', x.lower()).encode('ascii', 'ignore').decode())
N = [norm(w) for w, _ in W]
HL = {norm(k): v for k, v in plano.get('destaques', {}).items()}   # palavra -> "hl" (verde) | "hl2" (azul itálico)
MAXW = plano.get('palavras_por_bloco', 2)

def achar(frase):
    a = [norm(x) for x in frase.split() if norm(x)]
    for i in range(len(N)):
        if N[i:i + len(a)] == a: return i
    sys.exit(f'Frase não encontrada: "{frase}". Copie de palavras.json.')

def blocos(t0, t1):
    out, cur = [], []
    for w, s in W:
        if not (t0 - .05 <= s < t1 - .02): continue
        s = round(max(s - .04, t0), 2)
        if cur and (len(cur) == MAXW or w[:1].isupper()): out.append({'t0': cur[0][1], 'w': cur}); cur = []
        cur.append([w.strip(',.'), s, HL.get(norm(w), '')])
        if w[-1] in '.,?!': out.append({'t0': cur[0][1], 'w': cur}); cur = []
    if cur: out.append({'t0': cur[0][1], 'w': cur})
    if out: out[0]['t0'] = t0; out[0]['w'][0][1] = t0
    return out

cs = sorted(plano['cenas'], key=lambda c: achar(c['frase']))
ini = [0.0] + [round(W[achar(c['frase'])][1] - .06, 2) for c in cs[1:]]
cenas = []
for k, c in enumerate(cs):
    t0, t1 = ini[k], (ini[k + 1] if k + 1 < len(cs) else D)
    s = dict(type=c.get('tipo', 'sky'), t0=t0, t1=t1, src='pessoa.webm', src0='voz.mp4', chunks=blocos(t0, t1),
             estilo=c.get('estilo', 'low'), flash=bool(c.get('flash')))
    if c.get('card'): s['card'] = c['card']; s['cardT'] = t0
    if s['type'] == 'dark' and not c.get('card'): sys.exit(f'cena dark precisa de card: {c["frase"]}')
    cenas.append(s)
json.dump({'duration': D, 'fps': 30, 'scenes': cenas}, open(job / 'spec.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump([['whoosh', s['t0']] for s in cenas[1:] if s['type'] == 'dark' or cenas[cenas.index(s) - 1]['type'] == 'dark'] +
          [['pop', s['t0'] + .05] for s in cenas if s.get('card') and s['type'] == 'sky'], open(job / 'sfx.json', 'w'))
for c in cenas: print(f"{c['t0']:6.2f}-{c['t1']:6.2f} {c['type']:5} {(c.get('card') or {}).get('tipo','-'):7} {' / '.join(' '.join(w[0] for w in b['w']) for b in c['chunks'])[:90]}")
