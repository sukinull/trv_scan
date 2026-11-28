---
description: "Task list for field-test rig v2"
---

# Tasks: Field-Test Rig v2 — Metrology Frame and Tolerance-Absorbing Design

**Input**: `/specs/002-rig-v2-metrology-frame/` + `docs/design/`

**Legend**: `[P]` parallelisable · `[USn]` user story · 🤖 agent, unattended · ★ owner decision from pictures · 🖨 owner prints / tries (no precise measuring)

## Phase 1: Setup

- [X] T001 🤖 Engineering requirements, design rules, brief, elements library, prompts, reviewer agent in `docs/` and `.claude/agents/`
- [X] T002 🤖 Estimates script and tests: `tools/eng_calcs.py`, `hardware/tests/test_eng_calcs.py`
- [X] T003 🖨 Owner: install the local environment (`docs/setup/windows_setup.md`) and confirm the agent can render a test part — smoke test passed 2026-11-28 (40 × 20 mm plate rendered and measured locally)
- [ ] T004 🤖 Create `hardware/cad_v2/` skeleton: `params.py`, `render.py` (2×2 grid, exploded, sections, FOV overlay, decision sheet), `gates.py`

## Phase 2: Foundational

- [ ] T005 🤖 Fetch vendor geometry: Livox Mid-360S STEP/drawing (hole pattern, optical centre), Raspberry Pi 5 STEP; record values + source in `config/scanner_params.yaml`
  - [X] Livox Mid-360S: read from the vendor STEP (owner-supplied 2026-11-28) → `lidar.*` in params (M3 pattern 48 × 36, locating hole + slot, FOV apex heights 42.83 / 46.40 mm)
  - [ ] Raspberry Pi 5: owner has `rpi-5b_no_graphics.step` in `vendor_models/`; read envelope, port openings and the 58 × 49 M2.5 pattern locally
- [ ] T006 🤖 Port the validator (LiDAR blockage, camera occlusion, mass/COM) to `hardware/cad_v2/gates.py`; add rear-wedge logic and first-mode estimate per support
- [ ] T007 [P] 🤖 `hardware/cad_v2/joints.py`: insert boss, three-pad seat, dowel pair, compression-limiter hole, tongue-and-groove lip, slot + washer, cantilever snap, quarter-turn lock — each with a section render and a test
- [ ] T008 [P] 🤖 Fit-ladder generator (insert hole, dowel press, slide, snap) → `hardware/out_v2/coupons/`
- [ ] T009 🤖 Verify candidate bought parts in `docs/design/design_elements.md` (rod clamps, cheese plate, mini V-lock, X4 cage): fetch dimensions/patterns from vendor pages, mark ✅ or drop

## Phase 3: US2 — layout (P1) 🎯 first decision

- [ ] T010 [US2] 🤖 S1 requirements digest from `docs/design/brief.md`
- [ ] T011 [US2] 🤖 S2: three layouts as massing + FOV cones; decision sheet with blockage, occlusion, mass, COM, first mode
- [ ] T012 [US2] ★ Owner picks a layout from the decision sheet

## Phase 4: US1 — metrology frame (P1)

- [ ] T013 [US1] 🤖 Datum plate: outline, Livox pattern, dowel holes, three-pad interface to the shell; DXF + printed drill jig
- [ ] T014 [US1] 🤖 Spine/rails from bought rods or tube + clamps; adjustability ±30 mm in camera height
- [ ] T015 [US1] 🤖 Kinematic camera seat (plane + two-point fence + stop, thumbscrew preload, compliant pad); alternative using a bought X4 cage
- [ ] T016 [US1] 🤖 Tilt joint at the carrier interface, 0/15/20/25°, moving the whole frame
- [ ] T017 [US1] 🤖 Gate: trace the LiDAR↔camera load path and fail if any printed part is in it

## Phase 5: US3 — builds without measuring (P1)

- [ ] T018 [US3] 🤖 Audit every interface for how unknown dimensions are absorbed; add slots/clamps/pads where missing
- [ ] T019 [US3] 🖨 Owner prints fit ladders and reports which step fits; 🤖 records results in params
- [ ] T020 [US3] 🤖 Gate: assembly guide contains no step needing a measurement finer than ±0.5 mm

## Phase 6: US4 + US5 — stiffness, parts, joints, grip (P2)

- [ ] T021 [US5] 🤖 S3 part-split plan + S4 interface table; exploded render
- [ ] T022 [US5] ★ Owner approves split plan
- [ ] T023 [P] [US5] 🤖 Grip (two back-angles), pad recesses, record-button pocket, lanyard eye
- [ ] T024 [P] [US5] 🤖 Compute bay shells, service cover, cooler air path, cable channels
- [ ] T025 [P] [US5] 🤖 Battery foot on mini V-lock, safety catch, D-Tap strain relief
- [ ] T026 [P] [US5] 🤖 LiDAR collar below the window band, bumpers, set-down feet
- [ ] T027 [US4] 🤖 Lightening pass: pockets, ribs, wall/infill notes per part; mass and first-mode gates
- [ ] T028 [US5] 🤖 S6: run gates + `mech-reviewer`; fix CRITICAL/MAJOR
- [ ] T029 [US5] 🤖 S7 print pack: 3MF/STEP, slicer notes, BOM, illustrated assembly guide
- [ ] T030 🖨 Owner prints, assembles, carries for an hour; fills `docs/gates/field_test_log.md`
- [ ] T031 [US4] 🖨 Tap test recorded by the LiDAR; 🤖 reads the spectrum (SC-004)
- [ ] T032 [US1] 🖨 Ten camera re-seats with short recordings; 🤖 computes repeatability (SC-001)

## Phase 7: US6 — robot adapter (P3)

- [ ] T033 [US6] 🤖 Carrier adapter with four standard grommet mounts, swappable stiffness
- [ ] T034 [US6] 🖨 Hand-carry vs rolling recordings; 🤖 compares spectra and tunes ER-11

## Dependencies

T003 → everything local. T005–T009 → all design. T012 gates Phases 4–6. T019 gates final fits. T028 gates T030.

## Implementation Strategy

MVP = Phases 1–5: a frame that holds calibration, sees correctly and assembles without measuring,
on a plain printed grip. Product detail (Phase 6) follows once the frame is proven.
