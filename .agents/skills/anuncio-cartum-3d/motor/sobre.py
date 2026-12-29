"""O que vai por cima da imagem, num arquivo .ass so: legenda palavra a palavra, nome dos depoimentos."""
FONTE, SERIFA, ALTURA = "Jakarta Cartum", "Instrument Serif", 1.26  # ALTURA: corpo do .ass para 1 px de letra


def _cor(h, a=0): return f"&H{a:02X}{h[5:7]}{h[3:5]}{h[1:3]}&"
def _t(s): s = max(0, int(s * 100 + .01)); return f"{s // 360000}:{s // 6000 % 60:02d}:{s // 100 % 60:02d}.{s % 100:02d}"
def _limpo(s): return s.replace("\\", "").replace("{", "(").replace("}", ")")


def monta(arq, linha, cfg):
    st, fps, ev = cfg.get("legenda", {}), linha["fps"], []
    y, dest = st.get("y", 1450), _cor(st.get("destaque", "#FFFFFF"))
    poe = lambda cam, est, a, b, txt: ev.append(f"Dialogue: {cam},{_t(a)},{_t(b)},{est},,0,0,0,,{txt}")
    corta = lambda a, b: min([b] + [q["em"] - .14 for q in linha["passagens"] if a < q["em"] - .3 and b > q["em"] - .14])  # nada escrito por cima da cortina
    trocas = [d["de"] for c in linha["cenas"] for d in c.get("trechos", [])]
    gruda = lambda v: next((q for q in trocas if abs(q - v) < .13), v)  # a frase troca junto com a pessoa
    for g in linha["legendas"]:
        g = {**g, "de": gruda(g["de"]), "ate": gruda(g["ate"])}
        g = {**g, "ate": corta(g["de"], g["ate"])}
        n, ps = sum(len(p["p"]) for p in g["pal"]) + len(g["pal"]) - 1, g["pal"]
        tam = round(82 * ALTURA * min(1, 19 / n)); cortes = [g["de"], *(p["de"] - .03 for p in ps[1:]), g["ate"]]
        if ps[0]["de"] - .03 > g["de"] + .04: cortes[1:1] = [ps[0]["de"] - .03]
        extra = len(cortes) - 1 - len(ps)
        for i, (a, b) in enumerate(zip(cortes, cortes[1:])):
            b = min(b, g["ate"])
            if b - a < .01: continue
            i0, i1 = round((g["de"] - a) * 1000), round((g["de"] + .22 - a) * 1000)
            cresce = rf"\fscx90\fscy90\t({i0},{i1},.45,\fscx100\fscy100)" if i1 > 0 else ""
            poe(2, "Fala", a, b, rf"{{\an5\pos(540,{y - 26})\fs{tam}{cresce}}}" + " ".join((rf"{{\1c{dest}}}{_limpo(p['p'])}{{\1c&HFFFFFF&}}" if j == i - extra else _limpo(p["p"])) for j, p in enumerate(ps)))
    for c in linha["cenas"]:
        ant = None
        for d in c.get("trechos", []):
            if d["nome"] != ant: fim = max(e["ate"] for e in c["trechos"] if e["nome"] == d["nome"]); fim = corta(d["de"], fim); poe(2, "Nome", d["de"], fim, rf"{{\an5\pos(540,{y + 72})\fad(250,0)}}{_limpo(d['nome'])}")
            ant = d["nome"]
    base = "0,0,0,0,100,100,0,0,1"
    arq.write_text(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Fala,{FONTE},93,&H00FFFFFF,&H00FFFFFF,&H0F1C162B,&H00000000,{base},7,0,5,0,0,0,1
Style: Nome,{SERIFA},92,&H00FFFFFF,&H00FFFFFF,&H40120E19,&H00000000,0,1,0,0,100,100,0,0,1,4.5,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n", encoding="utf8")
