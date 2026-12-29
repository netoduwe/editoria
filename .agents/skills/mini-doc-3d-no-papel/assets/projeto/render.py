"""Filme quadro a quadro. python -X utf8 render.py fotos PASTA t1 t2 ... | filme TOTAL_S SAIDA [inicio_s fim_s] | final FILME SOM.wav PASTA
filme guarda partes de 2 s em saida/partes: mudou uma cena, apague só as partes dela e rode de novo. final: gera 9:16 (faixa no meio, preto em volta) e 16:9."""
import asyncio, base64, mimetypes, os, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.async_api import async_playwright
AQUI = Path(__file__).resolve().parent; FPS, LOTE = 30, 60

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        a = (AQUI / self.path.split("?")[0].strip("/")).resolve()
        if not a.is_relative_to(AQUI) or not a.is_file(): return self.send_error(404)
        b = a.read_bytes(); self.send_response(200)
        self.send_header("Content-Type", "text/javascript" if a.suffix == ".js" else mimetypes.guess_type(a.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers()
        try: self.wfile.write(b)
        except ConnectionError: pass
    def log_message(self, *a): pass

class Srv(ThreadingHTTPServer): request_queue_size = 128
def fora(m): print(m, flush=True); os._exit(1)

async def pagina(b, url):
    p = await b.new_page(); er = []
    p.on("pageerror", lambda e: er.append((e.stack or str(e))[:600])); p.on("console", lambda m: m.type == "error" and er.append(f"{m.text} {m.location.get('url','')}:{m.location.get('lineNumber','')}"))
    await p.goto(url + "/palco.html")
    for _ in range(900):
        if await p.evaluate("window.pronto===true"): return p, er
        if er: fora("Erro: " + " | ".join(er[:3]))
        await asyncio.sleep(.1)
    raise SystemExit("O palco nao abriu em 90 s.")
async def quadro(p, er, t):
    d = await p.evaluate("t=>N.jpeg(t)", t)
    if er: fora(f"Erro em {t}: " + " | ".join(er[:3]))
    return base64.b64decode(d.split(",", 1)[1])

async def corre(fila, faz, n=2):
    s = Srv(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel="chrome", headless=True, args=["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"])
        async def um():
            p, er = await pagina(b, f"http://127.0.0.1:{s.server_port}")
            while fila: await faz(p, er, fila.pop(0))
        await asyncio.gather(*(um() for _ in range(min(n, len(fila))))); await b.close()
    s.shutdown()

def fotos(pasta, ts):
    pasta = Path(pasta); pasta.mkdir(parents=True, exist_ok=True)
    async def faz(p, er, t):
        t0 = time.time(); (pasta / f"{t}.jpg").write_bytes(await quadro(p, er, float(t))); print(t, f"{time.time()-t0:.2f}s", flush=True)
    asyncio.run(corre(list(ts), faz)); return pasta

def filme(total, saida, a=0, z=None):
    pasta = AQUI / "saida" / "partes"; pasta.mkdir(parents=True, exist_ok=True); n = round(total * FPS)
    partes = [(i, min(n, i + LOTE)) for i in range(0, n, LOTE)]; z = z or total
    fila = [p for p in partes if not (pasta / f"{p[0]:06d}.mp4").exists() and p[1] > a * FPS and p[0] < z * FPS]; faltam, feitos, t0 = sum(y - x for x, y in fila), [0], time.time()
    async def faz(p, er, par):
        x, y = par; tmp, fim = pasta / f"{x:06d}.tmp.mp4", pasta / f"{x:06d}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", str(tmp)], stdin=subprocess.PIPE)
        for k in range(x, y): await asyncio.to_thread(ff.stdin.write, await quadro(p, er, k / FPS))
        ff.stdin.close()
        if await asyncio.to_thread(ff.wait): raise SystemExit("O FFmpeg falhou.")
        tmp.replace(fim); feitos[0] += y - x; v = feitos[0] / (time.time() - t0); print(f"{feitos[0]}/{faltam} quadros, {v:.1f}/s, faltam {(faltam-feitos[0])/v/60:.1f} min", flush=True)
    if fila: asyncio.run(corre(fila, faz))
    if all((pasta / f"{x:06d}.mp4").exists() for x, _ in partes):
        l = pasta / "lista.txt"; l.write_text("".join(f"file '{x:06d}.mp4'\n" for x, _ in partes), encoding="utf8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(l), "-c", "copy", str(saida)], check=True); print("pronto", saida)

def final(video, som, pasta):
    Path(pasta).mkdir(parents=True, exist_ok=True); cor = ["-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart"]
    for nome, vf, q in (("reel_9x16", "scale=1080:608:flags=lanczos,pad=1080:1920:0:656:black,setsar=1", "17"), ("master_16x9", "null", "16")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", som, "-map", "0:v", "-map", "1:a", "-vf", vf, "-crf", q, *cor, str(Path(pasta) / f"{nome}.mp4")], check=True); print("pronto", nome)

if __name__ == "__main__":
    c, *r = sys.argv[1:]
    if c == "fotos": fotos(r[0], r[1:])
    elif c == "filme": filme(float(r[0]), r[1], *map(float, r[2:]))
    elif c == "final": final(*r)
