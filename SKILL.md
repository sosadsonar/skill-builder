---
name: skill-builder
description: Plan, edit and QA highlight montages with proof-backed checklists, seeded keyframes for transitions, hits, speed ramps and parallax, camera moves as formulas (a GIF for each), and session-scoped harness tooling. Use for montage workflows, post-production animation, tool selection, or harness re-audits. Includes a UE5 production profile and MOBA overrides.
---

# Highlight Montage

Resolve `RULEBOOK_ROOT` from the environment or this directory. Load only the sections needed for the task.

- For reset and sync, use the [commands](README.md#reset-và-lưu-bản-cũ) and [state schema](schemas/shot_state.schema.json). The script loads the catalog itself.
- For QA, look up the selected IDs, owner gates and relevant thresholds in [rulebook.json](rulebook.json). For other engines or DCCs, use the project policy and applicable general criteria.
- For production details, search [the UE5 rulebook](HIGHLIGHT_MONTAGE_RULEBOOK.md) by ID. Use §§2.1–2.6 for the core layers, §§2.7–2.10 for camera, editing and readiness, §§2.11–2.13 for animation, color and hardware. Consult Part 1 for source checks, Part 3 for conflicts and Part 4 for gate mapping.
- For transitions, shakes, speed ramps, parallax or any other post-production move, read [keyframes/README.md](keyframes/README.md). Look at `keyframes/sheet/<technique>.jpg` (or the GIF) before choosing. Give every clip its camera angle (`view`: top, side, close, eyes): `scripts/keyframes.py suits <view> [<next view>]` lists the moves and combos that fit, and `plan` refuses the others. Do not pass `force` unless the user asked for that move. Generate with `scripts/keyframes.py` from marks the user or the match gives, a style and a seed; do not invent fixed numbers. Render or check with `scripts/keyframe_render.py`.
- For how a virtual camera moves through a shot (orbit, crane, dolly zoom, tripod, tracking, rack focus, time-slice ...), read [camera-movements/README.md](camera-movements/README.md) and look at `camera-movements/sheet/<move>.jpg`. Ask `scripts/camera_moves.py suits <view> --long <seconds>` first, then `make`; `setup` tells in metres, degrees and millimetres where the camera stands first and last, and draws it with `--svg <folder>`. Choose the angle before the move, and take the moment of a hit and the way of the subject from the match data.
- For montages of MOBA replays, apply `profile_overrides.moba_highlight` in [rulebook.json](rulebook.json) (§2.9.4). A raw export for an editor gets none of these effects: constant speed, no added blur, shake or bars.

## Harness Tool Discovery & Acquisition Contract

Use the purpose, target engine or DCC, and tools chosen by the user for the current session. If a needed choice is missing, present relevant options and continue work that is independent of that choice. Treat [tool_requirements.json](tool_requirements.json) as a capability catalog. Prefer already available tools within the session's scope and reuse compatible lock entries when they match the user's choices. Download, install, or update a tool only when the user explicitly requests that action for the session and the environment permits it, including in a sandbox. Follow the [discovery and acquisition protocol](README.md#harness-tool-discovery--acquisition-protocol-portable) for evaluation, smoke tests, and session records in `state/_harness/harness.lock.json`.

For a scoped checklist, record the user's selections in the [session lock](schemas/harness_lock.schema.json). Set `checklist_ids` to the relevant template IDs and `delivery` to the requested outputs. Map each tool to the IDs it produces or checks in `proof_items`. Use `--from-template --session <id>` for initial creation only. Use `--sync-checklist` after review. Existing state is reset by `--from-template`.

Require QA and Critic approval for each pass. Record each tool used as a separate line `tool_version: <slot>=<tool>@<version>` in the item note. Verify the file digest and review the contents when they change. A scoped checklist covers its selected items only. Confirm all applicable production gates separately before release.
