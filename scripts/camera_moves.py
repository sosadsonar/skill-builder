#!/usr/bin/env python3
"""Camera moves as formulas: how a virtual camera goes, from the framing somebody chose. Needs nothing but Python.

    python3 scripts/camera_moves.py list [--json]                     every move, its formula and when to use it
    python3 scripts/camera_moves.py suits side --long 1.5              the moves that work from an angle (top, side, close) in that time
    python3 scripts/camera_moves.py make dolly_zoom --pose yaw=20,pitch=9,distance=7,fov=50,lift=1.5 --long 2 [--amount .6] [--flip] [--hit .4]

A framing: the camera looks at a point "lift" metres over the subject, from "distance" metres away, "pitch" degrees above it, "yaw" degrees round it (0 from the south,
90 from the east), with "fov" degrees across the picture. A move comes back as rows, each with "w", its place in time 0..1:
    roll                 the camera turned about the line it looks along, degrees
    side, ahead          the point it looks at, moved so many metres to the east and to the north
"smooth": true means: go through all rows in one go, value = monotone cubic through the rows over ease(w), ease(x) = x * x * (3 - 2 * x), and rest only at both ends.
Without it the camera eases from row to row and rests at each. The formulas are in camera-movements/moves.json.
"""
import argparse
import json
import math
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "camera-movements" / "moves.json"
KEYS = "yaw", "pitch", "distance", "fov", "lift", "roll", "side", "ahead"
POSE = {"yaw": 0.0, "pitch": 20.0, "distance": 9.0, "fov": 48.0, "lift": 1.4, "roll": 0.0, "side": 0.0, "ahead": 0.0}
SNAP = .18                                # seconds a crash zoom takes
ease = lambda x: x * x * (3 - 2 * x)
tan, wide = lambda fov: math.tan(math.radians(fov) / 2), lambda t: math.degrees(2 * math.atan(t))


def catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def looking(pose, turn=0.0):
    """(from the point looked at to the camera, to the right) as [east, north, up] of a pose; turn: degrees its yaw is counted from."""
    yaw, pitch = math.radians(pose["yaw"] + turn), math.radians(pose["pitch"])
    return [math.sin(yaw) * math.cos(pitch) * pose["distance"], -math.cos(yaw) * math.cos(pitch) * pose["distance"], math.sin(pitch) * pose["distance"]], [math.cos(yaw), math.sin(yaw)]


def seen_from(pose, away, turn=0.0):
    """The pose with yaw, pitch and distance of a camera that stands there from the point looked at."""
    far = max(math.sqrt(sum(v * v for v in away)), 1e-6)
    yaw = math.degrees(math.atan2(away[0], -away[1])) - turn
    return {**pose, "yaw": yaw + 360 * round((pose["yaw"] - yaw) / 360), "pitch": math.degrees(math.asin(max(-1, min(1, away[2] / far)))), "distance": far}


def turned_to(pose, right=0.0, up=0.0, turn=0.0):
    """The camera stays, and looks at a point so many metres farther right and up."""
    (x, y, z), (rx, ry) = looking(pose, turn)
    return seen_from({**pose, "side": pose["side"] + rx * right, "ahead": pose["ahead"] + ry * right, "lift": pose["lift"] + up}, [x - rx * right, y - ry * right, z - up], turn)


