"""Passo 4: vídeo renderizado + voz + trilha + SFX -> MP4 final.
Uso: python mixar.py PASTA_JOB video_mudo.mp4 final.mp4 [--trilha musica.mp3] [--sfx PASTA_SFX]
PASTA_SFX precisa ter whoosh.wav e pop.wav (veja SKILL.md: onde baixar). Sem trilha/SFX sai só a voz."""
import json, subprocess, sys
from pathlib import Path

job, vid, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
a = sys.argv[4:]
trilha = a[a.index('--trilha') + 1] if '--trilha' in a else None
sfxdir = Path(a[a.index('--sfx') + 1]) if '--sfx' in a else None
D = json.load(open(job / 'palavras.json', encoding='utf-8'))['duracao']
ins, f, n = ['-i', vid, '-i', str(job / 'voz.mp4')], ['[1:a]volume=1.5,asplit[v][vk]'], ['[v]']
k = 2
if trilha:  # trilha baixa (0,08) e ainda abaixa sozinha quando há fala
    ins += ['-stream_loop', '-1', '-i', trilha]
    f.append(f'[{k}:a]atrim=0:{D},volume=0.08,afade=t=in:d=0.6,afade=t=out:st={max(0, D-1.2)}:d=1.2[m];[m][vk]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=350[md]')
    n.append('[md]'); k += 1
else: f.append('[vk]anullsink')
if sfxdir:
    for i, (nome, t) in enumerate(json.load(open(job / 'sfx.json'))):
        ins += ['-i', str(sfxdir / f'{nome}.wav')]
        vol, adi = (0.3, 0.12) if nome == 'whoosh' else (0.4, 0)
        f.append(f'[{k}:a]volume={vol},adelay={int(max(0, t - adi) * 1000)}:all=1[s{i}]'); n.append(f'[s{i}]'); k += 1
f.append(''.join(n) + f'amix=inputs={len(n)}:normalize=0:duration=first,alimiter=limit=0.95[a]')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '0:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
print('ok', out)
