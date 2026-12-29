"""Narração + tempo de cada palavra. Gera som/voz.wav e som/palavras.json.
python -X utf8 voz.py [--voz pt-BR-AntonioNeural] [--ritmo 18] [--pausa 0.22]     voz sintética (o texto vai para o serviço de voz da Microsoft)
python -X utf8 voz.py --audio gravacao.wav                                         sua gravação, lida na ordem do roteiro
roteiro.txt: uma frase por linha. Para prender a frase num horário: inicio|fim|frase"""
import argparse, asyncio, difflib, json, re, subprocess, unicodedata
from pathlib import Path
import numpy as np
SR = 48000; a = argparse.ArgumentParser(); a.add_argument("--voz", default="pt-BR-AntonioNeural"); a.add_argument("--ritmo", type=int, default=18); a.add_argument("--pausa", type=float, default=.22); a.add_argument("--audio"); A = a.parse_args()
F = []
for l in Path("roteiro.txt").read_text(encoding="utf8").strip().splitlines():
    p = l.split("|"); F.append((float(p[0]), float(p[1]), p[2].strip()) if len(p) == 3 else (None, None, l.strip()))
def pcm(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def grava(x, P):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "som/voz.wav"], input=x.astype(np.float32).tobytes(), check=True)
    Path("som/palavras.json").write_text(json.dumps(P, ensure_ascii=False), encoding="utf8")
    for i, f in enumerate(F): q = [p for p in P if p["f"] == i]; print(f"{i:2d}  {q[0]['s']:6.2f} a {q[-1]['e']:6.2f}  " + " ".join(f"{k}:{p['w']}" for k, p in enumerate(q)))
    print(f"voz: {len(x)/SR:.2f} s")

async def tts(txt, ritmo):
    import edge_tts
    c, w, b = edge_tts.Communicate(txt, A.voz, rate=f"{ritmo:+d}%", boundary="WordBoundary"), [], b""
    async for ch in c.stream():
        if ch["type"] == "audio": b += ch["data"]
        elif ch["type"] == "WordBoundary": w.append([ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7])
    return b, w
async def sintetica():
    s = asyncio.Semaphore(4); Path("som/f").mkdir(parents=True, exist_ok=True)
    async def uma(i, ini, fim, txt):
        async with s:
            b, w = await tts(txt, A.ritmo)
            if ini is not None:                                          # ajusta o ritmo para caber no horário pedido
                raz = (w[-1][2] - w[0][1]) * (1 + A.ritmo / 100) / (fim - ini); b, w = await tts(txt, round((min(1.45, max(1, raz * 1.04)) - 1) * 100))
        Path(f"som/f/{i:02d}.mp3").write_bytes(b); return i, w
    pedacos, P, fim = [], [], 0.
    for i, w in sorted(await asyncio.gather(*(uma(i, *f) for i, f in enumerate(F)))):
        x = pcm(f"som/f/{i:02d}.mp3"); keep, p = [], max(0, w[0][1] - .05)
        for u, z in zip(w, w[1:]):                                       # encurta respiros internos longos
            if z[1] - u[2] > .2: keep.append((p, u[2] + .1)); p = z[1] - .08
        keep.append((p, min(len(x) / SR, w[-1][2] + .14)))
        def m(t):
            o = 0
            for u, z in keep:
                if t <= z: return o + max(0, t - u)
                o += z - u
            return o
        seg = []
        for u, z in keep: y = x[int(u * SR):int(z * SR)].copy(); f = min(240, len(y) // 2); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); seg.append(y)
        ini = max(0, max(F[i][0] if F[i][0] is not None else 0, fim + (A.pausa if P else .15)) - .05); pedacos.append((ini, np.concatenate(seg)))
        P += [dict(f=i, w=t, s=round(ini + m(u), 3), e=round(ini + m(z), 3)) for t, u, z in w]; fim = P[-1]["e"]
    y = np.zeros(int((fim + .5) * SR), np.float32)
    for ini, x in pedacos: k = int(ini * SR); x = x[:len(y) - k]; y[k:k + len(x)] += x
    grava(y, P)
def gravada():
    from faster_whisper import WhisperModel
    x = pcm(A.audio); y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", A.audio, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
    s, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(y, word_timestamps=True, language="pt"); O = [q for z in s for q in z.words]
    n = lambda s: re.sub(r"\W", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
    R = [(i, p) for i, f in enumerate(F) for p in f[2].split() if n(p)]; T = [None] * len(R); ok = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [n(p) for _, p in R], [n(q.word) for q in O], autojunk=False).get_opcodes():
        if op == "equal": ok += i2 - i1
        if op == "delete" or i1 == i2: continue
        u, z = O[j1].start, O[j2 - 1].end                                # trechos diferentes: divide o tempo ouvido
        for k in range(i1, i2): T[k] = (O[j1 + k - i1].start, O[j1 + k - i1].end) if op == "equal" else (u + (z - u) * (k - i1) / (i2 - i1), u + (z - u) * (k - i1 + 1) / (i2 - i1))
    falta = [p for (_, p), t in zip(R, T) if t is None]
    if falta or ok < .8 * len(R): raise SystemExit(f"A gravação não bate com o roteiro: {ok} de {len(R)} palavras iguais; sem áudio: {falta[:12]}. Corrija o roteiro.txt.")
    grava(x, [dict(f=i, w=p, s=round(float(t[0]), 3), e=round(float(t[1]), 3)) for (i, p), t in zip(R, T)])
if A.audio: gravada()
else: asyncio.run(sintetica())
