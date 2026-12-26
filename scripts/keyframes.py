#!/usr/bin/env python3
"""Keyframes for cuts and hits: ranges instead of fixed numbers, the same seed always gives the same keyframes.

    python3 scripts/keyframes.py list                                   the techniques, when to use them, their ranges
    python3 scripts/keyframes.py make hit_shake --strength .8 --seed film:3 [--variant kick] [--set far=.01] [-o k.json]
    python3 scripts/keyframes.py suits top [close]                      what suits a camera angle, or a cut from one to another; the combos
    python3 scripts/keyframes.py plan marks.json -o edit.json           chooses and makes one effect for every mark
    python3 scripts/keyframes.py frames k.json                          one row per frame (CSV), for any other program
    python3 scripts/keyframes.py eases [overshoot]                      the easings, or one of them as rows of time and place
"list", "suits" and "eases" print JSON with --json, for an interface.

marks.json: {"fps": 30, "size": [1920, 804], "seed": "film", "marks": [{"at": 12.4, "kind": "hit", "strength": .8, "direction": 20,
"focus": [.4, .5], "use": "speed_ramp", "ease": "overshoot"}]}. The times come from the editor or from the match, never from guessing beats. "kind" is cut, hit, drop or
calm; "cut": true when a hit or a drop is also a cut; "use" (a technique, or "none"), "variant" and "set" are optional and win over chance. "direction" is where things move on the screen (0 right, 90 down).

Which move suits which camera is in techniques.json ("views", "combos", "suits" of every technique) and plan keeps to it: each of the "clips" says
"view": top, side, close or eyes (two of them, ["top", "side"], when the camera changes on the way), and may name a "combo". Without clips: "views": [[0, "top"], [2.4, "close"]]. A cut between different angles
stays plain, unless an effect fills the picture there ("burst": true on the mark). A "use" that does not suit is an error; "force": true insists.

"ease" is how a move runs from its start to its end: linear, in, out, in_out, overshoot, bounce, elastic, one of the thirty of easings.net (easeInSine,
easeOutBack, easeInOutExpo ...), or four numbers of your own [x1, y1, x2, y2]. Over a cut it runs through both shots: its first half carries the old picture away, its second half brings the new one in. Without it every
technique keeps the curves it was made with. What changes time (hit_stop, speed_ramp, freeze, rewind) takes none that goes back, or the film would run
backwards for a moment; "force": true on the mark insists here too, and inside a clip with "velocity".

"velocity" on a clip ({} or values of its own, see "velocity" in techniques.json) is the velocity edit of short videos: the whole clip runs slowly and leaps
forward for a moment on every beat, with a zoom, a shake and blur in the leap. Beats: "beats": [seconds of the film] of the whole film, the hits of the
clip, its cuts; without beats of a song one every "every" seconds. From one beat to the next exactly as much is shown as at normal speed, so hits, cuts
and sound stay where they are. hit_stop and speed_ramp give way inside such a clip.

How a value is found: the range in keyframes/techniques.json, then the strength of the hit, the room to the neighbouring marks, and last a small
draw from the seed. What belongs together is drawn together. The speed of a zoom is the same on both sides of a cut.
Result: {"tracks": {"a.scale": [[frame, value, [x1, y1, x2, y2]], ...]}} with frame 0 at the mark; the four numbers are the cubic Bezier
that leads to that key, as in CSS, After Effects, Blender and Unreal. a is the picture before the cut, b the one after it. x is a share of the
width, y of the height. "margin" is how much bigger than the frame the picture has to be so that no edge shows. Only Python is needed.
"""
import argparse
import bisect
import csv
import json
import math
from pathlib import Path
import random
import sys

CATALOG = Path(__file__).resolve().parents[1] / "keyframes" / "techniques.json"
LINE, IN, OUT, BOTH = (0, 0, 1, 1), (.60, 0, .85, .40), (.15, .60, .40, 1), (.42, 0, .30, 1)
BOTH_WAYS = (.37, 0, .63, 1)                # from one end of a swing to the other, as a sine
REST = {"scale": 1.0, "x": 0.0, "y": 0.0, "rot": 0.0, "skew": 0.0, "speed": 1.0, "white": 0.0, "dark": 0.0, "hush": 0.0, "gain": 1.0, "split": 0.0}
ROOM = .45                                # share of the time to the next mark that an effect may take
RAMP_SOURCE, RAMP_ROOM = 2, .6           # slow motion chosen by itself: a shot with twice the pictures of the film, seconds until the next mark


def bezier(curve, x):
    """The height of a cubic Bezier from 0, 0 to 1, 1 at x."""
    x1, y1, x2, y2 = curve
    if tuple(curve) == LINE or x <= 0 or x >= 1:
        return min(max(x, 0.0), 1.0)
    low, high = 0.0, 1.0
    for _ in range(40):
        t = (low + high) / 2
        if 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3 < x:
            low = t
        else:
            high = t
    return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3


def bounce(x):
    n, d = 7.5625, 2.75
    for start, middle, up in ((1, 0, 0), (2, 1.5, .75), (2.5, 2.25, .9375), (3, 2.625, .984375)):
        if x < start / d:
            return n * (x - middle / d) ** 2 + up
    return 1.0


def elastic(x):
    return 0.0 if x <= 0 else 1.0 if x >= 1 else 2 ** (-10 * x) * math.sin((x * 10 - .75) * 2 * math.pi / 3) + 1


FAMILIES = {                              # how each family of the library gathers speed, 0..1; "out" and "in-out" are the same way turned round
    "Sine": lambda x: 1 - math.cos(x * math.pi / 2), "Quad": lambda x: x ** 2, "Cubic": lambda x: x ** 3, "Quart": lambda x: x ** 4, "Quint": lambda x: x ** 5,
    "Expo": lambda x: 0.0 if x <= 0 else 2 ** (10 * x - 10), "Circ": lambda x: 1 - math.sqrt(max(1 - x * x, 0)), "Back": lambda x: 2.70158 * x ** 3 - 1.70158 * x ** 2,
    "Elastic": lambda x: 1 - elastic(1 - x), "Bounce": lambda x: 1 - bounce(1 - x)}


def turned(family, way):
    """easeIn, easeOut or easeInOut of a family, under the names of easings.net."""
    gather = FAMILIES[family]
    if way == "InOut" and family in ("Back", "Elastic"):  # these two swing a little less far when they do it twice
        back, wave = 1.70158 * 1.525, 2 * math.pi / 4.5
        gather = (lambda x: x * x * ((back + 1) * x - back)) if family == "Back" else lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else -2 ** (10 * x - 10) * math.sin((10 * x - 11.125) * wave)
    run = {"In": gather, "Out": lambda x: 1 - gather(1 - x), "InOut": lambda x: gather(2 * x) / 2 if x < .5 else 1 - gather(2 - 2 * x) / 2}[way]
    return lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else run(x)


LIBRARY = {f"ease{way}{family}": turned(family, way) for family in FAMILIES for way in ("In", "Out", "InOut")}
EASES = {"linear": LINE, "in": (.32, 0, .67, 0), "out": (.33, 1, .68, 1), "in_out": (.65, 0, .35, 1), "overshoot": (.34, 1.56, .64, 1), "bounce": bounce, "elastic": elastic, **LIBRARY}
MOST_SPEED = 4.5                          # of a leap: faster than that a picture is only a smear
GOES_BACK = {"overshoot", "bounce", "elastic", *(name for name in LIBRARY if name.endswith(("Back", "Elastic", "Bounce")))}
TIME = {"hit_stop", "speed_ramp", "freeze", "rewind"}


def easing(ease):
    """The function 0..1 -> 0..1 of a name or of four numbers."""
    if isinstance(ease, str):
        if ease not in EASES:
            raise ValueError(f"no ease {ease}; there are {', '.join(EASES)}, or four numbers")
        ease = EASES[ease]
    elif len(ease) != 4 or not all(isinstance(v, (int, float)) for v in ease) or not (0 <= ease[0] <= 1 and 0 <= ease[2] <= 1):
        raise ValueError("an ease of your own is [x1, y1, x2, y2], x1 and x2 between 0 and 1")
    return ease if callable(ease) else lambda x: bezier(ease, x)


