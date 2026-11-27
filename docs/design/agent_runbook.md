# trv_scan — Agent Runbook v1.2

> v1.1: build target is the **P0 adjustable rig** (spec §9A); sealing parts and the sunk X4 socket are P1 and must not be modelled now.
> v1.0.1: adds keyframe publisher, `trv_guide_lite`, G-CAM-5, G-GUIDE-1.
> Executes `trv_scan_spec_v1.0.md` (content version 1.2) using `config/scanner_params.yaml`.
> 🤖 = Claude Code (or named sub-agent) runs unattended. 🔧 = human + hardware checkpoint (CP). An agent must **stop** at a CP and report; it must not invent values marked `MEASURE`/`null`.

## Global rules for agents
1. Read the spec and params first. Any needed param that is `null` → stop, list it, request the CP.
2. Licences: run `agpl-auditor` before adding any dependency. No AGPL. GPL-2.0 only inside `ws_gpl`, never linked or copied into `ws_trv`. VGGT offline only.
3. `livox_ros_driver2` builds only in `ws_livox`; `xfer_format` is set in launch files (1 = CustomMsg, 0/2 = PointCloud2).
4. CAD: build123d or CadQuery; every dimension from params; export STEP + 3MF; **re-import STEP in the same process** and assert volume/bbox delta < 0.1 %; assert part bbox ≤ `part_bbox_max_mm`.
5. TF/URDF values are generated from CAD; calibration files are keyed by camera serial.
6. `trv_pano` and all nodes are headless (no EGL/GL/Qt sinks).
7. Do not state the camera platform as decided; implement against `PanoramaSource` and `cam_variant`.
8. Label every result in reports as computed (🤖) vs measured (🔧).

## Repository layout
```
trv_scan/
  config/scanner_params.yaml, ntrip_profiles.yaml, profiles/record_{R0,R1,R2}.yaml, qos_overrides.yaml
  cad/  params.py  parts/*.py  assembly.py  checks.py  out/{step,3mf,report}/
  urdf/scanner.urdf.xacro (generated)
  ws_livox/  ws_trv/src/{trv_msgs,trv_pano,trv_recorder,trv_power,trv_gnss,trv_coach,trv_guide_lite,trv_webui,trv_calib_tools}
  ws_cam/ (A5 only)   ws_gpl/ (isolated)   offline/trv_offline/
  deploy/{systemd,chrony,linuxptp,docker}/
  docs/{spec,runbook,gate_reports}/
```

## Phase 0 — Inventory and measurements

**CP-0 🔧 (P0: blocks only `pi_tray` and `vplate_mount`; X4 body values are already filled from official data + STEP model)**
- Calipers on Insta360 X4 (sanity check only): width, body thickness below the lenses, height → compare with 46.0 / 26.3 / 123.6. USB-recess measurements are **not needed for P0**.
- From the Livox Mid-360S manual (🤖, no hardware): optical-centre height above base → `lidar.oc_above_base_mm`; bolt pattern from the STEP.
- Weigh: X4, Pi 5, Pi + Active Cooler + Board (D) + 970 EVO stack (also stack height), VB99 SE, V-lock plate, Arca plates.
- Check: Mid-360S kit contains 1-to-3 splitter; LiDAR IP label; 40-pin header reachable with Board (D) fitted (GPIO 13/18/26, I²C); V-lock plate bolt pattern; Entaniya CS adapter length (A5).
- Enter values into `scanner_params.yaml`. Exit: no `null` under `x4`, `compute`, `battery`.

## Phase 1 — Scaffold (🤖)
| Task | Agent | Exit |
|---|---|---|
| Create repo layout, params loader + schema validation (fail on null) | Claude Code | unit tests pass |
| `trv_msgs` (GnssStatus, CoachHint, GuideEvent, ScannerHealth, srv/Record) | Claude Code + ros-msg-validator | `colcon build` + interface tests |
| Licence manifest (SPDX) for all planned deps; flag unverified repos | agpl-auditor | report in `docs/` |
| CI: build each workspace separately; GPL isolation check (no cross-workspace link/include) | test-runner | green |

## Phase 2 — CAD core (🤖 → 🔧)
P0 order (v1.2, default preset E first): `handle_frame_rh` (grip + D-guard, `IF-END` top and bottom) → `tilt_mount` (one design, both ends) → `x4_carriage` → `lidar_seat` → `drop_cradle` → `pi_tray` → `vplate_adapter`; then the parts only needed for presets A–D: `head_rail`, `lidar_mast_seg`, `lidar_tilt_wedge_*`, risers. Then `cad/config_validator.py` over all presets (FOV intrusion, camera occlusion mask, mass/COM/wrist torque, pitch-range collisions); `lidar_height_mm: AUTO` is resolved by the validator. Do not model `cam_deck_x4` socket, `x4_port_boot`, `compute_bay` enclosure or any gasket in P0.

🤖 per part: model, export, STEP re-import check, bbox check. 🤖 assembly: interference check; LiDAR FOV occlusion check (ray-cast −7…+52° ring against assembly, report occluded azimuth/elevation); pitch sweep 0–45° clearance; mass/COM/inertia roll-up vs `head_mass_max_g`; print-orientation notes. Output `cad/out/report/mass_com.md`, `occlusion.md`.

