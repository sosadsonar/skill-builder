import json
import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import keyframes as kf                                   # noqa: E402

CASES = [(name, variant) for name, spec in kf.catalog().items() for variant in spec["variants"]]


def some(name, variant, n):
    r = random.Random(f"{name}{variant}{n}")
    return kf.make(name, seed=str(n), variant=variant, strength=r.random(), fps=r.choice((24, 30, 60)), size=r.choice(((1920, 1080), (1920, 804), (1080, 1920))),
                   room=(r.uniform(.4, 2), r.uniform(.4, 2)), direction=r.uniform(0, 360), focus=(r.uniform(.2, .8), r.uniform(.2, .8)))


class KeyframesTest(unittest.TestCase):
    def test_same_seed_same_keys_other_seed_other_keys(self):
        for name, variant in CASES:
            with self.subTest(name=name, variant=variant):
                self.assertEqual(some(name, variant, 1), some(name, variant, 1))
                a, b = (kf.make(name, seed=s, variant=variant, room=(1, 1))["tracks"] for s in "xy")
                self.assertNotEqual(a, b)

    def test_drawn_values_stay_in_their_range(self):
        for name, variant in CASES:
            for n in range(12):
                for key, got in some(name, variant, n)["params"].items():
                    low, high, *_ = kf.catalog()[name]["params"][key]
                    self.assertTrue(low - 1e-9 <= got <= high + 1e-9 or key in ("before", "after", "long", "in", "hold", "out", "up", "down", "still") and got < low, (name, key, got))

    def test_keys_in_order_and_at_rest_at_the_ends(self):
        for name, variant in CASES:
            e = some(name, variant, 3)
            for track, keys in e["tracks"].items():
                frames = [k[0] for k in keys]
                self.assertEqual(frames, sorted(frames), (name, track))
                self.assertTrue(all(math.isfinite(k[1]) for k in keys))
                rest = kf.REST.get(track.split(".")[-1])
                if rest is not None and track not in ("mask", "plate") and e["kind"] != "layers":
                    end = 0 if track.startswith("a.") else -1       # before the cut a starts at rest, after it b ends there
                    self.assertAlmostEqual(keys[end][1], rest, 4, (name, variant, track))

    def test_margin_covers_every_edge(self):
        for name, variant in CASES:
            if name in kf.MIRROR or kf.catalog()[name]["kind"] == "layers" or name == "slide":
                continue
            e = some(name, variant, 5)
            tall = e["size"][1] / e["size"][0]
            reach = (1 + e["margin"]) / 2 + 1e-3
            corners = [(sx / 2, sy * tall / 2) for sx in (-1, 1) for sy in (-1, 1)]
            for step in range(int(e["span"][0]) * 3, int(e["span"][1]) * 3 + 1):
                for x, y in kf.back(e, "a" if step < 0 else "b", step / 3, corners):
                    self.assertLessEqual(max(abs(x), abs(y) / tall), reach + .002, (name, variant, step / 3))

    def test_plan_is_repeatable_varied_and_obeys_the_editor(self):
        marks = [{"at": 1 + n * .8, "kind": "cut" if n % 2 else "hit", "strength": .6} for n in range(16)]
        marks[3]["use"], marks[5]["use"] = "none", "whip"
        film = {"fps": 30, "size": [1920, 1080], "seed": "t", "marks": marks}
        ready = json.loads(kf.CATALOG.read_text(encoding="utf-8"))["styles"]
        chosen = {}
        for style in ready:
            edit = kf.plan({**film, "style": style})
            self.assertEqual(edit, kf.plan({**film, "style": style}))
            at = {e["at"]: e["technique"] for e in edit["effects"]}
            self.assertNotIn(marks[3]["at"], at)
            self.assertEqual(at[marks[5]["at"]], "whip")
            cuts = {m["at"] for m in marks if m["kind"] == "cut"}
            self.assertTrue(all(e["at"] in cuts for e in edit["effects"] if e["kind"] == "transition"))
            last = {}
            for e in edit["effects"]:
                self.assertNotEqual(last.get(e["technique"]), e["variant"])
                last[e["technique"]] = e["variant"]
            chosen[style] = tuple(sorted(at.items()))
        self.assertEqual(len(set(chosen.values())), len(ready))
        self.assertNotEqual(kf.plan({**film, "style": "hype"})["effects"], kf.plan({**film, "style": "hype", "seed": "u"})["effects"])

    def test_every_technique_has_its_pictures(self):
        for name in [*kf.catalog(), "styles"]:
            self.assertTrue((ROOT / "keyframes" / "gif" / f"{name}.gif").is_file(), name)
            self.assertTrue((ROOT / "keyframes" / "sheet" / f"{name}.jpg").is_file(), name)

    def test_render_leaves_no_empty_edge(self):
        try:
            import cv2
            import numpy as np
            from keyframe_render import Film
        except ImportError:
            self.skipTest("needs numpy and OpenCV")
        with tempfile.TemporaryDirectory() as folder:
            for clip in "ab":
                (Path(folder) / clip).mkdir()
                for n in range(60):
                    cv2.imwrite(f"{folder}/{clip}/{n:05d}.png", np.full((90, 160, 3), 90 + 100 * (clip == "b"), np.uint8))
            clips = [{"src": f"{folder}/a", "long": 1}, {"src": f"{folder}/b", "long": 1}]
            for name, at in (("slide", 1), ("hit_shake", 1.3), ("punch_cut", 1)):
                effect = {"at": at, **kf.make(name, seed="r", strength=.9, size=(160, 90), room=(1, 1))}
                film = Film({"fps": 30, "size": [160, 90], "clips": clips, "effects": [effect]})
                pictures = [film.frame(n) for n in range(film.count)]
                self.assertEqual((len(pictures), film.empty), (60, 0), name)
                self.assertGreater(min(float(p.min()) for p in pictures), .30, name)      # grey clips: nothing darker than the darker one
            marks = [{"at": .3, "kind": "hit", "use": "hit_shake", "strength": 1}, {"at": 1, "kind": "cut", "use": "slide", "variant": "overshoot"}, {"at": 1.5, "kind": "hit", "use": "hit_shake"}]
            film = Film(kf.plan({"fps": 30, "size": [160, 90], "seed": "p", "clips": clips, "marks": marks}))
            self.assertGreater(min(film.zoom), 1)
            for n in range(film.count):
                film.frame(n)
            self.assertEqual(film.empty, 0)

    def test_command_line(self):
        run = lambda *a: subprocess.run([sys.executable, "-B", str(ROOT / "scripts" / "keyframes.py"), *a], capture_output=True, text=True)
        self.assertIn("punch_cut", run("list").stdout)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "k.json"
            self.assertEqual(run("make", "hit_shake", "--seed", "a", "--set", "far=.01", "-o", str(out)).returncode, 0)
            self.assertEqual(json.loads(out.read_text())["params"]["far"], .01)
            self.assertIn("frame,", run("frames", str(out)).stdout)
        self.assertNotEqual(run("make", "no_such_thing").returncode, 0)


if __name__ == "__main__":
    unittest.main()
