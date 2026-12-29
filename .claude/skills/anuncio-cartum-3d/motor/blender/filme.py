"""Roda dentro do Blender: monta lugares, personagem e cenas do projeto e tira os quadros pedidos.
blender -b --factory-startup -P filme.py -- <pasta> <largura> <amostras> <destino> <lista.json | sons>"""
import importlib.util
import json
import math
import os
import sys
import traceback
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bpy
from mathutils import Euler, Matrix, Vector
from blender import base as B, objetos as O
from blender.boneco import Boneco
from blender.cenarios import LUGARES
from blender.util import mix, onda, prende, trilho, vento

PASSA = .54  # segundos que a cortina leva para cruzar (cartum.py usa o mesmo valor)
norma = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isascii() and c.isalnum())


class Cena:
    """O que cada funcao de cenas.py recebe."""
    def __init__(s, filme, c):
        s.f, s.id, s.de, s.ate, s.heroi, s.cam = filme, c["id"], c["de"], c["ate"], filme.heroi, filme.cam
        s.cfg = filme.cfg; s.cores, s.marca = s.cfg["cores"], s.cfg["marca"]
        s.pal = [p for p in filme.linha["palavras"] if p["cena"] == s.id]; s.soltas = []

    def w(s, txt, reserva=.5, fim=False):
        """Instante em que a palavra e dita. Se ela sair do roteiro, usa a fracao da cena."""
        a = norma(txt)
        q = next((p for p in s.pal if norma(p["p"]) == a), None) or next((p for p in s.pal if norma(p["p"]).startswith(a)), None)
        if q: return q["ate" if fim else "de"]
        s.soltas.append(txt); return s.de + reserva * (s.ate - s.de)

    def poe(s, o, x=0, y=0, z=0, giro=0, t=1):
        """Coloca um objeto na cena."""
        B.poe(getattr(o, "o", o), x, y, z, giro, t); return o

    def move(s, o, x=None, y=None, z=None, rx=None, ry=None, rz=None, t=None):
        o = getattr(o, "o", o)
        for i, v in enumerate((x, y, z)):
            if v is not None: o.location[i] = v
        for i, v in enumerate((rx, ry, rz)):
            if v is not None: o.rotation_euler[i] = v
        if t is not None: o.scale = (max(.001, t),) * 3

    def segura(s, o, mao="D", pos=(0, .06, .03), rot=(0, 0, 0)):
        """Prende o objeto na mao."""
        o.matrix_local = s.heroi.gm @ s.heroi.maos[mao == "D"].m @ Matrix.Translation(pos) @ Euler(rot, "ZYX").to_matrix().to_4x4()

    def logo(s, larg, alt):
        return O.imagem(s.f.pasta / s.marca["logo"], larg, alt) if s.marca.get("logo") else None


