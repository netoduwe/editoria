"""Passo 1: bruto -> voz.mp4 (só as tomadas boas, sem pausas, 6% mais rápido) + palavras.json.
Uso:
  python cortar.py BRUTO.mov PASTA_JOB --transcrever          # só transcreve o bruto (para escolher tomadas)
  python cortar.py BRUTO.mov PASTA_JOB --trechos "0.1-1.95,26.15-28.85,..."
Sem --trechos usa o bruto inteiro. Requer ffmpeg, faster-whisper e numpy."""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

SIL_MIN, MARGEM, VEL = 0.30, 0.10, 1.06  # pausa mínima cortada (s), margem nas bordas (s), aceleração
# shortcut: corte por energia; pausas < 0,3 s ficam. Mais agressivo come sílabas (testado).

def ff(*a): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *a], check=True)

def audio(f, job):
    w = job / 't.wav'; ff('-i', str(f), '-ac', '1', '-ar', '16000', str(w))
    return np.frombuffer(wave.open(str(w)).readframes(10**10), np.int16).astype(np.float32) / 32768

_M = None
def transcrever(a):
    global _M
    _M = _M or WhisperModel('small', device='cpu', compute_type='int8')
    s, _ = _M.transcribe(a, word_timestamps=True, language='pt', vad_filter=True, condition_on_previous_text=False)
    return [g for g in s]

bruto, job = Path(sys.argv[1]), Path(sys.argv[2]); job.mkdir(parents=True, exist_ok=True)
args = sys.argv[3:]
if '--transcrever' in args:
    for g in transcrever(audio(bruto, job)):
        print(f'[{g.start:6.2f}-{g.end:6.2f}] {g.text.strip()}')
    sys.exit()

# 1) junta as tomadas escolhidas
tr = args[args.index('--trechos') + 1] if '--trechos' in args else None
base = job / 'base.mp4'
if tr:
    rs = [tuple(map(float, x.split('-'))) for x in tr.split(',')]
    f = ''.join(f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}];' for i, (a, b) in enumerate(rs))
    f += ''.join(f'[v{i}][a{i}]' for i in range(len(rs))) + f'concat=n={len(rs)}:v=1:a=1[v][a]'
    ff('-i', str(bruto), '-filter_complex', f, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-c:a', 'aac', '-ar', '48000', str(base))
else:
    ff('-i', str(bruto), '-vf', 'fps=30', '-c:v', 'libx264', '-crf', '16', '-c:a', 'aac', '-ar', '48000', str(base))

# 2) corta pausas e acelera
a = audio(base, job); fr = 320
e = np.sqrt(np.convolve(a**2, np.ones(fr) / fr, 'same'))[::fr]; sil = e < np.percentile(e, 20) * 1.3
cuts, i = [], 0
while i < len(sil):
    j = i
    while j < len(sil) and sil[j] == sil[i]: j += 1
    if sil[i] and (j - i) * .02 > SIL_MIN: cuts.append((i * .02 + MARGEM, j * .02 - MARGEM))
    i = j
D, keep, p = len(a) / 16000, [], 0
for c0, c1 in cuts:
    if c0 > p: keep.append((p, c0))
    p = c1
keep.append((p, D))
f = ''.join(f'[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,areverse,afade=t=in:d=0.012,areverse[a{i}];' for i, (a, b) in enumerate(keep))
f += ''.join(f'[v{i}][a{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=1:a=1[cv][ca];[cv]setpts=PTS/{VEL},fps=30[v];[ca]atempo={VEL}[a]'
(job / 'corte.txt').write_text(f)
ff('-i', str(base), '-filter_complex_script', str(job / 'corte.txt'), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-c:a', 'aac', '-ar', '48000', str(job / 'voz.mp4'))

# 3) transcreve a voz final (tempos que o spec usa)
a = audio(job / 'voz.mp4', job)
W = [[x.word.strip(), round(x.start, 2), round(x.end, 2)] for g in transcrever(a) for x in g.words]
json.dump({'duracao': round(len(a) / 16000, 2), 'palavras': W}, open(job / 'palavras.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(f'ok voz.mp4 {len(a)/16000:.1f}s, {len(W)} palavras. Confira palavras.json: frase faltando = pausa cortada demais.')
print(' '.join(f'{w}@{s}' for w, s, _ in W))
