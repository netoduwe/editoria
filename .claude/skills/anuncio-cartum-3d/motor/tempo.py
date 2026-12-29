"""Narracao -> linha do tempo: alinha o roteiro com a voz, corta o que nao entra, encaixa depoimentos e legendas."""
import difflib, json, re, subprocess, unicodedata
from pathlib import Path
import numpy as np

SR = 48000


def le_audio(arq, sr=SR, de=None, ate=None):
    corte = (["-ss", str(de)] if de is not None else []) + (["-to", str(ate)] if ate is not None else [])
    r = subprocess.run(["ffmpeg", "-v", "error", *corte, "-i", str(arq), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        raise SystemExit(f"Nao consegui ler o audio de {arq}: {r.stderr.decode(errors='ignore')[-300:]}")
    return np.frombuffer(r.stdout, np.float32).copy()


def le_projeto(pasta):
    return json.loads((Path(pasta) / "projeto.json").read_text(encoding="utf8"))


def norma(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


_modelo = None


def ouve(audio16, idioma):
    global _modelo
    if _modelo is None:
        from faster_whisper import WhisperModel
        _modelo = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = _modelo.transcribe(audio16, language=idioma, word_timestamps=True, condition_on_previous_text=False)
    return [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in s.words]


NUM = {"pt": "zero um dois tres quatro cinco seis sete oito nove dez onze doze".split(), "en": "zero one two three four five six seven eight nine ten eleven twelve".split(), "es": "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce".split()}


def alinha(texto, audio16, idioma="pt"):
    """Tempo de cada palavra do roteiro. Vale o texto do roteiro; a transcricao so empresta os tempos.
    Compara letra a letra, entao aguenta "alombar" no lugar de "a lombar" e "7" no lugar de "sete"."""
    alvo, nums = texto.split(), NUM.get(idioma, [])
    ext = lambda p: nums[int(p)] if p.isdigit() and int(p) < len(nums) else p
    letras = "".join(ext(norma(p)) for p in alvo)
    dono = [i for i, p in enumerate(alvo) for _ in ext(norma(p))]
    ouv, tl = "", []
    for p, de, ate in ouve(audio16, idioma):
        q = ext(norma(p))
        ouv += q
        tl += [(de + (ate - de) * k / len(q), de + (ate - de) * (k + 1) / len(q)) for k in range(len(q))]
    tempos, certos = [None] * len(alvo), 0
    for i, j, n in difflib.SequenceMatcher(None, letras, ouv, autojunk=False).get_matching_blocks():
        certos += n
        for k in range(n):
            w, (de, ate) = dono[i + k], tl[j + k]
            tempos[w] = (min(tempos[w][0], de), max(tempos[w][1], ate)) if tempos[w] else (de, ate)
    fim = len(audio16) / 16000
    for i, t in enumerate(tempos):  # palavra que a transcricao pulou: reparte o vao
        if t is None:
            j = i
            while j < len(tempos) and tempos[j] is None:
                j += 1
            de = tempos[i - 1][1] if i else 0
            ate = tempos[j][0] if j < len(tempos) else fim
            passo = max(.05, (ate - de) / (j - i))
            tempos[i] = (de, de + passo)
    return [{"p": p, "de": t[0], "ate": max(t[1], t[0] + .06)} for p, t in zip(alvo, tempos)], certos / max(1, len(letras))


def silencio(audio, de, ate, sr=SR):
    """Ponto mais quieto entre dois instantes, para cortar sem comer silaba."""
    i, f = int(max(0, de) * sr), int(max(de + .02, ate) * sr)
    x = np.abs(audio[i:f])
    j = int(.02 * sr)
    if len(x) < j * 2:
        return (de + ate) / 2
    e = np.convolve(x, np.ones(j) / j, "valid")
    baixos = np.flatnonzero(e <= e.min() + .0008)
    return de + (baixos[len(baixos) // 2] + j / 2) / sr


SOLTAS = set("a o as os e de da do das dos com pra para por um uma que em na no se é".split())  # nao terminam bloco


def agrupa(pal, maximo=16):
    """Legenda em blocos curtos que nunca atravessam pontuacao."""
    g, out = [], []
    for p in pal:
        if g and (len(" ".join(q["p"] for q in g + [p])) > maximo or len(g) == 3 or p["cena"] != g[0]["cena"]):
            resto = [g.pop()] if len(g) > 1 and g[-1]["p"].lower() in SOLTAS and p["cena"] == g[-1]["cena"] else []
            out.append(g)
            g = resto
        g.append(p)
        if re.search(r"[.,!?…]$", p["p"]):
            out.append(g)
            g = []
    if g:
        out.append(g)
    r = [{"de": g[0]["de"] - .04, "ate": g[-1]["ate"] + .25, "pal": [{"p": q["p"], "de": q["de"]} for q in g]} for g in out]
    for a, b in zip(r, r[1:]):
        if b["de"] - a["ate"] < .35:
            a["ate"] = b["de"]
    return r


def _palavras(pasta, proj, trab):
    """Alinhamento com memoria: so ouve de novo se a voz ou o roteiro mudou."""
    arq = Path(pasta) / proj["narracao"]
    texto = " ".join(c["texto"] for c in proj["roteiro"])
    chave = [texto, arq.stat().st_size, int(arq.stat().st_mtime)]
    memo = trab / "alinhamento.json"
    if memo.exists():
        m = json.loads(memo.read_text(encoding="utf8"))
        if m["chave"] == chave:
            return m["palavras"], m["acerto"]
    pal, ac = alinha(texto, le_audio(arq, 16000), proj.get("idioma", "pt"))
    memo.write_text(json.dumps({"chave": chave, "palavras": pal, "acerto": ac}, ensure_ascii=False), encoding="utf8")
    return pal, ac


def linha_do_tempo(pasta):
    pasta = Path(pasta)
    proj, trab = le_projeto(pasta), pasta / "trabalho"
    trab.mkdir(exist_ok=True)
    fps = proj.get("fps", 30)
    voz = le_audio(pasta / proj["narracao"])
    pal, acerto = _palavras(pasta, proj, trab)
    if acerto < .8:
        raise SystemExit(f"So {acerto:.0%} das palavras do roteiro aparecem na narracao. Confira se o texto do projeto.json e o mesmo do audio.")
    arq = pasta / "depoimentos.json"
    depos = json.loads(arq.read_text(encoding="utf8")) if arq.exists() else []
    # onde cada cena comeca no audio original
    i, blocos = 0, []
    for c in proj["roteiro"]:
        n = len(c["texto"].split())
        blocos.append({**c, "pal": pal[i:i + n]})
        i += n
    dur = len(voz) / SR
    cortes = [0.] + [silencio(voz, max(a["pal"][-1]["ate"] - .12, b["pal"][0]["de"] - .6), b["pal"][0]["de"] + .02) for a, b in zip(blocos, blocos[1:])] + [dur]
    cenas, palavras, pedacos, passagens, t = [], [], [], [], 0.
    quadro = lambda s: round(s * fps) / fps
    for k, b in enumerate(blocos):
        a, z = cortes[k], cortes[k + 1]
        if b.get("fora") or (b.get("so_com_depoimentos") and not depos):
            continue
        fim = quadro(t + z - a + b.get("respiro", 0))
        desloca = t - a
        pedacos.append((a, z, t))
        for p in b["pal"]:
            palavras.append({"p": p["p"], "de": round(p["de"] + desloca, 3), "ate": round(p["ate"] + desloca, 3), "cena": b["id"]})
        if b.get("passagem") and t > 0 and all(abs(q["em"] - t) > .01 for q in passagens):
            passagens.append({"em": t, "lado": 1 if len(passagens) % 2 == 0 else -1})
        cenas.append({"id": b["id"], "de": t, "ate": fim})
        t = fim
        if b.get("so_com_depoimentos"):
            trechos = []
            passagens.append({"em": t, "lado": -1})
            ini, arq_memo = t, trab / "depoimentos-tempos.json"
            memo = json.loads(arq_memo.read_text(encoding="utf8")) if arq_memo.exists() else {}
            for d in depos:
                q = quadro(d["ate"] - d["de"])
                chave = f'{d["arquivo"]}|{d["de"]}|{d["ate"]}|{d["frase"]}'
                if chave not in memo:
                    memo[chave] = alinha(d["frase"], le_audio(pasta / d["arquivo"], 16000, d["de"], d["ate"]), proj.get("idioma", "pt"))[0]
                ws = memo[chave]
                for w in ws:
                    palavras.append({"p": w["p"], "de": round(t + w["de"], 3), "ate": round(min(t + q, t + w["ate"]), 3), "cena": "depo" + str(len(trechos))})
                trechos.append({**d, "ini": d["de"], "fim": d["ate"], "de": t, "ate": quadro(t + q)})
                t = quadro(t + q)
            arq_memo.write_text(json.dumps(memo, ensure_ascii=False), encoding="utf8")
            cenas.append({"id": "depoimentos", "tipo": "depoimentos", "de": ini, "ate": t, "trechos": trechos})
            passagens.append({"em": t, "lado": 1})
    if proj.get("cauda", 1.2):
        t = quadro(t + proj.get("cauda", 1.2))
        cenas[-1]["ate"] = t
    # voz ja montada no tempo do filme
    filme = np.zeros(int(t * SR) + SR, np.float32)
    fade = np.linspace(0, 1, int(.012 * SR), dtype=np.float32)
    for a, z, em in pedacos:
        x = voz[int(a * SR):int(z * SR)].copy()
        x[:len(fade)] *= fade
        x[-len(fade):] *= fade[::-1]
        filme[int(em * SR):int(em * SR) + len(x)] += x
    filme = filme[:int(t * SR)]
    np.save(trab / "voz.npy", filme)
    h = SR // 60
    e = np.sqrt((filme[:len(filme) // h * h].reshape(-1, h) ** 2).mean(1))
    e = np.convolve(e, [.25, .5, .25], "same")
    ref = np.percentile(e[e > .005], 92) if (e > .005).any() else 1
    boca = np.clip((e / ref - .12) * 1.05, 0, 1) ** .8
    linha = {"fps": fps, "dur": t, "cenas": cenas, "palavras": palavras, "legendas": agrupa(palavras), "passagens": passagens, "boca": [round(float(v), 3) for v in boca], "acerto": acerto}
    (trab / "linha.json").write_text(json.dumps(linha, ensure_ascii=False), encoding="utf8")
    return proj, linha


def quadros_depo(pasta, linha, larg=1080):
    """Recorta os depoimentos em pe (1080x1920), quadro a quadro."""
    trab = Path(pasta) / "trabalho" / "depo"
    cena = next((c for c in linha["cenas"] if c.get("tipo") == "depoimentos"), None)
    if not cena:
        return
    marca = trab / "pronto.json"
    chave = json.dumps(cena["trechos"], sort_keys=True)
    if marca.exists() and marca.read_text(encoding="utf8") == chave:
        return
    trab.mkdir(parents=True, exist_ok=True)
    for f in trab.glob("*.jpg"):
        f.unlink()
    fps, n0 = linha["fps"], 0
    for d in cena["trechos"]:
        n = round((d["ate"] - d["de"]) * fps)
        x, y, w = d["corte"]
        z = d.get("zoom", 1)
        w2, h2 = w / z, w / z * 16 / 9
        x, y = x + (w - w2) / 2, y + (w * 16 / 9 - h2) * .4
        vf = f"fps={fps},crop={w2:.0f}:{h2:.0f}:{x:.0f}:{y:.0f},scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration=1"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(d["ini"]), "-i", str(Path(pasta) / d["arquivo"]), "-vf", vf, "-frames:v", str(n), "-q:v", "2", "-start_number", str(n0), str(trab / "%05d.jpg")], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"Falhou o depoimento de {d['nome']}: {r.stderr[-300:]}")
        n0 += n
    marca.write_text(chave, encoding="utf8")
