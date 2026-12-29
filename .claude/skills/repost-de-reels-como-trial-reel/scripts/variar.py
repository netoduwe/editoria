"""Gera uma variação de um vídeo vertical com pequenas mudanças aleatórias.

Uso:
  python variar.py entrada.mp4 saida.mp4 [--seed N] [--n K]

Com --n K gera K variações: saida_1.mp4 ... saida_K.mp4.
Imprime em JSON os parâmetros usados em cada variação.
Requer ffmpeg e ffprobe no PATH.
"""
import argparse
import json
import os
import random
import subprocess
import sys


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:format=duration", "-of", "json", path],
        capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    s = d["streams"][0]
    return int(s["width"]), int(s["height"]), float(d["format"]["duration"])


def variar(src, dst, rng):
    w, h, dur = probe(src)
    p = {
        "zoom": round(rng.uniform(1.06, 1.12), 3),      # corta as bordas
        "dx": round(rng.uniform(-0.3, 0.3), 2),          # desloca o recorte
        "dy": round(rng.uniform(-0.3, 0.3), 2),
        "speed": round(rng.uniform(1.01, 1.05), 3),
        "brightness": round(rng.uniform(0.02, 0.09), 3),
        "contrast": round(rng.uniform(1.05, 1.18), 3),
        "saturation": round(rng.uniform(1.05, 1.28), 3),
        "sharpen": round(rng.uniform(0.4, 0.9), 2),
        "trim_start": round(rng.uniform(0.15, 0.5), 2),
        "trim_end": round(rng.uniform(0.0, 0.4), 2),
        "loudness": round(rng.uniform(-14.5, -12.5), 1),
        "crf": rng.choice([20, 21, 22]),
    }
    k = 1 / p["zoom"]
    vf = (
        f"crop=iw*{k:.4f}:ih*{k:.4f}:"
        f"(iw-iw*{k:.4f})/2*(1+{p['dx']}):(ih-ih*{k:.4f})/2*(1+{p['dy']}),"
        f"scale={w}:{h},setpts=PTS/{p['speed']},"
        f"eq=brightness={p['brightness']}:contrast={p['contrast']}:saturation={p['saturation']},"
        f"unsharp=5:5:{p['sharpen']}:5:5:0.0,format=yuv420p"
    )
    af = f"atempo={p['speed']},loudnorm=I={p['loudness']}:TP=-1:LRA=9,afade=t=in:d=0.25"
    take = max(dur - p["trim_start"] - p["trim_end"], 1.0)
    cmd = [
        "ffmpeg", "-n", "-v", "error", "-ss", str(p["trim_start"]), "-t", f"{take:.3f}",
        "-i", src, "-map_metadata", "-1", "-map_chapters", "-1",
        "-vf", vf, "-af", af,
        "-c:v", "libx264", "-preset", "medium", "-crf", str(p["crf"]), "-r", "30",
        "-c:a", "aac", "-b:a", "160k",
        "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact",
        "-movflags", "+faststart", dst,
    ]
    subprocess.run(cmd, check=True)
    _, _, out_dur = probe(dst)
    p.update({"saida": dst, "duracao": round(out_dur, 2), "bytes": os.path.getsize(dst)})
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--n", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    base, ext = os.path.splitext(a.saida)
    res = []
    for i in range(1, a.n + 1):
        dst = a.saida if a.n == 1 else f"{base}_{i}{ext}"
        res.append(variar(a.entrada, dst, rng))
    sys.stdout.write(json.dumps(res, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
