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
5. `docs/design/system_design_spec.md` — system-level design record (background, decision
   register, geometry, gates). Long; search it, do not load it whole unless needed.

## Repository map

| Path | Contents | Edited by |
|---|---|---|
| `.specify/` | Spec Kit templates, scripts, constitution | Spec Kit commands only |
| `.claude/skills/speckit-*` | Spec Kit skills for Claude Code | generated |
| `specs/NNN-name/` | Feature spec, plan, research, tasks, checklists | agents + owner |
| `specs/ROADMAP.md` | Feature list and status | agents + owner |
| `config/` | `scanner_params.yaml` — single source of truth | agents (values), owner (measurements) |
| `hardware/cad/` | CadQuery part generators, build + validator | agents |
| `hardware/tests/` | pytest checks for CAD and validator | agents |
| `hardware/out/` | Generated STEP/STL/reports/previews (committed snapshot of the last build) | generated — never hand-edit |
| `software/` | ROS 2 workspaces (not started; see its README) | agents |
| `docs/design/` | System design record, agent runbook, render prompt | agents + owner |
| `docs/interfaces/` | Interfaces shared with the trv_bot workstream | change only by explicit decision |
| `docs/gates/` | Physical test (gate) reports + template | owner (measurements), agents (analysis) |
| `tools/` | Small helper scripts | agents |

## Commands

```bash
make setup     # install Python dependencies (cadquery, numpy, pyyaml, matplotlib, pytest)
make cad       # build parts, export STEP/STL, run the configuration validator -> hardware/out/
make test      # pytest hardware/tests
make clean     # remove hardware/out
```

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

## Spec Kit workflow
New work starts as a feature: `/speckit-specify` → (`/speckit-clarify`) → `/speckit-plan` →
`/speckit-tasks` → (`/speckit-analyze`) → `/speckit-implement`. Agents without Spec Kit commands
follow the same order by hand using the templates in `.specify/templates/` and the script
`.specify/scripts/bash/create-new-feature.sh`. One branch per feature, named like its directory.

## Current state (2026-11-28)
- Feature `001-p0-adjustable-rig`: first-pass CAD exists and is computed-only; nothing has been
  printed. Preset F (X4 on top, LiDAR inverted below the handle) passes the validator; preset E
  does not. See `specs/001-p0-adjustable-rig/tasks.md` for what is open.
- Software features are planned in `specs/ROADMAP.md` but not specified yet.
