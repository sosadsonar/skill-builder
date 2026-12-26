#!/usr/bin/env python3
"""Camera moves as formulas: how a virtual camera goes, from the framing somebody chose. Needs nothing but Python.

    python3 scripts/camera_moves.py list [--json]                     every move, its formula and when to use it
    python3 scripts/camera_moves.py suits side --long 1.5              the moves that work from an angle (top, side, close) in that time
    python3 scripts/camera_moves.py setup crane --pose distance=7,fov=50      where the camera stands first and last: metres, degrees, millimetres
    python3 scripts/camera_moves.py make dolly_zoom --pose yaw=20,pitch=9,distance=7,fov=50,lift=1.5 --long 2 [--amount .6] [--flip] [--hit .4]

A framing: the camera looks at a point "lift" metres over the subject, from "distance" metres away, "pitch" degrees above it, "yaw" degrees round it (0 from the south,
90 from the east), with "fov" degrees across the picture. A move comes back as rows, each with "w", its place in time 0..1:
    roll                 the camera turned about the line it looks along, degrees
    side, ahead          the point it looks at, moved so many metres to the east and to the north
    focus, fstop         rack_focus only: how many metres away it is sharp, and the aperture for a camera with a sensor 36 mm wide
A move may bring its own angle: "facing" (its yaw counts from the way the subject looks: give that as turn), "eyes" (the camera sits in the head of the subject;
the rows only say which lens) or "freeze" (the scene stands still while the camera goes on).
"smooth": true means: go through all rows in one go, value = monotone cubic through the rows over ease(w), ease(x) = x * x * (3 - 2 * x), and rest only at both ends.
Without it the camera eases from row to row and rests at each. The formulas are in camera-movements/moves.json.
"""
import argparse
import json
import math
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "camera-movements" / "moves.json"
LENS = "focus", "fstop"
KEYS = "yaw", "pitch", "distance", "fov", "lift", "roll", "side", "ahead"
POSE = {"yaw": 0.0, "pitch": 20.0, "distance": 9.0, "fov": 48.0, "lift": 1.4, "roll": 0.0, "side": 0.0, "ahead": 0.0}
SNAP, PULL = .18, .45                     # seconds a crash zoom and a change of focus take
SENSOR, SOFT = .036, .05                  # metres of film; share of the picture that a point out of focus is smeared over at amount 1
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
    ahead = lambda far: {"side": pose["side"] - looking({**pose, "pitch": 0, "distance": 1}, turn)[0][0] * far, "ahead": pose["ahead"] - looking({**pose, "pitch": 0, "distance": 1}, turn)[0][1] * far}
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
        "tracking": lambda u: slid(.25 * a * across * s),
        "leading": lambda u: {"distance": d * math.exp(-.5 * a * (u - .5))},
        "overhead": lambda u: {"yaw": y + 70 * a * s * (u - .5)},
        "aerial": lambda u: ahead(.9 * a * across * s * (u - .5)),
        "pov": lambda u: {},
        "rack_focus": lambda u: {},
        "time_slice": lambda u: {"yaw": y + 180 * a * s * u},
        "swoop": lambda u: {"distance": d * math.exp(1.5 * a * (1 - u)), "pitch": p + 45 * a * (1 - u), "yaw": y + 70 * a * s * (1 - u), "roll": pose["roll"] + 18 * a * s * math.sin(math.pi * u)},
        "dutch": lambda u: {"roll": pose["roll"] + 25 * a * s * (.6 + .4 * u), "distance": d * math.exp(-.15 * (u - .5))},
        "roll": lambda u: {"roll": pose["roll"] + 360 * a * s * (1 - u)},
        "zoom": lambda u: {"fov": wide(tan(f) * math.exp(-.9 * a * s * (u - .5)))},
        "crash_zoom": lambda u: {"fov": wide(tan(f) * math.exp(.9 * a * (1 - u)))},
        "dolly_zoom": lambda u: {"distance": d * math.exp(.9 * a * s * (u - .5)), "fov": wide(tan(f) * math.exp(-.9 * a * s * (u - .5)))},
    }[name]


CURVED = {"pan": 5, "tilt": 5, "swoop": 6, "dolly_zoom": 6, "zoom": 3}       # rows for moves that are no straight line between two


def framing(name, pose, flip=False):
    """The framing a move brings along instead of the chosen one: its own angle, or as far away as it needs."""
    say = catalog()["moves"][name]
    pose = {**pose, **say.get("pose", {})}
    if "facing" in say:
        pose["yaw"] = say["facing"] * (-1 if flip and "flip" in say else 1)
    if name == "overhead":
        pose["distance"] = max(pose["distance"], 9)
    if name == "aerial":
        pose.update(pitch=max(pose["pitch"], 32), distance=max(pose["distance"], 22))
    return pose


