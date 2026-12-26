#!/usr/bin/env python3
"""Check a portable skill bundle and optionally copy it to a new directory."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "SKILL.md", "README.md", "HIGHLIGHT_MONTAGE_RULEBOOK.md",
    "rulebook.json", "tool_requirements.json",
    "templates/shot_checklist.template.md",
    "schemas/shot_state.schema.json", "schemas/harness_lock.schema.json",
    "state/_example/shot_01.json",
    "scripts/bootstrap.py", "scripts/reset_state.py", "tests/test_checklist.py",
    "scripts/keyframes.py", "scripts/keyframe_render.py", "scripts/keyframe_showcase.py", "tests/test_keyframes.py",
    "keyframes/README.md", "keyframes/techniques.json",
    "keyframes/gif/combo_top_chain.gif", "keyframes/gif/combo_top_travel.gif", "keyframes/gif/combo_top_velocity.gif", "keyframes/gif/combo_melee_side.gif",
    "keyframes/gif/combo_side_to_face.gif", "keyframes/gif/combo_portrait.gif", "keyframes/gif/combo_change_angle.gif", "keyframes/gif/combo_burst_change.gif", "keyframes/gif/combo_theme_turn.gif",
    "keyframes/sheet/combos.jpg",
    "keyframes/gif/dissolve.gif", "keyframes/sheet/dissolve.jpg",
    "keyframes/gif/morph.gif", "keyframes/sheet/morph.jpg",
    "keyframes/gif/dip.gif", "keyframes/sheet/dip.jpg",
    "keyframes/gif/wipe.gif", "keyframes/sheet/wipe.jpg", "keyframes/gif/smash_cut.gif", "keyframes/sheet/smash_cut.jpg",
    "keyframes/gif/freeze.gif", "keyframes/sheet/freeze.jpg",
    "keyframes/gif/rewind.gif", "keyframes/sheet/rewind.jpg",
    "scripts/camera_moves.py", "tests/test_camera_moves.py", "camera-movements/README.md", "camera-movements/moves.json",
    "camera-movements/gif/still.gif", "camera-movements/sheet/still.jpg",
    "camera-movements/gif/in.gif", "camera-movements/sheet/in.jpg",
    "camera-movements/gif/out.gif", "camera-movements/sheet/out.jpg",
    "camera-movements/gif/left.gif", "camera-movements/sheet/left.jpg",
    "camera-movements/gif/right.gif", "camera-movements/sheet/right.jpg",
    "camera-movements/gif/up.gif", "camera-movements/sheet/up.jpg",
    "camera-movements/gif/down.gif", "camera-movements/sheet/down.jpg",
    "camera-movements/gif/orbit.gif", "camera-movements/sheet/orbit.jpg",
    "camera-movements/gif/helix.gif", "camera-movements/sheet/helix.jpg",
    "camera-movements/gif/crane.gif", "camera-movements/sheet/crane.jpg",
    "camera-movements/gif/pedestal.gif", "camera-movements/sheet/pedestal.jpg",
    "camera-movements/gif/truck.gif", "camera-movements/sheet/truck.jpg",
    "camera-movements/gif/pan.gif", "camera-movements/sheet/pan.jpg",
    "camera-movements/gif/tilt.gif", "camera-movements/sheet/tilt.jpg",
    "camera-movements/gif/tripod.gif", "camera-movements/sheet/tripod.jpg",
    "camera-movements/gif/tracking.gif", "camera-movements/sheet/tracking.jpg",
    "camera-movements/gif/leading.gif", "camera-movements/sheet/leading.jpg",
    "camera-movements/gif/overhead.gif", "camera-movements/sheet/overhead.jpg",
    "camera-movements/gif/aerial.gif", "camera-movements/sheet/aerial.jpg",
    "camera-movements/gif/pov.gif", "camera-movements/sheet/pov.jpg",
    "camera-movements/gif/handheld.gif", "camera-movements/sheet/handheld.jpg",
    "camera-movements/gif/rack_focus.gif", "camera-movements/sheet/rack_focus.jpg",
    "camera-movements/gif/time_slice.gif", "camera-movements/sheet/time_slice.jpg",
    "camera-movements/gif/swoop.gif", "camera-movements/sheet/swoop.jpg",
    "camera-movements/gif/dutch.gif", "camera-movements/sheet/dutch.jpg",
    "camera-movements/gif/roll.gif", "camera-movements/sheet/roll.jpg",
    "camera-movements/gif/zoom.gif", "camera-movements/sheet/zoom.jpg",
    "camera-movements/gif/crash_zoom.gif", "camera-movements/sheet/crash_zoom.jpg",
    "camera-movements/gif/dolly_zoom.gif", "camera-movements/sheet/dolly_zoom.jpg",
    "keyframes/gif/punch_cut.gif", "keyframes/sheet/punch_cut.jpg",
    "keyframes/gif/slide.gif", "keyframes/sheet/slide.jpg",
    "keyframes/gif/whip.gif", "keyframes/sheet/whip.jpg",
    "keyframes/gif/roll_cut.gif", "keyframes/sheet/roll_cut.jpg",
    "keyframes/gif/smooth_shake.gif", "keyframes/sheet/smooth_shake.jpg",
    "keyframes/gif/flash_cut.gif", "keyframes/sheet/flash_cut.jpg",
    "keyframes/gif/mask_reveal.gif", "keyframes/sheet/mask_reveal.jpg",
    "keyframes/gif/fore_wipe.gif", "keyframes/sheet/fore_wipe.jpg",
    "keyframes/gif/hit_shake.gif", "keyframes/sheet/hit_shake.jpg",
    "keyframes/gif/hit_kick.gif", "keyframes/sheet/hit_kick.jpg",
    "keyframes/gif/hit_stop.gif", "keyframes/sheet/hit_stop.jpg",
    "keyframes/gif/speed_ramp.gif", "keyframes/sheet/speed_ramp.jpg",
    "keyframes/gif/drift.gif", "keyframes/sheet/drift.jpg",
    "keyframes/gif/parallax.gif", "keyframes/sheet/parallax.jpg",
    "keyframes/gif/styles.gif", "keyframes/sheet/styles.jpg",
)


def check_bundle(root):
    data = {}
    for name in FILES:
        path = root / name
        if not path.is_file() or path.is_symlink() or path.resolve() != path or not path.stat().st_size:
            raise ValueError(f"Missing or invalid bundle file: {name}")
        if path.suffix == ".json":
            with path.open(encoding="utf-8") as source:
                data[name] = json.load(source)

    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        print("JSON parsed. Schema checks skipped because jsonschema is unavailable.")
    else:
        from jsonschema.exceptions import ValidationError, SchemaError

        manifest = data["tool_requirements.json"]
        checks = (
            ("schemas/shot_state.schema.json", data["state/_example/shot_01.json"]),
            (manifest["lock_schema"], {"manifest_version": manifest["schema_version"], "sessions": {}}),
        )
        for name, example in checks:
            schema = data[name]
            try:
                Draft202012Validator.check_schema(schema)
                Draft202012Validator(schema, format_checker=FormatChecker()).validate(example)
            except (SchemaError, ValidationError) as error:
                raise ValueError(f"{name}: {error.message}") from error
        print("JSON and both schemas passed.")
    subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=root, env=dict(os.environ, RULEBOOK_ROOT=str(root)), check=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install-to", type=Path, help="new skill directory, relative to the current directory")
    args = parser.parse_args()
    try:
        check_bundle(ROOT)
        if args.install_to is None:
            return
        target = args.install_to.absolute()
        if target.exists() or target.is_symlink():
            raise ValueError(f"Destination already exists: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as stage:
            draft = Path(stage) / "skill-builder"
            for name in FILES:
                path = draft / name
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / name, path)
            draft.rename(target)
        print(f"Installed local skill bundle at {target}")
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
