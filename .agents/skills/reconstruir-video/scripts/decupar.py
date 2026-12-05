"""Passo 0 obrigatório: divide a referência INTEIRA em planos e gera, para cada plano, uma folha densa de quadros
(com número do quadro e segundo) + uma ficha vazia. Nenhum segundo do vídeo fica sem folha e sem ficha.
Uso: python decupar.py ref.mp4 PASTA_SAIDA [--max 2.0] [--passo 4]
Saída: PASTA/planos/pNN.jpg, PASTA/fichas.json (uma ficha por plano, a preencher), PASTA/INDICE.md"""
import json, subprocess, sys, re
from pathlib import Path
from PIL import Image, ImageDraw

ref, out = sys.argv[1], Path(sys.argv[2]); a = sys.argv[3:]
MAX = float(a[a.index('--max') + 1]) if '--max' in a else 2.0      # plano longo é quebrado em pedaços de no máx. 2 s
PASSO = int(a[a.index('--passo') + 1]) if '--passo' in a else 4    # 1 quadro a cada 4 (≈7,5/s a 30 fps)
(out / 'planos').mkdir(parents=True, exist_ok=True)
pr = lambda k: subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', k, '-of', 'csv=p=0', ref]).decode().strip()
fps = eval(pr('stream=r_frame_rate')); dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', ref]).decode())
# cortes: troca de cena (limiar baixo, pega também chicotes e mergulhos)
log = subprocess.run(['ffmpeg', '-i', ref, '-vf', "select='gt(scene,0.18)',showinfo", '-f', 'null', '-'], capture_output=True, text=True).stderr
cortes = sorted({round(float(x), 3) for x in re.findall(r'pts_time:([\d.]+)', log)})
bordas = [0.0]
for c in cortes + [dur]:
    while c - bordas[-1] > MAX: bordas.append(round(bordas[-1] + MAX, 3))
    if c - bordas[-1] >= .25: bordas.append(c)
if bordas[-1] < dur: bordas.append(dur)
# quadros densos uma vez só
tmp = out / '_q'; tmp.mkdir(exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ref, '-vf', f"select='not(mod(n\\,{PASSO}))',scale=360:-2", '-vsync', '0', '-frame_pts', '1', str(tmp / '%05d.jpg')], check=True)
qs = sorted(tmp.glob('*.jpg'), key=lambda p: int(p.stem))
fichas, ind = [], ['# Índice de planos', f'Referência: `{ref}` · {dur:.2f} s · {fps:.3f} fps · {len(bordas) - 1} planos', '',
                   '| plano | início | fim | folha | ficha preenchida |', '|---|---|---|---|---|']
for i in range(len(bordas) - 1):
    t0, t1 = bordas[i], bordas[i + 1]
    sel = [q for q in qs if t0 <= int(q.stem) / fps < t1]
    if not sel: continue
    w, h = Image.open(sel[0]).size; col = 6; lin = (len(sel) + col - 1) // col
    F = Image.new('RGB', (col * w, lin * (h + 22)), (20, 20, 20)); d = ImageDraw.Draw(F)
    for k, q in enumerate(sel):
        x, y = (k % col) * w, (k // col) * (h + 22); n = int(q.stem)
        F.paste(Image.open(q), (x, y + 22)); d.text((x + 6, y + 5), f'f{n} · {n / fps:.3f}s', fill=(240, 240, 240))
    nome = f'p{i + 1:02d}.jpg'; F.save(out / 'planos' / nome, quality=85)
    fichas.append({'plano': i + 1, 'ini': t0, 'fim': t1, 'folha': f'planos/{nome}', 'fala': '', 'cenario': '', 'camadas': [],
                   'camera': [], 'texto': [], 'transicao_entrada': {}, 'transicao_saida': {}, 'detalhes': [], 'assets': [], 'feito': False})
    ind.append(f'| {i + 1} | {t0:.2f} | {t1:.2f} | planos/{nome} | ☐ |')
for q in qs: q.unlink()
tmp.rmdir()
json.dump(fichas, open(out / 'fichas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
(out / 'INDICE.md').write_text('\n'.join(ind) + '\n\nRegra: só se recria quando TODAS as fichas tiverem "feito": true.\n', encoding='utf-8')
print(f'{len(fichas)} planos cobrindo 0–{dur:.2f} s ->', out)