def aperture(fov, one, two, soft):
    """The f-stop at which what is sharp at one metres is smeared over that share of the picture when it is sharp at two, and the other way round."""
    lens = SENSOR / 2 / tan(fov)
    return min(max(lens ** 2 * abs(1 / one - 1 / two) / (SENSOR * max(soft, 1e-4)), .05), 22)


def trembling(pose, a, long, turn):
    """The rows of a camera held in a hand: slow swings with quicker ones on them, no two directions alike."""
    across, right = 2 * pose["distance"] * tan(pose["fov"]), looking(pose, turn)[1]
    swing = lambda k, t: .7 * math.sin(2 * math.pi * .62 * t + 2.1 * k) + .3 * math.sin(2 * math.pi * 1.15 * t + k)
    many, rows = max(3, round(long / .16) + 1), []
    for k in range(many):
        w = k / (many - 1)
        x, y, z = (swing(q, w * long) for q in range(3))
        rows.append({"w": round(w, 4), **pose, "side": pose["side"] + right[0] * .028 * a * across * x, "ahead": pose["ahead"] + right[1] * .028 * a * across * x,
                     "lift": pose["lift"] + .02 * a * across * y, "roll": pose["roll"] + 1.4 * a * z})
    return rows


def kept(rows, limits):
    """The rows moved back into what is allowed: as a whole where they fit, else cut off. A dolly zoom keeps the size of its subject: both numbers go together."""
    for key, (low, high) in limits.items():
        values = [r[key] for r in rows]
        by = max(0, low - min(values)) - max(0, max(values) - high) if max(values) - min(values) <= high - low and key in ("pitch", "lift") else 0
        for row in rows:
            row[key] = min(max(row[key] + by, low), high)
    return rows


def make(name, pose, amount=None, flip=False, long=2.0, hit=None, turn=0.0, subject=None, limits=None, focus=None, framed=False):
    """{"rows", "smooth", "notes"} of a move. pose: the framing. long: seconds. hit: when something lands, 0..1 of the shot.
    turn: degrees the yaw is counted from (0: the map). subject: w -> [east, north, up] of what is looked at; "tripod" needs it. focus: the metres
    to the two things that "rack_focus" goes between. framed: pose has been through framing() already."""
    all_ = catalog()
    if name not in all_["moves"]:
        raise ValueError(f"no move {name}; there are {', '.join(all_['moves'])}")
    say, limits, notes = all_["moves"][name], limits or all_["limits"], []
    a = say["usual"] if amount is None else min(max(float(amount), 0.0), 1.0)
    pose = {**POSE, **{k: float(v) for k, v in pose.items() if k in KEYS}}
    pose = pose if framed else framing(name, pose, flip)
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
    if name == "handheld":
        return {"rows": kept(trembling(pose, a, long, turn), limits), "smooth": True, "notes": notes}
    if name == "rack_focus":
        one, two = [max(float(v), .3) for v in (focus or (pose["distance"], pose["distance"] * 2.5))][::-1 if flip else 1]
        if abs(1 / one - 1 / two) < .02:
            notes.append("both are about as far away: the focus has nowhere to go")
        half, stop = min(PULL / long / 2, .3), round(aperture(pose["fov"], one, two, SOFT * a), 3)
        rows = [{"w": round(w, 4), **pose, "focus": round(f, 3), "fstop": stop} for w, f in ((0, one), (.5 - half, one), (.5 + half, two), (1, two))]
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


def standing(pose):
    """How to put up the camera of a pose for somebody who holds a real one: metres behind, to the right of and over the foot of the subject as the yaw
    counts, how far it is turned and tilted, and its lens in millimetres (a full-frame camera)."""
    (x, y, z), _ = looking(pose)
    return {"right": x + pose["side"], "behind": -(y + pose["ahead"]), "high": z + pose["lift"], "turned": -pose["yaw"], "down": pose["pitch"], "roll": pose["roll"], "mm": SENSOR / 2 / tan(pose["fov"]) * 1000}


def setup(made, moments=(0, .5, 1)):
    """[(w, standing)] of a move."""
    return [(w, standing(at(made, w))) for w in moments]