def takes(name, ease):
    """Why a technique cannot take an ease, or \"\"."""
    back = ease in GOES_BACK if isinstance(ease, str) else not (0 <= ease[1] <= 1 and 0 <= ease[3] <= 1)
    return f"{name} changes time: an ease that goes back plays the film backwards for a moment. \"force\": true insists" if name in TIME and back else ""


def value(keys, frame):
    """A track at any frame, also between two; before the first and after the last key it stands still. Two keys on one frame are a jump."""
    k = bisect.bisect_right(keys, frame, key=lambda key: key[0]) - 1
    if k < 0:
        return keys[0][1]
    if k == len(keys) - 1:
        return keys[-1][1]
    (f0, v0, _), (f1, v1, curve) = keys[k], keys[k + 1]
    return v0 + (v1 - v0) * bezier(curve, (frame - f0) / (f1 - f0))


def at(effect, name, frame):
    keys = effect["tracks"].get(name)
    return value(keys, frame) if keys else REST[name.split(".")[-1]]


class Draw:
    """Values out of the ranges: strength and room first, chance last."""

    def __init__(self, spec, seed, strength, room, fps, fixed, pace=None):
        self.spec, self.chance, self.strength, self.room, self.fps, self.fixed = spec, random.Random(seed), strength, room, fps, dict(fixed)
        self.pace, self.got, self.notes = self.chance.random(), {}, []
        if pace is not None:
            self.pace = (self.pace + pace) / 2
        unknown = set(self.fixed) - set(spec["params"])
        if unknown:
            raise ValueError(f"no parameter {', '.join(sorted(unknown))}; there are {', '.join(spec['params'])}")

    def __call__(self, name):
        if name in self.got:
            return self.got[name]
        low, high, unit, by = self.spec["params"][name]
        free = self.chance.random()                      # drawn even if not needed: one fixed value does not change the others
        share = {"strength": self.strength + (free - .5) * .3, "-strength": 1 - self.strength + (free - .5) * .3, "pace": .7 * self.pace + .3 * free, "free": free}[by]
        out = low + (high - low) * min(max(share, 0), 1)
        if name in self.fixed:
            out = float(self.fixed[name])
            if not low <= out <= high:
                self.notes.append(f"{name} {out:g} is outside of the range {low:g} to {high:g}")
        self.got[name] = out
        return out

    def times(self, before=(), after=()):
        """Lengths in frames; all shortened together when a neighbour is close."""
        out = {}
        for names, room in ((before, self.room[0]), (after, self.room[1])):
            long = sum(self(n) for n in names)
            squeeze = min(1.0, room * ROOM / long) if room and long else 1.0
            if squeeze < .6:
                self.notes.append(f"only {room:.2f} s to the next mark: {' + '.join(names)} cut to {squeeze:.0%}; a plain cut may be better")
            for n in names:
                self.got[n] = self(n) * squeeze
                out[n] = max(1, round(self.got[n] * self.fps))
        return [out[n] for n in (*before, *after)]

    def curve(self, base):
        """A little different every time, never so much that it stops being the same kind of curve."""
        x1, y1, x2, y2 = base
        move = lambda v: min(max(v + (self.chance.random() - .5) * .08, 0), 1) if 0 < v < 1 else v
        return tuple(round(v, 4) for v in (move(x1), y1, move(x2), y2))


def leave(curve):
    """How fast a curve ends, per unit of its length."""
    return (1 - curve[3]) / max(1 - curve[2], 1e-3)


def arrive(speed, base=OUT):
    """OUT with a given speed at its start."""
    x1 = min(base[0], .98 / max(speed, 1e-3))
    return (round(x1, 4), round(min(speed * x1, 1), 4), base[2], base[3])


def side(c):
    """The nearest of right, down, left, up as (dx, dy)."""
    return ((1, 0), (0, 1), (-1, 0), (0, -1))[round(c["direction"] / 90) % 4]


def heading(c):
    angle = math.radians(c["direction"])
    return math.cos(angle), math.sin(angle)


# --- the techniques: each returns its tracks
def punch_cut(d, c):
    before, after = d.times(["before"], ["after"])
    curve, a, b = d.curve(IN), d("deep"), d("deep_b")
    speed = a * leave(curve) / before / (1 + a)          # share of the size per frame at the cut
    if c["variant"] == "bounce":
        return {"a.scale": [[-before, 1, LINE], [0, 1 + a, curve]], "b.scale": [[0, 1 + b, LINE], [after, 1, arrive(speed * (1 + b) * after / b)]]}
    return {"a.scale": [[-before, 1, LINE], [0, 1 + a, curve]], "b.scale": [[0, 1, LINE], [after, 1 + b, arrive(speed * after / b)], [round(after * 2.5), 1, BOTH]]}


def slide(d, c):
    long, = d.times(after=["long"])
    first, last = -math.floor(long / 2), math.ceil(long / 2)
    (dx, dy), skew = side(c), d("skew")
    over = d("over") if c["variant"] == "overshoot" else 0.0
    name, sign = ("x", dx) if dx else ("y", dy)
    curve = d.curve((.55, 0, .20, 1))
    rows = lambda start: [[first, start, LINE], [last, start + sign * (1 + over), curve], *([[last + max(2, round(long * .6)), start + sign, BOTH]] if over else [])]
    tilt = [[first, 0, LINE], [(first + last) / 2, -sign * skew if dx else 0, BOTH], [last, 0, BOTH]]
    return {f"a.{name}": rows(0), f"b.{name}": rows(-sign), "a.skew": tilt, "b.skew": tilt}


def whip(d, c):
    before, after = d.times(["before"], ["after"])
    (dx, dy), far, roll = heading(c), d("far"), d("roll") * d.chance.choice((-1, 1))
    curve = d.curve(IN)
    back = far * (1.0 if c["variant"] == "even" else .75)
    soft = arrive(far * leave(curve) / before * after / back)
    out = {}
    for name, part in (("x", dx), ("y", dy * c["size"][0] / c["size"][1])):
        out[f"a.{name}"] = [[-before, 0, LINE], [0, part * far, curve]]
        out[f"b.{name}"] = [[0, -part * back, LINE], [after, 0, soft]]
    return {**out, "a.rot": [[-before, 0, LINE], [0, roll, curve]], "b.rot": [[0, roll * .6, LINE], [after, 0, OUT]]}


def roll_cut(d, c):
    before, after = d.times(["before"], ["after"])
    turn, curve, deep = d("turn") * d.chance.choice((-1, 1)), d.curve(IN), d("deep")
    back = turn * .7
    out = {"a.rot": [[-before, 0, LINE], [0, turn, curve]], "b.rot": [[0, -back, LINE], [after, 0, arrive(abs(turn) * leave(curve) / before * after / abs(back))]]}
    if c["variant"] == "zoom":
        out.update({"a.scale": [[-before, 1, LINE], [0, 1 + deep, curve]], "b.scale": [[0, 1 + deep, LINE], [after, 1, OUT]]})
    return out


