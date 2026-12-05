"""Pré-preenche as fichas da decupagem com tudo que dá para medir sem olhar: fala do plano, cortes,
movimentos de câmera medidos (camera.py) e nível de movimento. O revisor multimodal só completa o visual
(cenário, camadas, texto, detalhes, assets) olhando a folha do plano.
Uso: python pre_fichas.py JOB   (usa JOB/decupagem/fichas.json, JOB/palavras.json e JOB/camera/CAMERA.md)"""
import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
job = Path(sys.argv[1]).resolve()
F = json.loads((job / 'decupagem' / 'fichas.json').read_text(encoding='utf-8'))
P = json.loads((job / 'palavras.json').read_text(encoding='utf-8'))['palavras']
cam = (job / 'camera' / 'CAMERA.md').read_text(encoding='utf-8') if (job / 'camera' / 'CAMERA.md').exists() else ''
mov = [(float(a), float(b), n.strip(), v.strip()) for a, b, n, v in re.findall(r'^\| ([\d.]+) \| ([\d.]+) \| ([^|]+) \| ([^|]+) \|', cam, re.M)]
cortes = [float(x) for x in re.findall(r'[\d.]+', cam.split('## Cortes (s)')[1].split('##')[0])] if '## Cortes' in cam else []
for f in F:
    f['fala'] = ' '.join(w for w, s, _ in P if f['ini'] <= s < f['fim'])
    f['camera'] = [{'ini': a, 'fim': b, 'movimento': n, 'total': v} for a, b, n, v in mov if a < f['fim'] and b > f['ini']]
    f['cortes'] = [c for c in cortes if f['ini'] <= c < f['fim']]
    f['pendente_visual'] = ['cenario', 'camadas', 'texto (entrada/vida/saída)', 'transicao_entrada', 'transicao_saida', 'detalhes', 'assets']
(job / 'decupagem' / 'fichas.json').write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(F), 'fichas pré-preenchidas com fala, cortes e câmera; falta só o visual em cada uma.')