def drawing(made, side=False, size=(320, 220)):
    """The setup as an SVG: from above (the subject looks up, away from the camera at yaw 0) or from its right side; dashed is the way, faint the first place."""
    (W, H), told = size, [at(made, k / 24) for k in range(25)]
    spots = [looking(p)[0] for p in told]
    spots = [((p["ahead"] + y, -(p["lift"] + z)) if side else (p["side"] + x, -(p["ahead"] + y))) for p, (x, y, z) in zip(told, spots)]
    goals = [((p["ahead"], -p["lift"]) if side else (p["side"], -p["ahead"])) for p in told]
    body = [(0, 0), (0, -2)] if side else [(0, 0)]
    xs, ys = zip(*spots, *body)
    k = min((W - 60) / max(max(xs) - min(xs), 6), (H - 60) / max(max(ys) - min(ys), 4))
    dot = lambda p: (round((p[0] - (min(xs) + max(xs)) / 2) * k + W / 2, 1), round((p[1] - (min(ys) + max(ys)) / 2) * k + H / 2, 1))
    def seen(n, faint):
        (x, y), (gx, gy), half = dot(spots[n]), dot(goals[n]), math.atan(tan(told[n]["fov"]) * (9 / 16 if side else 1))
        way_, far = math.atan2(gy - y, gx - x), max(24, min(math.hypot(gx - x, gy - y) * 1.1, 110))
        rim = " ".join(f"{x + far * math.cos(way_ + q):.1f},{y + far * math.sin(way_ + q):.1f}" for q in (-half, half))
        return f'<polygon points="{x},{y} {rim}" fill="#e8a33d" fill-opacity="{.1 if faint else .3}" stroke="#e8a33d" stroke-opacity="{.4 if faint else 1}"/><circle cx="{x}" cy="{y}" r="4" fill="{"none" if faint else "#e8a33d"}" stroke="#e8a33d"/>'
    (x0, y0), (x1, y1) = dot(body[0]), dot(body[-1])
    who = f'<path d="M{x0} {y0}V{y1}" stroke="#fff" stroke-width="5"/><path d="M8 {y0}H{W - 8}" stroke="#fff" stroke-opacity=".3"/>' if side else f'<circle cx="{x0}" cy="{y0}" r="5" fill="#fff"/>'
    line = " ".join(f"{x},{y}" for x, y in map(dot, spots))
    lens = " → ".join(dict.fromkeys(f"{standing(told[n])['mm']:.0f} mm" for n in (0, -1)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#141414"/>{who}{seen(0, True)}'
            f'<polyline points="{line}" fill="none" stroke="#e8a33d" stroke-dasharray="5 4"/>{seen(-1, False)}<text x="8" y="16" fill="#bbb" font-family="sans-serif" font-size="11">{"SIDE" if side else "TOP"} · {lens}</text></svg>')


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
    parser.add_argument("what", choices=("list", "suits", "make", "setup"))
    parser.add_argument("name", nargs="?")
    parser.add_argument("--pose", default="", help="yaw=20,pitch=9,distance=7,fov=50,lift=1.5")
    parser.add_argument("--amount", type=float)
    parser.add_argument("--long", type=float, default=2.0)
    parser.add_argument("--hit", type=float)
    parser.add_argument("--focus", help="metres to the two things rack_focus goes between: 4,9")
    parser.add_argument("--svg", type=Path, help="setup: also draws it from above and from the side, <name>.top.svg and <name>.side.svg in this folder")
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
            made = make(args.name, dict(v.split("=") for v in args.pose.split(",") if v), args.amount, args.flip, args.long, args.hit,
                        focus=[float(v) for v in args.focus.split(",")] if args.focus else None)
            if args.what == "setup":
                told = setup(made)
                if args.svg:
                    args.svg.mkdir(parents=True, exist_ok=True)
                    for side in (False, True):
                        (args.svg / f"{args.name}.{'side' if side else 'top'}.svg").write_text(drawing(made, side), encoding="utf-8")
                if args.json:
                    return print(json.dumps([{"w": w, **{k: round(v, 2) for k, v in s.items()}} for w, s in told], indent=1))
                print("".join(f"{'':8s}{'right':>8s}{'behind':>8s}{'high':>8s}{'turned':>8s}{'down':>8s}{'roll':>8s}{'lens':>8s}"))
                for w, s in told:
                    print(f"{ {0: 'first', .5: 'middle', 1: 'last'}[w]:8s}" + "".join(f"{s[k]:8.1f}" for k in ("right", "behind", "high", "turned", "down", "roll")) + f"{s['mm']:6.0f}mm")
                return
            made["rows"] = [{k: round(v, 3) for k, v in r.items()} for r in made["rows"]]
            print(json.dumps(made, ensure_ascii=False, indent=1))
    except (ValueError, KeyError) as problem:
        parser.exit(1, f"error: {problem}\n")


if __name__ == "__main__":
    main()