def smooth_shake(d, c):
    """Swings that grow into the cut and die away after it, on one line for both pictures: the cut falls where the swing is fastest."""
    before, after = d.times(["before"], ["after"])
    kind, tall = c["variant"], c["size"][0] / c["size"][1]
    far, turn, deep, sign = d("far"), d("turn"), d("deep"), d.chance.choice((-1, 1))
    half = max(3, round(c["fps"] / d("beat") / 2))       # frames from one end of a swing to the other
    (dx, dy), (sx, sy, sr) = heading(c), {"sway": (1, .35, .5), "loop": (.8, .8, .5), "roll": (.35, .25, 1)}[kind]
    ends = [f for f in (-half / 2 - half * k for k in range(9)) if f > -before] [::-1] + [half / 2 + half * k for k in range(9) if half / 2 + half * k < after]
    size = lambda f: (1 - abs(f) / (before if f < 0 else after)) ** 1.4 / (1 - half / 2 / max(before, after, half)) ** 1.4
    rows = {"x": [[-before, 0, LINE]], "y": [[-before, 0, LINE]], "rot": [[-before, 0, LINE]]}
    for f in ends:
        way = sign * (1 if round((f - half / 2) / half) % 2 else -1) * min(size(f), 1)
        late = way * (d.chance.uniform(.75, 1.1) if kind == "loop" else 1)
        rows["x"].append([f, way * far * (dx * sx - dy * sy * .4), BOTH_WAYS])
        rows["y"].append([f, late * far * (dy * sx + dx * sy * .4) * tall, BOTH_WAYS])
        rows["rot"].append([f, way * turn * sr, BOTH_WAYS])
    if kind == "loop":                                   # up and down comes a quarter of a swing later: the picture goes round
        rows["y"] = [rows["y"][0], *([f + half / 4, v, k] for f, v, k in rows["y"][1:] if f + half / 4 < after)]
    for keys in rows.values():
        keys.append([after, 0, BOTH_WAYS])
    grow = d.curve(IN)
    return {**rows, "a.scale": [[-before, 1, LINE], [0, 1 + deep, grow]], "b.scale": [[0, 1 + deep, LINE], [after, 1, OUT]]}


def flash_cut(d, c):
    up, down = d.times(["up"], ["down"])
    peak = d("peak")
    name, rest, top = {"white": ("white", 0, peak), "dark": ("dark", 0, peak), "burn": ("gain", 1, 1 + 3.5 * peak)}[c["variant"]]
    return {name: [[-up, rest, LINE], [0, top, d.curve(IN)], [down, rest, d.curve(OUT)]]}


def mask_reveal(d, c):
    long, = d.times(after=["long"])
    d("soft"), d("rough")
    return {"mask": [[0, 0, LINE], [long, 1, d.curve((.30, 0, .55, 1) if c["variant"] == "spread" else (.50, 0, .75, .75))]]}


def dissolve(d, c):
    long, = d.times(after=["long"])
    half = max(1, round(long / 2))                       # both pictures are there on both sides of the cut
    d("deep")
    return {"mask": [[-half, 0, LINE], [half, 1, d.curve((.35, 0, .65, 1))]]}


def morph(d, c):
    long, = d.times(after=["long"])
    half = max(1, round(long / 2))
    return {"mask": [[-half, 0, LINE], [half, 1, d.curve((.45, 0, .55, 1))]]}


def dip(d, c):
    up, still, down = d.times(["up"], ["hold", "down"])
    half = max(1, round(still / 2))
    return {"white" if c["variant"] == "white" else "dark": [[-up - half, 0, LINE], [-half, 1, d.curve(IN)], [half, 1, LINE], [half + down, 0, d.curve(OUT)]]}


def smash_cut(d, c):
    """From silence into the noise: everything goes quiet, then the next picture comes down with a blow. "hush" is for the sound: how much of it is gone, 0..1."""
    quiet, after = d.times(["quiet"], ["after"])
    far, deep, beat = d("far"), d("deep"), 11.0
    fade = lambda n: math.exp(-3.2 * n / after) * (1 - n / after)
    (dx, dy), tall = heading(c), c["size"][0] / c["size"][1]
    swing = [far * math.cos(2 * math.pi * min(beat, c["fps"] / 2.6) * n / c["fps"]) * fade(n) for n in range(after + 1)]
    out = {"hush": [[-quiet, 0, LINE], [-quiet + max(1, round(quiet * .3)), 1, BOTH], [0, 1, LINE], [0, 0, LINE]], "b.scale": [[0, 1 + deep, LINE], [after, 1, d.curve((.10, .55, .35, 1))]],
           "b.x": [[n, dx * v, LINE] for n, v in enumerate(swing)], "b.y": [[n, dy * v * tall, LINE] for n, v in enumerate(swing)]}
    if c["variant"] == "black":
        hold = min(max(1, round(d("hold") * c["fps"])), max(1, quiet - 1))
        out["dark"] = [[-hold, 0, LINE], [-hold, 1, LINE], [0, 1, LINE], [0, 0, LINE]]
    return out


def wipe(d, c):
    long, = d.times(after=["long"])
    d("soft")
    return {"mask": [[0, 0, LINE], [long, 1, d.curve(BOTH)]]}


def freeze(d, c):
    still, = d.times(after=["still"])
    out = {"speed": [[0, 1, LINE], [0, 0, LINE], [still, 0, LINE], [still, 1, LINE]]}
    if c["variant"] == "push":
        out["scale"] = [[0, 1, LINE], [still, 1 + d("deep"), LINE], [still + max(2, round(.12 * c["fps"])), 1, OUT]]
    return out


def rewind(d, c):
    wait, back = d.times(after=["wait", "back"])
    fast = d("fast")
    run = max(2, round(back / fast))                     # so many frames backwards show "back" of the shot again
    fast = back / run
    again = [[wait + run, 1, LINE]] if c["variant"] == "again" else [[wait + run, .45, LINE], [wait + run + round(back / .45 * .8), .45, LINE], [wait + run + round(back / .45), 1, BOTH]]
    return {"speed": [[0, 1, LINE], [wait, 1, LINE], [wait, -fast, LINE], [wait + run, -fast, LINE], *again]}


def fore_wipe(d, c):
    long, = d.times(after=["long"])
    half, (dx, _) = max(1, round(long / 2)), side(c)
    d("wide"), d("soft")
    return {"plate": [[-half, -1, LINE], [half, 1, d.curve((.35, .20, .65, .80))]]}


def hit_shake(d, c):
    long, = d.times(after=["long"])
    (dx, dy), far, turn, beat = heading(c), d("far"), d("turn"), d("beat")
    kind, tall = c["variant"], c["size"][0] / c["size"][1]
    phase = [d.chance.uniform(0, 2 * math.pi) for _ in range(6)]
    beat = min(beat, c["fps"] / 2.6)                     # faster than the frames can show would look random
    rows = {"x": [], "y": [], "rot": []}
    for n in range(int(long) + 1):
        t = n / c["fps"]
        fade = math.exp(-3.2 * n / long) * (1 - n / long)
        swing = lambda k, more=1.0: math.sin(2 * math.pi * beat * more * t + phase[k])
        if kind == "kick":                               # the first frame is the furthest, along the blow
            along, across = math.cos(2 * math.pi * beat * t) * far, .30 * swing(0, 1.3) * far
            x, y, r = dx * along - dy * across, dy * along + dx * across, .45 * turn * swing(1)
        elif kind == "rattle":
            x, y = far * (.7 * swing(0) + .4 * swing(1, 1.45)), far * (.7 * swing(2, 1.15) + .4 * swing(3, 1.6))
            r = .5 * turn * swing(4)
        else:
            x, y, r = .35 * far * swing(0), .35 * far * swing(1, 1.2), turn * math.cos(2 * math.pi * beat * .6 * t) * (1 if phase[2] > math.pi else -1)
        for name, v in (("x", x), ("y", y * tall), ("rot", r)):
            rows[name].append([n, round(v * fade, 6), LINE])
    return {k: [[0, 0, LINE], *v] for k, v in rows.items()}


def hit_kick(d, c):
    long, = d.times(after=["long"])
    curve, out = d.curve((.10, .55, .35, 1)), {}
    if c["variant"] != "split":
        out["scale"] = [[0, 1, LINE], [0, 1 + d("deep"), LINE], [long, 1, curve]]
    if c["variant"] != "punch":
        out["split"] = [[0, 0, LINE], [0, d("split"), LINE], [long, 0, curve]]
    return out