def way(name, pose, a, s, turn):
    """u -> pose: the formula of a move."""
    y, p, d, f, l = (pose[k] for k in KEYS[:5])
    across = 2 * d * tan(f)
    slid = lambda far: {"side": pose["side"] + looking(pose, turn)[1][0] * far, "ahead": pose["ahead"] + looking(pose, turn)[1][1] * far}
    return {
        "still": lambda u: {},
        "in": lambda u: {"distance": d * math.exp(-a * (u - .5))},
        "out": lambda u: {"distance": d * math.exp(a * (u - .5))},
        "left": lambda u: {"yaw": y - 90 * a * (u - .5)},
        "right": lambda u: {"yaw": y + 90 * a * (u - .5)},
        "up": lambda u: {"pitch": p + 40 * a * (u - .5)},
        "down": lambda u: {"pitch": p - 40 * a * (u - .5)},
        "orbit": lambda u: {"yaw": y + 360 * a * s * (u - .5)},
        "helix": lambda u: {"yaw": y + 180 * a * s * (1 - u), "pitch": p + 40 * a * (1 - u), "distance": d * math.exp(.7 * a * (1 - u))},
        "crane": lambda u: {"pitch": p + 35 * a * (1 - u if s > 0 else u), "distance": d * math.exp(.5 * a * (1 - u if s > 0 else u))},
        "pedestal": lambda u: {"lift": l + 2 * a * s * (u - .5)},
        "truck": lambda u: slid(.6 * a * across * s * (u - .5)),
        "pan": lambda u: turned_to(pose, right=.8 * a * across * s * (u - .5), turn=turn),
        "tilt": lambda u: turned_to(pose, up=.45 * a * across * s * (u - .5), turn=turn),
        "swoop": lambda u: {"distance": d * math.exp(1.5 * a * (1 - u)), "pitch": p + 45 * a * (1 - u), "yaw": y + 70 * a * s * (1 - u), "roll": pose["roll"] + 18 * a * s * math.sin(math.pi * u)},
        "dutch": lambda u: {"roll": pose["roll"] + 25 * a * s * (.6 + .4 * u), "distance": d * math.exp(-.15 * (u - .5))},
        "roll": lambda u: {"roll": pose["roll"] + 180 * a * s * (1 - u)},
        "zoom": lambda u: {"fov": wide(tan(f) * math.exp(-.9 * a * s * (u - .5)))},
        "crash_zoom": lambda u: {"fov": wide(tan(f) * math.exp(.9 * a * (1 - u)))},
        "dolly_zoom": lambda u: {"distance": d * math.exp(.9 * a * s * (u - .5)), "fov": wide(tan(f) * math.exp(-.9 * a * s * (u - .5)))},
    }[name]


CURVED = {"pan": 5, "tilt": 5, "swoop": 6, "dolly_zoom": 6, "zoom": 3}       # rows for moves that are no straight line between two


def kept(rows, limits):
    """The rows moved back into what is allowed: as a whole where they fit, else cut off. A dolly zoom keeps the size of its subject: both numbers go together."""
    for key, (low, high) in limits.items():
        values = [r[key] for r in rows]
        by = max(0, low - min(values)) - max(0, max(values) - high) if max(values) - min(values) <= high - low and key in ("pitch", "lift") else 0
        for row in rows:
            row[key] = min(max(row[key] + by, low), high)
    return rows


def make(name, pose, amount=None, flip=False, long=2.0, hit=None, turn=0.0, subject=None, limits=None):
    """{"rows", "smooth", "notes"} of a move. pose: the framing. long: seconds. hit: when something lands, 0..1 of the shot.
    turn: degrees the yaw is counted from (0: the map). subject: w -> [east, north, up] of what is looked at; "tripod" needs it."""
    all_ = catalog()
    if name not in all_["moves"]:
        raise ValueError(f"no move {name}; there are {', '.join(all_['moves'])}")
    say, limits, notes = all_["moves"][name], limits or all_["limits"], []
    a = say["usual"] if amount is None else min(max(float(amount), 0.0), 1.0)
    pose = {**POSE, **{k: float(v) for k, v in pose.items() if k in KEYS}}
    if long < say.get("least", 0):
        notes.append(f"{name} wants {say['least']} s or more, there are {long:.1f}")
    if name == "tripod":
        if subject is None:
            raise ValueError("tripod needs the way of its subject")
        middle, rows = subject(.5), []
        camera = [m + v for m, v in zip(middle, looking(pose, turn)[0])]
        for w in (0, .2, .4, .6, .8, 1):
            away = [c - v for c, v in zip(camera, subject(w))]
            rows.append({"w": w, **seen_from(pose if not rows else {**pose, "yaw": rows[-1]["yaw"]}, away, turn)})
        return {"rows": kept(rows, limits), "smooth": True, "notes": notes}
    go = way(name, pose, a, -1 if flip else 1, turn)
    if name == "dolly_zoom":                             # as far as distance and lens both may go: beyond, the subject would change its size
        far, lens = limits["distance"], limits["fov"]
        across = pose["distance"] * tan(pose["fov"])
        far = max(far[0], across / tan(lens[1])), min(far[1], across / tan(lens[0]))
        most = 2 * min(math.log(max(pose["distance"] / far[0], 1)), math.log(max(far[1] / pose["distance"], 1))) / .9
        if a > most:
            notes.append(f"amount {a:.2f} cut to {most:.2f}: the lens or the distance ends there")
            go = way(name, pose, most, -1 if flip else 1, turn)
    if name == "crash_zoom":
        lands = min(max(.5 if hit is None else hit, SNAP / long + .05), .98) if long > SNAP * 1.5 else .98
        steps = [(0, 0), (max(lands - SNAP / long, .01), 0), (lands, 1), (1, 1)]
        return {"rows": kept([{"w": round(w, 4), **pose, **go(u)} for w, u in steps], limits), "smooth": True, "notes": notes}      # flat, up, flat: the cubic rests at both
    many = CURVED.get(name, 2)
    rows = [{"w": k / (many - 1), **pose, **go(ease(k / (many - 1)))} for k in range(many)]
    return {"rows": kept(rows, limits), "smooth": many > 2, "notes": notes}


