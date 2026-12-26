#!/usr/bin/env python3
"""Puts the keyframes of keyframes.py onto pictures: an edit without an editor. Needs numpy, OpenCV and ffmpeg.

    python3 scripts/keyframe_render.py edit.json out.mp4 [--size 1920x804]      .mov: ProRes; a folder name: numbered PNG
    python3 scripts/keyframe_render.py edit.json --check                       only says what would go wrong, with numbers

edit.json is what "keyframes.py plan" writes, with "clips" one after the other:
    {"fps": 30, "size": [1920, 804], "clips": [{"src": "folder of pictures or video", "fps": 30, "from": 1.2, "long": 2.0}], "effects": [...]}
"from" and "long" are seconds; the effects of a cut lie at the second where two clips meet. More of a clip:
    "over": .08        its pictures were rendered this much wider and higher than the frame
    "anchor": [film second, clip second]      what must be seen when: keeps a hit on its mark although the speed changes before it
    "look": {"tint": [1, 1, 1], "sat": 1, "gain": 1}       another colouring (blue, green, red)
    "layers": [{"src": ..., "depth": .6, "over": .3}]      pictures with transparency in front of it, for parallax; "depth": .25 is the clip's own
Where a clip runs slower or faster than it was filmed, the pictures in between are made from the movement in the two next to them, so slow motion does
not stand still between them; "between": false in edit.json leaves that out. Things that cross more than a tenth of the frame from one picture to the next
stay soft: a source with more pictures a second is better.
"margin" says what happens when a move needs more picture than there is: "zoom" (enlarge the whole clip as much as needed, the default),
"mirror", or "none" (black; for testing).
"""
import argparse
import functools
import json
import math
import multiprocessing
from pathlib import Path
import subprocess
import sys
import tempfile

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from keyframes import at, side                          # noqa: E402

SHUTTER = .5                              # share of a frame in which the picture is taken: blur from the keyframes themselves
BOTH_SEEN = {"slide", "mask_reveal", "dissolve", "morph", "wipe"}


def flow(a, b, most=960):
    """Where everything goes from picture a to picture b, and back, in points of the picture."""
    h, w = a.shape[:2]
    share = min(1.0, most / max(w, h))
    grey = [cv2.cvtColor((cv2.resize(p[..., :3], (round(w * share), round(h * share)), interpolation=cv2.INTER_AREA).clip(0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) for p in (a, b)]
    find = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return [cv2.resize(find.calc(p, q, None), (w, h)) / share for p, q in (grey, grey[::-1])]


def halfway(a, b, there, back, t):
    """A picture between two, made from the movement; where that was not understood, both lie over each other."""
    h, w = a.shape[:2]
    x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    from_a, from_b = t * t * back - (1 - t) * t * there, (1 - t) ** 2 * there - t * (1 - t) * back
    a_, b_ = (cv2.remap(p, x + v[..., 0], y + v[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for p, v in ((a, from_a), (b, from_b)))
    lost = cv2.blur(np.abs(a_ - b_)[..., :3].max(2), (9, 9))[..., None]          # both ways lead to different pictures
    trust = np.clip(1 - (lost - .06) / .18, 0, 1)
    return ((a_ * (1 - t) + b_ * t) * trust + (a * (1 - t) + b * t) * (1 - trust)).astype(np.float32)


class Pictures:
    def __init__(self, src, fps):
        self.path, self.fps = Path(src).expanduser(), fps
        if self.path.is_file():
            self.keep = tempfile.TemporaryDirectory()
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.path), "-q:v", "2", f"{self.keep.name}/%06d.jpg"], check=True)
            self.path = Path(self.keep.name)
        self.files = sorted(f for f in self.path.iterdir() if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"))
        if not self.files:
            raise ValueError(f"no pictures in {src}")

    @functools.lru_cache(maxsize=24)
    def number(self, n):
        picture = cv2.imread(str(self.files[min(max(n, 0), len(self.files) - 1)]), cv2.IMREAD_UNCHANGED)
        return picture.astype(np.float32) / (65535 if picture.dtype == np.uint16 else 255)

    @functools.lru_cache(maxsize=6)
    def flows(self, n):
        """Where everything goes from picture n to the next, and back."""
        return flow(self.number(n), self.number(n + 1))

    def between(self, place):
        """The picture at a place that need not be a whole number, made from the movement between its neighbours."""
        place = min(max(float(place), 0.0), len(self.files) - 1)
        n, t = int(place), place - int(place)
        if t < .06 or t > .94:                           # nobody can see so little, and a real picture is sharper
            return self.number(round(place))
        return halfway(self.number(n), self.number(n + 1), *self.flows(n), t)

    def swept(self, second, step, shutter):
        """The picture of a second in a clip that does not run at its own speed: smeared along the way it goes while the shutter is open."""
        place, way = second * self.fps + 1e-6, step * self.fps * shutter
        many = min(max(math.ceil(abs(way) * 3), 1), 6)     # way is below 0 while the film runs backwards
        return np.mean([self.between(place + way * k / many) for k in range(many)], 0) if many > 1 else self.between(place)

    def at(self, second, step):
        """The picture of a second; when the clip runs fast, the mean of those that are passed over."""
        first = second * self.fps + 1e-6
        many = min(max(int(round(step * self.fps * SHUTTER)), 1), 5)
        return np.mean([self.number(int(first) + k) for k in range(many)], 0) if many > 1 else self.number(int(first))


def shift(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]])


