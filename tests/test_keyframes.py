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
                self.assertGreater(len({json.dumps(kf.make(name, seed=s, variant=variant, room=(3, 3))["tracks"]) for s in "wxyz"}), 1)     # whole frames: two may agree

    def test_drawn_values_stay_in_their_range(self):
        for name, variant in CASES:
            for n in range(12):
                for key, got in some(name, variant, n)["params"].items():
                    low, high, *_ = kf.catalog()[name]["params"][key]
                    self.assertTrue(low - 1e-9 <= got <= high + 1e-9 or key in ("before", "after", "long", "in", "hold", "out", "up", "down", "still", "wait", "back", "quiet") and got < low, (name, key, got))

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

    def test_an_ease_changes_the_way_and_nothing_else(self):
        for name, spec in kf.catalog().items():
            for variant in spec["variants"]:
                plain = kf.make(name, seed="e", strength=.8, variant=variant)
                self.assertNotIn("ease", plain)
                for ease in (*kf.EASES, [.2, 0, .1, 1]):
                    if kf.takes(name, ease):
                        with self.assertRaises(ValueError):
                            kf.make(name, seed="e", ease=ease)
                        continue
                    one = kf.make(name, seed="e", strength=.8, variant=variant, ease=ease)
                    said = f"{name} {variant} {ease}"
                    self.assertEqual((one["params"], one["ease"]), (plain["params"], ease), said)
                    self.assertLessEqual(one["span"][1], plain["span"][1] + 1e-6, said)
                    self.assertEqual(one["tracks"].keys(), plain["tracks"].keys(), said)
                    for track, keys in one["tracks"].items():
                        frames = [k[0] for k in keys]
                        self.assertEqual(frames, sorted(frames), said)
                        if not track.startswith("b.") or name == "slide":            # starts and ends where it did; at the cut the ease decides
                            self.assertAlmostEqual(keys[0][1], plain["tracks"][track][0][1], 5, said + track)
                        if not track.startswith("a.") or name == "slide":
                            self.assertAlmostEqual(keys[-1][1], plain["tracks"][track][-1][1], 5, said + track)
                    if "speed" in one["tracks"] and name != "rewind":
                        self.assertGreaterEqual(min(v for _, v, _ in one["tracks"]["speed"]), 0, said)
                        if variant == "catch":
                            film, shown = kf.source_seconds({**one, "span": [0, one["tracks"]["speed"][-1][0]]})
                            self.assertAlmostEqual(film, shown, 2, said)

    def test_eases_run_from_0_to_1_and_a_plate_hides_its_cut(self):
        for name in kf.EASES:
            move = kf.easing(name)
            self.assertAlmostEqual(move(0), 0, 6)
            self.assertAlmostEqual(move(1), 1, 6)
            top = max(move(k / 200) for k in range(201))
            self.assertEqual(top > 1.01, name in ("overshoot", "elastic", "easeOutBack", "easeInOutBack", "easeOutElastic", "easeInOutElastic"), name)
            plate = kf.make("fore_wipe", seed="e", ease=name)
            self.assertLess(abs(kf.at(plate, "plate", 0)), .05, name)
        for wrong in ("quick", [0, 1], [2, 0, .5, 1]):
            with self.assertRaises(ValueError):
                kf.easing(wrong)
        film = {"clips": [{"long": 2, "view": "top"}, {"long": 2, "view": "top"}], "marks": [{"at": 2, "kind": "cut", "use": "slide", "ease": "bounce"}]}
        self.assertEqual(kf.plan(film)["effects"][0]["ease"], "bounce")
        film["marks"][0]["ease"] = "quick"
        with self.assertRaises(ValueError):
            kf.plan(film)

    def test_the_library_is_that_of_easings_net(self):
        self.assertEqual(len(kf.LIBRARY), 30)
        known = {"easeInSine": .07612, "easeOutQuad": .4375, "easeInCubic": .015625, "easeInOutQuart": .03125, "easeOutExpo": .823223, "easeInCirc": .031754, "easeInBack": -.064137,
                 "easeOutElastic": .911612, "easeInOutBounce": .117188, "easeInOutElastic": .011970}
        for name, there in known.items():                    # a quarter of the way
            self.assertAlmostEqual(kf.easing(name)(.25), there, 4, name)
        for name in kf.LIBRARY:
            rows = [kf.easing(name)(k / 200) for k in range(201)]
            self.assertEqual(any(b < a - 1e-9 for a, b in zip(rows, rows[1:])), name in kf.GOES_BACK, name)

    def test_who_insists_gets_what_does_not_suit(self):
        clips = [{"long": 2, "view": "close"}, {"long": 2, "view": "top", "velocity": {}}]
        made = lambda **mark: kf.plan({"seed": "f", "clips": clips, "marks": [{"at": 1, "kind": "hit", **mark}]})["effects"][0]
        for more in ({"use": "hit_stop", "ease": "easeOutBack"}, {"use": "speed_ramp"}):
            with self.assertRaises(ValueError):
                made(**more)
            self.assertEqual(made(**more, force=True)["technique"], more["use"])
        self.assertEqual(made(use="hit_shake", strength=1)["strength"], .4)              # a close-up bears less, unless somebody insists
        self.assertEqual(made(use="hit_shake", strength=1, force=True)["strength"], 1)
        self.assertEqual(made(at=3, use="hit_stop", force=True)["technique"], "hit_stop")       # inside a clip with velocity
        for name in kf.catalog():
            for ease in kf.EASES:
                self.assertLess(kf.make(name, seed="f", ease=ease, force=True, room=(1, 1))["margin"], 1.5, (name, ease))

    def test_a_rewind_goes_back_all_the_way_whatever_the_ease(self):
        for ease in (None, "easeInOutSine", "easeOutExpo"):
            one = kf.make("rewind", seed="r", variant="again", ease=ease)
            first, last = one["span"]
            gone = sum(kf.at(one, "speed", first + (k + .5) / 10) for k in range(round(last - first) * 10)) / 10
            wait = one["tracks"]["speed"][1][0]
            self.assertAlmostEqual(gone, wait - round(one["params"]["back"] * 30), 1, ease)

    def test_a_smash_cut_is_quiet_until_the_picture_comes(self):
        for variant in ("hard", "black"):
            one = kf.make("smash_cut", seed="s", variant=variant, strength=.8, room=(2, 2))
            self.assertEqual([kf.at(one, "hush", f) for f in (one["span"][0], -1, 0, 5)], [0, 1, 0, 0])
            self.assertGreater(kf.at(one, "b.scale", 0), 1.05)
            self.assertEqual(kf.at(one, "dark", -1), variant == "black")
            self.assertEqual(kf.at(one, "dark", 0), 0)
        self.assertEqual(kf.make("smash_cut", seed="s", ease="easeOutBounce")["tracks"]["hush"], kf.make("smash_cut", seed="s")["tracks"]["hush"])

    def test_velocity_leaps_on_the_beat_and_loses_no_time(self):
        clips = [{"name": "a", "long": 2.4, "view": "top", "velocity": {}}, {"name": "b", "long": 1.3, "view": "side", "velocity": {"slow": .2}}, {"name": "c", "long": 1, "view": "side"}]
        film = {"fps": 30, "size": [1920, 1080], "seed": "v", "clips": clips, "marks": [{"at": 1.13, "kind": "hit", "strength": .9}, {"at": 2.4, "kind": "cut"}, {"at": 3.1, "kind": "hit", "strength": .9, "use": "speed_ramp"}, {"at": 3.7, "kind": "cut"}]}
        for beats in ([], [.31, .77, 1.23, 1.69, 2.15, 2.61, 3.07, 3.53]):
            edit = kf.plan({**film, "beats": beats})
            self.assertEqual(edit, kf.plan({**film, "beats": beats}))
            self.assertNotIn("speed_ramp", [e["technique"] for e in edit["effects"]])
            self.assertTrue(any("gives way" in n for n in edit["notes"]))
            rows = [e for e in edit["effects"] if e["technique"] == "velocity"]
            self.assertEqual([e["at"] for e in rows], [0, 2.4])
            self.assertIn(1.1333, rows[0]["beats"])                          # a hit is a beat, and comes before one of the song that is too near
            for e, clip in zip(rows, clips):
                speed = [kf.at(e, "speed", f + .5) for f in range(round(clip["long"] * 30))]
                shown = [sum(speed[:f]) for f in range(len(speed) + 1)]
                for beat in (*e["beats"], e["at"] + clip["long"]):           # there the film is where it would be without velocity
                    f = round((beat - e["at"]) * 30)
                    self.assertAlmostEqual(shown[f], f, 3)
                self.assertAlmostEqual(min(speed), e["params"]["slow"], 2)
                self.assertGreater(max(speed), 1.6)
                for beat in e["beats"]:
                    f = min(round((beat - e["at"]) * 30), len(speed) - 1)
                    self.assertGreater(speed[f], 3 * e["params"]["slow"])
        still = kf.plan({**film, "clips": [{**clips[0], "velocity": {"zoom": 0, "shake": 0}}]})["effects"][-1]
        self.assertEqual((set(still["tracks"]), still["margin"]), ({"speed", "blur"}, 0))
        for wrong in ({"slow": 3}, {"quick": 1}):
            with self.assertRaises(ValueError):
                kf.plan({**film, "clips": [{**clips[0], "velocity": wrong}]})

    def test_moves_keep_to_the_cameras_they_suit(self):
        film = lambda a, b, **mark: {"seed": "v", "clips": [{"long": 2, "view": a}, {"long": 2, "view": b}], "marks": [{"at": 2, "kind": "cut", "strength": 1, **mark}]}
        made = lambda *a, **k: [e["technique"] for e in kf.plan(film(*a, **k))["effects"]]
        self.assertEqual(made("top", "close"), [])                      # another angle: a plain cut
        self.assertIn(made("top", "close", burst=True)[0], ("flash_cut", "mask_reveal"))
        self.assertEqual(made("top", "top", use="smooth_shake"), ["smooth_shake"])
        for a, b in (("top", "side"), ("close", "close"), ("eyes", "top")):
            with self.assertRaises(ValueError):
                kf.plan(film(a, b, use="smooth_shake"))
        self.assertEqual(made("side", "side", use="smooth_shake", force=True), ["smooth_shake"])
        dive = {"seed": "v", "clips": [{"long": 2, "view": "top"}, {"long": 2, "view": ["top", "side"]}, {"long": 2, "view": "side"}],
                "marks": [{"at": 2, "kind": "cut", "use": "smooth_shake"}, {"at": 4, "kind": "cut", "use": "whip"}]}
        self.assertEqual(len(kf.plan(dive)["effects"]), 2)
        ramp = {"seed": "v", "views": [[0, "close"]], "marks": [{"at": 1, "kind": "hit", "use": "speed_ramp"}]}
        with self.assertRaises(ValueError):
            kf.plan(ramp)
        for seed in range(60):                               # whatever chance and style say
            for style in (None, "hype", "velocity", "cinematic", "theme"):
                views = random.Random(seed).choices(("top", "side", "close", "eyes"), k=6)
                marks = [{"at": k + d, "kind": kind, "strength": .6 + .08 * k} for k in range(6) for d, kind in ((0, "cut"), (.5, "hit")) if k or d]
                edit = kf.plan({"seed": seed, "style": style, "clips": [{"long": 1, "view": v} for v in views], "marks": marks})
                for e in edit["effects"]:
                    k = int(e["at"])
                    before = views[k - 1] if e["at"] == k else views[k]
                    self.assertTrue(kf.suits(e["technique"], before, views[k], e["mark"] == "cut"), (e["technique"], before, views[k]))
                    self.assertLessEqual(e["strength"], kf.catalog()[e["technique"]]["suits"].get("most", {}).get(views[k], 1) + (1 if e["mark"] == "cut" else 0))

    def test_slow_motion_is_only_chosen_where_the_shot_allows_it(self):
        def chosen(fps, gap, **more):
            clips = [{"src": "a", "view": "top", "long": 2, "fps": fps}, {"src": "b", "view": "top", "long": 4, "fps": fps}]
            out = [kf.plan({"seed": k, "style": "velocity", "clips": clips, "marks": [{"at": 1, "kind": "hit", "strength": .95, **more}, {"at": 1 + gap, "kind": "hit", "strength": .5, "use": "none"}]}) for k in range(40)]
            return [e for film in out for e in film["effects"] if e["technique"] == "speed_ramp"]
        self.assertTrue(chosen(120, .9))
        self.assertFalse(chosen(30, .9))                                    # not enough pictures
        self.assertFalse(chosen(120, .4))                                   # no time to be seen
        asked = chosen(30, .9, use="speed_ramp")                            # who asks for it gets it, and is told
        self.assertEqual(len(asked), 40)
        self.assertTrue(all(any("are made from one" in note for note in e["notes"]) for e in asked))

    def test_combos_are_made_of_moves_that_suit(self):
        known = json.loads(kf.CATALOG.read_text(encoding="utf-8"))
        for name, combo in known["combos"].items():
            self.assertTrue((ROOT / "keyframes" / "gif" / f"combo_{name}.gif").is_file(), name)
            for view in combo["views"]:
                for part in ("cut", "hit", "strong", "calm"):
                    for one in combo[part]:
                        technique, _, variant = one.partition(".")
                        self.assertTrue(one == "none" or variant in known["techniques"][technique]["variants"], (name, one))
                clips = [{"long": 1.5, "view": view, "combo": name}] * 2
                marks = [{"at": .7, "kind": "hit"}, {"at": 1.5, "kind": "cut", "burst": name == "burst_change"}, {"at": 2.2, "kind": "hit", "strength": .9}]
                effects = kf.plan({"seed": "c", "clips": clips, "marks": marks})["effects"]
                self.assertTrue(effects, (name, view))
        with self.assertRaises(ValueError):
            kf.plan({"clips": [{"long": 1, "view": "close", "combo": "top_chain"}], "marks": []})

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
            for name, ease, at in (("slide", "overshoot", 1), ("punch_cut", "elastic", 1), ("hit_kick", "bounce", 1.3), ("flash_cut", "overshoot", 1)):
                effect = {"at": at, **kf.make(name, seed="r", strength=.9, size=(160, 90), room=(1, 1), ease=ease, variant="white" if name == "flash_cut" else None)}
                film = Film({"fps": 30, "size": [160, 90], "clips": clips, "effects": [effect]})
                self.assertGreater(min(float(film.frame(n).min()) for n in range(20, 50)), .30, (name, ease))
                self.assertEqual(film.empty, 0, (name, ease))
            marks = [{"at": .3, "kind": "hit", "use": "hit_shake", "strength": 1}, {"at": 1, "kind": "cut", "use": "slide", "variant": "overshoot"}, {"at": 1.5, "kind": "hit", "use": "hit_shake"}]
            film = Film(kf.plan({"fps": 30, "size": [160, 90], "seed": "p", "clips": clips, "marks": marks}))
            self.assertGreater(min(film.zoom), 1)
            alone = [p.copy() for p in film.pictures()]
            self.assertEqual(film.empty, 0)
            two = [p.copy() for p in film.pictures(2)]
            self.assertTrue(all((a == b).all() for a, b in zip(alone, two, strict=True)))      # two processes, the same film
            self.assertEqual([(r["first"], len(r["seconds"])) for r in film.shown()], [(0, 30), (30, 30)])

    def test_command_line(self):
        run = lambda *a: subprocess.run([sys.executable, "-B", str(ROOT / "scripts" / "keyframes.py"), *a], capture_output=True, text=True)
        self.assertIn("punch_cut", run("list").stdout)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "k.json"
            self.assertEqual(run("make", "hit_shake", "--seed", "a", "--set", "far=.01", "-o", str(out)).returncode, 0)
            self.assertEqual(json.loads(out.read_text())["params"]["far"], .01)
            self.assertIn("frame,", run("frames", str(out)).stdout)
            self.assertEqual(run("make", "slide", "--ease", ".3,0,.2,1", "-o", str(out)).returncode, 0)
            self.assertEqual(json.loads(out.read_text())["ease"], [.3, 0, .2, 1])
        self.assertNotEqual(run("make", "no_such_thing").returncode, 0)
        self.assertNotEqual(run("make", "hit_stop", "--ease", "easeInBack").returncode, 0)
        self.assertEqual(json.loads(run("eases", "--json").stdout)["never_back"], ["freeze", "hit_stop", "rewind", "speed_ramp"])
        self.assertIn("smooth_shake", json.loads(run("suits", "top", "--json").stdout)["cut"])
        self.assertIn("techniques", json.loads(run("list", "--json").stdout))


if __name__ == "__main__":
    unittest.main()
