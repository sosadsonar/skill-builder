#!/usr/bin/env python3
"""Shows every technique on real footage: a GIF to watch, a sheet of pictures with its curves to read. Needs numpy, OpenCV, Pillow, ffmpeg.

    python3 scripts/keyframe_showcase.py footage.json keyframes [technique ...]       writes gif/<technique>.gif and sheet/<technique>.jpg
    python3 scripts/keyframe_showcase.py footage.json keyframes --seed other          the same techniques, drawn differently
    python3 scripts/keyframe_showcase.py footage.json keyframes --combos       every combo on clips of the angle it is for
    python3 scripts/keyframe_showcase.py footage.json keyframes --styles [--films folder]      one little film in every style: gif/styles.gif, sheet/styles.jpg

All variants stand side by side: first in real time, then four times slower. footage.json names the clips (see keyframes/README.md).
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from keyframe_render import Film                        # noqa: E402
from keyframes import CATALOG, REST, at, catalog, make, plan           # noqa: E402

INKS = ((255, 196, 92), (96, 208, 255), (255, 120, 140), (150, 230, 140), (205, 160, 255), (240, 240, 240))
FONT = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "C:/Windows/Fonts/segoeui.ttf") if Path(f).exists()), None)


STYLES = json.loads(CATALOG.read_text(encoding="utf-8"))["styles"]


def font(size):
    return ImageFont.truetype(FONT, size) if FONT else ImageFont.load_default(size)


def example(name, variant, footage, seed):
    """A film of one cut or one hit, and the frame at which it happens."""
    fps, size, folder = footage["fps"], footage["size"], Path(footage["folder"]).expanduser()
    scene = {**footage["scenes"][name], **footage["scenes"][name].get(variant, {})}
    clip = lambda src, start, long, **more: {"src": str(folder / src), "fps": fps, "from": round(max(start, 0), 4), "long": long, **more}
    calm = "calm" in scene
    effect = make(name, seed=seed, strength=scene.get("strength", .7), fps=fps, size=size, room=(1.4, scene["long"] if calm else 1.6), variant=variant,
                  direction=scene.get("direction", 0), focus=scene.get("focus", (.5, .5)))
    if "a" in scene:
        before, after = .55, max(.55, effect["span"][1] / fps + .25)
        clips = [clip(scene["a"][0], scene["a"][1] - before, before, look=scene.get("look_a")), clip(*scene["b"], after, look=scene.get("look_b"))]
        when = before
    elif calm:
        clips, when = [clip(*scene["calm"], scene["long"], layers=[{"src": str(folder / s), "depth": d, "over": o} for s, d, o in scene.get("layers", ())])], 0
    else:
        when = max(.45, -effect["span"][0] / fps + .2)
        clips = [{**clip(scene["hit"][0], 0, when + effect["span"][1] / fps + .35), "anchor": [when, scene["hit"][1]]}]
    return Film({"fps": fps, "size": size, "clips": clips, "effects": [{"at": when, **effect}]}), effect, round(when * fps)


def graph(effect, first, last, now, w, h, words=True):
    """The curves of an effect, each filling the height; the line is the present frame."""
    page = Image.new("RGB", (w, h), (18, 20, 26))
    pen, small = ImageDraw.Draw(page), font(max(9, h // 9))
    place = lambda f: (f - first) / max(last - first, 1) * (w - 12) + 6
    pen.line([(place(0), 0), (place(0), h)], fill=(70, 74, 86))
    names = [n for n, keys in effect["tracks"].items() if len({v for _, v, _ in keys}) > 1]
    for k, name in enumerate(names[:6]):
        steps = [first + (last - first) * s / 160 for s in range(161)]
        cross = name[:2]
        steps = [s for s in steps if (cross != "a." or s <= max(0, effect["tracks"][name][-1][0])) and (cross != "b." or s >= effect["tracks"][name][0][0])]
        values = [at(effect, name, s) for s in steps]
        low, high = min(values), max(values)
        rise = lambda v: h - 8 - (v - low) / ((high - low) or 1) * (h - 24)
        pen.line([(place(s), rise(v)) for s, v in zip(steps, values)], fill=INKS[k], width=2)
        if words:
            rest = REST[name.split(".")[-1]]
            most = max((low, high), key=lambda v: abs(v - rest))
            pen.text((6 + (k % 3) * w / 3, 2 + (k // 3) * (h // 8 + 3)), f"{name} {most:.3g}", font=small, fill=INKS[k])
    if now is not None:
        pen.line([(place(now), 0), (place(now), h)], fill=(255, 255, 255))
    return np.asarray(page)


def label(text, w, h):
    page = Image.new("RGB", (w, h), (18, 20, 26))
    ImageDraw.Draw(page).text((6, h // 2), text, font=font(int(h * .58)), fill=(235, 238, 244), anchor="lm")
    return np.asarray(page)


def show(name, footage, folder, seed):
    cv2.setNumThreads(2)
    spec = catalog()[name]
    parts = [(v, *example(name, v, footage, seed)) for v in spec["variants"]]
    fps, tall = footage["fps"], footage["size"][1] / footage["size"][0]
    calm = "calm" in footage["scenes"][name]
    wide = 300 if len(parts) == 2 else 256
    high = round(wide * tall / 2) * 2
    first = max(-13, min(e["span"][0] for _, _, e, _ in parts) - 5)
    last = max(e["span"][1] for _, _, e, _ in parts) + 6
    first, last = max(first, -min(m for *_, m in parts)), max(last, 8)
    columns, sheets = [], []
    for variant, film, effect, middle in parts:
        film.size = (wide, high)
        head = label(f"{variant}: {spec['variants'][variant]}", wide, 20)
        pictures = {f: (film.frame(min(max(middle + f, 0), film.count - 1))[..., ::-1] * 255 + .5).astype(np.uint8) for f in range(first, last + 1)}
        columns.append({f: np.vstack([head, p, graph(effect, first, last, f, wide, 70)]) for f, p in pictures.items()})
        a, b = effect["span"]
        spots = [round(a - 1 + (b - a + 2) * k / 7) for k in range(8)] if b - a > 8 else list(range(int(a) - 1, int(a) + 7))
        film.size = (480, round(480 * tall / 2) * 2)
        cells = []
        for f in spots:
            p = (film.frame(min(max(middle + f, 0), film.count - 1))[..., ::-1] * 255 + .5).astype(np.uint8).copy()
            cv2.putText(p, f"{f:+d}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 0, 0), 4, cv2.LINE_AA)
            cv2.putText(p, f"{f:+d}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 235, 90), 1, cv2.LINE_AA)
            cells.append(p)
        numbers = ", ".join(f"{k} {v:.3g} {spec['params'][k][2]}" for k, v in effect["params"].items())
        sheets += [label(f"{name} · {variant}: {spec['variants'][variant]}   |   {numbers}   |   margin {effect['margin']:.1%}", 1920, 30),
                   np.vstack([np.hstack(cells[:4]), np.hstack(cells[4:])]), graph(effect, first, last, None, 1920, 120)]
    line = np.full((columns[0][first].shape[0], 4, 3), 60, np.uint8)
    pages = [np.hstack([v for c in columns for v in (c[f], line)][:-1]) for f in range(first, last + 1)]
    order = [(p, (30, 30, 40)[k % 3]) for k, p in enumerate(pages)] + [(pages[-1], 400)]
    order = [(p, 100) for p in pages[::3]] if calm else order + [(p, 130) for p in pages[5:-5]] + [(pages[-1], 500)]
    (folder / "gif").mkdir(parents=True, exist_ok=True)
    (folder / "sheet").mkdir(exist_ok=True)
    base = Image.fromarray(np.vstack(pages[:: max(1, len(pages) // 8)])).quantize(64, dither=Image.Dither.NONE)       # one palette for all: no flicker
    images = [Image.fromarray(p).quantize(palette=base, dither=Image.Dither.NONE) for p, _ in order]
    target = folder / "gif" / f"{name}.gif"
    images[0].save(target, save_all=True, append_images=images[1:], duration=[d for _, d in order], loop=0, optimize=False)
    Image.fromarray(np.vstack(sheets)).save(folder / "sheet" / f"{name}.jpg", quality=84)
    return target.stat().st_size, [f"{v}: empty edge {f.empty:.2%}{''.join('; ' + n for n in f.notes)}" for v, f, _, _ in parts]


def styled(style, footage, films, seed, base=None):
    """The film of footage.json in one style: its small pictures, and what was chosen at every mark. base: another little film, without a style."""
    cv2.setNumThreads(2)
    base = base or footage["film"]
    clips = [{"fps": footage["fps"], **c, "src": str(Path(footage["folder"]).expanduser() / c["src"])} for c in base["clips"]]
    edit = plan({"fps": footage["fps"], "size": footage["size"], "seed": seed or base["seed"], **({"style": style} if style in STYLES else {}), "clips": clips, "marks": base["marks"]})
    film = Film(edit, (480, round(240 * footage["size"][1] / footage["size"][0]) * 2))
    if films:
        films.mkdir(parents=True, exist_ok=True)
        (films / f"{style}.json").write_text(json.dumps(edit, ensure_ascii=False, indent=1))
        big = Film(edit, (960, round(480 * footage["size"][1] / footage["size"][0]) * 2))
        big.write(films / f"{style}.mp4")
    pictures = [(film.frame(n)[..., ::-1] * 255 + .5).astype(np.uint8) for n in range(film.count)]
    return pictures, [(e["frame"], e["technique"], e["variant"]) for e in film.effects], film.notes + edit["notes"] + [f"empty edge {film.empty:.2%}"] * (film.empty > 0)


def styles(footage, folder, films, seed):
    ready = json.loads(CATALOG.read_text(encoding="utf-8"))["styles"]
    with ProcessPoolExecutor(4) as pool:
        made = dict(zip(ready, pool.map(styled, ready, *([v] * len(ready) for v in (footage, films, seed)))))
    rows, pages = [], []
    for name, (pictures, chosen, notes) in made.items():
        print(f"{name}: " + ", ".join(f"{t} {v}" for _, t, v in chosen) + "".join(f"\n  ! {n}" for n in notes))
        cells, names = [], {f: (t, v) for f, t, v in chosen}
        for frame in (round(m["at"] * footage["fps"]) for m in footage["film"]["marks"][1:]):
            technique, variant = names.get(frame, ("–", ""))
            around = [np.asarray(Image.fromarray(pictures[min(max(frame + f, 0), len(pictures) - 1)]).resize((240, 100))) for f in (-2, 0, 3)]
            cells.append(np.vstack([label(f"{technique} {variant}", 240, 20), *around]))
        rows += [label(f"{name}: {ready[name]['vi']}", 240 * len(cells), 26), np.hstack(cells)]
    for n in range(0, len(pictures), 3):
        tiles = [np.vstack([label(name, 480, 24), made[name][0][n]]) for name in ready]
        page = np.vstack([np.hstack(tiles[k:k + 2]) for k in range(0, len(tiles), 2)])
        pages.append(Image.fromarray(page).resize((560, round(560 * page.shape[0] / page.shape[1]))))
    base = Image.fromarray(np.vstack([np.asarray(p) for p in pages[::12]])).quantize(64, dither=Image.Dither.NONE)
    pages = [p.quantize(palette=base, dither=Image.Dither.NONE) for p in pages]
    for sub in ("gif", "sheet"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    pages[0].save(folder / "gif" / "styles.gif", save_all=True, append_images=pages[1:], duration=100, loop=0, optimize=False)
    Image.fromarray(np.vstack(rows)).save(folder / "sheet" / "styles.jpg", quality=84)


def cells_of(pictures, chosen, marks, fps):
    """Three moments around every mark, with what was made there."""
    out = []
    for frame in (round(m["at"] * fps) for m in marks):
        names = " + ".join(f"{t} {v}" for f, t, v in chosen if f == frame) or "cắt trơn"
        around = [np.asarray(Image.fromarray(pictures[min(max(frame + f, 0), len(pictures) - 1)]).resize((336, 140))) for f in (-3, 0, 4)]
        out.append(np.vstack([label(names, 336, 20), *around]))
    return np.hstack(out)


def combos(footage, folder, seed):
    """A little film for every combo: gif/combo_<name>.gif, sheet/combos.jpg."""
    ready, wanted = json.loads(CATALOG.read_text(encoding="utf-8"))["combos"], footage["combos"]
    with ProcessPoolExecutor(5) as pool:
        made = dict(zip(wanted, pool.map(styled, wanted, *([v] * len(wanted) for v in (footage, None, seed)), wanted.values())))
    rows, wide = [], 0
    for name, (pictures, chosen, notes) in made.items():
        print(f"{name}: " + ", ".join(f"{t} {v}" for _, t, v in chosen) + "".join(f"\n  ! {n}" for n in notes))
        rows.append((label(f"{name}: {ready[name]['vi']}", 336 * 4, 26), cells_of(pictures, chosen, wanted[name]["marks"], footage["fps"])))
        pages = [Image.fromarray(np.vstack([label(f"{name}: {ready[name]['vi']}", 480, 24), p])).resize((400, round(400 * (p.shape[0] + 24) / 480))) for p in pictures[::2]]
        base = Image.fromarray(np.vstack([np.asarray(p) for p in pages[::6]])).quantize(80, dither=Image.Dither.NONE)
        pages = [p.quantize(palette=base, dither=Image.Dither.NONE) for p in pages]
        pages[0].save(folder / "gif" / f"combo_{name}.gif", save_all=True, append_images=pages[1:], duration=70, loop=0, optimize=False)
    wide = max(r.shape[1] for _, r in rows)
    fill = lambda p: np.pad(p, ((0, 0), (0, max(wide - p.shape[1], 0)), (0, 0)))[:, :wide]
    Image.fromarray(np.vstack([fill(p) for row in rows for p in row])).save(folder / "sheet" / "combos.jpg", quality=84)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("footage", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--seed")
    parser.add_argument("--styles", action="store_true")
    parser.add_argument("--combos", action="store_true", help="a little film for every combo")
    parser.add_argument("--films", type=Path, help="with --styles: also an .mp4 and the edit.json of every style")
    parser.add_argument("--jobs", type=int, default=6, help="techniques at a time; each needs up to 1 GB")
    args = parser.parse_args()
    footage = json.loads(args.footage.read_text(encoding="utf-8"))
    if args.combos:
        return combos(footage, args.folder, args.seed)
    if args.styles:
        return styles(footage, args.folder, args.films, args.seed)
    names = args.names or list(catalog())
    with ProcessPoolExecutor(args.jobs) as pool:
        for name, (size, notes) in zip(names, pool.map(show, names, *([v] * len(names) for v in (footage, args.folder, args.seed or "showcase")))):
            print(f"{name}: {size / 1e6:.2f} MB | " + " | ".join(notes), flush=True)


if __name__ == "__main__":
    main()
