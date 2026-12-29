#!/usr/bin/env python3
"""Anuncio animado 3D por codigo.  Uso: python aida.py <comando> [pasta] [opcoes]"""
import argparse, asyncio, hashlib, importlib.util, shutil, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "motor" / "py"))
sys.stdout.reconfigure(encoding="utf8")
FORA = shutil.ignore_patterns("trabalho", "__pycache__", "saida")


def verificar(_):
    itens = [(p, shutil.which(p)) for p in ("ffmpeg", "ffprobe")] + [(m, importlib.util.find_spec(m)) for m in ("numpy", "playwright", "faster_whisper")]
    for n, ok in itens: print(("ok     " if ok else "FALTA  ") + n)
    if not all(o for _, o in itens): sys.exit("Instale o que falta: pip install -r requirements.txt, e o FFmpeg pelo site oficial ou pelo gerenciador do sistema.")

    async def placa():
        from playwright.async_api import async_playwright
        import render
        async with async_playwright() as p:
            try: b = await p.chromium.launch(channel="chrome", args=["--use-angle=d3d11" if sys.platform == "win32" else "--use-angle=default", "--ignore-gpu-blocklist"])
            except Exception: b = await p.chromium.launch()
            pg = await b.new_page()
            r = await pg.evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2');if(!g)return null;const e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e?e.UNMASKED_RENDERER_WEBGL:g.RENDERER)})()")
            await b.close(); return r
    print("ok      navegador, desenho por:", asyncio.run(placa()))


def nova(a):
    d = Path(a.pasta)
    if d.exists() and any(d.iterdir()): sys.exit(f"{d} ja existe e nao esta vazia.")
    shutil.copytree(RAIZ / "modelo", d, dirs_exist_ok=True, ignore=FORA)
    print(f"Projeto criado em {d}. Edite projeto.json, troque a narracao e rode: python aida.py prova {d}")


def _abre(a):
    import tempo
    proj, linha = tempo.linha_do_tempo(a.pasta)
    tempo.quadros_depo(a.pasta, linha)
    print(f"Voz alinhada: {linha['acerto']:.0%} das palavras. Filme com {linha['dur']:.1f} s.")
    return proj, linha


def _chave(a, larg, n):
    h = hashlib.sha1(f"{larg}{n}".encode())
    for f in sorted([*(RAIZ / "motor").glob("*.js"), *Path(a.pasta).glob("*.js*"), Path(a.pasta) / "trabalho" / "linha.json"]): h.update(f.read_bytes())
    return h.hexdigest()


def prova(a):
    import render
    proj, linha = _abre(a)
    fps, trab = linha["fps"], Path(a.pasta) / "trabalho"
    cenas = [c for c in linha["cenas"] if not a.cena or c["id"] in a.cena.split(",")]
    k = a.por_cena
    lista = [int((c["de"] + (c["ate"] - c["de"]) * (i + .5) / k) * fps) for c in cenas for i in range(k)] if not a.t else [int(float(t) * fps) for t in a.t.split(",")]

    async def vai():
        async with render.Palco(a.pasta, proj, linha, a.largura, a.amostras) as p:
            d = await render.dados_da_cena(p)
            if d["soltas"]: print("Palavras que as cenas esperam e o roteiro nao tem (o gesto usa o tempo reserva):", "; ".join(d["soltas"]))
            shutil.rmtree(trab / "prova", ignore_errors=True)
            await render.fotos(p, lista, trab / "prova", a.paginas)
    asyncio.run(vai())
    render.folha(trab / "prova", Path(a.pasta) / "prova.jpg", a.colunas, a.folha)
    print("Folha pronta:", Path(a.pasta) / "prova.jpg")


def som(a):
    import render, som as S
    proj, linha = _abre(a)

    async def vai():
        async with render.Palco(a.pasta, proj, linha, 270, 1) as p: return await render.dados_da_cena(p)
    d = asyncio.run(vai())
    arq, (lufs, pico) = S.monta(a.pasta, proj, linha, d["sons"])
    print(f"Som pronto: {arq}  volume {lufs:.1f} LUFS, pico {pico:.1f} dB, {len(d['sons'])} efeitos")
    return proj, linha, arq


def _filme(a, larg, n, crf, nome):
    import render
    proj, linha, audio = som(a)
    trab, total = Path(a.pasta) / "trabalho", round(linha["dur"] * linha["fps"])

    async def vai():
        async with render.Palco(a.pasta, proj, linha, larg, n) as p:
            return await render.filme(p, total, linha["fps"], trab, _chave(a, larg, n), a.paginas, crf)
    partes, lista = asyncio.run(vai())
    saida = Path(a.pasta) / nome
    render.fecha(lista, audio, saida)
    shutil.rmtree(partes)
    print("Video pronto:", saida)
    if nome == "final.mp4": conferir(a)


def conferir(a):
    """Confere o arquivo final: tamanho, quadros, volume e se a fala bate com o roteiro."""
    import json, tempo, som as S
    arq = Path(a.pasta) / "final.mp4"
    linha = json.loads((Path(a.pasta) / "trabalho" / "linha.json").read_text(encoding="utf8"))
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "json", str(arq)], capture_output=True, text=True).stdout)["streams"][0]
    lufs, pico = S.volume(arq)
    texto = " ".join(p["p"] for p in linha["palavras"])
    _, ac = tempo.alinha(texto, tempo.le_audio(arq, 16000), tempo.le_projeto(a.pasta).get("idioma", "pt"))
    certo = r["width"] == 1080 and int(r["nb_frames"]) == round(linha["dur"] * linha["fps"]) and abs(lufs + 16) < 1.5 and pico < -.5 and ac > .85
    print(f"{r['width']}x{r['height']}, {r['nb_frames']} quadros, volume {lufs:.1f} LUFS, pico {pico:.1f} dB, fala confere em {ac:.0%}")
    print("Conferencia: OK" if certo else "Conferencia: ATENCAO, algum numero saiu do esperado")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("verificar", help="confere programas e placa de video")
    for n, h in dict(nova="cria um projeto a partir do modelo", prova="folha com quadros de cada cena", som="so o audio", rascunho="video pequeno e rapido", final="video 1080x1920", conferir="confere o final.mp4").items():
        q = s.add_parser(n, help=h); q.add_argument("pasta"); q.add_argument("--paginas", type=int, default=2, help="janelas de render ao mesmo tempo")
        if n == "prova":
            q.add_argument("--cena"); q.add_argument("--t", help="instantes em segundos: 1.2,3.5"); q.add_argument("--por-cena", type=int, default=2)
            q.add_argument("--largura", type=int, default=540); q.add_argument("--amostras", type=int, default=12); q.add_argument("--colunas", type=int, default=8); q.add_argument("--folha", type=int, default=300)
    a = p.parse_args()
    dict(verificar=verificar, nova=nova, prova=prova, som=som, conferir=conferir, rascunho=lambda a: _filme(a, 432, 4, 22, "rascunho.mp4"), final=lambda a: _filme(a, 1080, 16, 18, "final.mp4"))[a.cmd](a)


if __name__ == "__main__":
    main()
