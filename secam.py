"""Revue hors ligne et génération de cartouches Atari 2600 SECAM."""
import argparse
import base64
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from statistics import median

from profiles import PROFILES

PALETTES = json.loads(Path("palettes.json").read_text())


def digest(b):
    return hashlib.sha256(b).hexdigest()


def inspect(path):
    rom = path.read_bytes()
    p = PROFILES.get(digest(rom), {"shots": [60, 120, 180], "keys": []})
    lines, frames = capture(rom, p)
    count = median(lines)
    print(f"{path} · {len(rom)} octets · SHA-256 {digest(rom)}")
    print(f"{count:g} lignes · cadence probable {'60' if count < 287 else '50'} Hz")
    print("Profil :", p.get("name", "à créer"))
    print("Indices visibles :", " ".join(f"${v:02X}" for v in sorted(set(b"".join(frames.values())))))
    print("Pistes immédiates (à vérifier au désassemblage) :")
    for match in re.finditer(rb"(?=(\xa9(.)\x85([\x06-\x09])))", rom, re.S):
        reg = ("COLUP0", "COLUP1", "COLUPF", "COLUBK")[match[3][0] - 6]
        print(f"  0x{match.start()+1:04x} : #${match[2][0]:02X} → {reg}")


def load(path):
    rom = path.read_bytes()
    p = PROFILES.get(digest(rom))
    if not p:
        raise ValueError(f"{path}: profil manquant pour SHA-256 {digest(rom)}")
    groups, used = [], set()
    for spec in p["groups"]:
        for label, target, offsets in spec(rom) if callable(spec) else [spec]:
            for i in offsets:
                if i in used or not 0 <= i < len(rom):
                    raise ValueError(f"Offset invalide ou dupliqué : {i:x}")
                used.add(i)
            codes = sorted({rom[i] & 254 for i in offsets})
            if len(codes) != 1:
                raise ValueError(f"{label} : prévoir un groupe par indice source")
            groups.append(dict(label=label, target=target, offsets=offsets, code=codes[0]))
    return rom, p, groups


def patch(rom, groups, choices):
    if not isinstance(choices, list) or len(choices) != len(groups):
        raise ValueError("Nombre de choix incorrect")
    result = bytearray(rom)
    for g, value in zip(groups, choices):
        if type(value) is not int or value not in range(0, 16, 2):
            raise ValueError("Indice SECAM invalide")
        for i in g["offsets"]:
            result[i] = (rom[i] & 0xf1) | value
    return bytes(result)


def capture(rom, p):
    args = json.dumps([list(p["shots"]), p["keys"]])
    raw = subprocess.check_output([sys.executable, "capture.py", args], input=rom, timeout=60)
    result = json.loads(raw)
    return result["lines"], {int(k): base64.b64decode(v) for k, v in result["frames"].items()}


def simulate(rom, p, groups, choices=None):
    lines, original = capture(rom, p)
    count = median(lines)
    if (count < 287) != (p["standard"] == "NTSC"):
        raise ValueError("Cadence incompatible avec le profil")
    defaults = [g["target"] for g in groups]
    if choices is None:
        choices = defaults
    candidate = patch(rom, groups, choices)

    def replay(data):
        timing, frames = capture(data, p)
        if timing != lines or list(map(len, frames.values())) != list(map(len, original.values())):
            raise ValueError("La synchronisation du scénario a changé")
        return frames

    target = replay(candidate)
    # Marquage différentiel : décaler les 3 bits par les chiffres en base 8
    # de l'identifiant du groupe. Zéro = pixel indépendant du patch.
    masks = {k: bytearray(len(v)) for k, v in original.items()}
    if len(groups) > 255:
        raise ValueError("Maximum 255 groupes par profil")
    for shift in range(0, len(groups).bit_length(), 3):
        probe = bytearray(rom)
        for n, g in enumerate(groups, 1):
            for i in g["offsets"]:
                probe[i] = (rom[i] & 0xf1) | ((rom[i] + 2 * (n >> shift)) & 14)
        for k, frame in replay(probe).items():
            for i, (src, dst) in enumerate(zip(original[k], frame)):
                masks[k][i] |= (((dst - src) & 14) >> 1) << shift

    frames = []
    deltas = [0] + [v - g["code"] for v, g in zip(choices, groups)]
    for k, frame in original.items():
        if max(masks[k]) > len(groups):
            raise ValueError(f"Propagation non linéaire à l’image {k}")
        predicted = bytes((src + deltas[n]) & 14 for src, n in zip(frame, masks[k]))
        actual = bytes(v & 14 for v in target[k])
        if predicted != actual:
            raise ValueError(f"Écart entre aperçu et émulation à l’image {k}")
        frames.append(dict(number=k, label=p["shots"][k], src=encode(frame),
                           mask=encode(masks[k]), actual=encode(actual)))
    return candidate, count, frames


def encode(data):
    return base64.b64encode(data).decode()


def review_id(p, groups, frames):
    # L'identité de revue dépend des captures originales, pas des choix.
    data = [p["sha"], p["standard"], PALETTES, groups,
            [(f["number"], f["src"], f["mask"]) for f in frames]]
    return digest(json.dumps(data, sort_keys=True).encode())


def save(path, rom, data, groups):
    changes = [dict(offset=i, before=rom[i], after=data[i], label=g["label"])
               for g in groups for i in g["offsets"] if rom[i] != data[i]]
    audit = dict(source=digest(rom), result=digest(data), changes=changes)
    path.write_bytes(data)
    path.with_suffix(".json").write_text(json.dumps(audit, indent=2))
    print(f"{path} · {len(changes)} octets modifiés")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    scan = commands.add_parser("inspect", help="Identifier une ROM et les pistes de couleur")
    scan.add_argument("rom", type=Path)
    review = commands.add_parser("review", help="Préparer la revue HTML")
    review.add_argument("rom", type=Path, nargs="+")
    build = commands.add_parser("build", help="Appliquer une validation exportée")
    build.add_argument("rom", type=Path)
    build.add_argument("validation", type=Path)
    args = parser.parse_args()
    if args.action == "inspect":
        return inspect(args.rom)
    out = Path("out")
    out.mkdir(exist_ok=True)
    games = []
    for path in args.rom if args.action == "review" else [args.rom]:
        rom, p, groups = load(path)
        standard = "SECAM60" if p["standard"] == "NTSC" else "SECAM"
        choices = None
        if args.action == "build":
            decision = json.loads(args.validation.read_text())
            if not isinstance(decision, dict) or decision.get("approved") is not True or decision.get("sha") != p["sha"]:
                raise ValueError("Validation absente ou ROM différente")
            choices = decision["choices"]
            if not isinstance(choices, list):
                raise ValueError("Choix manquants")
        data, count, frames = simulate(rom, p, groups, choices)
        uid = review_id(p, groups, frames)
        stem = f'{p["name"]} [{standard}]'
        if args.action == "build":
            if decision.get("review") != uid:
                raise ValueError("Profil ou captures différents : régénérer la revue")
            save(out / f"{stem}.a26", rom, data, groups)
            return
        save(out / f"{stem}.preview.a26", rom, data, groups)
        games.append(dict(name=p["name"], sha=p["sha"], standard=p["standard"],
                          mode=standard, lines=count, note=p["note"], groups=groups,
                          frames=frames, review=uid))
    html = Path("review.html").read_text()
    payload = json.dumps(dict(games=games, palettes=PALETTES)).replace("<", "\\u003c")
    (out / "index.html").write_text(html.replace("/*DATA*/", payload))
    print("Ouvrir out/index.html")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        sys.exit(str(error))
