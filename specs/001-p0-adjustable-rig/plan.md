# Implementation Plan: P0 Adjustable Test Rig

**Branch**: `001-p0-adjustable-rig` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-p0-adjustable-rig/spec.md`

## Summary

Build a hand-adjustable test rig so the sensor layout is chosen by measurement. A double-ended
handle with a right-hand D-guard carries the camera on one end and the LiDAR on the other through a
shared interface and one indexed tilt-mount design. All geometry is generated from
`config/scanner_params.yaml` by CadQuery scripts; a configuration validator computes sensor
blockage, mass and centre of mass per preset before anything is printed. First build: preset
`F_dumbbell_inverted` (camera top, LiDAR inverted below the handle).

## Technical Context

**Language/Version**: Python 3.11+ (developed on 3.13)

**Primary Dependencies**: CadQuery 2.x (OCP kernel), NumPy, PyYAML, Matplotlib (previews)

**Storage**: Files only — `config/scanner_params.yaml` in, `hardware/out/{step,stl,report}` out

**Testing**: pytest (`hardware/tests`), run with `make test`; physical gates recorded in `docs/gates/`

**Target Platform**: any Linux/macOS machine for CAD generation; parts printed on a Bambu Lab A1

**Project Type**: parametric CAD library + command-line build/validator

**Performance Goals**: full build + validation of two presets in under 2 minutes on a laptop

**Constraints**: part bounding box ≤ 250 mm per axis; PETG / PETG-CF / TPU; load-bearing threads in
metal; LiDAR needs ≥ 10 mm clearance and a heat-conducting mounting surface [DATASHEET]; no sealing
in this feature

**Scale/Scope**: about 12 printable parts, 6 presets (A–F), one validator

## Constitution Check

*GATE: checked before research and again after design.*

| Principle | Status | Note |
|---|---|---|
| I. Measured / computed / inferred never mixed | PASS | Reports are labelled "computed"; provisional optical-centre height is printed in every report; masses are estimates |
| II. One source of truth | PARTIAL — tracked | First-pass constants live in `hardware/cad/parts.py` dict `D`, marked PROVISIONAL; task T014 migrates them |
| III. Parametric, modular, interface-stable | PASS | `IF-END` identical on both ends; accessory pattern shared |
| IV. Open parameters stay open | PASS | Camera handled as carriage + parameters; layout chosen by gate G-LAYOUT-1 |
| V. Licence hygiene | PASS | CadQuery (Apache-2.0), NumPy (BSD), PyYAML (MIT), Matplotlib (PSF-style); third-party X4 model not committed |
| VI. Agent autonomy boundaries | PASS | Tasks marked unattended vs checkpoint |
| VII. Verifiable artifacts | PASS | STEP re-import check and validator run in `make cad` / `make test` |

## Project Structure

### Documentation (this feature)

```text
specs/001-p0-adjustable-rig/
├── spec.md
├── plan.md
├── research.md
├── tasks.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
config/scanner_params.yaml      # parameters and presets
hardware/
├── cad/
│   ├── parts.py                # part generators (handle_frame, tilt_base, tilt_rocker, x4_carriage,
│   │                           #   lidar_seat, drop_cradle, pi_tray, dummies)
│   └── build.py                # assemble presets, export, validate, render, write report
├── tests/test_rig.py           # bbox, re-import, validator expectations
└── out/                        # generated snapshot: step/, stl/, report/
docs/gates/                     # physical gate reports
```

**Structure Decision**: single Python CAD package under `hardware/`; generated files are committed
as a snapshot so agents and people without CadQuery can inspect the last build.

## Design summary

- Frame: +x forward, +y left, +z up, origin at the grip centre; right-hand guard on −y.
- `IF-END`: 2× 1/4"-20 clearance holes 30 mm apart on the x axis + 2 dowels at y = ±14 mm →
  reversible. Accessory pattern: 4× M4 at (±28, ±22) mm.
- Tilt mount: base with ears (pivot 32 mm above the interface face) + rocker with outer cheeks;
  one row of detent holes on R26 every 15°, two pin holes in the rocker 37.5° apart give 7.5° steps.
- X4 carriage: raised deck so the thumbscrew is reachable; lip around the body footprint.
- LiDAR: bolted to a 70 × 70 × 3 mm aluminium plate (hole pattern from the Livox drawing; also the
  thermal path), plate bolted to the printed seat or cradle on a 60 mm square M3 pattern.
- Validator: surfaces are sampled at ~3 mm; points are expressed in the tilted LiDAR frame
  (blockage if elevation within −7…+52°) and in each lens frame (within 100° of the lens axis).

## First-pass result (computed 2026-11-27)

| | F inverted, −22.5° | E upright, +22.5° |
|---|---|---|
| Overall height | 419.6 mm | 437.6 mm |
| Mass without battery | ≈ 1.13 kg | ≈ 1.18 kg |
| LiDAR view blocked | 0 % | ≈ 44 % |
| Highest rig part seen by camera | −61° | −61° |

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| Provisional constants in code (Principle II) | First pass needed interface dimensions before review | Putting unreviewed values into the shared parameter file would give them the same standing as measured ones |
| Generated files committed | Owner and some agents cannot run CadQuery | Not committing would make the last build invisible on a phone or in a plain checkout |
