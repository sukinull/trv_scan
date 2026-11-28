# AGENTS.md — start here (any coding agent)

trv_scan is a handheld, robot-mountable panoramic LiDAR scanner (Livox Mid-360S + Insta360 X4 +
Raspberry Pi 5). This repository holds its requirements, parameters, parametric CAD and, later,
its ROS 2 software.

## Read in this order
1. `.specify/memory/constitution.md` — the rules that override everything else.
2. `specs/ROADMAP.md` — which features exist and their status.
3. The active feature directory `specs/NNN-name/` — `spec.md` (what/why), `plan.md` (how),
   `tasks.md` (ordered work, with `[ ]` / `[X]` state).
4. `config/scanner_params.yaml` — every dimension, threshold and preset. `null` = not measured yet.
5. For any mechanical work: `docs/design/DESIGN_RULES.md` (how to design), 
   `docs/design/engineering_requirements.md` (ER-01…ER-12), `docs/design/brief.md`,
   `docs/design/design_elements.md` (reuse before inventing).
6. `docs/design/system_design_spec.md` — system-level design record (background, decision
   register, geometry, gates). Long; search it, do not load it whole unless needed.

## Repository map

| Path | Contents | Edited by |
|---|---|---|
| `.specify/` | Spec Kit templates, scripts, constitution | Spec Kit commands only |
| `.claude/skills/speckit-*` | Spec Kit skills for Claude Code | generated |
| `specs/NNN-name/` | Feature spec, plan, research, tasks, checklists | agents + owner |
| `specs/ROADMAP.md` | Feature list and status | agents + owner |
| `config/` | `scanner_params.yaml` — single source of truth | agents (values), owner (measurements) |
| `hardware/cad/` | Feature 001: CadQuery massing model + validator (reference) | agents |
| `hardware/cad_v2/` | Feature 002: build123d design sources (to be created) | agents |
| `docs/prompts/` | Stage prompts S1…S7 for the design workflow | owner pastes, agents follow |
| `.claude/agents/mech-reviewer.md` | Read-only engineering review sub-agent | run before any print |
| `docs/setup/` | Local environment setup (Windows) | owner |
| `hardware/tests/` | pytest checks for CAD and validator | agents |
| `hardware/out/` | Generated STEP/STL/reports/previews (committed snapshot of the last build) | generated — never hand-edit |
| `software/` | ROS 2 workspaces (not started; see its README) | agents |
| `docs/design/` | System design record, agent runbook, render prompt | agents + owner |
| `docs/interfaces/` | Interfaces shared with the trv_bot workstream | change only by explicit decision |
| `docs/gates/` | Physical test (gate) reports + template | owner (measurements), agents (analysis) |
| `tools/` | Small helper scripts | agents |
| `vendor_models/` | Vendor STEP files (Livox, Pi 5, X4). Git-ignored: create it locally at the repo root; never commit | owner |

## Commands

Cross-platform (PowerShell, cmd, bash):

```bash
python tools/run.py setup    # install Python dependencies
python tools/run.py cad      # feature-001 build + validator -> hardware/out/
python tools/run.py test     # pytest hardware/tests
python tools/run.py calcs    # engineering estimates (resonance, isolator, extrinsic budget)
```

`make setup|cad|test|clean` does the same on Linux/macOS/WSL. The design loop for feature 002 uses
the `build123d-mcp` server declared in `.mcp.json` (render, measure, printability checks, export).

## Working rules (short form of the constitution)
- Never present a computed or estimated value as measured. Tag numbers: `[DATASHEET]`,
  `[GEOMETRY]`, `[INFERENCE]`, `[BENCH]`.
- If you need a parameter that is `null`, stop and report which physical checkpoint is required.
- All dimensions come from `config/scanner_params.yaml`. Provisional constants in code are marked
  `PROVISIONAL`.
- No AGPL. GPL code only as an isolated process in its own workspace. No third-party model files
  with unknown licences in the repo.
- Do not declare the panoramic camera platform decided; code against `PanoramaSource` /
  `cam_variant`.
- Do not change `IF-*` interfaces, the constitution or recorded decisions without the owner.
- Label every task and result as unattended (agent) or physical checkpoint (human + hardware).
- English for artifacts; the owner is addressed in Traditional Chinese.
- Never ask the owner to measure precisely (calipers only). Absorb unknown dimensions in the
  design; use printed go/no-go ladders; verify by software.
- Sensors that share a calibration are joined through metal only; printed parts are the shell.
- Show, do not tell: every claimed feature needs a render or section; decisions go to the owner as
  pictures with 2–3 options.

## Spec Kit workflow
New work starts as a feature: `/speckit-specify` → (`/speckit-clarify`) → `/speckit-plan` →
`/speckit-tasks` → (`/speckit-analyze`) → `/speckit-implement`. Agents without Spec Kit commands
follow the same order by hand using the templates in `.specify/templates/` and the script
`.specify/scripts/bash/create-new-feature.sh`. One branch per feature, named like its directory.

## Current state (2026-11-28)
- Feature `001-p0-adjustable-rig`: block-level massing model + configuration validator, computed
  only. Kept as reference; its mechanical concept is superseded.
- Feature `002-rig-v2-metrology-frame` (active): redesign around a metal metrology frame,
  kinematic seats and tolerance-absorbing printed parts. Documents and estimates are done; no v2
  geometry exists yet. Next task: T003/T004 in `specs/002-rig-v2-metrology-frame/tasks.md`.
- Software features are planned in `specs/ROADMAP.md` but not specified yet.
