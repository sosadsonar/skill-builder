import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import reset_state


ROOT = Path(__file__).resolve().parents[1]


class ChecklistTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("rulebook.json", "tool_requirements.json", "templates/shot_checklist.template.md"):
            target = self.root / name
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        self.lock = self.root / "state/_harness/harness.lock.json"
        self.lock.parent.mkdir(parents=True)
        self.state = self.root / "state/demo/shot_01.json"
        self.view = self.state.with_suffix(".md")
        self.proof = self.root / "review.log"
        self.proof.write_text("Synthetic QA fixture")

    def invoke(self, *args, montage="demo", success=True):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/reset_state.py"), "--montage", montage,
             "--shot", "shot_01", *args],
            cwd=self.root.parent, env=dict(os.environ, RULEBOOK_ROOT=str(self.root)),
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def save_session(self, **fields):
        session = {"purpose": "test", "slots": {}, **fields}
        self.lock.write_text(json.dumps({"manifest_version": 2, "sessions": {"review": session}}))

    def approve(self, *ids, note=""):
        state = json.loads(self.state.read_text())
        for item in state["items"]:
            if item["id"] in ids:
                item.update(status="pass", proof_uri=self.proof.name, note=note,
                            verified_by="editor_critic_agent:fixture", checked_at="2026-12-24T10:00:00Z")
        self.state.write_text(json.dumps(state))
        self.invoke("--sync-checklist")

    def items(self):
        return {item["id"]: item for item in json.loads(self.state.read_text())["items"]}

    def test_proof_change_invalidates_gate_and_reset_preserves_snapshot(self):
        self.invoke("--from-template")
        self.assertEqual(len(self.items()), 156)
        self.approve("QA-ANIMATION")
        self.assertEqual(self.items()["QA-ANIMATION"]["status"], "blocked")
        self.approve("QA-ANIMATION", "AN-01", "AN-02", "AN-03", "AN-04", "AN-05")
        self.assertEqual(self.view.read_text().count("- [x]"), 6)
        self.proof.write_text("Replaced after approval")
        self.invoke("--sync-checklist")
        self.assertNotIn("- [x]", self.view.read_text())
        self.assertEqual(self.items()["AN-01"]["status"], "blocked")
        self.approve("AN-01")
        before = self.state.read_bytes(), self.view.read_bytes()
        self.invoke("--archive-dir", "backups")
        archive, = (self.root / "backups").iterdir()
        self.assertEqual(before, ((archive / self.state.name).read_bytes(), (archive / self.view.name).read_bytes()))
        self.assertEqual(json.loads(self.state.read_text())["reset_count"], 1)
        for item in self.items().values():
            self.assertEqual(item["status"], "todo")
            self.assertNotIn("proof_sha256", item)
            for field in ("proof_uri", "verified_by", "checked_at"):
                self.assertIsNone(item[field])

    def test_session_tools_and_scope(self):
        for target in ("Blender", "Godot", "Unity", None):
            with self.subTest(target=target):
                self.save_session(engine_or_dcc=target, checklist_ids=["AN-02", "C-01"], slots={
                    "media_diff_inspector": {"status": "locked", "tool": "fixture", "version": "1",
                                             "proof_items": ["AN-02"]},
                    "dcc_bridge": {"status": "blocked", "reason": "fixture", "proof_items": ["C-01"]},
                })
                self.invoke("--from-template", "--session", "review")
                self.assertEqual(list(self.items()), ["AN-02", "C-01"])
                self.approve("AN-02", "C-01", note="tool_version: media_diff_inspector=fixture@2")
                self.assertEqual({row["status"] for row in self.items().values()}, {"blocked"})
                self.approve("AN-02", note="tool_version: media_diff_inspector=fixture@1")
                self.assertEqual(self.items()["AN-02"]["status"], "pass")
                self.invoke()
                self.assertEqual(len(self.items()), 2)

    def test_delivery_conditions(self):
        policy = json.loads((self.root / "rulebook.json").read_text())
        deps = policy["qa_gates"]["editor_critic_agent"]["must_pass"]
        self.save_session()
        self.invoke("--from-template", "--session", "review")
        self.approve("QA-CRITIC", *(key for key in deps if key != "CD-03"))
        self.assertEqual(self.items()["QA-CRITIC"]["status"], "pass")
        self.save_session(delivery={"hdr": True})
        self.invoke("--sync-checklist")
        self.assertEqual(self.items()["QA-CRITIC"]["status"], "blocked")

    def test_protected_paths_and_incomplete_state(self):
        self.save_session()
        self.invoke("--from-template")
        self.invoke("--from-template", montage="_harness", success=False)
        (self.root / "archive").symlink_to(self.lock.parent)
        self.invoke(success=False)
        self.assertEqual(list(self.lock.parent.iterdir()), [self.lock])
        self.proof.unlink()
        self.proof.symlink_to(ROOT / "rulebook.json")
        self.approve("N-01")
        self.assertEqual(self.items()["N-01"]["status"], "blocked")
        state = json.loads(self.state.read_text())
        state["items"].pop()
        self.state.write_text(json.dumps(state))
        before = self.state.read_bytes(), self.view.read_bytes()
        self.invoke("--sync-checklist", success=False)
        self.assertEqual(before, (self.state.read_bytes(), self.view.read_bytes()))

    def test_markdown_write_failure_rolls_back_json(self):
        self.invoke("--from-template")
        state = json.loads(self.state.read_text())
        state["reset_count"] += 1
        before = self.state.read_bytes(), self.view.read_bytes()
        replace = os.replace

        def fail_markdown(src, dst):
            if dst == self.view:
                raise OSError("simulated Markdown write failure")
            replace(src, dst)

        with patch.object(os, "replace", fail_markdown), self.assertRaises(OSError):
            reset_state.publish(state, reset_state.load_template(self.root), self.state, self.view, None)
        self.assertEqual(before, (self.state.read_bytes(), self.view.read_bytes()))
