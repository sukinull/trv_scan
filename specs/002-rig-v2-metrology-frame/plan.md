# Implementation Plan: Field-Test Rig v2

**Branch**: `002-rig-v2-metrology-frame` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-rig-v2-metrology-frame/spec.md`

## Summary

Rebuild the rig around a metal metrology frame (aluminium LiDAR plate + rod-pair or tube spine +
kinematic camera seat) carried by a printed handling shell (angled grip, compute bay, battery
foot), following the staged method in `docs/design/DESIGN_RULES.md`. Work happens locally in
Claude Code with a render-measure-critique loop (build123d + build123d-mcp); the existing validator
and engineering estimates become build gates.

## Technical Context

**Language/Version**: Python 3.12

**Primary Dependencies**: build123d, bd_warehouse, build123d-mcp (MCP server: render, measure,
printability checks, export), OCP CAD Viewer (VS Code); CadQuery kept for the feature-001 validator
until ported

**Storage**: files (`config/`, `hardware/out/`)

**Testing**: pytest gates (`hardware/tests`); reviewer sub-agent `.claude/agents/mech-reviewer.md`;
physical checks by fit ladders and software, never by precise measurement

**Target Platform**: owner's Windows machine with VS Code + Claude Code (or WSL); Bambu Lab A1

**Project Type**: parametric CAD library + gates + design documents

**Performance Goals**: one build-render-check cycle under 3 minutes

**Constraints**: see `docs/design/engineering_requirements.md` (ER-01…ER-12) and
`docs/design/DESIGN_RULES.md`; no sealing; owner measures nothing finer than ±0.5 mm

**Scale/Scope**: ~8–12 printed parts, ~10 bought metal parts, 4 tilt presets, 1 robot adapter

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I Measured / computed / inferred | PASS | All ER numbers tagged; `tools/eng_calcs.py` reproduces them |
| II One source of truth | PASS (planned) | Joint constants and fit-ladder results go to params (T012) |
| III Parametric, modular, interfaces | PASS | Metrology frame / handling shell / carrier adapter split |
| IV Open parameters | PASS | Layout chosen at S2 from options; camera seat swappable |
| V Licence hygiene | PASS | build123d (Apache-2.0), build123d-mcp (Apache-2.0); vendor models linked, not committed |
| VI Agent boundaries | PASS | ★ approvals; reviewer before print |
| VII Verifiable artifacts | PASS | Gates + renders + sections per build |
| VIII Design around uncertainty | PASS | FR-010/011; fit ladders |
| IX Metrology loop separate | PASS | FR-001…FR-003 |

## Project Structure

```text
specs/002-rig-v2-metrology-frame/   spec.md plan.md tasks.md checklists/
docs/design/                         engineering_requirements.md DESIGN_RULES.md brief.md design_elements.md
docs/prompts/stage_prompts.md        prompts for S1…S7
.claude/agents/mech-reviewer.md      review sub-agent
hardware/cad_v2/                     build123d sources (new): params.py joints.py parts/ layouts/ render.py gates.py
hardware/tests/                      pytest gates (FOV, occlusion, mass/COM, modes, walls, interference)
hardware/out_v2/                     renders, sections, decision sheets, STEP/3MF, coupons
tools/eng_calcs.py                   estimates; tools/run.py cross-platform task runner
```

**Structure Decision**: new `hardware/cad_v2/` in build123d next to the feature-001 CadQuery code,
which stays as the validator reference until its functions are ported.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| Two CAD libraries for a while | Validator exists in CadQuery; agent tooling is best on build123d | Porting first would delay the design loop; both share the same kernel |
| Bought metal parts in a "printable" rig | Calibration and stiffness need metal | All-printed supports fail ER-08 and ER-03 by estimate |
