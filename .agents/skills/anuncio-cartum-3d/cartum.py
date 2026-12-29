#!/usr/bin/env python3
"""Anuncio de cartum em cenario 3D, por codigo.  Uso: python cartum.py <comando> [pasta] [opcoes]"""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "motor"))
sys.stdout.reconfigure(encoding="utf8")
FORA = shutil.ignore_patterns("trabalho", "__pycache__", "saida")


def blender():
    achados = [os.environ.get("BLENDER"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender", "/snap/bin/blender"]
    achados += sorted(Path(os.environ.get("ProgramFiles", "C:/Program Files")).glob("Blender Foundation/*/blender.exe"), reverse=True)
    for a in achados:
        if a and Path(a).is_file(): return str(a)
    sys.exit("Nao achei o Blender. Instale pelo site oficial (blender.org) ou diga onde ele esta na variavel de ambiente BLENDER.")


def verificar(_):
    itens = [(p, shutil.which(p)) for p in ("ffmpeg", "ffprobe")] + [(m, importlib.util.find_spec(m)) for m in ("numpy", "faster_whisper")]
    for n, ok in itens: print(("ok     " if ok else "FALTA  ") + n)
    v = subprocess.run([blender(), "-v"], capture_output=True, text=True).stdout.split("\n")[0]
    n = tuple(int(x) for x in v.split()[1].split(".")[:2])
    print(("ok     " if n >= (5, 0) else "ANTIGO ") + v)
    if not all(o for _, o in itens) or n < (5, 0): sys.exit("Instale o que falta: pip install -r requirements.txt, FFmpeg e Blender 5.0 ou mais novo.")


def nova(a):
    d = Path(a.pasta)
    if d.exists() and any(d.iterdir()): sys.exit(f"{d} ja existe e nao esta vazia.")
    shutil.copytree(RAIZ / "modelo", d, dirs_exist_ok=True, ignore=FORA)
    print(f"Projeto criado em {d}. Edite projeto.json, troque a narracao e rode: python cartum.py prova {d}")


def _abre(a):
    import sobre, tempo
    proj, linha = tempo.linha_do_tempo(a.pasta)
    tempo.quadros_depo(a.pasta, linha)
    trab = Path(a.pasta) / "trabalho"
    sobre.monta(trab / "sobre.ass", linha, proj)
    shutil.copytree(RAIZ / "motor" / "fontes", trab / "fontes", dirs_exist_ok=True)
    print(f"Voz alinhada: {linha['acerto']:.0%} das palavras. Filme com {linha['dur']:.1f} s.")
    return proj, linha, trab


def _blender(a, larg, am, dest, modo):
    return subprocess.Popen([blender(), "-b", "--factory-startup", "-P", str(RAIZ / "motor" / "blender" / "filme.py"), "--", str(a.pasta), str(larg), str(am), str(dest), str(modo)],
                            stdout=open(f"{dest}.{Path(str(modo)).stem}.log", "w", encoding="utf8"), stderr=subprocess.STDOUT)


def _espera(ps, dest, avisa=None):
    while any(p.poll() is None for p in ps):
        time.sleep(1)
        if avisa: avisa()
    if any(p.returncode for p in ps):
        for l in sorted(dest.parent.glob(f"{dest.name}.*.log")):
            t = l.read_text(encoding="utf8", errors="replace")
            if "Traceback" in t or "Error" in t: sys.exit("O Blender parou:\n" + t[max(0, t.find("Traceback")):][-1800:])
        sys.exit(f"O Blender parou sem explicar. Veja os arquivos .log em {dest.parent}. Se faltou memoria, use --paginas 1.")


def _quadros(a, linha, trab, dest, lista, larg, am):
    """Divide os quadros entre processos do Blender. Os depoimentos ja vem prontos do video, menos onde a cortina passa."""
    dest.mkdir(parents=True, exist_ok=True); fps, faz = linha["fps"], []
    dep = next((c for c in linha["cenas"] if c.get("tipo") == "depoimentos"), None)
    for n in lista:
        fim = dest / f"{n:05d}.jpg"
        if fim.exists(): continue
        if dep and dep["de"] <= (n + .5) / fps < dep["ate"] and all(abs((n + .5) / fps - q["em"]) >= .27 for q in linha["passagens"]):
            fonte = trab / "depo" / f"{n - round(dep['de'] * fps):05d}.jpg"
            if larg == 1080: shutil.copyfile(fonte, fim)
            else: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(fonte), "-vf", f"scale={larg}:{round(larg * 16 / 9)}", "-q:v", "2", str(fim)], check=True)
        else: faz.append(n)
    if not faz: return
    k = min(a.paginas, len(faz)); ps = []
    for i in range(k):
        arq = trab / f"lista{i}.json"; arq.write_text(json.dumps(faz[len(faz) * i // k:len(faz) * (i + 1) // k])); ps.append(_blender(a, larg, am, dest, arq))
    t0, ult = time.time(), [time.time()]
    def avisa():
        if time.time() - ult[0] < 20: return
        ult[0] = time.time(); f = sum((dest / f"{n:05d}.jpg").exists() for n in faz)
        if f: print(f"{f}/{len(faz)} quadros, faltam {(len(faz) - f) * (time.time() - t0) / f / 60:.1f} min", flush=True)
    try: _espera(ps, dest, avisa)
    except KeyboardInterrupt:
        for p in ps: p.kill()
        raise


def _acaba(linha, larg):
    """Brilho macio nas luzes, borda escura e grao fino (fora dos depoimentos), depois a legenda."""
    dep = next((c for c in linha["cenas"] if c.get("tipo") == "depoimentos"), None)
    so = f":enable='not(between(t,{dep['de'] - .01:.3f},{dep['ate'] - .01:.3f}))'" if dep else ""
    return f"scale=in_range=full:in_color_matrix=bt601,eq=contrast=1.05:saturation=1.08{so},format=gbrp,colorchannelmixer=rr=1.07:gg=1.015:bb=1.05{so},split[a][b];[b]colorlevels=rimin=.5:gimin=.5:bimin=.5,gblur=sigma={larg / 38:.1f}[b];[a][b]blend=all_mode=screen:all_opacity=.16{so},format=rgb24,vignette=angle=0.42{so},noise=alls=3:allf=t{so},format=rgb24,ass=sobre.ass:fontsdir=fontes:original_size=1080x1920"


def prova(a):
    proj, linha, trab = _abre(a)
    fps, dest = linha["fps"], (trab / "prova").resolve()
    cenas = [c for c in linha["cenas"] if not a.cena or c["id"] in a.cena.split(",")]
    k = a.por_cena
    lista = [int(float(t) * fps) for t in a.t.split(",")] if a.t else [int((c["de"] + (c["ate"] - c["de"]) * (i + .5) / k) * fps) for c in cenas for i in range(k)]
    shutil.rmtree(dest, ignore_errors=True)
    _quadros(a, linha, trab, dest, lista, a.largura, 16)
    ordem = sorted(set(lista))
    for i, n in enumerate(ordem):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dest / f"{n:05d}.jpg"), "-vf", f"setpts=PTS+{n / fps:.4f}/TB," + _acaba(linha, a.largura) + f",scale={a.folha}:-2", "-q:v", "2", str(dest / f"p{i:03d}.png")], check=True, cwd=trab)
    col = min(a.colunas, len(ordem))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dest / "p%03d.png"), "-vf", f"tile={col}x{-(-len(ordem) // col)}", "-frames:v", "1", "-q:v", "2", str(Path(a.pasta) / "prova.jpg")], check=True)
    print("Folha pronta:", Path(a.pasta) / "prova.jpg")


