# Design elements library (reuse before inventing)

Status tags: ✅ referenced with a source in this repo · 🔎 candidate, dimensions to be fetched by an
agent from the vendor page/STEP before use · 💡 idea. Agents: extend this file; never copy
third-party model files with unknown licences into the repo — link and extract numbers only.

## Bought hardware (metal where calibration or drop loads matter)
| Element | Use here | Status |
|---|---|---|
| 3 mm 6061 aluminium plate (cut service or hand-drilled with a printed jig) | LiDAR datum + heat path | ✅ Livox manual requirement |
| 15 mm camera rods (Ø15, 60 mm centre spacing, "LWS" rail standard) + rod clamps | Metrology spine/rails: two parallel rods cannot rotate; clamps slide for adjustment | 🔎 verify clamp sizes; EI estimate in `tools/eng_calcs.py` |
| Aluminium or carbon tube Ø16 + tube clamps (drone-arm style) | Alternative single spine (needs an anti-rotation key) | 🔎 |
| "Cheese plate" (grid of 1/4"-20 and 3/8"-16 holes) | Ready-made metal interface between rods, plate and grip | 🔎 |
| SmallRig mini V-lock assembly kit MD2801 (dock with two 1/4"-20 anti-twist holes) | Battery foot | ✅ named in the research report; 🔎 hole pattern |
| Arca-Swiss plate + clamp with end stop | `IF-END` carrier interface | ✅ |
| Camera cage / utility frame for the Insta360 X4 (SmallRig 4278, Insta360 Utility Frame) | Metal holder for the camera with standard threads — avoids modelling the camera body | 🔎 check lens/port clearance and how it indexes |
| 1/4"-20 captive thumbscrew, steel dowel pins Ø3, compression limiters / spacer sleeves, wide washers | Seats and joints | ✅ |
| Heat-set inserts M2.5 / M3 / M4 | All printed bosses | ✅ |
| Silicone / Sorbothane grommets (≈ 5 N/mm each) | Carrier-adapter isolators (ER-11) | 🔎 |
| Ball-spring plungers | Detents, kinematic preload | 🔎 |
| Adhesive EVA / silicone / flock sheet 1–2 mm; 3M VHB or 300LSE tape | Grip pads | 💡 confirm on PETG |

## Joint and feature libraries
| Library | What to take |
|---|---|
| `bd_warehouse` (build123d) | Threads, fasteners, bearings, flanges as parametric objects |
| BOSL2 `joiners.scad`, `hinges.scad` (OpenSCAD) | Geometry and proportions of dovetails, snap pins, rabbit clips, snap-lock hinges; printer-fit `$slop` idea — re-implement in build123d |
| `cq_warehouse` | Fastener dimensions (existing CadQuery code) |
| Repo `hardware/cad/joints.py` (to be created in feature 002) | Our own tested joints: insert boss, three-pad seat, dowel pair, tongue-and-groove lip, cantilever snap, quarter-turn, slot + washer, coupon ladders |

## Existing designs to study (link, do not copy)
| Design | Why |
|---|---|
| mandeye_controller (MIT) — Pi + Mid-360 handheld, Onshape CAD and 3MF | LiDAR placement, protective cap, recorder layout |
| LIV_handhold / LIV_handhold_2 | LiDAR + camera rigs with hard sync; note licences |
| SHARE SLAM S20, XGRIDS Lixel K1, FJD Trion P1, CHCNAV RS10 (product photos/manuals) | Grip angle, head tilt 20–25°, battery in the grip, bumpers |
| Printables 1093109 "Insta360 X4 3D Scan" (free) | Camera envelope for clearance checks |
| MakerWorld X4 cases | Tight-fit cavity as an upper bound on body size |
| Raspberry Pi 5 official STEP; Livox Mid-360S official STEP | Exact hole patterns and envelopes — no measuring |

## Tolerance-absorbing patterns (owner does not measure)
Slot + washer · oversize hole · screw-closed clamp · shim stack · compliant pad opposite a hard
fence · set-screw stop · floating/captive nut · bedding compound · go/no-go coupon ladder ·
drill jig registered on existing holes · generous port windows.

## To do with a research sweep
A dedicated search for further reusable models (Mid-360 mounts, V-lock adapters, Pi 5 trays with
NVMe boards, quarter-turn latches, grip shells) should extend this file; each entry needs licence
and a note on what is reused.