class Filme:
    def __init__(s, pasta, larg, amostras):
        s.pasta = Path(pasta).resolve()
        s.linha = json.loads((s.pasta / "trabalho" / "linha.json").read_text(encoding="utf8")); s.cfg = json.loads((s.pasta / "projeto.json").read_text(encoding="utf8"))
        B.zera(); sc = s.sc = bpy.context.scene; m = B.E["mundo"]
        def novo(nome, d):
            o = bpy.data.objects.new(nome, d); sc.collection.objects.link(o); o.parent = m; return o
        s.cam = novo("camera", bpy.data.cameras.new("camera")); sc.camera = s.cam
        s.cam.data.sensor_fit, s.cam.data.sensor_height, s.cam.data.clip_start, s.cam.data.clip_end = "VERTICAL", 24, .05, 120
        s.cam.data.dof.use_dof = True
        s.sol, s.luz2 = novo("sol", bpy.data.lights.new("sol", "SUN")), novo("ceu", bpy.data.lights.new("ceu", "SUN"))
        s.sol.data.angle, s.luz2.data.angle = .16, 1.6
        s.ceu = sc.world = bpy.data.worlds.new("ceu"); s.ceu.use_nodes = True
        s.fundo = next(n for n in s.ceu.node_tree.nodes if n.type == "BACKGROUND")
        r = sc.render
        r.engine = "BLENDER_EEVEE"; r.resolution_x, r.resolution_y, r.resolution_percentage = larg, round(larg * 16 / 9), 100
        r.image_settings.file_format, r.image_settings.quality = "JPEG", 97
        r.use_persistent_data = True; sc.eevee.taa_render_samples = amostras; sc.eevee.use_raytracing = False
        sc.view_settings.view_transform, sc.view_settings.look = "Standard", "None"
        s.col, s.lug, s.prontas = {}, {}, {}
        s.col["heroi"] = B.colecao("heroi"); s.heroi = Boneco(s.cfg["personagem"])
        e = importlib.util.spec_from_file_location("cenas", s.pasta / "cenas.py"); s.cenas = importlib.util.module_from_spec(e); e.loader.exec_module(s.cenas)

    def passagem(s, t, fov):
        """Cortina fora de foco que cruza rente a camera e esconde a troca de lugar."""
        if not hasattr(s, "panos"):
            s.col["passa"] = B.colecao("passa"); s.panos, N = [], 120
            for k in ("cor1", "cor3", "cor2"):
                v = [((i / N - .5) * .52, y, .012 * math.sin(i / N * math.tau * 9) + .004 * math.sin(i / N * 71)) for y in (-.5, .5) for i in range(N + 1)]
                o = B.malha(v, [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)], B.desenho(B.tom(s.cfg["cores"][k], -.18), .34, .10)); o.parent = s.cam; o.visible_shadow = False; s.panos.append(o)
            B.E["mats"].pop("depo", None); m = B.E["mats"]["depo"] = bpy.data.materials.new("depo"); m.use_nodes = True; m.node_tree.nodes.clear(); n = B.No(m.node_tree)
            s.foto = n("ShaderNodeTexImage", n("ShaderNodeUVMap")).node; n.fim(n("ShaderNodeEmission", s.foto.outputs[0], 1.))
            s.tela = B.plano(1, 1, m); s.tela.data.uv_layers.new(); s.tela.parent = s.cam; s.tela.visible_shadow = False
            for l, uv in zip(s.tela.data.uv_layers[0].data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = uv
        k = math.tan(math.radians(fov) / 2) / math.tan(math.radians(17)); s.tela.hide_render = True
        for i, o in enumerate(s.panos):
            q = next((q for j, q in enumerate(s.linha["passagens"]) if j % len(s.panos) == i and abs(t - q["em"]) < PASSA / 2), None); o.hide_render = q is None
            if q: u = (t - q["em"]) / PASSA; B.poe(o, q["lado"] * (u + .22 * math.sin(u * math.tau) / math.tau) * .98 * k, 0, -.9, 0, (k, k * 1.3, 1)); o.rotation_euler.z = .05 * math.sin(u * 5)

    def depoimento(s, t, n, c):
        """Quadro de depoimento com a cortina por cima."""
        fov = 34; s.passagem(t, fov); d = s.cam.data; d.angle = math.radians(fov); h = 2 * 4 * math.tan(d.angle / 2)
        for k, col in s.col.items(): col.hide_render = k != "passa"
        f = s.pasta / "trabalho" / "depo" / f"{n - round(c['de'] * s.linha['fps']):05d}.jpg"
        if s.foto.image: bpy.data.images.remove(s.foto.image)
        s.foto.image = bpy.data.images.load(str(f)); s.tela.hide_render = False; B.poe(s.tela, 0, 0, -4, 0, (h * 9 / 16, h, 1))
        d.dof.focus_distance = 4; d.dof.aperture_fstop = d.lens / 1000 / .035; B.clima()

    def abre(s, c):
        i = c["id"]
        if i not in s.prontas:
            if not hasattr(s.cenas, i): raise SystemExit(f'cenas.py nao tem a cena "{i}"')
            s.col[i] = B.colecao(i); x = Cena(s, c); s.prontas[i] = {**getattr(s.cenas, i)(x), "c": x}
        return s.prontas[i]

    def lugar(s, n):
        if n not in s.lug: s.col[n] = B.colecao(n); s.lug[n] = LUGARES[n](s.cfg["cores"])
        return s.lug[n]

    def fala(s, t):
        f = t * 60; i = int(f); e = s.linha["boca"]; g = lambda j: e[j] if j < len(e) else 0
        return prende(g(i) * (1 - f + i) + g(i + 1) * (f - i))

    def quadro(s, n):
        t = (n + .5) / s.linha["fps"]; c = next((c for c in s.linha["cenas"] if t < c["ate"]), s.linha["cenas"][-1])
        if c.get("tipo") == "depoimentos": return s.depoimento(t, n, c)
        q = s.abre(c); l = s.lugar(q["cenario"])
        for k, col in s.col.items():
            v = k not in ("heroi", "passa", c["id"], q["cenario"])
            if col.hide_render != v: col.hide_render = v
        *_, fov = K = trilho(q["camera"], t); s.passagem(t, fov); tr = q["tremor"](t) if "tremor" in q else 0
        alvo = Vector(K[3:6]); pos = Vector(K[:3]) + Vector((vento(t, 21) * .022 + onda(t, 13) * tr, vento(t, 22) * .018 + onda(t, 17, 1) * tr, 0))
        s.cam.matrix_local = olha(pos, alvo, vento(t, 23) * .006); d = s.cam.data
        d.angle = math.radians(fov); d.dof.focus_distance = (alvo - pos).length; d.dof.aperture_fstop = d.lens / 1000 / (2 * q.get("lente", .022) * .8)
        luz, frio = q["clima"](t) if "clima" in q else (1, 0)
        B.clima(1 - (1 - luz) * .8, frio * .8); k = [luz * v for v in (1 - .42 * frio, 1 - .22 * frio, 1 + .1 * frio)]
        tinge = lambda h: [a * b for a, b in zip(B.linear(h), k)]
        s.sol.matrix_local = olha(Vector(l["dir"]), Vector()); s.sol.data.color, s.sol.data.energy = tinge(l["cor"]), l["forca"] * 1.25
        s.luz2.matrix_local = olha(Vector((-l["dir"][0] * .7, 3.5, 4)), Vector()); s.luz2.data.color, s.luz2.data.energy = tinge(l["ceu"]), .75
        s.fundo.inputs[0].default_value = (*tinge("#FFF1E0"), 1); s.fundo.inputs[1].default_value = .62
        if "vive" in l: l["vive"](t)
        q["quadro"](t, s.fala(t))

    def tira(s, n, arq):
        s.quadro(n); tmp = f"{arq}.tmp.jpg"; s.sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True); os.replace(tmp, arq)

    def sons(s):
        ce = [c for c in s.linha["cenas"] if c.get("tipo") != "depoimentos"]
        return dict(sons=[dict(t=t, som=n, g=(g or [1])[0]) for c in ce for t, n, *g in s.abre(c).get("sons", [])], soltas=[f'{c["id"]}: "{p}"' for c in ce for p in s.abre(c)["c"].soltas])


def olha(pos, alvo, torto=0.):
    z = (pos - alvo).normalized(); x = Vector((torto, 1, 0)).cross(z).normalized()
    return Matrix.Translation(pos) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()


if __name__ == "__main__":
    try:
        pasta, larg, am, dest, modo = sys.argv[sys.argv.index("--") + 1:]
        f = Filme(pasta, int(larg), int(am)); dest = Path(dest)
        if modo == "sons": dest.write_text(json.dumps(f.sons(), ensure_ascii=False), encoding="utf8")
        else:
            for n in json.loads(Path(modo).read_text()):
                if not (dest / f"{n:05d}.jpg").exists(): f.tira(n, str(dest / f"{n:05d}.jpg")); print("QUADRO", n, flush=True)
    except BaseException:
        traceback.print_exc(); sys.stdout.flush(); sys.stderr.flush(); os._exit(1)