def hit_stop(d, c):
    still, = d.times(after=["still"])
    out = {"speed": [[0, 1, LINE], [0, 0, LINE], [still, 0, LINE], [still, 1, LINE]], "scale": [[0, 1, LINE], [0, 1 + d("deep"), LINE], [still + 3, 1, OUT]]}
    if c["variant"] == "catch":
        rush = d("rush")
        end = still + max(1, round(still / (rush - 1)))
        rush = 1 + still / (end - still)                 # whole frames, and exactly the time that was lost
        out["speed"][3:] = [[still, rush, LINE], [end, rush, LINE], [end, 1, LINE]]
    return out


def speed_ramp(d, c):
    kind = c["variant"]
    first, hold, last = d.times(["in"], ["hold", "out"])
    slow, fast = d("slow"), d("fast")
    curve, back = d.curve(BOTH), d.curve(BOTH)
    if kind == "after":
        return {"speed": [[0, 1, LINE], [max(1, round(first / 2)), slow, curve], [hold, slow, LINE], [hold + last, 1, back]]}
    early = max(1, round(hold * .25))                    # already slow when the hit lands
    rows = [[-early - first, 1, LINE], [-early, slow, curve], [hold - early, slow, LINE], [hold - early + last, 1, back]]
    if kind == "rush":
        rows = [[-early - 3 * first, 1, LINE], [-early - 2 * first, fast, BOTH], [-early - first, fast, LINE], [-early, slow, curve], [hold - early, slow, LINE],
                [hold - early + last, fast, back], [hold - early + 2 * last, 1, BOTH]]
    return {"speed": rows}


# --- velocity: a whole clip in slow motion that leaps on the beat
def velocities():
    return json.loads(CATALOG.read_text(encoding="utf-8"))["velocity"]