def at(made, w):
    """The pose of a move at a moment, as a renderer has to play it."""
    rows, w = made["rows"], min(max(w, 0.0), 1.0)
    if not made["smooth"] or len(rows) < 3:
        k = min(max(sum(1 for r in rows if r["w"] <= w) - 1, 0), len(rows) - 2)
        x = ease(min(max((w - rows[k]["w"]) / max(rows[k + 1]["w"] - rows[k]["w"], 1e-6), 0), 1))
        return {q: rows[k][q] + (rows[k + 1][q] - rows[k][q]) * x for q in KEYS}
    xs, now = [ease(r["w"]) for r in rows], ease(w)
    return {q: _along(xs, [r[q] for r in rows], now) for q in KEYS}


def _along(xs, ys, x):
    last = len(xs) - 1
    k = next((i for i in range(last - 1) if x <= xs[i + 1]), last - 1)
    gap = max(xs[k + 1] - xs[k], 1e-6)
    t = (x - xs[k]) / gap
    rise = [(ys[i + 1] - ys[i]) / max(xs[i + 1] - xs[i], 1e-6) for i in range(last)]

    def slope(i):
        if i in (0, last):
            return rise[0 if i == 0 else -1]
        p, q = rise[i - 1], rise[i]
        return 0.0 if p * q <= 0 else 2 * p * q / (p + q)
    return (2 * t ** 3 - 3 * t * t + 1) * ys[k] + (t ** 3 - 2 * t * t + t) * gap * slope(k) + (3 * t * t - 2 * t ** 3) * ys[k + 1] + (t ** 3 - t * t) * gap * slope(k + 1)


def suits(view, long=None):
    """The moves that work from an angle, and in that time."""
    return [n for n, m in catalog()["moves"].items() if view in m["suits"] and (long is None or long >= m.get("least", 0))]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("list", "suits", "make"))
    parser.add_argument("name", nargs="?")
    parser.add_argument("--pose", default="", help="yaw=20,pitch=9,distance=7,fov=50,lift=1.5")
    parser.add_argument("--amount", type=float)
    parser.add_argument("--long", type=float, default=2.0)
    parser.add_argument("--hit", type=float)
    parser.add_argument("--flip", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.what == "list":
            moves = catalog()["moves"]
            print(json.dumps(moves, ensure_ascii=False, indent=1) if args.json else "\n".join(f"{n:11s} {m['vi']:14s} {m['formula']}\n{'':26s} {m['use']}" for n, m in moves.items()))
        elif not args.name:
            parser.error(f"{args.what} needs a name")
        elif args.what == "suits":
            print(" ".join(suits(args.name, args.long)))
        else:
            made = make(args.name, dict(v.split("=") for v in args.pose.split(",") if v), args.amount, args.flip, args.long, args.hit)
            made["rows"] = [{k: round(v, 3) for k, v in r.items()} for r in made["rows"]]
            print(json.dumps(made, ensure_ascii=False, indent=1))
    except (ValueError, KeyError) as problem:
        parser.exit(1, f"error: {problem}\n")


if __name__ == "__main__":
    main()