def som(a):
    import som as S
    proj, linha, trab = _abre(a)
    dest = (trab / "sons.json").resolve()
    _espera([_blender(a, 270, 1, dest, "sons")], dest)
    d = json.loads(dest.read_text(encoding="utf8"))
    if d["soltas"]: print("Palavras que as cenas esperam e o roteiro nao tem (o gesto usa o tempo reserva):", "; ".join(d["soltas"]))
    arq, (lufs, pico) = S.monta(a.pasta, proj, linha, d["sons"])
    print(f"Som pronto: {arq}  volume {lufs:.1f} LUFS, pico {pico:.1f} dB, {len(d['sons'])} efeitos")
    return linha, trab, arq


def _filme(a, larg, am, crf, nome):
    linha, trab, audio = som(a)
    total, h = round(linha["dur"] * linha["fps"]), hashlib.sha1(f"{larg}{am}".encode())
    for f in sorted([*(RAIZ / "motor" / "blender").glob("*.py"), *Path(a.pasta).glob("*.py"), Path(a.pasta) / "projeto.json", trab / "linha.json"]): h.update(f.read_bytes())
    dest = (trab / f"quadros{larg}-{h.hexdigest()[:10]}").resolve()
    _quadros(a, linha, trab, dest, range(total), larg, am)
    saida = (Path(a.pasta) / nome).resolve()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(linha["fps"]), "-i", str(dest / "%05d.jpg"), "-i", str(Path(audio).resolve()), "-map", "0:v", "-map", "1:a",
                    "-vf", _acaba(linha, larg) + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{total / linha['fps']:.4f}", str(saida)], check=True, cwd=trab)
    for q in trab.glob(f"quadros{larg}-*"):  # guarda os ultimos: mudar so legenda ou som nao redesenha nada
        if q.name != dest.name: shutil.rmtree(q) if q.is_dir() else q.unlink()
    print("Video pronto:", saida)
    if nome == "final.mp4": conferir(a)


