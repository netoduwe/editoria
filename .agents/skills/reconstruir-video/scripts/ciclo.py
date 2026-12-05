"""Ciclo automático render → revisão → ajuste, até zerar alertas ou acabar as rodadas.
Aplica a câmera medida da referência em cada cena ("camRef") e calibra a intensidade sozinho:
 - cena com ELEMENTO CORTANDO → intensidade cai pela metade;
 - cena com FALTA ANIMAÇÃO ou CÂMERA DIFERENTE (e sem corte) → intensidade sobe (até 1).
Cenas com câmera própria declarada ("camRef": false no plano) não são mexidas.
Uso: python ciclo.py JOB [--rodadas 3] [--motor PASTA_MOTOR]   (precisa de JOB/plano.json, JOB/palavras.json, JOB/ref.mp4, JOB/camera/camera.json)
Saída: JOB/recriacao.mp4 (melhor rodada), JOB/revisao/REVISAO.md e JOB/ciclo.md (histórico das rodadas)."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
job = Path(sys.argv[1]).resolve(); a = sys.argv[2:]
R = int(a[a.index('--rodadas') + 1]) if '--rodadas' in a else 3
aqui = Path(__file__).resolve().parent
motor = Path(a[a.index('--motor') + 1]).resolve() if '--motor' in a else aqui.parent / 'motor-base'
env = dict(os.environ, CHROME=os.environ.get('CHROME', r'C:\Program Files\Google\Chrome\Application\chrome.exe'))
run = lambda *c: subprocess.run([sys.executable, *map(str, c)], check=True, env=env, capture_output=True, text=True, encoding='utf-8').stdout
plano_p = job / 'plano.json'; hist = ['# Ciclo automático', '', '| rodada | alertas | câmera igual | cortando | falta animação |', '|---|---|---|---|---|']
melhor = None
for r in range(1, R + 1):
    plano = json.loads(plano_p.read_text(encoding='utf-8'))
    for c in plano['cenas']:
        if 'camRef' not in c: c['camRef'] = .5          # primeira rodada: meia intensidade em todas
    plano_p.write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding='utf-8')
    run(aqui / 'montar_spec.py', job)
    run(motor / 'render.py', job / 'spec.json', job / f'ciclo_r{r}.mp4', '--audio', job / 'ref.mp4')
    run(aqui / 'revisar.py', job, '--ref', job / 'ref.mp4', '--rec', job / f'ciclo_r{r}.mp4', '--motor', motor)
    rv = (job / 'revisao' / 'REVISAO.md').read_text(encoding='utf-8')
    cam = re.search(r'Câmera: (\d+)/(\d+)', rv); ok, tot = (int(cam[1]), int(cam[2])) if cam else (0, 0)
    linhas = re.findall(r'^\| ([\d.]+) \| ([A-ZÇÃÂÉÊÍÓÚ ]+) \|', rv, re.M)
    corte = sum(1 for _, k in linhas if 'CORTANDO' in k); anim = sum(1 for _, k in linhas if 'ANIMAÇÃO' in k)
    nota = len(linhas); hist.append(f'| {r} | {nota} | {ok}/{tot} | {corte} | {anim} |')
    if melhor is None or nota < melhor[0]: melhor = (nota, r); shutil.copy(job / f'ciclo_r{r}.mp4', job / 'recriacao.mp4'); shutil.copy(job / 'revisao' / 'REVISAO.md', job / 'revisao' / 'REVISAO_melhor.md')
    if nota == 0: break
    spec = json.loads((job / 'spec.json').read_text(encoding='utf-8'))
    for i, s in enumerate(spec['scenes']):
        c = plano['cenas'][i]
        if c.get('camRef') is False: continue
        ks = {k for t, k in linhas if s['t0'] <= float(t) < s['t1']}
        if any('CORTANDO' in k for k in ks): c['camRef'] = round(max(.1, c['camRef'] / 2), 2)
        elif any('ANIMAÇÃO' in k or 'CÂMERA' in k for k in ks): c['camRef'] = round(min(1, c['camRef'] + .25), 2)
    plano_p.write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding='utf-8')
hist += ['', f'Melhor rodada: {melhor[1]} ({melhor[0]} alertas) → recriacao.mp4 e revisao/REVISAO_melhor.md.',
         'O que sobrar precisa de cena nova ou de clipe (tipo "clipe") e da revisão visual das folhas por segundo.']
(job / 'ciclo.md').write_text('\n'.join(hist), encoding='utf-8'); print('\n'.join(hist))
