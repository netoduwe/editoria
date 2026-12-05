"""Etapa 1: baixa (ou copia) a referência e extrai a fala palavra a palavra.
Uso: python preparar.py LINK_OU_ARQUIVO PASTA_JOB
Saída: JOB/ref.mp4, JOB/palavras.json ({duracao, palavras:[[palavra, ini, fim]]}), JOB/info.txt"""
import json, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np
src, job = sys.argv[1], Path(sys.argv[2]); job.mkdir(parents=True, exist_ok=True); ref = job / 'ref.mp4'
if src.startswith('http'): subprocess.run(['yt-dlp', '-q', '--no-warnings', '-f', 'bv*+ba/b', '--merge-output-format', 'mp4', '-o', str(ref), src], check=True)
else: shutil.copy(src, ref)
info = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'default=nw=1', str(ref)]).decode()
(job / 'info.txt').write_text(info, encoding='utf-8'); print(info)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ref), '-ac', '1', '-ar', '16000', str(job / 'a.wav')], check=True)
from faster_whisper import WhisperModel
with wave.open(str(job / 'a.wav')) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(a, word_timestamps=True, vad_filter=True)
P = [[x.word.strip(), round(x.start, 2), round(x.end, 2)] for s in segs for x in s.words]
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(ref)]))
json.dump({'duracao': round(dur, 2), 'palavras': P}, open(job / 'palavras.json', 'w', encoding='utf-8'), ensure_ascii=False)
(job / 'a.wav').unlink(); print(len(P), 'palavras ->', job / 'palavras.json')