**CP-2 🔧** Print core parts (PETG first for fit, PETG-CF final), fit check with real components, record deviations → params. Then G-MECH-1, G-MECH-2, G-MECH-3.

## Phase 3 — Software core (🤖 → 🔧)
| Task | Unattended | Checkpoint |
|---|---|---|
| `ws_livox` build (Jazzy), launch files for both `xfer_format` | 🤖 | CP-3a: LiDAR streams on Pi |
| linuxptp/chrony/gpsd configs + systemd units | 🤖 | CP-3a: **G-SYNC-1** |
| `trv_recorder` state machine + profiles; tests with replayed public Mid-360 bags | 🤖 | CP-3b: **G-STO-1** |
| `trv_power` (INA226), shutdown logic (mock I²C tests) | 🤖 | CP-3b: **G-PWR-1**, **G-PWR-2** |
| `trv_pano`: `PanoramaSource`, `BagReplaySource`, `Insta360UvcSource`, `InsvFileSource` | 🤖 | CP-3c: X4 on USB3, **G-CAM-4** |
| Keyframe publisher in `trv_pano` (`/pano/keyframe/compressed`, source selection per `keyframe_source`) | 🤖 (replay/mocked) | CP-3c: **G-CAM-5** — does the X4 give live frames while recording internally? Result sets `keyframe_source` |
| `trv_webui` (FastAPI, minimap, voice prompts with shared priority queue, start/stop) | 🤖 (mocked) | CP-3c: phone/iPad on Pi AP |
| Robot contract nodes + zenoh/Cyclone configs | 🤖 | CP-3d (when host exists): **G-NET-1** |

## Phase 4 — Calibration and first dataset
- CP-4a 🔧 LiDAR–camera target-less calibration capture (`xfer_format: 0`); 🤖 run direct_visual_lidar_calibration (SuperGlue disabled), store per serial.
- CP-4b 🔧 2-h capture with X4 recording internally; 🤖 gyro↔IMU alignment → **G-CAM-1** report.
- 🤖 `trv_offline`: GLIM trajectory → coloured cloud → mesh/texture → COLMAP export → gsplat 3DGUT training; report PSNR/LPIPS.
- CP-4c 🔧 pitch trial with A12-H → **G-MECH-4** → set `pitch_deg`; 🤖 generate matching A12-W.
- D4 review with user after G-CAM-1/4 (and G-CAM-3 if A5 built).

## Phase 5 — Auxiliary modules
| Module | 🤖 | 🔧 |
|---|---|---|
| A2 remote battery kit | CAD belt/robot plate carrier, harness drawing | fit, voltage at head under load |
| A6 rain kit | **deferred to P1** | — |
| Layout study | generate preset reports, per-preset URDF and calibration slots | **G-MECH-5**, **G-LAYOUT-1** (same route per preset, include a high ceiling) |
| A11 `trv_coach` L0 | implement + synthetic tests | threshold tuning |
| A11 `trv_coach` L1/L2 | implement, bag-replay tests with injected holes/fast rotation | **G-CPU-1**, **G-COACH-1** |
| A10 feedback | buzzer/LED driver | audibility check |
| A4 GNSS | `trv_gnss`, raw logging, RTKLIB PPK script | **G-GNSS-1/2/3** |
| A13 `trv_guide_lite` | node + POI DB build script (open-data extract → sqlite, keeps `source_uri`), tests with replayed GNSS tracks | **G-GUIDE-1** city walk |
| A3, A9 | CAD | fit |
| A5 dual IMX477 (only if triggered) | `ws_cam`, `DualFisheyeCsiSource`, housing CAD | **G-SW-1**, **G-SYNC-2**, **G-CAM-2**, **G-CAM-3** |
| A8 stabiliser | nothing until **G-STAB-1** | G-STAB-1 |

## Phase 6 — Robot integration (when trv_bot host/carrier is defined)
- Input needed: `carrier_bolt_pattern`, `carrier_height_m`, host type.
- 🤖 `carrier_adapter_*` CAD; URDF with `carrier_link → pitch_joint → scanner_base`; LIO launch (rko_lio / GLIM / DLIO candidates benchmarked on bag replay); Nav2 costmap config (height band filter). `nitros-specialist`: optional Jetson acceleration of cloud filters.
- 🔧 On-robot: blind-distance check per pitch detent, obstacle detection test, Mode C recording.

## Gate report template (`docs/gate_reports/G-XXX.md`)
```
Gate: G-XXX   Date:   Operator:
Config: params hash, git SHA, hardware serials
Procedure: (as run)
Measured: (numbers, files)
Pass criterion: (from spec §11)
Result: PASS | FAIL | INCONCLUSIVE
Follow-up: param changes / branch decision
```

## Stop conditions (agent must halt and ask)
- A `MEASURE` param is null; a licence is unverified or copyleft-incompatible; a CAD check fails after two parameter-level fixes; any step needs hardware; a change would alter `IF-*` interface definitions or the decision register.