def beats_in(first, count, fps, beats, hits, every, wide, edges):
    """The frames of a clip on which it leaps, its own first frame being 0. edges: whether its first and its last frame are cuts. Hits come before
    beats, and two are never so close that their leaps would touch; a long stretch without any is divided, but only when no beats were given."""
    near = lambda rows: sorted({n for n in (round(b * fps) - first for b in rows) if 0 <= n <= count})
    least, out = max(3, math.ceil(wide * fps * 1.15)), [n for n, cut in ((0, edges[0]), (count, edges[1])) if cut]
    for n in (*near(hits), *near(beats)):
        if all(abs(n - other) >= least for other in out) and least / 2 <= n <= count - least / 2:
            out.append(n)
    out.sort()
    if not beats:
        rows, more = [0, *out, count], []
        for a, b in zip(rows, rows[1:]):
            parts = min(round((b - a) / (every * fps)), (b - a) // least)
            more += [a + round((b - a) * k / parts) for k in range(1, parts)]
        out = sorted({*out, *more})
    return out


def leaps(knots, count, fps, slow, wide, soft):
    """(speed of every frame, height 0..1 of the leap at any moment). The speed is slow, and higher around every knot; its mean from knot to knot is 1."""
    half = max(1.0, wide * fps / 2)
    height = lambda f: max((bezier(BOTH, min(1.0, (1 - abs(f - k) / half) / max(soft, .05))) for k in knots if abs(f - k) < half), default=0.0)
    share = [sum(height(f + (s + .5) / 8) for s in range(8)) / 8 for f in range(count)]
    rows = sorted({0, *knots, count})
    middle = lambda a, b: a + round((b - a) / 2)
    area = {k: (sum(share[middle(a, k):k]), sum(share[k:middle(k, b)])) for a, k, b in zip([0, *rows], rows, [*rows[1:], count])}
    speed = [1.0] * count
    for a, b in zip(rows, rows[1:]):                     # the leaps on both sides are as high as it takes to make good what the slow part loses
        have = area[a][1] + area[b][0]
        if not have:
            continue
        top = min(MOST_SPEED, max(1.0, (b - a - slow * (b - a - have)) / have))
        calm = (b - a - top * have) / (b - a - have)
        for f in range(a, b):
            speed[f] = calm + (top - calm) * share[f]
    return speed, height


def velocity(clip, begin, count, fps, size, beats, hits, busy, edges, seed, strength=.6, style=None):
    """One effect over a whole clip. begin: its first frame in the film; hits, busy: seconds of the film with a hit, and with another effect that moves the picture."""
    spec, wishes = velocities(), dict(clip["velocity"] if isinstance(clip["velocity"], dict) else {})
    strength = min(max(wishes.pop("strength", strength), 0), 1)
    for name, v in wishes.items():
        if name in spec["params"] and not (isinstance(v, (int, float)) and spec["limits"][name][0] <= v <= spec["limits"][name][1]):
            raise ValueError(f"velocity: {name} goes from {spec['limits'][name][0]} to {spec['limits'][name][1]}")
    draw = Draw(spec, f"{seed}|velocity", strength, (None, None), fps, wishes, manners(style).get("pace"))
    got = {name: draw(name) for name in spec["params"]}
    knots = beats_in(begin, count, fps, beats, hits, got["every"], got["wide"], edges)
    speed, height = leaps(knots, count, fps, got["slow"], got["wide"], got["soft"])
    tracks = {"speed": [key for f, v in enumerate(speed) for key in ([f, v, LINE], [f + 1, v, LINE])] + [[count, 1, LINE]], "blur": [[0, got["blur"], LINE]]}
    if got["shake"] or got["zoom"]:
        still, r, tall = [round(b * fps) - begin for b in busy], random.Random(f"{seed}|velocity|way"), size[0] / size[1]
        moved = [k for k in knots if all(abs(k - other) > 2 for other in still)]      # a cut or a hit that has an effect of its own keeps it to itself
        ways = {k: (r.uniform(0, 2 * math.pi), r.choice((-1, 1))) for k in knots}
        half, rows = got["wide"] * fps / 2, {name: [] for name in ("scale", "x", "y", "rot")}
        for f in range(count + 1):
            k = min(moved, key=lambda k: abs(k - f), default=None)
            much = height(f) if k is not None and abs(f - k) < half else 0.0
            way, turn = ways[k] if k is not None else (0, 1)
            swing = math.sin(2 * math.pi * (f - (k or 0)) / max(3.0, half)) if much else 0.0
            for name, v in (("scale", 1 + got["zoom"] * much), ("x", got["shake"] * much * swing * math.cos(way)), ("y", got["shake"] * tall * much * swing * math.sin(way)),
                            ("rot", got["shake"] * 60 * much * swing * turn)):
                rows[name].append([f, v, LINE])
        tracks.update({name: keys for name, keys in rows.items() if any(abs(v - REST[name]) > 1e-6 for _, v, _ in keys)})
    effect = {"at": round(begin / fps, 4), "mark": "clip", "technique": "velocity", "kind": "time", "variant": "beat", "seed": f"{seed}|velocity", "strength": strength, "fps": fps, "size": list(size),
              "direction": 0.0, "focus": [.5, .5], "params": {k: round(v, 5) for k, v in got.items()}, "edge": "margin", "beats": [round((begin + k) / fps, 4) for k in knots],
              "fastest": round(max(speed), 2), "slowest": round(min(speed), 3), "tracks": {k: [[f, round(v, 6), list(curve)] for f, v, curve in keys] for k, keys in tracks.items()}, "span": [0, count], "notes": []}
    effect["margin"] = round(margin(effect), 4)
    return effect


def drift(d, c):
    long = max(2, round((c["room"][1] or 3.0) * c["fps"]))
    far, turn, beat, tall = d("far"), d("turn"), d("beat"), c["size"][0] / c["size"][1]
    parts = {"x": far, "y": far * tall * .7, "rot": turn} if c["variant"] == "hand" else {"x": far * .25, "y": far * tall, "rot": turn * .4}
    out = {}
    for name, most in parts.items():
        a, b, shift = d.chance.uniform(0, 6.28), d.chance.uniform(0, 6.28), d.chance.uniform(.85, 1.15)
        wave = lambda t: (.68 * math.sin(2 * math.pi * beat * shift * t + a) + .32 * math.sin(2 * math.pi * beat * shift * 1.62 * t + b)) * most
        edge = lambda n: min(1.0, n / (.5 * c["fps"]), (long - n) / (.5 * c["fps"]))
        out[name] = [[n, round(wave(n / c["fps"]) * bezier(BOTH, edge(n)), 6), LINE] for n in range(0, long + 1)]
    return out


def parallax(d, c):
    long, (dx, _) = max(2, round((c["room"][1] or 3.0) * c["fps"])), side(c)
    curve = d.curve((.30, .10, .45, 1))
    far, deep = d("far"), d("deep")
    if c["variant"] == "push":
        return {"cam.z": [[0, 0, LINE], [long, deep, curve]], "cam.x": [[0, 0, LINE], [long, far * .3 * (dx or 1), curve]]}
    if c["variant"] == "side":
        return {"cam.x": [[0, -far * (dx or 1), LINE], [long, far * (dx or 1), curve]], "cam.z": [[0, 0, LINE], [long, deep * .25, curve]]}
    return {"cam.y": [[0, far * 1.5, LINE], [long, -far * 1.5, curve]], "cam.z": [[0, 0, LINE], [long, deep * .4, curve]]}


def eased(name, tracks, d, c, ease):
    """The same move along another curve, one key a frame. What was drawn (how far, how long, which way) stays."""
    move, sample = easing(ease), lambda first, last, rows: [[f, rows(f), LINE] for f in (*range(math.ceil(first), math.floor(last)), math.floor(last))]
    first, last = min(k[0][0] for k in tracks.values()), max(k[-1][0] for k in tracks.values())
    through = lambda f: move(.5 * (1 + f / -first) if f < 0 else .5 + .5 * f / last)         # 0..1 over both sides of a cut
    away, home = lambda f: 2 * through(f), lambda f: 2 * (1 - through(f))
    if name in ("punch_cut", "whip", "roll_cut"):
        out = {}
        for track, keys in tracks.items():
            rest, before = REST[track[2:]], track[0] == "a"
            if before:
                far = keys[-1][1] - rest
                out[track] = sample(first, 0, lambda f: rest + far * (away(f) if f < 0 else 2 * move(.5)))
            elif name == "punch_cut" and c["variant"] == "through":              # goes on inwards, then settles
                far, half = keys[1][1] - rest, last / 2
                out[track] = sample(0, last, lambda f: rest + far * (move(f / half) if f < half else 1 - move((f - half) / half)))
            else:
                far = keys[0][1] - rest
                out[track] = sample(0, last, lambda f: rest + far * home(f))
        return out
    if name == "slide":
        first, last = tracks["a.skew"][0][0], tracks["a.skew"][-1][0]            # without the extra way of "overshoot": the ease does that
        run, tilt = lambda f: move((f - first) / (last - first)), tracks["a.skew"][1][1]
        axis = "x" if "a.x" in tracks else "y"
        start = tracks[f"b.{axis}"][0][1]
        lean = sample(first, last, lambda f: 4 * tilt * (f - first) * (last - f) / (last - first) ** 2)
        return {f"a.{axis}": sample(first, last, lambda f: -start * run(f)), f"b.{axis}": sample(first, last, lambda f: start - start * run(f)), "a.skew": lean, "b.skew": lean}
    if name == "smooth_shake":
        half, out = max(3, round(c["fps"] / d("beat") / 2)), {}
        size = lambda f: min(max(away(f) if f < 0 else home(f), -.6), 1.4)
        for track in ("x", "y", "rot"):
            late = half / 4 if track == "y" and c["variant"] == "loop" else 0
            far = next((v for f, v, _ in tracks[track] if f >= 0), 0)            # the first swing after the cut is a full one
            out[track] = sample(first, last, lambda f: far * math.sin(math.pi * (f - late) / half) * size(f))
        deep = tracks["a.scale"][-1][1] - 1
        return {**out, "a.scale": sample(first, 0, lambda f: 1 + deep * (away(f) if f < 0 else 2 * move(.5))), "b.scale": sample(0, last, lambda f: 1 + deep * home(f))}
    if name == "flash_cut":
        (track, keys), = tracks.items()
        rest, far = keys[0][1], keys[1][1] - keys[0][1]
        return {track: sample(first, last, lambda f: rest + far * min(max(away(f) if f < 0 else home(f), 0), 1))}
    if name == "mask_reveal":
        return {"mask": sample(0, last, lambda f: min(max(move(f / last), 0), 1))}
    if name == "fore_wipe":                              # wherever the ease is half way, the plate has to stand before the cut
        middle = next(k / 1000 for k in range(1001) if move(k / 1000) >= .5)
        return {"plate": sample(first, last, lambda f: 2 * move((f - first) / -first * middle if f < 0 else middle + f / last * (1 - middle)) - 1)}
    if name == "hit_shake":                              # the swings stay, the way they die away is the ease
        fade = lambda f: math.exp(-3.2 * f / last) * (1 - f / last)
        out = {}
        for track, keys in tracks.items():
            swing = {f: v / fade(f) for f, v, _ in keys[1:] if fade(f) > 1e-6}
            out[track] = [[0, 0, LINE], *([f, v * (1 - move(f / last)), LINE] for f, v in swing.items()), [last, 0, LINE]]
        return out
    if name == "hit_kick":
        return {track: [[0, keys[0][1], LINE], *sample(0, last, lambda f: keys[2][1] + (keys[1][1] - keys[2][1]) * (1 - move(f / last)))] for track, keys in tracks.items()}
    if name == "hit_stop":
        out, deep, end = dict(tracks), tracks["scale"][1][1] - 1, tracks["scale"][-1][0]
        out["scale"] = [[0, 1, LINE], *sample(0, end, lambda f: 1 + deep * (1 - move(f / end)))]
        if c["variant"] == "catch":                      # the lost time comes back along the ease, all of it
            still, end = tracks["speed"][2][0], tracks["speed"][-1][0]
            steps = [(f, 1 + still * (move((f + 1 - still) / (end - still)) - move((f - still) / (end - still)))) for f in range(still, end)]
            out["speed"] = [*tracks["speed"][:3], *(key for f, v in steps for key in ([f, v, LINE], [f + 1, v, LINE])), [end, 1, LINE]]
        return out
    if name == "smash_cut":                              # the silence and the black stay sudden; the ease is how the blow settles
        far = tracks["b.scale"][0][1] - 1
        return {**tracks, "b.scale": sample(0, last, lambda f: 1 + far * (1 - move(f / last)))}
    if name == "freeze":                                 # time comes to a stand along the ease, in a third of the while; so does what is enlarged
        still = tracks["speed"][2][0]
        brake = max(1, round(still / 3))
        out = {"speed": [*sample(0, brake, lambda f: 1 - move(f / brake)), [still, 0, LINE], [still, 1, LINE]]}
        if "scale" in tracks:
            far = tracks["scale"][1][1] - 1
            out["scale"] = [*sample(0, still, lambda f: 1 + far * move(f / still)), tracks["scale"][-1]]
        return out
    if name == "rewind":                                 # the way back along the ease, all of it
        keys = tracks["speed"]
        wait, end, back_ = keys[1][0], keys[3][0], -keys[2][1] * (keys[3][0] - keys[2][0])
        steps = [(f, -back_ * (move((f + 1 - wait) / (end - wait)) - move((f - wait) / (end - wait)))) for f in range(wait, end)]
        return {"speed": [*keys[:2], *(key for f, v in steps for key in ([f, v, LINE], [f + 1, v, LINE])), *keys[4:]]}
    if name == "drift":                                  # how it comes and goes, half a second each
        edge = lambda f: min(1.0, f / (.5 * c["fps"]), (last - f) / (.5 * c["fps"]))
        return {track: [[f, v / bezier(BOTH, edge(f)) * move(edge(f)) if edge(f) > 0 else 0, LINE] for f, v, _ in keys] for track, keys in tracks.items()}
    if name in ("speed_ramp", "dip"):                    # piece by piece: what holds a value keeps holding it
        (track, keys), = tracks.items()
        out = [keys[0]]
        for (f0, v0, _), (f1, v1, _) in zip(keys, keys[1:]):
            out += [[f1, v1, LINE]] if v0 == v1 else sample(f0, f1, lambda f: v0 + (v1 - v0) * move((f - f0) / (f1 - f0)))[1:]
        return {track: out}
    return {track: sample(keys[0][0], keys[1][0], lambda f, k=keys: k[0][1] + (k[1][1] - k[0][1]) * move((f - k[0][0]) / (k[1][0] - k[0][0]))) for track, keys in tracks.items()}


for _k in ("x", "y", "z"):
    REST.setdefault(_k, 0.0)
REST.update({"mask": 0.0, "plate": -1.0, "blur": .5})
MAKERS = {f.__name__: f for f in (punch_cut, slide, whip, roll_cut, smooth_shake, flash_cut, mask_reveal, fore_wipe, dissolve, morph, dip, wipe, smash_cut, hit_shake, hit_kick, hit_stop, freeze, rewind, speed_ramp, drift, parallax)}
MIRROR = {"whip", "roll_cut", "smooth_shake"}      # the blur hides a mirrored edge; no margin could be big enough


def catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))["techniques"]