def matrix(effect, who, frame, depth=0.0):
    """The move of picture a or b at a moment, in units of the frame's width around its middle."""
    tall = effect["size"][1] / effect["size"][0]
    get = lambda name: at(effect, f"{who}.{name}" if f"{who}.{name}" in effect["tracks"] else name, frame)
    if effect["kind"] == "layers":
        scale, x, y = 1 + at(effect, "cam.z", frame) * depth, -at(effect, "cam.x", frame) * depth, -at(effect, "cam.y", frame) * depth
        return shift(x, y * tall) @ np.diag([scale, scale, 1])
    fx, fy = effect["focus"][0] - .5, (effect["focus"][1] - .5) * tall
    turn, lean, scale = math.radians(get("rot")), math.tan(math.radians(get("skew"))), get("scale")
    c, s = math.cos(turn), math.sin(turn)
    return shift(get("x") + fx, get("y") * tall + fy) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1, lean, 0], [0, 1, 0], [0, 0, 1.0]]) \
        @ np.diag([scale, scale, 1]) @ shift(-fx, -fy)


@functools.lru_cache(maxsize=8)
def noise(seed, w, h, coarse):
    rng = np.random.default_rng(seed)
    small = rng.standard_normal((max(2, round(coarse * h / w)) + 2, coarse + 2)).astype(np.float32)
    out = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
    return out / max(float(np.abs(out).max()), 1e-6)


def seed_of(effect):
    return sum(ord(c) * (k + 7) for k, c in enumerate(effect["seed"])) % 100003


