"""Mede a câmera da referência QUADRO A QUADRO (fluxo óptico): zoom, scroll/pan, rotação e cortes.
Pega o que folha de quadros não mostra: zoom durante a digitação, scroll lateral, push lento, chicote.
Uso: python camera.py ref.mp4 PASTA_SAIDA
Saída: camera.json (matriz acumulada por quadro desde o último corte, em px de 1920 de largura; o motor aplica com "camRef"),
       CAMERA.md (lista de movimentos com segundo de início/fim e intensidade) e camera.png (curvas)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, cv2

ref, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
W, H = 480, 270; K = 1920 / W
fps = eval(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', ref]).decode().strip().split(',')[0].split()[0])
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', ref, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'])
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
acc = np.eye(3); mats, cortes, passos = [acc[:2].copy()], [0.0], [(1, 0, 0, 0)]
for i in range(1, len(F)):
    a, b = F[i - 1], F[i]; corte = False; M = None
    if np.abs(a.astype(int) - b.astype(int)).mean() > 40: corte = True
    else:
        p0 = cv2.goodFeaturesToTrack(a, 300, .01, 6)
        if p0 is not None and len(p0) > 12:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None)
            ok = st.ravel() == 1
            if ok.sum() > 12:
                M, inl = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=2)
                if M is None or inl.sum() < .4 * ok.sum(): corte = M is None
        if M is None and not corte: M = np.array([[1, 0, 0], [0, 1, 0]], float)
    if corte:
        acc = np.eye(3); cortes.append(round(i / fps, 3)); passos.append((1, 0, 0, 0))
    else:
        s = float(np.hypot(M[0, 0], M[1, 0])); r = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
        passos.append((s, M[0, 2] * K, M[1, 2] * K, r))
        acc = np.vstack([M, [0, 0, 1]]) @ acc
    m = acc[:2].copy(); m[:, 2] *= K; mats.append(m)
json.dump({'fps': fps, 'largura': 1920, 'cortes': cortes, 'quadros': [[round(v, 5) for v in m.ravel()] for m in mats]}, open(out / 'camera.json', 'w'))
# resumo de movimentos (segmentos contínuos com zoom/pan/rotação acima do limiar)
P = np.array(passos); zoom = (P[:, 0] - 1) * 100; px = P[:, 1]; py = P[:, 2]; rot = P[:, 3]
def seg(sinal, lim, nome_pos, nome_neg):
    o, i, n = [], 0, len(sinal)
    while i < n:
        if abs(sinal[i]) > lim:
            j = i; sg = np.sign(sinal[i])
            while j < n and abs(sinal[j]) > lim * .5 and np.sign(sinal[j]) == sg: j += 1
            if j - i >= 3: o.append((i / fps, j / fps, nome_pos if sg > 0 else nome_neg, float(np.sum(sinal[i:j]))))
            i = j
        else: i += 1
    return o
mov = seg(zoom, .25, 'zoom in', 'zoom out') + seg(px, 3, 'pan → (conteúdo vai p/ direita)', 'pan ← (conteúdo vai p/ esquerda)') + \
      seg(py, 3, 'pan ↓', 'pan ↑') + seg(rot, .08, 'rotação horária', 'rotação anti-horária')
mov.sort()
md = ['# Câmera medida quadro a quadro', f'{len(F)} quadros · {fps:.3f} fps · {len(cortes) - 1} cortes', '',
      '## Cortes (s)', ', '.join(f'{c:.2f}' for c in cortes[1:]), '', '## Movimentos', '| início | fim | movimento | total |', '|---|---|---|---|']
md += [f'| {a:.2f} | {b:.2f} | {n} | {v:+.1f}{"%" if "zoom" in n else "°" if "rot" in n else " px"} |' for a, b, n, v in mov]
(out / 'CAMERA.md').write_text('\n'.join(md), encoding='utf-8')
# gráfico
G = np.full((360, len(F)), 255, np.uint8); G = cv2.cvtColor(G, cv2.COLOR_GRAY2BGR)
for k, (sig, cor, esc) in enumerate([(zoom, (0, 0, 220), 20), (px, (200, 0, 0), 2), (py, (0, 150, 0), 2)]):
    y0 = 60 + k * 120
    for i in range(1, len(F)): cv2.line(G, (i - 1, int(y0 - np.clip(sig[i - 1] * esc, -55, 55))), (i, int(y0 - np.clip(sig[i] * esc, -55, 55))), cor, 1)
for c in cortes[1:]: cv2.line(G, (int(c * fps), 0), (int(c * fps), 359), (180, 180, 180), 1)
cv2.imwrite(str(out / 'camera.png'), cv2.resize(G, (max(1200, len(F)), 360)))
print(len(mov), 'movimentos ·', len(cortes) - 1, 'cortes ->', out / 'CAMERA.md')