def manners(style):
    ready = json.loads(CATALOG.read_text(encoding="utf-8"))["styles"]
    if style and style not in ready:
        raise ValueError(f"no style {style}; there are {', '.join(ready)}")
    return ready.get(style, {})


def make(name, *, seed="0", strength=.6, fps=30, size=(1920, 1080), room=(None, None), direction=0.0, focus=(.5, .5), variant=None, avoid=(), fixed=None, style=None, most=1.0, source=None, ease=None, force=False):
    """One effect. room: seconds to the mark before and after; source: pictures a second of the shot; avoid: variants used just now; style: one of "styles" in the catalogue."""
    spec, manner = catalog()[name], manners(style)
    strength = round(min(max(strength + manner.get("strength", 0), 0), 1), 4)
    strength = min(strength, most)
    pick = random.Random(f"{seed}|{name}|variant")
    names = list(spec["variants"])
    if variant and variant not in names:
        raise ValueError(f"{name} has no variant {variant}; there are {', '.join(names)}")
    variant = variant or pick.choice([v for v in names if v not in avoid] or names)
    draw = Draw(spec, f"{seed}|{name}|{variant}", strength, room, fps, fixed or {}, manner.get("pace"))
    context = {"fps": fps, "size": list(size), "room": list(room), "direction": direction, "variant": variant}
    tracks = MAKERS[name](draw, context)
    if ease:
        if takes(name, ease) and not force:
            raise ValueError(takes(name, ease))
        tracks = eased(name, tracks, draw, context, ease)
    effect = {"technique": name, "kind": spec["kind"], "variant": variant, "seed": str(seed), "strength": strength, **{k: context[k] for k in ("fps", "size", "direction")},
              "focus": list(focus), **({"source_fps": source} if source else {}), **({"ease": ease if isinstance(ease, str) else list(ease)} if ease else {}), "params": {k: round(v, 5) for k, v in draw.got.items()}, "edge": "mirror" if name in MIRROR else "margin",
              "tracks": {k: [[f, round(v, 6), list(curve)] for f, v, curve in keys] for k, keys in tracks.items()}}
    effect["span"] = [min(k[0][0] for k in effect["tracks"].values()), max(k[-1][0] for k in effect["tracks"].values())]
    effect["margin"] = 0.0 if name in MIRROR else round(margin(effect), 4)
    effect["notes"] = draw.notes + problems(effect)
    return effect


# --- what an effect needs from the pictures
def back(effect, who, frame, points):
    """Where in picture a or b (or both: "") points of the frame come from. Units: the width of the frame, its middle is 0, 0."""
    tall = effect["size"][1] / effect["size"][0]
    get = lambda name: at(effect, f"{who}.{name}" if f"{who}.{name}" in effect["tracks"] else name, frame)
    fx, fy = effect["focus"][0] - .5, (effect["focus"][1] - .5) * tall
    turn, lean, scale = math.radians(get("rot")), math.tan(math.radians(get("skew"))), get("scale")
    left, up, cos, sin = get("x") + fx, get("y") * tall + fy, math.cos(turn), math.sin(turn)
    out = []
    for px, py in points:
        x, y = px - left, py - up
        x, y = x * cos + y * sin, -x * sin + y * cos
        out.append(((x - lean * y) / scale + fx, y / scale + fy))
    return out


def margin(effect):
    """How much bigger than the frame, as a share, the pictures must be so that no corner is ever empty."""
    tall, (first, last) = effect["size"][1] / effect["size"][0], effect["span"]
    if effect["kind"] == "layers":                       # the nearest layer moves most
        worst = 0.0
        for f in range(int(first), int(last) + 1):
            z = 1 + at(effect, "cam.z", f)
            worst = max(worst, (1 + 2 * abs(at(effect, "cam.x", f))) / z - 1, (1 + 2 * abs(at(effect, "cam.y", f))) / z - 1)
        return worst
    rim = [(u / 8 - .5, s * tall / 2) for u in range(9) for s in (-1, 1)] + [(s / 2, (u / 8 - .5) * tall) for u in range(9) for s in (-1, 1)]
    sliding, worst = effect["technique"] == "slide", 0.0
    for step in range(int(first) * 4, int(last) * 4 + 1):
        f = step / 4
        needs = [[max(abs(x) * 2, abs(y) * 2 / tall) - 1 for x, y in back(effect, who, f, rim)] for who in ("ab" if sliding else "a" if f < 0 else "b")]
        worst = max(worst, max(map(min, zip(*needs))))
    return worst


def source_seconds(effect):
    """(seconds of film the effect lasts, seconds of the shot it shows)"""
    first, last = effect["span"]
    steps = 200
    shown = sum(at(effect, "speed", first + (last - first) * (k + .5) / steps) for k in range(steps)) / steps * (last - first)
    return (last - first) / effect["fps"], shown / effect["fps"]


def problems(effect):
    out, tracks = [], effect["tracks"]
    if "speed" in tracks and effect["technique"] == "speed_ramp":
        slow = min(v for _, v, _ in tracks["speed"])
        effect["wants_fps"] = math.ceil(effect["fps"] / slow / 10) * 10
        effect["film_and_source_s"] = [round(v, 3) for v in source_seconds(effect)]
        have = effect.get("source_fps") or effect["fps"]
        if have < effect["wants_fps"]:
            out.append(f"sharp in slow motion only from a source of about {effect['wants_fps']} pictures a second; at {have:g} {effect['fps'] / have / slow:.1f} frames are made from one, and what moves fast is soft in them")
    deep = max([v for k in tracks if k.endswith("scale") for _, v, _ in tracks[k]] or [1])
    if deep > 1.35:
        out.append(f"enlarges {deep:.2f} times: look at the sharpest frame, or render the shot bigger")
    return out


# --- which move suits which camera
def suits(name, before, after, cut=False, burst=False):
    """0 not allowed .. 1 and more; before and after: the views on both sides of the mark, None when nobody said."""
    spec = catalog()[name]
    if before is None or after is None:
        return 1
    if spec["kind"] == "transition":
        table = spec["suits"]
        return max(table["cuts"].get(f"{before}-{after}", 0), table.get("burst", 0) if burst else 0) if cut or before != after else table["cuts"].get(f"{after}-{after}", 0)
    return spec["suits"]["at"].get(after, 0)


def fitting(before, after, cut=False, burst=False, kinds=("cut", "hit", "drop", "calm")):
    return [k for k, spec in catalog().items() if set(kinds) & set(spec["for"]) and suits(k, before, after, cut, burst)]