def opened(effect, frame, w, h, next_=None):
    """How much of picture b (next_) is seen where, 0..1."""
    done = at(effect, "mask", frame)
    if effect["technique"] == "dissolve":
        if effect["variant"] == "even":
            return min(max(done, 0.0), 1.0)
        deep = effect["params"]["deep"]                  # what is bright in the next picture comes first
        light = cv2.GaussianBlur(next_ @ np.array([.114, .587, .299], np.float32), (0, 0), max(w / 320, .8))
        return np.clip(done * (1 + deep) - (1 - light / max(float(light.max()), 1e-3)) * deep, 0, 1)[..., None]
    soft, rough = effect["params"]["soft"], effect["params"].get("rough", 0)
    x, y = np.meshgrid((np.arange(w, dtype=np.float32) + .5) / w - effect["focus"][0], ((np.arange(h, dtype=np.float32) + .5) / h - effect["focus"][1]) * h / w)
    if effect["variant"] == "blade":
        angle = math.radians(effect["direction"])
        field = np.abs(-math.sin(angle) * x + math.cos(angle) * y)
    elif effect["variant"] == "line":
        angle = math.radians(effect["direction"])
        field = math.cos(angle) * x + math.sin(angle) * y
    elif effect["variant"] == "clock":
        field = np.mod(np.arctan2(x, -y), 2 * math.pi) / (2 * math.pi)
    else:
        field = np.hypot(x, y)
        if effect["variant"] == "spread":
            field = field + rough * (noise(seed_of(effect), w, h, 9) + .5 * noise(seed_of(effect) + 1, w, h, 28))
    low, high = float(field.min()), float(field.max())
    return np.clip((low - soft + done * (high - low + 2 * soft) - field) / soft + .5, 0, 1)[..., None]


