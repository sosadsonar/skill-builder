#!/usr/bin/env python3
"""Archive and reset one checklist, or sync its Markdown view after review."""

import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ID_PATTERN = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,63}")
ITEM_ID = re.compile(r"[A-Z0-9]+(?:-[A-Z0-9]+)+")
TEMPLATE_ROW = re.compile(
    r"- \[ \] `(?P<id>[A-Z0-9-]+)` — (?P<label>.+)"
    r" · gate_owner: `(?P<owner>[^\x60]+)` · proof: `<proof_uri>`"
)
CHECKED_AT = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})"
)
STATUSES = {"todo", "pass", "fail", "blocked"}
PROOF_TYPES = {
    ".json", ".log", ".txt", ".csv", ".jsonl", ".xml",
    ".png", ".jpg", ".jpeg", ".webp", ".exr", ".tif", ".tiff", ".bmp", ".hdr", ".avif",
    ".mp4", ".mov", ".mkv", ".avi", ".webm", ".mxf", ".m4v", ".gif",
}


def path_id(value):
    if not ID_PATTERN.fullmatch(value):
        raise argparse.ArgumentTypeError("use 1–64 letters, digits, underscores or hyphens")
    return value


def directory(path):
    if path.is_symlink():
        raise ValueError(f"symlink directory is unsupported: {path}")
    path.mkdir(exist_ok=True)
    return path