def scenes(film):
    """[(first second, view, combo)] from the clips, or from "views"."""
    known, whole = json.loads(CATALOG.read_text(encoding="utf-8")), 0.0
    out = [(row[0], row[1], row[2] if len(row) > 2 else None) for row in film.get("views", ())]
    if not out:
        for clip in film.get("clips", ()):
            view = clip.get("view")
            if isinstance(view, list):                   # the camera changes within the shot: the angle at its start, then the one at its end
                combo = clip.get("combo")
                fits = [combo if combo is None or v in known["combos"].get(combo, {"views": [v]})["views"] else None for v in view]
                out += [(whole, view[0], fits[0]), (whole + clip.get("long", 0) / 2, view[-1], fits[-1])]
            else:
                out.append((whole, view, clip.get("combo")))
            whole += clip.get("long", 0)
    for _, view, combo in out:
        if view is not None and view not in known["views"]:
            raise ValueError(f"no view {view}; there are {', '.join(k for k in known['views'] if k != 'note')}")
        if combo is not None:
            if combo not in known["combos"]:
                raise ValueError(f"no combo {combo}; there are {', '.join(known['combos'])}")
            if view not in known["combos"][combo]["views"]:
                raise ValueError(f"combo {combo} is for {', '.join(known['combos'][combo]['views'])}, not for {view}")
    return out


def around(rows, second):
    """(view before, view after, combo) of a moment."""
    now = max([k for k, r in enumerate(rows) if r[0] <= second + .02], default=0)
    if not rows:
        return None, None, None
    meets = now > 0 and abs(rows[now][0] - second) <= .02
    return rows[now - 1 if meets else now][1], rows[now][1], rows[now][2]


def filmed(film, second):
    """Pictures a second of the shot on the screen at a moment; None when the clips do not say."""
    whole = 0.0
    for clip in film.get("clips", ()):
        whole += clip.get("long", 0)
        if second < whole - .001:
            return clip.get("fps")
    return None


def running_at(film, second):
    """The clip on the screen at a moment; {} when there are none."""
    whole = 0.0
    for clip in film.get("clips", ()):
        whole += clip.get("long", 0)
        if second < whole - .001:
            return clip
    return {}


def ramps_well(source, fps, after):
    """Is slow motion worth choosing without being asked: enough pictures in the shot, and time to be seen?"""
    return (source is None or source >= RAMP_SOURCE * fps) and (after is None or after >= RAMP_ROOM)


# --- a whole film
def plan(film):
    """One effect for every mark, no variant twice in a row, and what the whole would do wrong."""
    marks = sorted(film["marks"], key=lambda m: m["at"])
    ready, fps, size, out, used, last = catalog(), film.get("fps", 30), film.get("size", [1920, 1080]), [], {}, None
    manner = manners(film.get("style"))
    taste, plain, rows, combos = manner.get("weights", {}), manner.get("plain", {}), scenes(film), json.loads(CATALOG.read_text(encoding="utf-8"))["combos"]
    found = [] if rows and all(r[1] for r in rows) else ["no \"view\" on every clip: nothing keeps a move away from a camera it does not suit"]
    for n, mark in enumerate(marks):
        kind, seed = mark.get("kind", "hit"), f"{film.get('seed', 0)}|{film.get('style') or ''}|{mark.get('id', n)}"
        name, before, after, combo = mark.get("use"), *around(rows, mark["at"])
        source, after_it = filmed(film, mark["at"]), marks[n + 1]["at"] - mark["at"] if n + 1 < len(marks) else None
        ramp = bool(mark.get("force")) or ramps_well(source, fps, after_it)
        insists = bool(mark.get("force") and mark.get("use"))
        leaping = running_at(film, mark["at"]).get("velocity") is not None and kind != "cut" and not insists
        crossing, burst = kind == "cut" or bool(mark.get("cut")), bool(mark.get("burst"))      # a transition needs two shots that meet; only the flash does without
        if not name and combo:                           # the combo of the shot that begins or goes on here
            strong = kind != "calm" and mark.get("strength", .6) >= .8 and not (kind == "cut")
            recipe = combos[combo]["cut" if kind == "cut" else "calm" if kind == "calm" else "strong" if strong else "hit"]
            ready_made = [r for r in recipe if r == "none" or suits(r.split(".")[0], before, after, crossing, burst) and (ramp or r.split(".")[0] != "speed_ramp")]
            if kind != "cut" and strong:
                name = ready_made                        # all of them, on top of each other
            else:
                name = random.Random(f"{seed}|combo").choice(ready_made) if ready_made else "none"
        if name == "none" or not name and mark.get("strength", .6) < .9 and random.Random(f"{seed}|plain").random() < plain.get(kind, 0):
            continue                                     # a plain cut: what stands out needs something to stand out from
        names = name if isinstance(name, list) else [name] if name else []
        if leaping and any(one.split(".")[0] in TIME for one in names):
            if mark.get("use"):
                found.append(f"{mark['at']} s: {mark['use']} gives way to the velocity of its clip")
            names = [one for one in names if one.split(".")[0] not in TIME]
            if not names:
                continue
        for one in names:
            if one.split(".")[0] not in ready:
                raise ValueError(f"no technique {one}; there are {', '.join(ready)}")
            if not mark.get("force") and not suits(one.split(".")[0], before, after, crossing, burst):
                there = f"a cut from {before} to {after}" if crossing and before != after else f"the view {after}"
                can = [k for k in fitting(before, after, crossing, burst, (kind,))]
                raise ValueError(f"{one} at {mark['at']} s does not suit {there}. Fitting: {', '.join(can) or 'a plain cut'} (\"use\": \"none\"). \"force\": true insists.")
        if not names:
            pool = [k for k, spec in ready.items() if kind in spec["for"] and spec["kind"] != "layers" and spec.get("auto", True)
                    and (spec["kind"] != "transition" or crossing or k == "flash_cut" and kind == "drop")]
            pool = [k for k in pool if suits(k, before, after, crossing, burst) and (ramp or k != "speed_ramp") and not (leaping and k in TIME)]
            if not pool:
                continue                                 # another angle: the cut itself is enough
            weights = [taste.get(k, 1) * suits(k, before, after, crossing, burst) * (.15 if k == last else 1) / (1 + .5 * len(used.get(k, []))) * (.25 if k == "speed_ramp" and mark.get("strength", .6) < .7 else 1) for k in pool]
            if not any(weights):
                continue
            names = random.Random(f"{seed}|technique").choices(pool, weights)
        ease = mark.get("ease")
        if ease:
            easing(ease)                                 # a wrong one is an error even when no effect takes it
            if mark.get("use") and len(names) == 1 and not insists and takes(names[0].split(".")[0], ease):
                raise ValueError(f"{mark['at']} s: {takes(names[0].split('.')[0], ease)}")
        room = [mark["at"] - marks[n - 1]["at"] if n else None, marks[n + 1]["at"] - mark["at"] if n + 1 < len(marks) else None]
        if kind == "calm":
            room[1] = mark.get("long", room[1])
        for one in names:
            name, _, wanted = one.partition(".")
            most = ready[name]["suits"].get("most", {}).get(after, 1) if not mark.get("force") else 1
            effect = make(name, seed=seed, strength=mark.get("strength", .6), most=most, fps=fps, size=size, room=room, direction=mark.get("direction", 0.0), focus=mark.get("focus", (.5, .5)),
                          variant=wanted or mark.get("variant"), avoid=used.get(name, [])[-1:], fixed=mark.get("set") if len(names) == 1 else None, style=film.get("style"), source=source, ease=None if ease and takes(name, ease) and not insists else ease, force=insists)
            used.setdefault(name, []).append(effect["variant"])
            last = name
            out.append({"at": mark["at"], "mark": kind, **({"view": after if before == after else f"{before}-{after}"} if after else {}), **effect})
    begin = 0
    for n, clip in enumerate(film.get("clips", ())):
        count = round(clip["long"] * fps)
        if clip.get("velocity") is not None:
            inside = lambda rows: [t for t in rows if begin - .5 <= t * fps <= begin + count + .5]
            view = clip.get("view")
            if odd := [v for v in (view if isinstance(view, list) else [view]) if v in ("close", "eyes")]:
                found.append(f"velocity in {clip.get('name', n)}: in the view {odd[0]} little moves across the picture, so the leaps hardly show")
            hits = inside([m["at"] for m in sorted(marks, key=lambda m: -m.get("strength", .6)) if m.get("kind", "hit") in ("hit", "drop")])
            busy = inside([e["at"] for e in out if set(e["tracks"]) - {"speed"} or e["technique"] in ("slide", "fore_wipe", "mask_reveal", "dissolve", "morph", "wipe")])
            out.append(velocity(clip, begin, count, fps, size, inside(film.get("beats", ())), hits, busy, (n > 0, n < len(film["clips"]) - 1), f"{film.get('seed', 0)}|{clip.get('name', n)}", style=film.get("style")))
        begin += count
    flashes = [e["at"] for e in out if e["technique"] == "flash_cut"]
    if any(sum(a <= b < a + 1 for b in flashes) > 3 for a in flashes):
        found.append("more than 3 flashes within a second: dangerous for people with photosensitive epilepsy")
    ramps = [e["at"] for e in out if e["technique"] == "speed_ramp"]
    crowd = max((sum(a <= b < a + 30 for b in ramps) for a in ramps), default=0)
    if crowd > film.get("ramps_per_30s", 4):
        found.append(f"{crowd} speed ramps within 30 s: none of them will stand out")
    return {**{k: v for k, v in film.items() if k != "marks"}, "fps": fps, "size": size, "effects": out, "margin_needed": max([e["margin"] for e in out] or [0]), "notes": found}


