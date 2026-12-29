"""Valida plano intermediário; não renderiza nem modifica arquivos."""
import argparse
import json
from pathlib import Path
import sys

try:
    from jsonschema import Draft202012Validator
except ImportError:
    print("Use um runtime Python existente com jsonschema.", file=sys.stderr)
    sys.exit(2)


def check_plan(plan, root, allow_missing=False):
    schema_path = Path(__file__).resolve().parents[1] / "references" / "plan.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema).iter_errors(plan))
    if errors:
        return [f"schema {'.'.join(map(str, e.absolute_path))}: {e.message}" for e in errors[:8]]

    problems = []
    duration, fps = plan["duration_frames"], plan["canvas"]["fps"]
    ids = set()

    def require(condition, message):
        if not condition:
            problems.append(message)

    def unique(obj):
        require(obj["id"] not in ids, f"ID duplicado: {obj['id']}")
        ids.add(obj["id"])

    def interval(obj, lo=0, hi=None):
        if hi is None:
            hi = duration
        start, end = obj["start_frame"], obj["end_frame"]
        require(lo <= start < end <= hi, f"Intervalo inválido: {obj['id']}")

    assets = {}
    for asset in plan["assets"]:
        unique(asset)
        assets[asset["id"]] = asset
        path = Path(asset["path"])
        if not path.is_absolute():
            path = root / path
        if plan["status"] == "ready" or not allow_missing:
            require(path.is_file(), f"Asset ausente: {asset['id']} ({path})")
        if asset["kind"] in {"video", "audio"}:
            require(asset.get("prepared_fps") == fps, f"Timebase não conformada: {asset['id']}")
            require("duration_frames" in asset, f"Duração não declarada: {asset['id']}")

    def lookup(asset_id, kinds):
        asset = assets.get(asset_id)
        require(asset is not None, f"Asset ID ausente: {asset_id}")
        if asset:
            require(asset["kind"] in kinds, f"Tipo de asset incompatível: {asset_id}")
        return asset

    cursor = 0
    for segment in plan["source_segments"]:
        asset = lookup(segment["asset_id"], {"video", "audio"})
        start, end = segment["source_start_frame"], segment["source_end_frame"]
        require(0 <= start < end, "Range de source inválido")
        require(segment["timeline_start_frame"] == cursor, "Mapa source com gap, overlap ou fora de ordem")
        cursor = segment["timeline_start_frame"] + end - start
        require(cursor <= duration, "Mapa source excede timeline")
        if asset:
            require(end <= asset.get("duration_frames", -1), f"Range excede source: {asset['id']}")
    if plan["source_segments"]:
        require(cursor == duration, "Mapa source não cobre toda a timeline")

    cursor = 0
    for scene in plan["scenes"]:
        unique(scene)
        interval(scene)
        require(scene["start_frame"] == cursor, f"Scene fora de sequência: {scene['id']}")
        cursor = scene["end_frame"]
        for element in scene["elements"]:
            unique(element)
            interval(element, scene["start_frame"], scene["end_frame"])
            if "asset_id" in element:
                lookup(element["asset_id"], {"image"} if element["kind"] == "image" else {"video"})
            previous = -1
            for key in element["motion"]:
                require(element["start_frame"] <= key["frame"] < element["end_frame"], f"Keyframe fora do elemento: {element['id']}")
                require(key["frame"] > previous, f"Keyframes sem ordem estrita: {element['id']}")
                previous = key["frame"]
    require(cursor == duration, "Scenes não cobrem a timeline")

    speech_end = -1
    for caption in sorted(plan["captions"], key=lambda x: x["start_frame"]):
        unique(caption)
        interval(caption)
        if caption["role"] == "speech":
            require(caption["start_frame"] >= speech_end, f"Legendas de fala sobrepostas: {caption['id']}")
            speech_end = caption["end_frame"]

    for cue in plan["audio_cues"]:
        unique(cue)
        interval(cue)
        asset = lookup(cue["asset_id"], {"audio", "video"})
        if asset:
            media_end = cue["media_start_frame"] + cue["end_frame"] - cue["start_frame"]
            require(media_end <= asset.get("duration_frames", -1), f"Cue excede mídia: {cue['id']}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--root", type=Path, help="Base dos paths relativos; default: pasta do plano")
    parser.add_argument("--allow-missing-assets", action="store_true", help="Somente para planos draft")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
        problems = check_plan(plan, (args.root or args.plan.parent).resolve(), args.allow_missing_assets)
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2
    if problems:
        print("\n".join(problems[:12]), file=sys.stderr)
        return 1
    print("Plano válido (estrutura/tempos/arquivos conforme modo); render e qualidade não avaliados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