def plate(effect, frame, w, h):
    """A dark thing right before the lens, 0..1."""
    wide, soft = effect["params"]["wide"], effect["params"]["soft"]
    middle = at(effect, "plate", frame) * (.5 + wide / 2 + soft) * (side(effect)[0] or 1)
    x = np.broadcast_to((np.arange(w, dtype=np.float32) + .5) / w - .5 - middle, (h, w))
    edge = .10 * noise(seed_of(effect), w, h, 6)[:, w // 3:w // 3 + 1] + .02 * noise(seed_of(effect) + 1, w, h, 40)[:, w // 3:w // 3 + 1] if effect["variant"] == "rock" else 0
    return np.clip((wide / 2 + np.minimum(edge, 0) + soft * .5 + (0 if effect["variant"] == "post" else .11) - np.abs(x)) / soft, 0, 1)[..., None]


class Film:
    def __init__(self, film, size=None):
        self.film, self.fps = film, film["fps"]
        if film.get("margin", "zoom") not in ("zoom", "mirror", "none"):
            raise ValueError("margin is zoom, mirror or none")
        self.size = tuple(size or film["size"])
        self.clips, self.starts, self.effects = film["clips"], [], []
        start = 0
        for clip in self.clips:
            self.starts.append(start)
            start += round(clip["long"] * self.fps)
        self.count, self.notes, self.empty = start, [], 0.0
        for e in film["effects"]:
            f = round(e["at"] * self.fps)
            cut = min(range(len(self.starts)), key=lambda k: abs(self.starts[k] - f))
            crossing = any(k[:2] in ("a.", "b.") for k in e["tracks"]) or e["technique"] in BOTH_SEEN | {"fore_wipe"}
            if crossing and (cut == 0 or abs(self.starts[cut] - f) > 1):
                raise ValueError(f"{e['technique']} at {e['at']} s needs a cut there; cuts are at {[round(s / self.fps, 3) for s in self.starts[1:]]}")
            self.effects.append({**e, "frame": self.starts[cut] if crossing else f, "cut": cut if crossing else None})
        cache = {}
        load = lambda src, fps: cache.setdefault(str(src), Pictures(src, fps))
        self.sources = [[(load(c["src"], c.get("fps", self.fps)), c.get("depth", .25 if c.get("layers") else 1.0), c.get("over", 0))]
                         + [(load(v["src"], c.get("fps", self.fps)), v["depth"], v.get("over", 0)) for v in c.get("layers", ())]
                        for c in self.clips]
        self.seconds = [self.clock(k) for k in range(len(self.clips))]
        self.zoom = [1 + self.lacking(k) if film.get("margin", "zoom") == "zoom" else 1.0 for k in range(len(self.clips))]

    def touching(self, k):
        """The effects that move clip k."""
        a, b = self.starts[k], (self.starts + [self.count])[k + 1]
        return [e for e in self.effects if (e["cut"] in (k, k + 1) if e["cut"] is not None else a <= e["frame"] < b)]

    def lacking(self, k):
        need, over = max([e["margin"] for e in self.touching(k)] or [0]), self.clips[k].get("over", 0)
        lack = max((1 + need) / (1 + over) - 1, 0)
        if lack > .0005:
            self.notes.append(f"clip {k}: moves need {need:.1%} more picture, there is {over:.1%}: enlarged {1 + lack:.3f} times")
        return lack

    def clock(self, k):
        """Clip seconds for every frame of the film, also a second beyond both cuts, where a transition may look."""
        first, last = self.starts[k] - round(self.fps), (self.starts + [self.count])[k + 1] + round(self.fps)
        parts, speeds = 8, []
        ramps = [e for e in self.touching(k) if "speed" in e["tracks"]]
        for f in range(first, last):
            speeds.append(np.mean([math.prod(at(e, "speed", f + (s + .5) / parts - e["frame"]) for e in ramps) for s in range(parts)]))
        seconds = np.concatenate([[0], np.cumsum(speeds) / self.fps])
        film_at, clip_at = self.clips[k].get("anchor", [self.starts[k] / self.fps, self.clips[k].get("from", 0.0)])
        seconds += clip_at - np.interp(film_at * self.fps, np.arange(first, last + 1), seconds)
        have = len(self.sources[k][0][0].files) / self.sources[k][0][0].fps
        inside = seconds[self.starts[k] - first:last - round(self.fps) - first]
        if len(inside) and (inside.min() < -1e-3 or inside.max() > have + 1e-3):
            self.notes.append(f"clip {k}: needs seconds {inside.min():.2f} to {inside.max():.2f} of a source that has 0 to {have:.2f}: the last picture stands still")
        return first, seconds

    def layer(self, k, n, moves):
        """Clip k in frame n at the given moments: a (picture, covered) for each; a picture is already darker where it is only partly there."""
        w, h = self.size
        first, seconds = self.seconds[k]
        index = min(max(n - first, 0), len(seconds) - 2)
        look, out = self.clips[k].get("look"), []
        for source, depth, over in self.sources[k]:
            step = seconds[index + 1] - seconds[index]
            if self.film.get("between", True) and abs(step * self.fps - 1) > .02:
                blur = next((at(e, "blur", n - e["frame"]) for e in self.touching(k) if "blur" in e["tracks"]), SHUTTER)
                picture = source.swept(seconds[index], step, blur if abs(step) * self.fps > 1 else 0)
            else:
                picture = source.at(seconds[index], step)
            if look:
                grey = picture[..., :3] @ np.array([.114, .587, .299], np.float32)
                coloured = (grey[..., None] + (picture[..., :3] - grey[..., None]) * look.get("sat", 1)) * np.array(look.get("tint", (1, 1, 1)), np.float32) * look.get("gain", 1)
                picture = np.dstack([coloured.clip(0, 1), picture[..., 3:]]).astype(np.float32) if picture.shape[2] == 4 else coloured.clip(0, 1).astype(np.float32)
            out.append((picture, depth, over))
        mirror = self.film.get("margin", "zoom") == "mirror"
        for t in moves:
            stack = None
            for number, (picture, depth, over) in enumerate(out):
                m = np.diag([self.zoom[k], self.zoom[k], 1.0])
                reflect = mirror
                for e in self.touching(k):
                    if e["span"][0] - 1 <= t - e["frame"] <= e["span"][1] + 1:
                        m = matrix(e, "a" if e["cut"] == k + 1 else "b", t - e["frame"], depth) @ m
                        reflect = reflect or e["edge"] == "mirror"
                ph, pw = picture.shape[:2]
                unit = (1 + over) / pw
                full = np.diag([w, w, 1.0])
                full = shift(w / 2 - .5, h / 2 - .5) @ full @ m @ np.diag([unit, unit, 1]) @ shift(-(pw - 1) / 2, -(ph - 1) / 2)
                border = cv2.BORDER_REFLECT_101 if reflect else cv2.BORDER_CONSTANT
                if unit * w < .6:                        # much smaller than the source: soften first, or edges flicker
                    picture = cv2.GaussianBlur(picture, (0, 0), .35 / (unit * w))
                moved = cv2.warpAffine(picture, full[:2], (w, h), flags=cv2.INTER_LINEAR, borderMode=border)
                if number == 0:
                    alpha = np.ones((h, w, 1), np.float32) if reflect else cv2.warpAffine(np.ones((ph, pw), np.float32), full[:2], (w, h), flags=cv2.INTER_LINEAR)[..., None]
                    stack = [moved[..., :3], alpha]
                elif moved.shape[2] == 4:
                    stack[0] = stack[0] * (1 - moved[..., 3:]) + moved[..., :3] * moved[..., 3:]
            yield stack

    def frame(self, n):
        w, h = self.size
        k = max(i for i, s in enumerate(self.starts) if s <= n)
        live = [e for e in self.effects if e["span"][0] - 1 <= n - e["frame"] <= e["span"][1] + 1]
        cross = next((e for e in live if e["technique"] in BOTH_SEEN and e["cut"] in (k, k + 1)), None)
        a, b = (cross["cut"] - 1, cross["cut"]) if cross else (k, None)
        corners = np.array([[-.5, -.5 * h / w, 1], [.5, -.5 * h / w, 1], [-.5, .5 * h / w, 1], [.5, .5 * h / w, 1]]).T
        far = 0.0
        for e in live:                                   # as many moments as the fastest corner asks for
            who = "a" if e["cut"] is not None and n < e["frame"] else "b"
            f = n - e["frame"]
            far = max(far, float(np.abs((matrix(e, who, f + SHUTTER, 1) - matrix(e, who, f, 1)) @ corners).max()) * w)
        many = int(min(max(math.ceil(far / 5), 1), 28))
        moments = [n + SHUTTER * (s + .5) / many if many > 1 else n for s in range(many)]
        total = np.zeros((h, w, 3), np.float32)
        if cross:
            for t, (pa, ca), (pb, cb) in zip(moments, self.layer(a, n, moments), self.layer(b, n, moments)):
                if cross["technique"] == "slide":
                    covered = cb + ca * (1 - cb)
                    joint = np.where(covered > .5, covered, 1)       # both edges are soft where the pictures meet: no dark line there
                    total += (pb + pa * (1 - cb)) / joint
                    covered = np.where(covered > .5, 1, covered)
                elif cross["technique"] == "morph":
                    share = min(max(at(cross, "mask", t - cross["frame"]), 0.0), 1.0)
                    total += halfway(pa, pb, *flow(pa, pb, 480), share)
                    covered = ca * (1 - share) + cb * share
                else:
                    share = opened(cross, t - cross["frame"], w, h, pb)
                    total += pa * (1 - share) + pb * share
                    covered = ca * (1 - share) + cb * share
                self.empty = max(self.empty, float((covered[2:-2, 2:-2] < .98).mean()))
        else:
            for picture, covered in self.layer(k, n, moments):
                total += picture
                self.empty = max(self.empty, float((covered[2:-2, 2:-2] < .98).mean()))
        p = total / many
        for e in live:
            f = n - e["frame"]
            if "plate" in e["tracks"] and e["span"][0] <= f <= e["span"][1]:
                cover = np.mean([plate(e, f + SHUTTER * s / 4, w, h) for s in range(4)], 0)
                near = cv2.blur(p, (w // 6 * 2 + 1, h // 10 * 2 + 1)) * .16 + np.array([.030, .022, .016], np.float32)      # dark, not a black frame
                p = p * (1 - cover) + cover * near
            split = at(e, "split", f) * w
            if split > .3:
                angle = math.radians(e["direction"])
                for c, sign in ((0, -1), (2, 1)):
                    p[..., c] = cv2.warpAffine(p[..., c], np.float32([[1, 0, sign * split * math.cos(angle)], [0, 1, sign * split * math.sin(angle)]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
            p = p * at(e, "gain", f) * (1 - at(e, "dark", f))
            white = at(e, "white", f)
            p = p + (1 - p) * white if white else p
        return p.clip(0, 1)

    def shown(self):
        """For every clip: its first frame in the film and the second of the clip every frame shows. Sound and overlays follow it."""
        rows = []
        for k, (first, seconds) in enumerate(self.seconds):
            a, b = self.starts[k], (self.starts + [self.count])[k + 1]
            rows.append({"clip": self.clips[k].get("name", k), "first": a, "seconds": [round(float(v), 5) for v in seconds[a - first:b - first]]})
        return rows

    def pictures(self, jobs=1):
        """The finished frames in order, as bytes a video takes. jobs: processes at a time, each with up to 24 pictures in memory."""
        if jobs < 2 or self.count < 60:
            for n in range(self.count):
                yield (self.frame(n) * 255 + .5).astype(np.uint8)
            return
        data = {**self.film, "clips": [{**c, "src": str(s[0][0].path)} for c, s in zip(self.clips, self.sources)]}      # videos are taken apart only once
        with multiprocessing.get_context("spawn").Pool(jobs, share, (data, self.size)) as pool:      # fork: OpenCV's threads do not survive it
            for picture, empty in pool.imap(shared_frame, range(self.count), chunksize=4):
                self.empty = max(self.empty, empty)
                yield picture

    def write(self, output, jobs=1, say=lambda done: None):
        """say: told after every picture how many there are."""
        output, (w, h) = Path(output), self.size
        if not output.suffix:
            output.mkdir(parents=True, exist_ok=True)
            for n, picture in enumerate(self.pictures(jobs)):
                cv2.imwrite(str(output / f"{n:05d}.png"), picture)
                say(n + 1)
            return
        kind = ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"] if output.suffix == ".mov" else ["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p"]
        work = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(self.fps), "-i", "-", *kind,
                                 "-movflags", "+faststart", str(output)], stdin=subprocess.PIPE)
        for n, picture in enumerate(self.pictures(jobs)):
            work.stdin.write(picture.tobytes())
            say(n + 1)
        work.stdin.close()
        if work.wait():
            raise ValueError("ffmpeg could not write the film")


SHARED = None


def share(data, size):
    global SHARED
    cv2.setNumThreads(1)
    SHARED = Film(data, size)


def shared_frame(n):
    return (SHARED.frame(n) * 255 + .5).astype(np.uint8), SHARED.empty


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("edit", type=Path)
    parser.add_argument("output", nargs="?")
    parser.add_argument("--size")
    parser.add_argument("--jobs", type=int, default=4, help="processes at a time; 1920 x 1080 needs up to 1 GB each")
    parser.add_argument("--clock", type=Path, help="writes which second of which clip every frame shows, for sound that follows changes of speed")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--progress", action="store_true", help="prints PICTURE 12/300 after every picture, for an interface")
    args = parser.parse_args()
    if not args.output and not args.check:
        parser.error("name an output, or --check")
    try:
        data = json.loads(args.edit.read_text(encoding="utf-8"))
        film = Film(data, [int(v) for v in args.size.split("x")] if args.size else None)
        if args.clock:
            args.clock.write_text(json.dumps({"fps": film.fps, "clips": film.shown()}))
        if not args.check:
            film.write(args.output, args.jobs, (lambda done: print(f"PICTURE {done}/{film.count}", flush=True)) if args.progress else lambda done: None)
            print(f"{args.output}: {film.count} pictures, {film.count / film.fps:.2f} s; empty edge at most {film.empty:.2%} of a picture")
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"error: {error}\n")
    for note in (*data.get("notes", ()), *film.notes, *(f"{e['at']} s {e['technique']}: {n}" for e in data["effects"] for n in e["notes"])):
        print("!", note)


if __name__ == "__main__":
    main()
