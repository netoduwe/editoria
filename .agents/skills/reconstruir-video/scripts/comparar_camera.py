"""Compara a câmera medida (camera.py) da referência com a da recriação, em janelas de 0,5 s.
Uso: python comparar_camera.py JOB/camera/camera.json JOB/camera_rec/camera.json
Lista cada movimento da referência (zoom > 3% ou pan > 60 px por 0,5 s) e diz se a recriação faz o mesmo (OK) ou não (FALTA)."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
def passos(p):
    Q = [np.vstack([np.array(q).reshape(2, 3), [0, 0, 1]]) for q in json.load(open(p))['quadros']]
    M = [b @ np.linalg.inv(a) for a, b in zip(Q, Q[1:])]
    return np.array([np.hypot(m[0, 0], m[1, 0]) - 1 for m in M]), np.array([m[0, 2] for m in M]), json.load(open(p))['fps']
zr, xr, fps = passos(sys.argv[1]); zv, xv, _ = passos(sys.argv[2]); n = min(len(zr), len(zv)); w = int(fps / 2); ok = tot = 0; L = []
for i in range(0, n - w, w):
    a, b, c, d = zr[i:i + w].sum() * 100, zv[i:i + w].sum() * 100, xr[i:i + w].sum(), xv[i:i + w].sum()
    if not (abs(a) > 3 or abs(c) > 60): continue
    tot += 1; bate = (np.sign(a) == np.sign(b) and abs(a) > 3 and abs(b) > 1.5) or (np.sign(c) == np.sign(d) and abs(c) > 60 and abs(d) > 25); ok += bate
    L.append(f'| {i / fps:.1f} | zoom {a:+.0f}% · pan {c:+.0f} px | zoom {b:+.0f}% · pan {d:+.0f} px | {"✓" if bate else "❌ FALTA"} |')
print(f'Movimentos de câmera da referência reproduzidos: {ok}/{tot}\n\n| s | referência | recriação | |\n|---|---|---|---|\n' + '\n'.join(L))
