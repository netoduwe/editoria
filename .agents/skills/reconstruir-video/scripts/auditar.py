"""Passo final obrigatório: compara recriação x referência no vídeo INTEIRO, janela a janela, e reprova as janelas que divergem.
Mede a cada 0,5 s: cor (diferença média), estrutura (bordas) e movimento (quanto a imagem muda entre quadros = zoom/transição).
Uso: python auditar.py ref.mp4 recriacao.mp4 PASTA_SAIDA [--limite 0.35]
Saída: PASTA/RELATORIO.md (nota por janela, lista das reprovadas) e PASTA/reprovadas/jNN.jpg (referência em cima, recriação embaixo, 8 quadros)."""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ref, rec, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); a = sys.argv[4:]
LIM = float(a[a.index('--limite') + 1]) if '--limite' in a else .35
(out / 'reprovadas').mkdir(parents=True, exist_ok=True)
W, H, FPS = 96, 54, 10

def ler(p):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255

A, B = ler(ref), ler(rec); n = min(len(A), len(B)); A, B = A[:n], B[:n]
bordas = lambda X: np.abs(np.diff(X.mean(-1), axis=1))[:, :, :-1] + np.abs(np.diff(X.mean(-1), axis=2))[:, :-1, :]
mov = lambda X: np.r_[0, np.abs(np.diff(X, axis=0)).mean((1, 2, 3))]
cor = np.abs(A - B).mean((1, 2, 3)); est = np.abs(bordas(A) - bordas(B)).mean((1, 2)) * 4; mv = np.abs(mov(A) - mov(B)) * 6
win = FPS // 2; linhas, rep = [], []
for i in range(0, n - win + 1, win):
    s = slice(i, i + win); nota = float(np.clip(cor[s].mean() * 2 + est[s].mean() + mv[s].mean(), 0, 1))
    linhas.append((i / FPS, nota, cor[s].mean(), est[s].mean(), mv[s].mean()))
    if nota > LIM: rep.append(i / FPS)
# agrupa janelas reprovadas vizinhas e gera folha ref x recriação
grupos = []
for t in rep:
    if grupos and t - grupos[-1][1] <= .5 and t + .5 - grupos[-1][0] <= 2: grupos[-1][1] = t + .5
    else: grupos.append([t, t + .5])
for k, (t0, t1) in enumerate(grupos):
    ts = np.linspace(t0, t1, 8, endpoint=False); fr = []
    for p in (ref, rec):
        for t in ts:
            img = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', p, '-frames:v', '1', '-vf', 'scale=320:180', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
            fr.append(Image.frombytes('RGB', (320, 180), img))
    F = Image.new('RGB', (8 * 320, 2 * 180 + 24), (15, 15, 15)); d = ImageDraw.Draw(F)
    for j, im in enumerate(fr): F.paste(im, ((j % 8) * 320, 24 + (j // 8) * 180))
    d.text((8, 5), f'{t0:.1f}–{t1:.1f}s   em cima: referência   embaixo: recriação', fill=(255, 220, 80))
    F.save(out / 'reprovadas' / f'j{k + 1:02d}.jpg', quality=85)
ok = 100 * (1 - len(rep) / max(1, len(linhas)))
md = [f'# Auditoria completa', f'Referência `{ref}` x recriação `{rec}` · {n / FPS:.1f} s · janelas de 0,5 s · limite {LIM}', '',
      f'**Aprovadas: {ok:.0f}% das janelas. Reprovadas: {len(rep)} janelas em {len(grupos)} trechos.**', '',
      '## Trechos reprovados (ver reprovadas/jNN.jpg)', *[f'- j{k + 1:02d}: {g[0]:.1f}–{g[1]:.1f} s' for k, g in enumerate(grupos)], '',
      '## Todas as janelas', '| segundo | nota (0 = igual) | cor | estrutura | movimento | |', '|---|---|---|---|---|---|',
      *[f'| {t:.1f} | {v:.2f} | {c:.2f} | {e:.2f} | {m:.2f} | {"❌" if v > LIM else "✓"} |' for t, v, c, e, m in linhas],
      '', 'Regra: nada vai para o aluno com trecho ❌ sem explicação escrita do porquê (ex.: asset licenciado que não dá para copiar).']
(out / 'RELATORIO.md').write_text('\n'.join(md), encoding='utf-8')
print(f'aprovadas {ok:.0f}% · {len(grupos)} trechos reprovados ->', out / 'RELATORIO.md')
