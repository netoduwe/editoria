"""Abre o palco no Chrome, tira cada quadro e entrega ao FFmpeg. Retoma de onde parou."""
import asyncio, base64, hashlib, json, mimetypes, shutil, subprocess, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MOTOR = Path(__file__).resolve().parents[1]


def servidor(pasta, proj, linha):
    raizes = {"motor": MOTOR, "projeto": Path(pasta).resolve(), "trabalho": Path(pasta).resolve() / "trabalho"}
    dados = json.dumps({"linha": linha, "cfg": proj}, ensure_ascii=False).encode()

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            cam = self.path.split("?")[0].strip("/")
            if cam == "dados":
                return self.manda(dados, "application/json")
            raiz, _, resto = cam.partition("/")
            arq = (raizes[raiz] / resto).resolve() if raiz in raizes else None
            if not arq or not arq.is_relative_to(raizes[raiz]) or not arq.is_file():
                return self.send_error(404)
            tipo = "text/javascript" if arq.suffix == ".js" else mimetypes.guess_type(arq.name)[0] or "application/octet-stream"
            self.manda(arq.read_bytes(), tipo)

        def manda(self, b, tipo):
            self.send_response(200); self.send_header("Content-Type", tipo + ("; charset=utf-8" if "text" in tipo or "json" in tipo else "")); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers()
            try: self.wfile.write(b)
            except ConnectionError: pass

        def log_message(self, *a): pass

    s = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_port}"


class Palco:
    def __init__(self, pasta, proj, linha, larg=1080, amostras=12):
        self.a, self.larg, self.n = (pasta, proj, linha), larg, amostras

    async def __aenter__(self):
        from playwright.async_api import async_playwright
        self.s, self.url = servidor(*self.a)
        self.pw = await async_playwright().start()
        op = dict(headless=True, args=["--use-angle=d3d11" if shutil.which("cmd") else "--use-angle=default", "--ignore-gpu-blocklist", "--enable-gpu"])
        try: self.b = await self.pw.chromium.launch(channel="chrome", **op)
        except Exception: self.b = await self.pw.chromium.launch(**op)
        return self

    async def __aexit__(self, *e):
        await self.b.close(); await self.pw.stop(); self.s.shutdown()

    async def pagina(self):
        p = await self.b.new_page()
        erros = []
        p.on("pageerror", lambda e: erros.append(str(e))); p.on("console", lambda m: m.type == "error" and erros.append(f"{m.text} {m.location.get('url', '')}"))
        await p.goto(f"{self.url}/motor/palco.html?l={self.larg}&n={self.n}")
        for _ in range(600):
            if await p.evaluate("window.pronto===true"): return p
            if erros: raise SystemExit("Erro na cena: " + " | ".join(erros[:3]))
            await asyncio.sleep(.1)
        raise SystemExit("O palco nao abriu em 60 s.")

    async def quadro(self, p, n):
        return base64.b64decode((await p.evaluate("([n])=>palco.jpeg(n)", [n])).split(",", 1)[1])


async def dados_da_cena(pal):
    p = await pal.pagina()
    r = await p.evaluate("({sons:palco.sons(), soltas:palco.soltas(), total:palco.total})")
    r["placa"] = await p.evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e?e.UNMASKED_RENDERER_WEBGL:g.RENDERER)})()")
    await p.close()
    return r


async def fotos(pal, lista, destino, paginas=2):
    destino = Path(destino); destino.mkdir(parents=True, exist_ok=True)
    fila = list(enumerate(lista))

    async def corre():
        p = await pal.pagina()
        while fila:
            i, n = fila.pop(0)
            (destino / f"{i:03d}.jpg").write_bytes(await pal.quadro(p, n))
        await p.close()
    await asyncio.gather(*(corre() for _ in range(min(paginas, len(lista)))))


async def filme(pal, total, fps, trab, chave, paginas=2, crf=14, lote=60, avisa=print):
    pasta = Path(trab) / f"partes-{hashlib.sha1(chave.encode()).hexdigest()[:10]}"
    pasta.mkdir(parents=True, exist_ok=True)
    partes = [(i, min(total, i + lote)) for i in range(0, total, lote)]
    fila = [p for p in partes if not (pasta / f"{p[0]:06d}.mp4").exists()]
    t0, feitos, faltam = time.time(), 0, sum(b - a for a, b in fila)

    async def corre():
        nonlocal feitos
        p = await pal.pagina()
        while fila:
            a, b = fila.pop(0)
            tmp, fim = pasta / f"{a:06d}.tmp.mp4", pasta / f"{a:06d}.mp4"
            ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", str(tmp)], stdin=subprocess.PIPE)
            for n in range(a, b):
                q = await pal.quadro(p, n)
                await asyncio.to_thread(ff.stdin.write, q)
            ff.stdin.close()
            if await asyncio.to_thread(ff.wait): raise SystemExit("O FFmpeg falhou ao gravar um trecho.")
            tmp.replace(fim); feitos += b - a
            v = feitos / (time.time() - t0)
            avisa(f"{feitos}/{faltam} quadros, {v:.1f} por segundo, faltam {(faltam - feitos) / v / 60:.1f} min", flush=True)
        await p.close()
    if fila:
        await asyncio.gather(*(corre() for _ in range(min(paginas, len(fila)))))
    lista = pasta / "lista.txt"
    lista.write_text("".join(f"file '{a:06d}.mp4'\n" for a, _ in partes), encoding="utf8")
    return pasta, lista


def fecha(lista, audio, saida):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(saida)], check=True)


def folha(pasta, saida, colunas=6, larg=300):
    n = len(list(Path(pasta).glob("*.jpg")))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(Path(pasta) / "%03d.jpg"), "-vf", f"scale={larg}:-1,tile={colunas}x{-(-n // colunas)}", "-frames:v", "1", "-q:v", "2", str(saida)], check=True)
