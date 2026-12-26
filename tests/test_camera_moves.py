import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import camera_moves as cm                                # noqa: E402

MOVES, LIMITS = cm.catalog()["moves"], cm.catalog()["limits"]
POSE = {"yaw": 20, "pitch": 12, "distance": 8, "fov": 50, "lift": 1.4}
still = lambda w: [0.0, 0.0, 0.0]
runs = lambda w: [8 * w, 3 * w, 0.0]
make = lambda name, **more: cm.make(name, more.pop("pose", POSE), subject=more.pop("subject", runs), **more)


def camera(pose, turn=0.0):
    """Where the camera stands, from the subject."""
    (x, y, z), _ = cm.looking(pose, turn)
    return x + pose["side"], y + pose["ahead"], z + pose["lift"]


class CameraMovesTest(unittest.TestCase):
    def test_every_move_says_what_it_is_and_can_be_made(self):
        for name, say in MOVES.items():
            with self.subTest(name=name):
                self.assertTrue({"group", "vi", "says", "formula", "usual", "keeps", "suits", "use", "avoid"} <= say.keys())
                self.assertTrue(set(say["suits"]) <= {"top", "side", "close"} and say["suits"])
                for flip in (False, True):
                    for amount in (0, .3, 1):
                        for long in (.6, 2, 8):
                            made = make(name, amount=amount, flip=flip, long=long, hit=.4)
                            places = [r["w"] for r in made["rows"]]
                            self.assertEqual((places[0], places[-1], places), (0, 1, sorted(set(places))))
                            for w in (k / 40 for k in range(41)):
                                pose = cm.at(made, w)
                                for key, (low, high) in LIMITS.items():
                                    self.assertTrue(low - .02 <= pose[key] <= high + .02, (key, pose[key], w))

    def test_the_chosen_framing_is_seen_where_the_move_keeps_it(self):
        for name, say in MOVES.items():
            if name == "tripod" or name == "dutch":      # a tilted camera is meant to stay tilted
                continue
            made = make(name, long=2, hit=.4)
            pose = cm.at(made, {"start": 0, "end": 1, "middle": .5}[say["keeps"]])
            for key, value in cm.framing(name, POSE).items():      # some bring an angle of their own along
                self.assertAlmostEqual(pose[key], value, delta=.25, msg=(name, key))

    def test_flip_and_amount_change_the_way(self):
        for name, say in MOVES.items():
            rows = lambda **more: make(name, **more)["rows"]
            self.assertEqual(rows(flip=True) != rows(), "flip" in say, name)
            if name not in ("still", "tripod", "pov"):
                self.assertNotEqual(rows(amount=.2), rows(amount=.7), name)

    def test_a_dolly_zoom_keeps_the_size_of_its_subject(self):
        for flip in (False, True):
            for amount in (.4, 1):
                made = make("dolly_zoom", amount=amount, flip=flip)
                sizes = [p["distance"] * cm.tan(p["fov"]) for p in (cm.at(made, k / 60) for k in range(61))]
                self.assertLess(max(sizes) / min(sizes), 1.012)
                self.assertGreater(abs(math.log(made["rows"][-1]["distance"] / made["rows"][0]["distance"])), .3)

    def test_who_pans_or_tilts_stays_and_who_trucks_looks_the_same_way(self):
        for turn in (0, 70):
            for name in ("pan", "tilt"):
                spots = [camera(cm.at(make(name, amount=.6, turn=turn), k / 30), turn) for k in range(31)]
                self.assertLess(max(math.dist(spots[0], s) for s in spots), .12, name)
            slid = [cm.at(make("truck", turn=turn), w) for w in (0, 1)]
            self.assertEqual(slid[0]["yaw"], slid[1]["yaw"])
            self.assertGreater(math.dist(camera(slid[0], turn), camera(slid[1], turn)), 1)

    def test_a_tripod_stands_while_its_subject_runs(self):
        made = make("tripod", long=2)
        spots = [[a + b for a, b in zip(camera(r), runs(r["w"]))] for r in made["rows"]]
        self.assertLess(max(math.dist(spots[0], s) for s in spots), .01)
        with self.assertRaises(ValueError):
            cm.make("tripod", POSE)
        same = make("tripod", subject=still)["rows"]
        self.assertAlmostEqual(same[0]["yaw"], same[-1]["yaw"], 6)

    def test_a_crash_zoom_lands_on_the_hit(self):
        made = make("crash_zoom", long=2, hit=.6)
        self.assertAlmostEqual(cm.at(made, .6)["fov"], 50, 3)
        self.assertGreater(cm.at(made, .6 - 1.2 * cm.SNAP / 2)["fov"], 62)
        self.assertEqual(make("crash_zoom", long=.2)["rows"][-1]["fov"], 50)

    def test_a_tracking_camera_stands_beside_its_subject_and_leaves_room_in_front(self):
        for turn in (0, 65):                             # degrees of the back of the subject
            for flip, right in ((False, 1), (True, -1)):
                pose = cm.at(make("tracking", turn=turn, flip=flip, pose={**POSE, "yaw": 33}), .5)
                back = math.radians(turn)
                front, side = (-math.sin(back), math.cos(back)), (math.cos(back), math.sin(back))
                x, y, _ = camera(pose, turn)
                self.assertGreater((x * side[0] + y * side[1]) * right, 7)
                self.assertGreater(pose["side"] * front[0] + pose["ahead"] * front[1], .5)
            x, y, _ = camera(cm.at(make("leading", turn=turn), .5), turn)
            self.assertGreater(x * front[0] + y * front[1], 7)

    def test_the_focus_goes_from_one_to_the_other_and_blurs_as_much_as_asked(self):
        made = make("rack_focus", focus=(4, 10), long=2, amount=.5)
        rows = made["rows"]
        self.assertEqual([r["focus"] for r in rows], [4, 4, 10, 10])
        self.assertAlmostEqual((rows[2]["w"] - rows[1]["w"]) * 2, cm.PULL, 3)
        lens = cm.SENSOR / 2 / cm.tan(50)                # what is 10 m away, on the film, while 4 m are sharp
        self.assertAlmostEqual(lens ** 2 / rows[0]["fstop"] * (1 / 4 - 1 / 10) / cm.SENSOR, .025, 3)
        self.assertEqual([r["focus"] for r in make("rack_focus", focus=(4, 10), flip=True)["rows"]], [10, 10, 4, 4])
        self.assertTrue(make("rack_focus", focus=(8, 8.2))["notes"])

    def test_a_hand_trembles_as_wide_as_the_amount_whatever_the_distance(self):
        for distance in (4, 16):
            made = make("handheld", amount=.5, long=4, pose={**POSE, "distance": distance})
            far = max(math.hypot(r["side"], r["ahead"]) for r in made["rows"]) / (2 * distance * cm.tan(50))
            self.assertTrue(.006 < far <= .0141, far)

    def test_how_to_put_a_camera_up(self):
        told = dict(cm.setup(make("orbit", amount=.5, pose={**POSE, "yaw": 0, "pitch": 0})))
        self.assertAlmostEqual(told[.5]["behind"], 8, 1)
        self.assertAlmostEqual(told[0]["right"], -8, 1)
        self.assertAlmostEqual(told[1]["right"], 8, 1)
        self.assertAlmostEqual(told[.5]["mm"], 38.6, 1)
        self.assertAlmostEqual(cm.standing({**cm.POSE, **POSE})["high"], 1.4 + 8 * math.sin(math.radians(12)), 6)

    def test_a_setup_can_be_drawn(self):
        import xml.etree.ElementTree as tree
        for name in cm.catalog()["moves"]:
            for side in (False, True):
                more = {"subject": lambda w: [w, 0, 0]} if name == "tripod" else {}
                self.assertTrue(tree.fromstring(cm.drawing(make(name, long=2, **more), side)).tag.endswith("svg"))

    def test_what_suits_an_angle_and_a_length(self):
        self.assertNotIn("dutch", cm.suits("top"))
        self.assertIn("orbit", cm.suits("side", 2))
        self.assertNotIn("orbit", cm.suits("side", .8))
        self.assertIn("wants", make("orbit", long=.5)["notes"][0])
        with self.assertRaises(ValueError):
            make("teleport")

    def test_command_line(self):
        run = lambda *words: subprocess.run([sys.executable, str(ROOT / "scripts" / "camera_moves.py"), *words], capture_output=True, text=True)
        self.assertEqual(set(json.loads(run("list", "--json").stdout)), set(MOVES))
        self.assertEqual(json.loads(run("make", "pan", "--pose", "yaw=20,distance=7", "--long", "2").stdout)["smooth"], True)
        self.assertIn("mm", run("setup", "crane", "--pose", "distance=7").stdout)
        self.assertNotEqual(run("make", "nothing").returncode, 0)


if __name__ == "__main__":
    unittest.main()