def frames(effect):
    names = list(effect["tracks"])
    yield ["frame", *names]
    for f in range(math.floor(effect["span"][0]), math.ceil(effect["span"][1]) + 1):
        yield [f, *(round(at(effect, n, f), 6) for n in names)]


def read_ease(text):
    return [float(v) for v in text.split(",")] if text and "," in text else text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="what", required=True)
    names = sub.add_parser("list")
    fit = sub.add_parser("suits")
    fit.add_argument("view")
    fit.add_argument("to", nargs="?")
    curves = sub.add_parser("eases")
    curves.add_argument("ease", nargs="?", help="a name, or four numbers x1,y1,x2,y2")
    for p in (names, fit, curves):
        p.add_argument("--json", action="store_true")
    one = sub.add_parser("make")
    one.add_argument("technique")
    one.add_argument("--seed", default="0")
    one.add_argument("--strength", type=float, default=.6, help="0 a light touch, 1 the kill of the film")
    one.add_argument("--fps", type=float, default=30)
    one.add_argument("--size", default="1920x1080")
    one.add_argument("--before", type=float, help="seconds to the mark before")
    one.add_argument("--after", type=float, help="seconds to the next mark; the length of drift and parallax")
    one.add_argument("--direction", type=float, default=0, help="degrees on the screen: 0 right, 90 down")
    one.add_argument("--focus", default=".5,.5", help="the point that stays in place, 0..1")
    one.add_argument("--variant")
    one.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", help="a value of your own; the others stay as drawn")
    one.add_argument("--ease", help="a name from eases, or four numbers x1,y1,x2,y2")
    many, rows = sub.add_parser("plan"), sub.add_parser("frames")
    many.add_argument("marks", type=Path)
    for p in (one, many):
        p.add_argument("--style", help="hype, velocity, cinematic or theme; in marks.json: \"style\"")
    rows.add_argument("effect", type=Path)
    for p in (one, many, rows):
        p.add_argument("-o", "--out", type=Path)
    args = parser.parse_args()
    try:
        if args.what == "eases":
            wanted = [read_ease(args.ease)] if args.ease else list(EASES)
            shown = {e if isinstance(e, str) else "own": {"bezier": None if isinstance(e, str) and callable(EASES[e]) else list(EASES[e] if isinstance(e, str) else e), "goes_back": bool(takes("hit_stop", e)),
                     "rows": [[k / 50, round(easing(e)(k / 50), 5)] for k in range(51)]} for e in wanted}
            print(json.dumps({"eases": shown, "without": [], "never_back": sorted(TIME)}) if args.json else "\n".join(
                f"{name:10s} {'goes past its end, not for ' + ', '.join(sorted(TIME)) if e['goes_back'] else ''}" + ("".join(f"\n  {x:.2f} {y:.3f}" for x, y in e["rows"]) if args.ease else "") for name, e in shown.items()))
            return
        if args.what == "list" and args.json:
            print(CATALOG.read_text(encoding="utf-8"))
            return
        if args.what == "suits" and args.json:
            to = args.to or args.view
            print(json.dumps({"cut": fitting(args.view, to, True, False, ("cut",)), "burst": fitting(args.view, to, True, True, ("cut",)),
                              **{kind: [k for k in fitting(to, to, False, False, (kind,)) if catalog()[k]["kind"] != "transition"] for kind in ("hit", "calm")}}))
            return
        if args.what == "list":
            for name, manner in json.loads(CATALOG.read_text(encoding="utf-8"))["styles"].items():
                print(f"--style {name:10s} {manner['vi']}")
            for name, spec in catalog().items():
                print(f"{name:12s} {'/'.join(spec['for']):14s} {spec['vi']}\n{'':12s} variants {', '.join(spec['variants'])}; "
                      + ", ".join(f"{k} {lo:g}..{hi:g} {unit}" for k, (lo, hi, unit, _) in spec["params"].items()))
            return
        if args.what == "suits":
            known, to = json.loads(CATALOG.read_text(encoding="utf-8")), args.to or args.view
            for view in (args.view, to):
                if view not in known["views"] or view == "note":
                    raise ValueError(f"no view {view}; there are {', '.join(k for k in known['views'] if k != 'note')}")
            show = lambda names: ", ".join(names) or "nothing: a plain cut"
            print(f"cut {args.view} > {to}: {show([k for k in fitting(args.view, to, True, False, ('cut',))])}")
            print(f"  with an effect that fills the picture: {show([k for k in fitting(args.view, to, True, True, ('cut',))])}")
            for kind in ("hit", "calm"):
                print(f"{kind} in {to}: {show([k for k in fitting(to, to, False, False, (kind,)) if catalog()[k]['kind'] != 'transition'])}")
            for name, combo in known["combos"].items():
                if to in combo["views"] and (args.view == to or combo["cut"] == ["none"] or any(suits(r.split('.')[0], args.view, to, True, name == "burst_change") for r in combo["cut"])):
                    print(f"combo {name:13s} cut {' or '.join(combo['cut'])}; hit {' or '.join(combo['hit'])}; strong hit {' + '.join(combo['strong'])}; calm {' or '.join(combo['calm'])}\n{'':20s}{combo['use']}")
            return
        if args.what == "make":
            result = make(args.technique, seed=args.seed, strength=args.strength, fps=args.fps, size=[int(v) for v in args.size.split("x")], room=(args.before, args.after),
                          direction=args.direction, focus=[float(v) for v in args.focus.split(",")], variant=args.variant, fixed=dict(v.split("=", 1) for v in args.set), style=args.style, ease=read_ease(args.ease))
        elif args.what == "plan":
            film = json.loads(args.marks.read_text(encoding="utf-8"))
            result = plan({**film, "style": args.style or film.get("style")})
        else:
            with (args.out.open("w", newline="") if args.out else sys.stdout) as file:
                csv.writer(file, lineterminator="\n").writerows(frames(json.loads(args.effect.read_text(encoding="utf-8"))))
            return
    except (KeyError, ValueError, OSError) as error:
        parser.exit(1, f"error: {error if not isinstance(error, KeyError) else f'no technique or field {error}'}\n")
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