def read_json(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def validate_state(state, montage, shot):
    if not isinstance(state, dict) or (state.get("montage_id"), state.get("shot_id")) != (montage, shot):
        raise ValueError("state IDs do not match the requested montage and shot")
    count = state.get("reset_count")
    if type(count) is not int or count < 0:
        raise ValueError("reset_count must be a non-negative integer")
    version = state.get("rulebook_version")
    if not isinstance(version, str) or not version.strip():
        raise ValueError("missing rulebook_version")
    if "session_id" in state and (
        not isinstance(state["session_id"], str) or not ID_PATTERN.fullmatch(state["session_id"])
    ):
        raise ValueError("invalid session_id")
    items = state.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a nonempty array")
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("each checklist item must be an object")
        item_id = item.get("id")
        if not isinstance(item_id, str) or not ITEM_ID.fullmatch(item_id) or item_id in seen:
            raise ValueError(f"invalid or duplicate item ID: {item_id!r}")
        seen.add(item_id)
        if not isinstance(item.get("owner"), str) or not item["owner"].strip():
            raise ValueError(f"{item_id}: missing owner")
        if not isinstance(item.get("status"), str) or item["status"] not in STATUSES:
            raise ValueError(f"{item_id}: invalid status")
        if not isinstance(item.get("note"), str):
            raise ValueError(f"{item_id}: note must be a string")
        for field in ("proof_uri", "verified_by", "checked_at"):
            if field not in item or (item[field] is not None and not isinstance(item[field], str)):
                raise ValueError(f"{item_id}: {field} must be a string or null")


def load_template(root):
    rows = {}
    template = root / "templates" / "shot_checklist.template.md"
    for line in template.read_text(encoding="utf-8").splitlines():
        if not line.startswith("- ["):
            continue
        match = TEMPLATE_ROW.fullmatch(line)
        if match is None or match["id"] in rows:
            raise ValueError(f"invalid or duplicate checklist template row: {line}")
        rows[match["id"]] = match.groupdict()
    if not rows:
        raise ValueError("empty checklist template")
    return rows


def validate_catalog(policy, rows):
    owners = dict(policy["checklist_policy"]["gate_ids"])
    expected = set(owners)
    for collection in ("rules", "environment_readiness", "conflicts"):
        expected.update(item["id"] for item in policy[collection])
    expected.update(item["id"] for item in policy["occlusion_policy"]["auto_checks"])
    if expected != rows.keys():
        raise ValueError(f"template/policy mismatch (missing {sorted(expected - rows.keys())}, "
                         f"extra {sorted(rows.keys() - expected)})")
    for agent, gate in policy["qa_gates"].items():
        for item_id in gate["must_pass"]:
            if item_id not in rows or rows[item_id]["owner"] != agent:
                raise ValueError(f"{agent}: missing or misassigned prerequisite {item_id}")
    for item_id, row in rows.items():
        if row["owner"] not in policy["qa_gates"] or owners.get(item_id, row["owner"]) != row["owner"]:
            raise ValueError(f"{item_id}: invalid template owner")


def session_scope(root, session_id, rows):
    if session_id is None:
        return rows, {}, {}
    manifest = read_json(root / "tool_requirements.json")
    lock = read_json(root / "state" / "_harness" / "harness.lock.json")
    if lock.get("manifest_version") != manifest["schema_version"]:
        raise ValueError("session lock and capability manifest versions differ")
    session = lock["sessions"].get(session_id)
    if not isinstance(session, dict) or not isinstance(session.get("purpose"), str) or not session["purpose"].strip():
        raise ValueError(f"missing session or purpose: {session_id}")
    selected = session.get("checklist_ids", list(rows))
    if (not isinstance(selected, list) or not selected
            or any(not isinstance(key, str) or key not in rows for key in selected)
            or len(set(selected)) != len(selected)):
        raise ValueError("checklist_ids must be a nonempty list of distinct template IDs")
    scoped = {key: rows[key] for key in selected}
    requirements = {}
    for slot, record in session["slots"].items():
        if slot not in manifest["capabilities"] or record["status"] not in ("locked", "blocked"):
            raise ValueError(f"invalid slot or status: {slot}")
        if record["status"] == "locked":
            if any(not isinstance(record.get(k), str) or not record[k].strip() for k in ("tool", "version")):
                raise ValueError(f"{slot}: missing tool or version")
            marker = f"tool_version: {slot}={record['tool']}@{record['version']}"
        else:
            if not record.get("reason"):
                raise ValueError(f"{slot}: missing blocked reason")
            marker = None
        for key in record.get("proof_items", []):
            if key not in scoped:
                raise ValueError(f"{slot}: proof item outside session scope: {key}")
            requirements.setdefault(key, {})[slot] = marker
    delivery = session.get("delivery", {})
    if not isinstance(delivery, dict) or any(
        key not in ("sdr", "hdr", "vertical_9_16") or type(value) is not bool
        for key, value in delivery.items()
    ):
        raise ValueError("invalid session delivery flags")
    return scoped, requirements, delivery


def template_state(policy, rows, montage, shot, old_state):
    notes = {item["id"]: item["note"] for item in old_state["items"]} if old_state else {}
    return {
        "montage_id": montage,
        "shot_id": shot,
        "rulebook_version": policy["meta"]["document_id"],
        "reset_count": old_state["reset_count"] if old_state else 0,
        "items": [
            {"id": row["id"], "owner": row["owner"], "status": "todo", "proof_uri": None,
             "verified_by": None, "checked_at": None, "note": notes.get(row["id"], "")}
            for row in rows.values()
        ],
    }


def pass_problem(item, output_files, root, digests):
    uri = item["proof_uri"]
    if not uri or not uri.strip() or Path(uri).is_absolute():
        return "Missing workspace-relative proof file."
    try:
        proof = (root / uri).resolve()
        if not proof.is_relative_to(root) or proof in output_files or not proof.is_file():
            return "Proof must be a workspace file distinct from the checklist."
        if proof.suffix.lower() not in PROOF_TYPES or proof.is_relative_to(root / "schemas") or proof in {
            root / "rulebook.json", root / "tool_requirements.json",
            root / "state" / "_harness" / "harness.lock.json",
        }:
            return "Provide a review image, video, log or JSON report."
        if proof not in digests:
            if proof.suffix.lower() == ".json":
                report = read_json(proof)
                if not isinstance(report, (dict, list)) or not report:
                    return "Empty or invalid JSON report."
                if isinstance(report, dict) and {"shot_id", "items", "reset_count"} <= report.keys():
                    return "Use a QA report as proof, not a checklist."
            digest = hashlib.sha256()
            with proof.open("rb") as evidence:
                if not proof.stat().st_size:
                    return "Proof file is empty."
                for block in iter(lambda: evidence.read(1024 * 1024), b""):
                    digest.update(block)
            digests[proof] = digest.hexdigest()
        if item.get("proof_sha256", digests[proof]) != digests[proof]:
            return "Proof changed since approval. Review again."
    except (OSError, ValueError, RuntimeError):
        return "Proof file is inaccessible."
    if not re.fullmatch(r"editor_critic_agent:[^\s<>]+", item["verified_by"] or ""):
        return "Missing named Editor/Critic review."
    timestamp = item["checked_at"] or ""
    if CHECKED_AT.fullmatch(timestamp):
        try:
            datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            item["proof_sha256"] = digests[proof]
            return None
        except ValueError:
            pass
    return "Missing or invalid Critic review timestamp."


def block(item, problem):
    item.update(status="blocked", verified_by=None, checked_at=None)
    item.pop("proof_sha256", None)
    if problem not in item["note"].splitlines():
        item["note"] = "\n".join(filter(None, (item["note"], problem)))
    print(f"Blocked {item['id']}: {problem}")


def review(state, policy, rows, requirements, output_files, root):
    items = {item["id"]: item for item in state["items"]}
    if items.keys() != rows.keys():
        raise ValueError("checklist differs from its scope. Check the session or rebuild with --from-template")
    digests = {}
    for key, item in items.items():
        if item["owner"] != rows[key]["owner"]:
            raise ValueError(f"{key}: owner differs from the template")
        if item["status"] != "pass":
            item.pop("proof_sha256", None)
            continue
        problem = pass_problem(item, output_files, root, digests)
        if problem:
            block(item, problem)
            continue
        for slot, marker in requirements.get(key, {}).items():
            if not marker or marker not in item["note"].splitlines():
                block(item, f"Check slot availability and tool_version for {slot}.")
                break

    # Resolve dependencies only after verifying every individual proof.
    disabled = set()
    for rule in policy["rules"]:
        condition = rule.get("applies_if")
        if condition:
            value = policy
            for part in condition["field"].split("."):
                value = value[part]
            if value != condition["equals"]:
                disabled.add(rule["id"])
    for key, owner in policy["checklist_policy"]["gate_ids"].items():
        if key not in items or items[key]["status"] != "pass":
            continue
        pending = [dep for dep in policy["qa_gates"][owner]["must_pass"]
                   if dep not in disabled and (dep not in items or items[dep]["status"] != "pass")]
        if pending:
            block(items[key], "Pending prerequisites: " + ", ".join(pending))


def inline_code(value):
    # HTML code spans prevent Markdown in a path or note from adding a checkbox.
    return f"<code>{escape(value).replace(chr(10), ' ').replace(chr(13), ' ')}</code>"


def render(state, rows):
    lines = [
        f"# Checklist {state['montage_id']} / {state['shot_id']}",
        "",
        f"Rulebook {inline_code(state['rulebook_version'])} · Reset {state['reset_count']}",
        "",
    ]
    if "session_id" in state:
        lines.extend([f"Phiên {inline_code(state['session_id'])} · {len(state['items'])} mục theo phạm vi đã chọn", ""])
    for item in state["items"]:
        item_id = item["id"]
        label = rows.get(item_id, {}).get("label", item_id)
        tick = "x" if item["status"] == "pass" else " "
        line = (f"- [{tick}] `{item_id}` — {label} · gate_owner: {inline_code(item['owner'])}"
                f" · status: `{item['status']}` · proof: {inline_code(item['proof_uri'] or '<proof_uri>')}")
        for key in ("verified_by", "checked_at", "note"):
            if item[key]:
                line += f" · {key}: {inline_code(item[key])}"
        lines.append(line)
    return "\n".join(lines) + "\n"


def publish(state, rows, state_path, markdown_path, archive_root):
    # Stage both outputs before creating a snapshot or replacing the active files.
    with tempfile.TemporaryDirectory(prefix=".checklist-", dir=state_path.parent) as staging:
        draft = Path(staging)
        next_state = draft / state_path.name
        next_markdown = draft / markdown_path.name
        next_state.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        next_markdown.write_text(render(state, rows), encoding="utf-8")
        if archive_root is not None:
            archive_root.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            archive = Path(tempfile.mkdtemp(
                prefix=f"{state['montage_id']}--{state['shot_id']}--{stamp}--", dir=archive_root
            ))
            for path in (state_path, markdown_path):
                if path.exists():
                    shutil.copy2(path, archive / path.name)
            print(f"Archived: {archive}")
        previous = draft / ".previous.json"
        if state_path.exists():
            shutil.copy2(state_path, previous)
        os.replace(next_state, state_path)
        try:
            os.replace(next_markdown, markdown_path)
        except OSError:
            if previous.exists():
                os.replace(previous, state_path)
            else:
                state_path.unlink()
            raise


def update(args, folder, root):
    state_path = folder / f"{args.shot}.json"
    markdown_path = folder / f"{args.shot}.md"
    output_files = {state_path, markdown_path}
    for path in output_files:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"expected a regular file path: {path}")
    old_state = read_json(state_path) if state_path.exists() else None
    if state_path.exists():
        validate_state(old_state, args.montage, args.shot)
    elif markdown_path.exists():
        raise ValueError(f"orphan Markdown view requires its state JSON: {markdown_path}")
    elif not args.from_template:
        raise ValueError(f"state does not exist: {state_path}. Initialize it with --from-template.")

    rows = load_template(root)
    state = old_state
    session_id = args.session or (old_state or {}).get("session_id")
    if args.from_template or args.sync_checklist:
        policy = read_json(root / "rulebook.json")
        validate_catalog(policy, rows)
        rows, requirements, delivery = session_scope(root, session_id, rows)
        for name, enabled in delivery.items():
            policy["profile"]["color_deliverable_profile"][name]["enabled"] = enabled
    if args.from_template:
        state = template_state(policy, rows, args.montage, args.shot, old_state)
        if session_id:
            state["session_id"] = session_id

    archive_root = None
    if args.sync_checklist:
        review(state, policy, rows, requirements, output_files, root)
    else:
        if old_state is not None:
            archive_root = (root / (args.archive_dir or Path("archive"))).resolve()
            harness_state = (root / "state" / "_harness").resolve()
            if archive_root.is_relative_to(harness_state):
                raise ValueError("state/_harness is reserved; choose another archive directory")
            state["reset_count"] += 1
        for item in state["items"]:
            item.update(status="todo", proof_uri=None, verified_by=None, checked_at=None)
            item.pop("proof_sha256", None)

    publish(state, rows, state_path, markdown_path, archive_root)
    print(f"Updated {state_path.relative_to(root)} and {markdown_path.relative_to(root)} "
          f"({len(state['items'])} items, reset_count={state['reset_count']})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--montage", type=path_id, required=True)
    parser.add_argument("--shot", type=path_id, required=True)
    parser.add_argument("--session", type=path_id, help="use a harness lock session with --from-template")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--from-template", action="store_true", help="initialize or rebuild from the current template")
    mode.add_argument("--sync-checklist", action="store_true", help="render Markdown and block passes missing proof or review")
    parser.add_argument("--archive-dir", type=Path,
                        help="archive parent directory (default: archive/; relative paths use RULEBOOK_ROOT)")
    args = parser.parse_args()
    if args.montage == "_harness":
        parser.error("--montage _harness is reserved for the harness lock")
    if args.session and not args.from_template:
        parser.error("--session requires --from-template")
    if args.sync_checklist and args.archive_dir:
        parser.error("--archive-dir applies to reset only")
    try:
        root = Path(os.environ.get("RULEBOOK_ROOT") or ROOT).resolve()
        folder = directory(directory(root / "state") / args.montage)
        lock_fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            update(args, folder, root)
        finally:
            os.close(lock_fd)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
