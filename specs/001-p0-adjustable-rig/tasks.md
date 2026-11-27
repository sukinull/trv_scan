---
description: "Task list for the P0 adjustable test rig"
---

# Tasks: P0 Adjustable Test Rig

**Input**: Design documents from `/specs/001-p0-adjustable-rig/`

**Prerequisites**: plan.md, spec.md, research.md

**Tests**: included — the constitution requires verifiable artifacts (Principle VII).

**Legend**: `[P]` parallelisable · `[USn]` user story · 🤖 unattended (agent) · 🔧 physical checkpoint (owner + hardware)

`[X]` = done in the first pass (computed only). Nothing below is printed or measured yet.

## Phase 1: Setup

- [X] T001 🤖 Create repository layout, `AGENTS.md`, `Makefile`, `requirements.txt`
- [X] T002 🤖 Initialise Spec Kit and write the constitution in `.specify/memory/constitution.md`
- [X] T003 🤖 Place parameters in `config/scanner_params.yaml` (spec v1.2, presets A–F)

## Phase 2: Foundational (blocks all stories)

- [X] T004 🤖 Parameter loader and PROVISIONAL constants dict in `hardware/cad/parts.py`
- [X] T005 🤖 Define `IF-END` and accessory patterns as shared helpers in `hardware/cad/parts.py`
- [X] T006 🤖 Export + same-process STEP re-import check in `hardware/cad/build.py`
- [ ] T007 🤖 Read LiDAR optical-centre height and hole pattern from the Livox Mid-360S drawing; set `lidar.oc_above_base_mm` in `config/scanner_params.yaml` and note the source
- [ ] T008 🔧 CP-0: weigh X4, Pi stack, V-plate; measure Pi stack height; caliper-check X4 width / body thickness / height; enter into `config/scanner_params.yaml`

## Phase 3: User Story 1 — Carry a working rig in the default layout (P1) 🎯 MVP

**Independent Test**: preset F assembles from printed parts; report shows SC-001…SC-004.

- [X] T009 [P] [US1] 🤖 `handle_frame` (grip, D-guard, both `IF-END`) in `hardware/cad/parts.py`
- [X] T010 [P] [US1] 🤖 `tilt_base` and `tilt_rocker` in `hardware/cad/parts.py`
- [X] T011 [P] [US1] 🤖 `x4_carriage` and `x4_dummy` in `hardware/cad/parts.py`
- [X] T012 [P] [US1] 🤖 `lidar_seat`, `lidar_plate`, `lidar_dummy` in `hardware/cad/parts.py`
- [X] T013 [US1] 🤖 Assemble preset `F_dumbbell_inverted` in `hardware/cad/build.py`
- [ ] T014 [US1] 🤖 Move reviewed constants from `parts.py` `D` into `config/scanner_params.yaml`
- [ ] T015 [US1] 🤖 Split `handle_frame` into printable pieces with dowelled joints; add print-orientation notes to `hardware/out/report/`
- [ ] T016 [US1] 🤖 Add Livox hole pattern to `lidar_plate` (after T007) and a 1:1 drill template PDF
- [ ] T017 [US1] 🤖 Add a set-down guard so the inverted LiDAR window never touches a surface
- [ ] T018 [US1] 🤖 Compact the tilt mount (target stack ≤ 36 mm) and lower the X4 deck to meet SC-010
- [ ] T019 [US1] 🔧 CP-2: print preset F parts in PETG, fit check with real sensors, record deviations in `docs/gates/CP-2.md`
- [ ] T020 [US1] 🔧 Weigh the assembled rig (SC-003); hold test with glove (Story 1 scenario 4)

## Phase 4: User Story 2 — Know what a layout will do before printing (P1)

**Independent Test**: reports for F and E reproduce the first-pass numbers and name blocking parts.

- [X] T021 [US2] 🤖 Sampling validator: LiDAR view blockage per part in `hardware/cad/build.py`
- [X] T022 [US2] 🤖 Camera occlusion per lens, mass, centre of mass, overall height in `hardware/cad/build.py`
- [X] T023 [US2] 🤖 Markdown + JSON report and preview render per preset in `hardware/out/report/`
- [X] T024 [P] [US2] 🤖 pytest: part bbox, re-import, F = 0 % blockage, E > 5 % blockage in `hardware/tests/test_rig.py`
- [ ] T025 [US2] 🤖 Explicit PASS/FAIL line per preset and an allow-list for accepted blockers (FR-010)
- [ ] T026 [US2] 🤖 Collision check over the full tilt range, including cables (edge case)
- [ ] T027 [US2] 🤖 Equirectangular occlusion mask PNG per lens for use by the offline pipeline
- [ ] T028 [US2] 🤖 Replace sampling with ray casting if sampling noise exceeds 0.5 % on repeated runs

## Phase 5: User Story 3 — Change the LiDAR tilt between sessions (P2)

- [X] T029 [US3] 🤖 Detent geometry for 7.5° steps, ±45° (in T010)
- [ ] T030 [US3] 🤖 Engrave step marks on the rocker cheek; add pin tether point
- [ ] T031 [US3] 🔧 G-MECH-3: re-seat ×10 per step, measure spread (≤ 0.2°) → `docs/gates/G-MECH-3.md`
- [ ] T032 [US3] 🔧 G-MECH-4: walk test at −22.5° and −45° (floor hit distance, ceiling coverage)

## Phase 6: User Story 4 — Swap ends and try other layouts (P3)

- [X] T033 [US4] 🤖 `drop_cradle` first version and preset `E_dumbbell_upright` (fails validator — kept as the baseline to beat)
- [ ] T034 [US4] 🤖 Redesign E: edge-on blade spine, neck from validator, meet SC-009
- [ ] T035 [P] [US4] 🤖 `head_rail`, `lidar_mast_seg`, `lidar_tilt_wedge_*`, risers for presets A–D
- [ ] T036 [US4] 🤖 Assemble and validate presets A–D
- [ ] T037 [US4] 🔧 G-MECH-5: re-assemble one preset ×10, compare LiDAR–camera extrinsic

## Phase 7: User Story 5 — Compute, battery and cables (P3)

- [ ] T038 [US5] 🤖 Final `pi_tray` from measured stack (after T008); buck, INA226, fuse positions
- [ ] T039 [P] [US5] 🤖 `vplate_adapter` for a free handle end (after V-plate pattern is measured)
- [ ] T040 [P] [US5] 🤖 Cable clips and service-loop guide across the tilt joint
- [ ] T041 [US5] 🔧 Tilt sweep with cables connected; battery swap handle ↔ belt

## Phase N: Polish

- [ ] T042 [P] 🤖 Left-hand mirror build and test
- [ ] T043 🤖 3MF export with print profiles; BOM of fasteners and inserts in `hardware/out/report/bom.md`
- [ ] T044 🤖 Update `docs/design/system_design_spec.md` §9A.7 with each new validator result

## Dependencies & Execution Order

- Phase 2 before everything; T007 unblocks T016 and firms up all view numbers; T008 unblocks T038.
- US1 and US2 are the MVP. US3 needs printed parts. US4 and US5 are independent of each other.
- Within US1: T014 → T015 → T018 → T019.

## Implementation Strategy

1. Close T007, then T014–T018 (all unattended) → second CAD pass of preset F.
2. Owner does T008 and prints (T019); first physical gates (T020, T031).
3. Record data with preset F; software features 002+ start in parallel.
4. US4 parts only when the layout study (feature 009) is scheduled.
