"""Conferências. python -X utf8 confere.py ...
folha PASTA_DE_FOTOS SAIDA.jpg                         junta as fotos do render.py numa folha
lado REFERENCIA NOSSO SAIDA.jpg INI FIM QPS [CROP]     referência em cima, nosso embaixo, mesmos instantes. CROP da referência (ffmpeg): 1080:608:0:656
tecnica VIDEO                                          duração, trechos parados e pretos, volume
fala VIDEO                                             transcreve o arquivo final e compara com roteiro.txt"""
import difflib, io, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.load_default(20)
def junta(L, col, saida):                                                # L: [(rótulo, imagem)]
    w, h = L[0][1].size; S = Image.new("RGB", (w * col, h * -(-len(L) // col)), "#222")
    for i, (r, im) in enumerate(L): x, y = i % col * w, i // col * h; S.paste(im, (x, y)); ImageDraw.Draw(S).text((x + 6, y + 4), r, font=F, fill="yellow", stroke_width=2, stroke_fill="black")
    S.save(saida, quality=88); print(saida, S.size)
def quadros(v, a, z, q, crop=None, larg=384):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(z - a), "-i", v, "-vf", (f"crop={crop}," if crop else "") + f"fps={q},scale={larg}:-2", "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "3", "-"], capture_output=True, check=True).stdout
    return [Image.open(io.BytesIO(b"\xff\xd8\xff" + p)).convert("RGB") for p in b.split(b"\xff\xd8\xff")[1:]]
def ff(*a): return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *a, "-f", "null", "-"], capture_output=True, check=True).stderr.decode(errors="ignore")
def folha(p, s):
    f = sorted(Path(p).glob("[0-9]*.jpg"), key=lambda x: float(x.stem)); junta([(x.stem, Image.open(x).convert("RGB").resize((640, 360))) for x in f], 3, s)
def lado(ref, nos, s, a, z, q, crop=None):
    a, z, q = float(a), float(z), float(q); A, B = quadros(ref, a, z, q, crop), quadros(nos, a, z, q); h = min(A[0].height, B[0].height); L = []; n = min(len(A), len(B))
    for i in range(0, n, 5):
        for nome, X in (("ref", A), ("nosso", B)): L += [(f"{nome} {a + k / q:.2f}", X[k].resize((384, h)) if k < n else Image.new("RGB", (384, h))) for k in range(i, i + 5)]
    junta(L, 5, s)
def tecnica(v):
    print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size", "-of", "compact", v], capture_output=True, text=True).stdout.strip())
    x = ff("-i", v, "-vf", "freezedetect=n=0.0006:d=0.5,blackdetect=d=0.1:pix_th=0.06", "-af", "ebur128=peak=true"); t = x.rsplit("Summary:", 1)[-1]
    for n, p in (("parado", r"freeze_start: ([\d.]+)"), ("parado por", r"freeze_duration: ([\d.]+)"), ("preto", r"black_start:([\d.]+ black_end:[\d.]+)"), ("volume LUFS (alvo -14)", r"I:\s+(-?[\d.]+)"), ("pico dBFS (até -1)", r"Peak:\s+(-?[\d.]+)")): print(f"{n}:", re.findall(p, t if "LUFS" in n or "pico" in n else x) or "nada")
def fala(v):
    from faster_whisper import WhisperModel
    n = lambda s: re.findall(r"\w+", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
    s, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32), language="pt"); ouvi = n(" ".join(z.text for z in s)); quis = n(" ".join(l.split("|")[-1] for l in Path("roteiro.txt").read_text(encoding="utf8").splitlines()))
    m = difflib.SequenceMatcher(None, quis, ouvi, autojunk=False); print(f"igual ao roteiro: {m.ratio():.0%}"); [print("  roteiro:", " ".join(quis[a:b]) or "-", "| ouvido:", " ".join(ouvi[c:d]) or "-") for o, a, b, c, d in m.get_opcodes() if o != "equal"]
if __name__ == "__main__": {"folha": folha, "lado": lado, "tecnica": tecnica, "fala": fala}[sys.argv[1]](*sys.argv[2:])