def conferir(a):
    """Confere o arquivo final: tamanho, quadros, volume e se a fala bate com o roteiro."""
    import tempo, som as S
    arq = Path(a.pasta) / "final.mp4"
    linha = json.loads((Path(a.pasta) / "trabalho" / "linha.json").read_text(encoding="utf8"))
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "json", str(arq)], capture_output=True, text=True).stdout)["streams"][0]
    lufs, pico = S.volume(arq)
    _, ac = tempo.alinha(" ".join(p["p"] for p in linha["palavras"]), tempo.le_audio(arq, 16000), tempo.le_projeto(a.pasta).get("idioma", "pt"))
    certo = r["width"] == 1080 and int(r["nb_frames"]) == round(linha["dur"] * linha["fps"]) and abs(lufs + 16) < 1.5 and pico < -.5 and ac > .85
    print(f"{r['width']}x{r['height']}, {r['nb_frames']} quadros, volume {lufs:.1f} LUFS, pico {pico:.1f} dB, fala confere em {ac:.0%}")
    print("Conferencia: OK" if certo else "Conferencia: ATENCAO, algum numero saiu do esperado")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("verificar", help="confere os programas")
    for n, h in dict(nova="cria um projeto a partir do modelo", prova="folha com quadros de cada cena", som="so o audio", rascunho="video pequeno e rapido", final="video 1080x1920", conferir="confere o final.mp4").items():
        q = s.add_parser(n, help=h); q.add_argument("pasta"); q.add_argument("--paginas", type=int, default=2, help="processos do Blender ao mesmo tempo")
        if n == "prova":
            q.add_argument("--cena"); q.add_argument("--t", help="instantes em segundos: 1.2,3.5"); q.add_argument("--por-cena", type=int, default=2)
            q.add_argument("--largura", type=int, default=540); q.add_argument("--colunas", type=int, default=7); q.add_argument("--folha", type=int, default=300)
    a = p.parse_args()
    dict(verificar=verificar, nova=nova, prova=prova, som=som, conferir=conferir, rascunho=lambda a: _filme(a, 540, 8, 22, "rascunho.mp4"), final=lambda a: _filme(a, 1080, 32, 18, "final.mp4"))[a.cmd](a)


if __name__ == "__main__":
    main()
