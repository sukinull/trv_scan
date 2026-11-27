# trv_scan — Handheld / Robot Panoramic LiDAR Scanner — Design Specification v1.2

> Merged from v0.1 (research report, 2026-11-22) + v0.2Δ + v0.3Δ + v0.4Δ. This document is self-contained and **supersedes** the three delta docs.
> **v1.2 changes (2026-11-27):** handle frame becomes **double-ended** (identical `IF-END` top and bottom); one `tilt_mount` design (±45°, 7.5° steps) used at either end; new **dumbbell presets** E (X4 top, LiDAR upright at bottom) and F (LiDAR inverted at bottom) in §9A.6. After the first CAD pass (§9A.7) the first build is **F**; E needs a redesign.
> **v1.1 changes (2026-11-27):** first build is the **P0 adjustable rig** (§9A): camera and LiDAR offset fore–aft instead of stacked, reversible head, grid-adjustable sensor positions, LiDAR-only tilt wedges, right-hand D-guard handle with the Pi on its outer face and the V-mount battery underneath; environmental sealing deferred to P1; X4 dimensions filled from official data and a user-supplied STEP model (see params). New gates G-LAYOUT-1, G-MECH-5.
> **v1.0.1 changes (2026-11-26):** low-rate keyframe topic (§10.2, §10.4); Pi-side `trv_guide_lite` for POI proximity and avoid-area warnings (§10.6.1); GNSS module raised from optional to recommended (§6, D6); new gate G-CAM-5 (live frames from X4 while it records internally); A11/A13 listed in §9.1. trv_bot topics moved to their own workstream (`trv_bot_brain_addendum_v1.1.md`).
> Companion files: `trv_scan_scanner_params.yaml` (single source of truth for CAD/TF/thresholds), `trv_scan_agent_runbook_v1.0.md` (phases, agent tasks, physical checkpoints).

## 0. Conventions

| Tag | Meaning |
|---|---|
| [DATASHEET] | Manufacturer / retailer spec sheet or primary repo/doc |
| [GEOMETRY] | Follows from geometry/physics; no test needed |
| [INFERENCE] | Engineering estimate; may be wrong |
| [BENCH] | Must be settled by a physical test (gate ID given) |
| 🤖 / 🔧 | Agent can run unattended / physical-device checkpoint |

- Parameters: `snake_case` with unit suffix (`_mm`, `_deg`, `_hz`, `_w`, `_g`). All live in `config/scanner_params.yaml`; CAD scripts and URDF/xacro generation read only from it.
- Red lines: no AGPL dependencies; GPL-2.0 code (FAST-LIVO2, FAST-LIO2, iG-LIO) only as isolated processes in `ws_gpl`; VGGT offline only; calibration values bound to a physical camera serial; **panoramic camera platform is an OPEN parameter**.

## 1. Goals and scope

| # | Requirement | Met by |
|---|---|---|
| R1 | Record rosbag suitable for 3DGS post-processing (priority 1) | LiDAR + IMU + pano frames + poses, §10.2, §10.9 |
| R2 | Record rosbag for metric scene (size/depth/distance), coloured cloud, textured mesh (priority 2) | Same bag; LiDAR gives metric scale |
| R3 | Real-time 3D point cloud for trv_bot obstacle avoidance & navigation | §3.1 Mode B/C, §10.3 |
| R4 | Lightweight, detachable from trv_bot for handheld recording | Modular core + `IF-DATUM`, battery off-head, §9 |
| R5 | Printable on Bambu Lab A1, split into parts | §9 |
| R6 | No custom PCB if avoidable | §8 — none required |
| R7 | Runtime ≥ 2 h, target 4 h | §7.3 |
| R8 | Rain-shower / snow-melt protection | **deferred to P1**; §9.8 kept as P1 intent |
| R9 | Spare Pi compute used for capture coaching | §10.6 |
| R10 | Guide hooks: POI proximity and avoid-area voice warnings on the Pi; low-rate keyframes for brain-side functions | §10.6.1, §10.2 |
| Out of scope | Robot chassis/arm design; China/HK regulatory handling; live colour mapping on robot (not a priority) | — |

## 2. Decision register

| ID | Decision | Status |
|---|---|---|
| D1 | LiDAR = Livox Mid-360S, `livox_ros_driver2` ≥ v1.2.6 (Jazzy), isolated `ws_livox` | FIXED |
| D2 | Pi 5 = recorder, PTP grandmaster, web UI, `trv_coach` | FIXED |
| D3 | Real-time LIO for navigation runs on trv_bot host (AGX Orin / Orin Nano / x86 handheld), Ubuntu 24.04 + Jazzy | RECOMMENDED |
| D4 | Panorama source | **OPEN.** Provisional: `x4` primary (appearance, 3DGS); `dual_imx477` optional module. Decided by G-CAM-1…4 |
| D5 | Time sync = (GNSS PPS →) chrony → PHC → ptp4l → Mid-360S; Pi free-runs as grandmaster without GNSS | RECOMMENDED |
| D6 | GNSS = auxiliary module, **recommended fit** (georeference + guide layer; metre-level is enough for the guide); PPK-first; baseline receiver Unicore UM980 USB board | RECOMMENDED |
| D7 | Mechanical datum = Arca-Swiss plate with end-stop + 2 anti-twist pins (`IF-DATUM`) | RECOMMENDED |
| D8 | Custom PCB | NONE |
| D9 | Pi host OS: 9a Ubuntu 24.04 + RPi libcamera fork; 9b Raspberry Pi OS + Jazzy in Ubuntu 24.04 container (approved fallback). With `cam_variant = x4` only, no CSI stack is needed → 9a trivially OK | OPEN (G-SW-1) |
| D10 | Robot-host LIO shortlist: rko_lio (MIT), GLIM (MIT), DLIO (MIT); FAST-LIO2 (GPL-2.0, isolated). Point-LIO excluded until licence cleared | OPEN |
| D11 | Battery = SmallRig VB99 SE (4608), power always via D-Tap cable; battery location is a cable choice | FIXED |
| D12 | Storage = Samsung 970 EVO 1 TB on Waveshare PCIe TO M.2 Board (D) Rev2.0, PCIe Gen2, aux 5 V wired | FIXED (G-STO-1) |
| D13 | Tilt via indexed `tilt_mount` at either end of the handle frame; ±45°, 7.5° steps; default ±22.5° for the LiDAR | FIXED mechanism, angle by G-MECH-4 / G-LAYOUT-1 |
| D14 | Carrier is a parameter: `handheld | robot_fixed | robot_arm | pole`. Arm not assumed | FIXED |
| D15 | Coaching output = web UI + voice prompts + piezo buzzer + one dim LED; no vibration motor on head | FIXED |
| D16 | Layout references: SHARE SLAM S20 (grip/battery split), XGRIDS Lixel K1 (head layout) | FIXED |
| D17 | Stabiliser/gimbal (A8) | OPEN branch behind G-STAB-1; not on build list |
| D18 | Build phases: **P0 adjustable rig** (§9A, current) → P1 integrated sealed design from the winning preset | FIXED |
| D19 | Camera and LiDAR offset fore–aft, never stacked on one axis; which is in front is OPEN (`head_reversed`), default X4 front | FIXED principle / OPEN order (G-LAYOUT-1) |
| D20 | Handle = right-hand D-guard; Pi tray fixed on its outer face; V-lock plate on its bottom bar; mirror for left hand by parameter | FIXED for P0 |
| D21 | With compute on the handle, the carrier-mounted unit is the whole handheld; robot interface pad reserved on the guard bottom | FIXED for P0 |
| D23 | Handle frame is double-ended; camera and LiDAR may each go to the top or bottom end; LiDAR may be upright or inverted. Default preset E (dumbbell, upright) | FIXED mechanism / OPEN preset |
| D22 | P1 X4 mounting intent: body sunk into a socket with a perimeter seal at the body cross-section (replaces the port-boot idea of v1.0.x) | INTENT |

## 3. System architecture

### 3.1 Operating modes

| Mode | Description | Pi 5 | trv_bot host |
|---|---|---|---|
| A Handheld | Record on battery | MCAP record, time master, web UI, coach | — |
| B Docked nav | Real-time cloud + odometry for Nav2 | Forward Livox stream, time master, optional record | LIO + Nav2 |
| C Hybrid | Record for 3DGS while navigating | Full record | LIO + Nav2 |

### 3.2 Block diagrams

Power
```
VB99 SE (14.54 V nom, 11.2 V cutoff, 100 W rated discharge)
└─ D-Tap (10 A max) ── [A2 extension 0.5–1.5 m optional] ── IF-PWR-IN (locking inline, at compute bay)
     ├─ fuse 3 A ── Mid-360S power pair (9–27 V)
     └─ fuse 5 A ── INA226 shunt ── buck 12→5.1 V / ≥5 A
            ├─ USB-C ── Pi 5
            └─ 3-pin aux 5 V ── Board (D) (NVMe)
VB99 SE USB-C (65 W in/out) ── charge input when docked (pass-through)
VB99 SE USB-A (5 V 3 A) or Pi USB3 ── Insta360 X4 feed (via A6-X4 boot in rain)
```

Data
```
Mid-360S ─100BASE-TX─ Pi eth0 (sensor LAN 192.168.1.0/24, HW-timestamp PTP)
Insta360 X4 ─USB3─ Pi (control / UVC preview; footage on X4 microSD)
[opt] IMX477 cam0/cam1 ─CSI-2 22-pin─ Pi CAM0/CAM1 ; XVS↔XVS
[opt] UM980 ─USB─ Pi ; PPS ─ GPIO18
NVMe ─PCIe FFC─ Pi
Pi ─USB3-GbE (robot LAN 10.42.0.0/24) or Wi-Fi─ trv_bot host ; Pi Wi-Fi AP ─ phone/iPad web UI
```

Time
```
[GNSS PPS+NMEA → gpsd/chrony] → CLOCK_REALTIME → phc2sys → eth0 PHC → ptp4l (GM) → Mid-360S (PTPv2 slave)
                                             → libcamera SensorTimestamp (IMX path)
                                             → chrony NTP server → robot host
X4: offline gyro (.insv) ↔ Livox IMU correlation + linear drift fit
No GNSS: Pi free-runs (RTC battery fitted); all sensors stay mutually consistent.
```

### 3.3 Pi 5 resource allocation

| Resource | Use | Note |
|---|---|---|
| eth0 (PHC) | Mid-360S + PTP | HW timestamping reported working in 2026 setups; G-SYNC-1 |
| USB3 #1 | USB3-GbE to robot (Mode B/C) | no PHC needed |
| USB3 #2 | Insta360 X4 | |
| USB2 | UM980 (A4) | |
| CSI ×2 | optional dual IMX477 (A5) | |
| PCIe ×1 | Board (D) + 970 EVO, Gen2 | write need ≤ 25 MB/s |
| GPIO18 | PPS in | check header access with Board (D) fitted 🔧 |
| GPIO13 / GPIO26 | buzzer (PWM) / status LED | jumper wires |
| I²C1 | INA226 | |
| Wi-Fi | AP for web UI | |

### 3.4 Compute placement
- ARM64 evidence: FAST-LIO2 + Mid-360 on Jetson Orin NX = 23.28 ms/scan (GLIO2 paper, arXiv 2610.12411) [DATASHEET]. No published Pi 5 + Mid-360 LIO benchmark [BENCH G-CPU-1].
- Pi 5 throttles from ~80–82 °C [DATASHEET].
- Navigation LIO → robot host. Pi-side lightweight LIO only for `trv_coach` L1/L2, gated by G-CPU-1.
- iPad Pro: browser UI only (no native ROS 2).

## 4. Panorama source (D4 — OPEN)

### 4.1 Comparison

| Aspect | `x4` (Insta360 X4) | `dual_imx477` (2× RPi HQ Camera CS-mount + Entaniya M12 280 via Entaniya adapter) |
|---|---|---|
| Angular sampling [GEOMETRY] | 8K equirect ≈ 21.3 px/deg | Ø4.2 mm circle / 1.55 µm ≈ 2710 px over 280° ≈ 9.7 px/deg |
| Sync | none in hardware; offline gyro alignment, need δt ≤ 2–3 ms (30°/s × 10 ms = 0.3° ≈ 6 px) [BENCH G-CAM-1] | XVS source/sink, PTP-traceable stamps |
| Pi load | ~0 (records internally, H.265 8K30) | JPEG encode on CPU |
| Head mass | ≈ 203 g [weigh] | ≈ 400 g (2 × 175 g lenses + boards) |
| Power | USB feed for > ~70 min sessions; behaviour under USB power [BENCH G-CAM-4] | from system |
| USB access | UVC 2880×1440@30 preview; Camera SDK is proprietary, enterprise application, kept in optional package | — |
| Shutter | rolling | rolling (3DGUT can model) |

Provisional roles (user priority: 3DGS quality > metric coloured cloud/mesh): `cam_variant = x4` default; `dual_imx477` built only if G-CAM-1 fails or sync-grade imagery is wanted. A second X4 is not justified (one unit covers the sphere).

### 4.2 Dual IMX477 notes (A5)
- Official HQ Camera has an XVS test point: wire XVS↔XVS and GND↔GND; overlays `imx477,cam0,always-on,sync-source` / `imx477,always-on,sync-sink`. External pull-up no longer required per current RPi docs [DATASHEET].
- Entaniya M12 280: f = 1.07 mm, F2.8, equisolid, image Ø4.2 mm, mechanical back 2.42 mm, 175 g [DATASHEET]; circle fits inside 3040 px sensor height [GEOMETRY]; focus/circle check G-CAM-2.
- Back-to-back axes ±Y; overlap band 100° wide on the front/back great circle; nadir/zenith occluded by rig/LiDAR [GEOMETRY].

### 4.3 3DGS / texture tool licences

| Tool | Licence | Use |
|---|---|---|
| gsplat (+3DGUT) | Apache-2.0 | primary trainer (fisheye, rolling shutter; MCMC) |
| nerfstudio | Apache-2.0 | optional |
| COLMAP | BSD | export format |
| Open3D / mvs-texturing | MIT / BSD-3 | mesh / texture |
| direct_visual_lidar_calibration | MIT (SuperGlue add-on non-commercial → disabled) | LiDAR–camera extrinsic |
| OpenSplat, OpenMVS | AGPL-3.0 (verify) | **excluded** |
| ImMesh, LIV-GaussMap, GS-LIVO, LI-GS, Gaussian-LIC, PanoGS | unverified | `agpl-auditor` must clear |
| VGGT | check weights | offline only |

>180° fisheye in 3DGS degrades near image boundary (arXiv 2508.06968) → `fisheye_train_max_theta_deg` ≈ 100–110 [BENCH G-CAM-3].

## 5. Time synchronisation

| Link | Mechanism | Hardware |
|---|---|---|
| GNSS → Pi | PPS GPIO18 (`pps-gpio`), NMEA over USB; gpsd + chrony | 1 jumper |
| Pi → Mid-360S | `phc2sys` + `ptp4l -i eth0` grandmaster; Mid-360S supports IEEE 1588-2008 PTPv2 [DATASHEET] | none |
| Fallback | GNSS PPS (3.3 V TTL) to Mid-360S sync line + GPRMC via SDK2 | splitter wire |
| cam0/cam1 | XVS + `SensorTimestamp` | 2 wires |
| X4 | offline gyro correlation | — |
| Robot host | chrony client of Pi | — |

No microcontroller required. Pi 5 PHY has no PPS-out pin → PPS fallback comes from the GNSS module [DATASHEET].

## 6. GNSS (A4, auxiliary)

### 6.1 Strategy: PPK-first
Navigation uses LIO; GNSS provides time and georeference. Georeference is computed after the trip.
- Always log raw observations: `/gnss/raw` + sidecar `gnss_raw.rtcm3`.
- Offline PPK against public CORS/IGS RINEX, or PPP (e.g. CSRS-PPP), with RTKLIB (BSD-2) → GNSS factors in GLIM [BENCH G-GNSS-2].

### 6.2 Tiers

| Tier | Source | Field network | σ_h typical | Scope |
|---|---|---|---|---|
| P0 | PPK/PPP offline | none | cm–dm | world-wide, primary |
| T0 | RTK FIXED (NTRIP) | phone data + caster | 1–2 cm | per country, optional |
| T1 | RTK FLOAT | same | 0.1–0.5 m | |
| T1b | PPP via Galileo HAS (E6-B, free) | none | ~0.2 m after 5–15 min (field reports, firmware-dependent) | global |
| T2 | SBAS/DGNSS | none | 0.5–1 m | regional |
| T3 | Standalone | none | 1–3 m | global |
| T4 | NO_FIX | — | — | indoor |

`trv_msgs/GnssStatus{tier, num_sv, hacc_m, vacc_m, corr_age_s}`; `NavSatFix` covariance from receiver. NTRIP profiles per country in `config/ntrip_profiles.yaml` (`host, port, mountpoint, user, pass`).

### 6.3 Hardware

| Module | E6/HAS | Verdict |
|---|---|---|
| Unicore UM980 USB board | yes | **baseline**; flash current firmware; G-GNSS-3 |
| Quectel LG290P | yes | budget alternative |
| u-blox ZED-F9P | no E6 | RTK/PPK only |
| u-blox ZED-X20P | E6 + L-band, paid PointPerfect Global | premium |
| u-blox M10 + PPS | no | timing only |

Guide layer use (§10.6.1): needs tier ≥ T3 only; no fix indoors → guide silent, last-known position not extrapolated.

Antenna: all-band helical incl. E6 (no ground plane). Placement [GEOMETRY]: Mid-360S sees up to +52°; an antenna of radius a is hidden if height above optical centre H > 1.28·a (Ø50 mm → ≥ 32 mm). Stalk occludes an azimuth wedge ≈ atan(`gnss_stalk_w_mm`/r). Avoid GNSS HAT form factor (stack conflict).

## 7. Power

### 7.1 VB99 SE (4608) [DATASHEET]
14.54 V 6800 mAh 98.872 Wh; rated discharge 100 W, charge 65 W; D-Tap/BP out 10 A, in 6.8 A; USB-C 5/9/12/15 V 3 A, 20 V 3.25 A; USB-A 5 V 3 A / 9 V 3 A / 12 V 2.5 A; 8 V 3 A; 12 V 3 A; cutoff 11.2 V; 595 ± 10 g; 112 × 72 × 53.8 mm. Button can change port/discharge state → recess in CAD (`vb_button_guard`), critical loads on D-Tap.

### 7.2 Pi 5 supply
VB99 SE USB-C cannot provide 5 V/5 A; without it Pi 5 limits downstream USB current [DATASHEET]. → D-Tap → 12→5.1 V ≥5 A buck (USB-C out) ; `usb_max_current_enable=1`, EEPROM `PSU_MAX_CURRENT=5000` [verify on target firmware]. Board (D) aux 3-pin fed from the same buck.

### 7.3 Budget [INFERENCE unless tagged → G-PWR-1]

| Load | Typ W | Peak W |
|---|---|---|
| Mid-360S | 6.5 [DATASHEET] | 18 startup [DATASHEET] |
| Pi 5 + Active Cooler | 6 | 9 |
| 970 EVO | 3 | 9 [DATASHEET] |
| UM980 + antenna | 1.1 | 1.2 |
| X4 USB feed | 6–10 | 12 |
| 2× IMX477 (opt) | 1.0 | 1.5 |
| USB3-GbE (docked) | 0.7 | 1 |
| DC-DC loss | 2 | 4 |

| Config | Typ W | Runtime on ~84 Wh usable |
|---|---|---|
| LiDAR + Pi (+GNSS), X4 on own battery | ~19 | ~4.4 h (X4 battery swaps ~70 min each) |
| + X4 fed | ~29 | ~2.9 h |
| + dual IMX477 instead of X4 | ~21 | ~4.0 h |

Peak ≈ 56 W < 100 W [GEOMETRY].

### 7.4 Protection
Blade fuses per branch; latching rocker ≥10 A; INA226 → `trv_power` closes bag and shuts down at `v_shutdown = 11.6 V`; Pi power-button pads to external momentary button. Docked: robot USB-C PD → VB99 SE (65 W in > load) [BENCH G-PWR-2]. Optional `pwr_dual_inlet` (off-the-shelf ideal-diode OR module) for hot swap; default false.

## 8. Interconnects (no PCB)

| # | From → To | Part | Class |
|---|---|---|---|
| 1 | Mid-360S M12 → power/Ethernet/sync | Livox 1-to-3 splitter (kit) | off-the-shelf |
| 2 | Splitter RJ45 → Pi eth0 | 0.2 m patch | cable |
| 3 | Battery D-Tap → `IF-PWR-IN` | D-Tap lead (0.3 m on-head or 0.5–1.5 m coiled, 18 AWG; 1.5 m ≈ 0.13 V drop at 2 A [GEOMETRY]) | cable |
| 4 | `IF-PWR-IN` → fuses → LiDAR pair / buck | Wago 221 + inline blade fuses | hand wiring |
| 5 | Buck → Pi USB-C; buck → Board (D) 3-pin | buck module w/ USB-C; PH2.0 3-pin lead | module + cable |
| 6 | Pi → Board (D) | 16-pin PCIe FFC 40 mm (supplied) | off-the-shelf |
| 7 | Pi USB3 → X4 | right-angle USB-C 0.3 m | cable |
| 8 | Pi USB → UM980; UM980 PPS → GPIO18 | USB-C + 1 jumper | cable |
| 9 | UM980 → antenna | SMA pigtail | cable |
| 10 | INA226 → I²C1 | Dupont | cable |
| 11 | Buzzer → GPIO13; LED (+resistor) → GPIO26 | Dupont | cable |
| 12 | Pi USB3 → USB3-GbE → robot | RTL8153-class adapter | off-the-shelf |
| 13 | [A5] Pi CAM0/1 → HQ Cam | 22-pin→15-pin FFC 200–300 mm | cable |
| 14 | [A5] XVS↔XVS, GND↔GND | 30 AWG pair, soldered to test points | hand wiring |

Optional `opt_carrier_v1` (fuse holder + screw terminals + PPS buffer) only if harness tidiness is wanted: KiCad 8 → JLCPCB PCBA. Not required.

## 9. Mechanical

### 9.1 Module architecture

Rule: Core = minimum for R1–R3. All extrinsic-bearing parts are in C1 + C3. Auxiliaries attach through interfaces and never alter core extrinsics.

| ID | Module | Contents | Interfaces |
|---|---|---|---|
| C1 | `sensor_core` | `core_frame` + `lidar_seat` + Mid-360S | `IF-DATUM` (bottom), `IF-DECK`, `IF-ACC`×3 |
| C2 | `compute_bay` | Pi 5, Active Cooler, Board (D)+970 EVO, buck, INA226, fuses, switch, buzzer | `IF-BAY`, `IF-PWR-IN`, gland plate |
| C3 | `pano_mount` | `cam_deck_x4` (default) | `IF-DECK` |
| C4 | `power_pack` | VB99 SE on metal V-lock plate + D-Tap lead | `IF-VPLATE` (mechanical only) |
| A1 | `handle_grip` | grip, record button, lanyard | Arca clamp on `IF-DATUM` |
| A2 | `remote_battery_kit` | V-plate on belt clip / robot + coiled D-Tap extension | `IF-VPLATE`, `IF-PWR-IN` |
| A3 | `body_support` | monopod stub + belt cup | 3/8"-16 under A1 |
| A4 | `gnss_mast` | UM980 + helical antenna on stalk | `IF-ACC` |
| A5 | `cam_deck_dual_imx477` | 2× HQ Cam CS + Entaniya adapter + lens, sealed housing | `IF-DECK` |
| A6 | `rain_kit` | gaskets, battery boot, vent hood, `x4_port_boot` | §9.8 |
| A7 | `carrier_adapter` | Arca clamp → robot plate / arm flange (pattern = parameter) | `IF-DATUM` |
| A8 | `stabiliser` (branch) | under-slung 1–3 DOF stage | between `IF-DATUM` and carrier |
| A9 | `ui_mount` | phone clamp | `IF-ACC` |
| A10 | `feedback_io` | buzzer + LED (in C2 lid, LED in rear blind wedge) | GPIO |
| A11 | `trv_coach` (software) | capture coaching, §10.6 | topics |
| A13 | `trv_guide_lite` (software) | POI proximity + avoid-area warnings on Pi, §10.6.1 | topics, needs A4 |
| A12 | `pitch_joint` | A12-H indexed hinge / A12-W fixed wedges | `IF-DATUM` both sides |

Interface definitions (all in params): `IF-DATUM` = 38 mm Arca-Swiss metal plate, 2× 1/4"-20 into aluminium, end-stop + 2× Ø4 dowel anti-twist; `IF-DECK` = 4× M3 heat-set on `deck_pattern_mm` + 2 locating pins; `IF-ACC` = 2× M3 at 20 mm + 1 pin; `IF-BAY` = 4× M3; `IF-VPLATE` = bolt pattern of the purchased V-lock plate; `IF-PWR-IN` = one locking inline DC connector pair.

### 9.2 Printer and materials (Bambu Lab A1, 256³ mm, open frame)

| Zone | Material |
|---|---|
| `core_frame`, `lidar_seat`, camera decks, A12 | PETG-CF (or PETG); option: 2 mm CF/aluminium plate + printed bosses |
| `compute_bay` | PETG / PETG-CF |
| handle shells, covers | PETG |
| gaskets, boots, bumpers, grommets | TPU 95A |
| excluded | PLA for structural/sun-exposed parts; ASA/ABS/PA-CF (no enclosure) |

Rules: ≥4 perimeters, 30–40 % gyroid, 5 top layers on wet surfaces; bolt faces flat on bed; `fit_clear_mm = 0.2`; M3 heat-set (hole Ø4.0–4.2 × ≥6 mm), M2.5 for Pi; 1/4"-20 and 3/8"-16 loads only through metal plates; every part bbox ≤ 250 mm.

### 9.3 Rigidity
All extrinsic-bearing sensors on one rigid `core_frame`; no elastomer between sensors; TPU allowed only at handle/battery. G-MECH-2.

### 9.4 Layout (S20-style grip/battery split, K1-style head)

```
 [A4 GNSS antenna ≥32 mm above LiDAR top]                (optional)
 [Mid-360S on lidar_seat]                                 C1
 [cam deck: X4 vertical, in LiDAR blind region]           C3
 [compute bay]                                            C2
 ── IF-DATUM (scanner_base) ──
 [A12 pitch joint]  → pitches everything above as one body
 [A1 handle]  → [V-plate + VB99 SE]  or  [A2: battery on belt/robot via cable]
```

- LiDAR blind region un-pitched: below −7°. An object at radius r is hidden if depth below optical centre > r·tan 7° (`deck_drop_mm ≥ r_max·tan7° + 5`) [GEOMETRY].
- With pitch p applied at A12 (whole head): forward lower FOV edge −(7+p)°, rear lower edge (p−7)° in world; first forward floor hit at h/tan(7°+p) (h = 1.2 m, p = 20° → 2.4 m) [GEOMETRY]. Operator/handle/cable exit sit rear-below.
- Robot: upright at height h has floor blind ring 8.1·h; pitch 30° → 1.33·h forward; 45° → 0.78·h [GEOMETRY]. A12-H provides the pose switch on a fixed carrier; an arm, if ever fitted, sets pose directly.

### 9.5 A12 pitch joint
- A12-H: M5 pivot + clamp knob; Ø3 steel dowel; staggered hole rows on R30 arc (row A 0/10/20/30/40°, row B 5/15/25/35/45°) → 5° steps; G-MECH-3 (≤0.2° over 20 re-seats).
- A12-W: fixed wedges `wedge_angles_deg = [0,10,15,20,25,30]`, 2 pins + 2 bolts.
- Workflow: explore with A12-H → G-MECH-4 picks angle → print A12-W.
- `pitch_deg` stored in `session.json`; cross-checked against IMU gravity when carrier is level and static (warn if > 2° off).

### 9.6 Mass

| Item | g | Tag |
|---|---|---|
| Mid-360S | 265 | [DATASHEET] |
| Pi 5 | ~46 | verify |
| Active Cooler + Board (D) + 970 EVO | ~45 | [INFERENCE] |
| Insta360 X4 | ~203 | weigh |
| Buck, INA226, fuses, wiring | ~80 | [INFERENCE] |
| Arca plate (metal) | ~60 | [INFERENCE] |
| Printed structure incl. handle | 350–500 | 🤖 CAD |
| **Head, X4 variant, battery off-head** | **≈1050–1200** | target `head_mass_max_g = 1200` |
| + A4 GNSS (recommended fit) | +75 | limit with A4: `head_mass_max_with_gnss_g = 1275` |
| + on-head V-plate + VB99 SE | +~90 + 595 | → ≈1.75–1.9 kg |
| A5 instead of X4 | +~200 | |

Agent output 🤖: per-module mass, total, COM and inertia in `scanner_base` (input for carrier/arm motor sizing). Static torque for 1.25 kg at reach 0.3 / 0.5 / 0.7 m = 3.7 / 6.1 / 8.6 N·m [GEOMETRY]. Handheld COM target: within 30 mm of grip axis.

### 9.7 Parts list for CAD

| Part | Max bbox (mm) | Key params |
|---|---|---|
| `core_frame` | 200×120×15 | `deck_pattern_mm`, `acc_pad_positions` |
| `lidar_seat` | Ø90 | bolt pattern from Livox STEP |
| `cam_deck_x4` | 80×60×140 | X4 body dims (measured), `x4_port_boot` seat |
| `cam_deck_dual_imx477` | 140×80×70 | CS flange 17.526 mm, `cam_baseline_mm`, `cam_axis_yaw_deg = ±90` |
| `compute_bay` base + lid | 130×95×60 | Pi 58×49 M2.5, Board (D) stack height, vents, gasket groove |
| `handle_grip` L/R | 220×50×45 | grip Ø, button, 3/8"-16 metal insert plate |
| `pitch_hinge_*`, `pitch_wedge_*` | 90×60×60 | §9.5 |
| `carrier_adapter_*` | 150×100×60 | `carrier_bolt_pattern` |
| `gnss_stalk` | 200 tall | `gnss_height_above_lidar_mm ≥ 32` |
| `battery_boot`, `x4_port_boot`, grommets (TPU) | — | §9.8 |

CAD rules 🤖: build123d or CadQuery; import vendor STEPs as reference; export STEP + 3MF; re-import STEP in the same process, assert volume/bbox delta < 0.1 %; assembly interference check; pitch sweep clearance check.

### 9.8 Environmental protection — IPX4-intent (verified by test, not certified)

| Zone | Measure |
|---|---|
| Mid-360S | IP67 class for Mid-360; confirm for S [verify]; connector mated, drip loop |
| `compute_bay` | lid skirt overlap ≥ 8 mm; gasket groove 2.4 × 1.8 mm for 2 mm silicone cord; downward labyrinth vents + hydrophobic mesh; cables exit bottom via PG7 glands / split grommet; ePTFE vent plug. Fallback: sealed bay with aluminium lid heat spreader |
| X4 | body sealed with door closed; USB feed in rain needs `x4_port_boot` |
| `x4_port_boot` (A6) | Insta360 sells IPX4 charging covers for X5 / X4 Air / Ace Pro; none found for X4. Design: TPU saddle gasket in `cam_deck_x4` sealing around the port recess on the flat body wall, 15–25 % compression from cradle clamp; right-angle plug inside; cable exits downward through split grommet. Inputs measured 🔧: `x4_port_recess_w/h/d_mm`, `x4_port_center_from_base_mm`, `x4_body_w/t_mm`, plug overmould. Cradle stays below lens FOV and leaves body faces open for heat. Fallback: internal battery + spares |
| VB99 SE | TPU boot over port face, ports down |
| GNSS | board inside bay or sleeved; antenna IP-rated part |
| A5 | closed housing, O-ring at lens barrel |

Gates: G-ENV-1 (spray 10 min, indicator paper dry), G-ENV-2 (closed bay thermal), G-ENV-3 (X4 boot spray while powered).

### 9.9 Frames / TF
```
carrier_link ─(carrier adapter)→ pitch_joint(pitch_deg) → scanner_base (IF-DATUM)
scanner_base → lidar_link → imu_link (Mid-360 config offset [-0.011,-0.02329,0.04412] m; verify for Mid-360S)
scanner_base → pano_link (x4) | cam0_optical, cam1_optical ; → gnss_arp
```
Nominals generated from CAD into `urdf/scanner.urdf.xacro`; refined by calibration; stored per camera serial.

### 9.10 Quick-release
Arca-Swiss chosen (D7). Alternatives kept for carrier side: 1/4"-20 + ARRI pins (permanent robot mount), NATO, Manfrotto RC2; 3-ball kinematic coupling is the upgrade path if G-MECH-1 fails. GoPro fingers rejected (rotational slop). Re-mount error only affects `carrier_link→scanner_base`.

## 9A. Build target P0 — adjustable rig (current build; overrides §9.4–§9.8 packaging where they conflict)

Purpose: the first build is an **adjustable test rig**, not the final enclosure. Sensor positions, head orientation and tilt are changed by hand between sessions so the layout is chosen by measurement. Environmental sealing is **out of scope for P0**. The integrated, sealed design (sunk X4 socket with perimeter seal at the body section, closed compute bay) is phase P1 and is derived from the winning P0 preset.

### 9A.1 Layout principle (from design review 2026-11-27)
- LiDAR directly above the camera was rejected: it removes a 30–50° half-angle cap around the camera zenith (ceilings, vault frescoes) [GEOMETRY].
- Camera and LiDAR are **offset fore–aft**. The camera stays below the LiDAR's lower FOV edge; the LiDAR then only occludes a patch of the camera view in the direction where it stands.
- Default preset `A_x4_front`: X4 forward (+50 mm from grip axis), LiDAR rear (−30 mm) and higher. Camera zenith fully clear; LiDAR occludes the camera only toward the operator (≈ ±22° azimuth, ≤ 43° elevation) [GEOMETRY]. Fore–aft moments about the grip roughly cancel (203 g × 50 vs 265 g × 30).
- Clearance rule (checked by tool, not by eye): every part of the camera and its carriage must lie below the cone `elevation < −(7° + lidar_local_tilt_deg)` seen from the LiDAR optical centre, plus `fov_margin_mm`. For horizontal offset r the camera top must be ≥ r·tan(7° + tilt) below the optical centre (r = 80 mm, tilt 0 → 9.8 mm).
- Which sensor is in front is **not decided**: the head mounts on `IF-DATUM` in either direction (0° / 180°), lenses stay left/right in both.

### 9A.2 Modules (P0)

| ID | Part | Function | Adjustment |
|---|---|---|---|
| H1 | `head_rail` | Plate ≈160 × 60 × 8 with a 10 mm pin/bolt grid (M4 inserts + Ø3 dowel holes); underside carries the Arca plate with **symmetric** stop/pin pattern | Reversible 0°/180° on `IF-DATUM` (`head_reversed`) |
| H2 | `x4_carriage` | Holds the X4 by its 1/4"-20 thread (metal thumbscrew through a metal washer plate) plus a printed fence against the base for anti-twist. Open: USB, buttons, battery door all accessible | Fore–aft position on grid (`x4_x_mm`, 10 mm steps); height by stackable risers (`x4_riser_mm`, 10 mm steps); yaw 0°/90° (`x4_yaw_deg`: lenses left/right or front/back) |
| H3 | `lidar_mast_seg` ×n | Stackable hollow segments (20 mm each, 2 dowels + 2 bolts per joint), cable inside | Height (`lidar_height_mm`) and fore–aft grid position (`lidar_x_mm`) |
| H4 | `lidar_seat` + `lidar_tilt_wedge_<deg>` | Seat with Livox bolt pattern; optional wedge between mast and seat | LiDAR-only tilt (`lidar_local_tilt_deg` ∈ {0, 10, 20}) in addition to whole-head pitch |
| H5 | `pitch_hinge` (A12-H) | Indexed hinge between `IF-DATUM` and handle | Whole-head pitch 0–45°, 5° steps (`pitch_deg`) |
| G1 | `handle_d_guard_rh` | Grip Ø36 × 125 inside a D-shaped guard (D seen from the front), right-hand version; closed loop for stiffness, back-of-hand rest. Attached **below** the hinge. `handedness` is a mirror parameter | Hand gap `guard_hand_gap_mm` (default 44) |
| G2 | `pi_tray` | Open, vented tray for Pi 5 + Active Cooler + Board (D) + buck + INA226 + fuses on the **outer face of the guard**; fixed (no quick release) | — |
| G3 | `vplate_mount` | Bottom bar of the guard carries the metal V-lock plate; battery hangs underneath or goes to the belt via extension lead | `battery_location` |
| G4 | `carrier_rail_reserve` | Flat pad with 2× 1/4"-20 metal inserts on the guard bottom for a future Arca rail (robot interface) | reserved, not populated |
| — | Cables | LiDAR Ethernet + power and X4 USB cross the hinge with a service loop; external clips on mast/guard (no sealed routing in P0) | — |

Consequences accepted for P0:
- Compute is on the handle, sensors on the head → the unit that goes onto a carrier/robot is the **whole handheld** (head + handle); `IF-DATUM` remains for head reversal, wedges and service.
- Battery under the guard: handheld ≈ 1.83 kg with COM ≈ 14 mm above grip centre; battery on belt: ≈ 1.15 kg with COM ≈ 94 mm above grip centre [INFERENCE → CAD roll-up]. The adjustable hardware (rail, risers, extra fasteners) adds an estimated 80–120 g over an integrated head.
- X4 mounted by its tripod thread: P0 does **not** need the USB-recess measurements; the `x4.port_*` parameters stay `null` until P1.
- Not in P0: gaskets, glands, boots, labyrinth vents, sunk socket (§9.8 deferred).

### 9A.3 Presets and bookkeeping
- A configuration is a named preset in `head_config.presets` (`x4_x_mm`, `x4_riser_mm`, `x4_yaw_deg`, `lidar_x_mm`, `lidar_height_mm`, `lidar_local_tilt_deg`, `head_reversed`, `pitch_deg`).
- Extrinsics are generated from CAD per preset; calibration results are stored per `(camera serial, preset id)` and never reused across presets.
- `session.json` records the preset id; the web UI asks for it at start.
- Grid + dowels give repeatable re-assembly; gate G-MECH-5.

### 9A.4 Configuration validator (🤖 `cad/config_validator.py`)
For every preset, from CAD geometry:
1. LiDAR FOV intrusion: any solid inside −7…+52° (rotated by local tilt) → fail, with offending part and angles.
2. Camera occlusion map: per lens, solid angle hidden by LiDAR, mast, guard, Pi tray, battery, as an equirect mask + summary (zenith cap, forward patch, lower-right patch).
3. Mass, COM (relative to grip centre) and static wrist torque at `pitch_deg`, for battery on/off handle.
4. Reach/collision over the pitch range (cables, guard, battery).
Output: `cad/out/report/preset_<id>.md` + mask PNG.

### 9A.5 Layout experiments

| Preset | Description | Question answered |
|---|---|---|
| `A_x4_front` | X4 +50, LiDAR −30, whole-head pitch | default; camera-first |
| `B_lidar_front` | same hardware, `head_reversed` | cost to camera forward view vs gain for LiDAR (less operator occlusion) |
| `C_lidar_tilt` | as A with `lidar_local_tilt_deg = 20`, `pitch_deg = 0`, X4 lowered to satisfy the clearance rule | commercial-style tilted LiDAR with upright camera |
| `D_lenses_fore_aft` | as A with `x4_yaw_deg = 90` | seam left/right instead of front/back |

Gate G-LAYOUT-1: same route (include a high ceiling) per preset → camera sky/zenith coverage, 3DGS held-out PSNR/LPIPS, LIO drift, share of LiDAR returns on the operator, operator comfort rating. The winner is frozen for P1.

### 9A.6 Double-ended handle and dumbbell presets (rev. 2026-11-27 b — overrides H5, G1–G4 above where they conflict)

**Handle frame.** `handle_frame_rh` = grip + D-guard + Pi tray as one rigid part set, with an identical end interface `IF-END` at the **top and the bottom** (metal Arca plate, symmetric stop/pin pattern, same as `IF-DATUM`). Either end accepts any of:

| Attachment | Use |
|---|---|
| `tilt_mount` (indexed hinge, see below) + `x4_carriage` | camera at that end |
| `tilt_mount` + `lidar_seat` | LiDAR bolted base-to-plate: **upright at the top end, inverted at the bottom end** |
| `tilt_mount` + `drop_cradle` + `lidar_seat` | LiDAR **upright at the bottom end**: rear spine + foot plate carry the LiDAR base below the handle; neck keeps the hand above the FOV (`neck_min_mm` from validator, ≈ 50) |
| `tilt_mount` + `head_rail` | the offset head of §9A.2 (presets A–D) |
| `vplate_adapter` | V-mount battery at that end (only when the end is free) |

**Tilt mount (replaces A12-H numbers).** One part design used at both ends. Range −45…+45°, **7.5° steps** (two staggered dowel rows, 15° pitch each, on R30; M5 pivot + clamp knob). Sign convention: positive = the attached sensor's forward edge goes **down**.

**Dumbbell layout.** Camera at the top end with nothing above it (full sphere clear; the LiDAR is at the camera's nadir behind handle and hand). LiDAR at the bottom end. Mass above the hand is the X4 only (≈ 203 g + carriage).

LiDAR orientation at the bottom end — both give the same forward view, they differ everywhere else [GEOMETRY, sensor FOV −7…+52°]:

| | Upright, tilt +22.5° (forward edge down) | Inverted, tilt −22.5° (forward edge up) |
|---|---|---|
| Forward | −29.5…+29.5° | −29.5…+29.5° |
| Sides (±90° azimuth) | −7…+52° | −52…+7° |
| Rear | +15.5…+74.5° | −74.5…−15.5° |
| Upper limit vs azimuth φ from forward | ≈ 52° − 22.5°·cos φ | ≈ 7° + 22.5°·cos φ |
| Sees | upper walls, ceiling behind and beside the operator | floor and near field all round |
| 3 m ceiling (sensor at 0.85 m) first hit | ahead at 3.8 m; behind almost overhead | ahead at 3.8 m only |
| 25 m vault | reached behind at ≈ 26 m slant range | reached ahead at ≈ 49 m slant range (beyond the 40 m @10 % rating) |
| Mounting | needs `drop_cradle` (LiDAR is held by its base only) | bolts straight to the tilt plate; dome faces down → needs a stand/bumper |
| Self-occlusion to check | hand/forearm enters the rear-upper FOV when tilted; Pi tray lower edge on the guard side | handle bottom is in the blind zone; operator legs at the rear |

Battery with the dumbbell: bottom end is occupied → `battery_location: remote` (belt) for presets E/F. When the LiDAR is at the top end (presets A–D on `head_rail`), the bottom end takes the `vplate_adapter`.

Additional presets:

| Preset | Top end | Bottom end | Question answered |
|---|---|---|---|
| `E_dumbbell_upright` | X4, tilt 0 | LiDAR upright in drop cradle, tilt +22.5° | default: camera sphere clear + ceilings in LiDAR |
| `F_dumbbell_inverted` | X4, tilt 0 | LiDAR inverted, tilt −22.5° | floor/near-field coverage; cost in ceiling geometry and crowd robustness |
| `A`–`D` | `head_rail` on tilt mount | battery | offset layouts of §9A.5 |

Estimated dimensions for E [INFERENCE → validator]: overall ≈ 380–400 mm without battery; LiDAR optical centre ≈ 0.85 m above ground in a relaxed carry.

G-LAYOUT-1 now compares A, B, C, D, E, F. Extra metrics for E/F: room-height recovery error, ceiling point density, LIO health in pedestrian flow, share of returns on the operator.

### 9A.7 First-pass CAD result (2026-11-27, computed only — nothing printed or measured)

Source: `trv_scan_cad/out/report/first_pass_report.md` (CadQuery models + sampling validator; LiDAR optical-centre height provisional at 47 mm above base).

| | F inverted, tilt −22.5° | E upright, tilt +22.5° (as first drawn) |
|---|---|---|
| Overall height | 419.6 mm | 437.6 mm |
| Mass, battery on belt | ≈ 1.13 kg | ≈ 1.18 kg |
| COM vs grip centre (x, y, z) | +6, −17, −17 mm | −10, −16, −28 mm |
| LiDAR FOV blocked by the rig | **0 %** | **≈ 44 %** of the FOV band (tilt rocker 17.6 %, cradle 22.8 %, Pi 2 %, hand 0.7 %) |
| Camera: highest elevation at which any rig part is visible | −61° (right lens, Pi stack), −69° (left) | same |

Findings:
- The earlier height estimate for E (380–400 mm) was wrong; the two-part tilt mount is 52 mm tall and the raised X4 carriage 30 mm.
- **E fails as drawn.** With the LiDAR upright below the handle, the tilt mount and the cradle's top plate sit inside the LiDAR's upper FOV. Lengthening the neck to 45 mm clears the tilt mount but costs height (≈ 471 mm) and the 44 mm-wide rear spine still blocks ≈ 11 %. E needs a redesign before it is worth building: blade-shaped spine (edge-on, ≈ 12 mm wide → ≈ 4 %), compact tilt mount, or the tilt pivot placed under the LiDAR.
- **F passes cleanly** and is the simplest mechanically, so F is the first build (`active: F_dumbbell_inverted`).
- F and ceilings: the tilt range covers it. At tilt −45° the inverted LiDAR's forward view is −7…+52° (rear −97…−38°), i.e. a 25 m vault is reached ahead at ≈ 32 m slant range instead of 49 m at −22.5°. Tilt is therefore a per-site setting (−22.5° general, −45° for tall interiors) [GEOMETRY; range performance BENCH].
- Camera sphere is clear above −60° in both presets.
- Open mechanical items from this pass: tilt mount is tall (52 mm) and should be compacted; handle frame is one 60 × 92 × 145 mm body and needs a print split; Pi tray is a placeholder until the stack is measured; Livox hole pattern lives on a 70 × 70 × 3 mm aluminium adapter plate (also the thermal path the Livox manual asks for), to be drilled from the Livox drawing.

## 10. Software

### 10.1 Workspaces

| Workspace | Contents | Licence | Isolation |
|---|---|---|---|
| `ws_livox` | Livox-SDK2 + livox_ros_driver2 | MIT | own overlay; `xfer_format` per launch (1 CustomMsg; 0/2 PointCloud2) |
| `ws_cam` | RPi libcamera fork + camera_ros (A5 only) | LGPL-2.1 (verify) | dynamic link |
| `ws_trv` | `trv_msgs`, `trv_pano`, `trv_recorder`, `trv_power`, `trv_gnss`, `trv_webui`, `trv_coach`, `trv_calib_tools` | Apache-2.0 | core |
| `ws_gpl` | FAST-LIVO2, FAST-LIO2 | GPL-2.0 | separate process, topics only |
| `ws_nav` (robot) | Nav2 (+STVL, LGPL-2.1 unmodified plugin) | — | robot host |

### 10.2 Recording profiles (MCAP, `zstd_fast`, 4 GiB splits)

| Profile | Content | MB/s | GB/h |
|---|---|---|---|
| R0 (default with `x4`) | LiDAR + IMU + GNSS (+raw) + health + coach/guide events + keyframes ≤1 Hz (~0.3 MB each, if a live source exists) | ~4.3 | ~16 |
| R1 | R0 + 2× IMX477 2028×1520 JPEG @10 fps | ~20 | ~72 |
| R2 | R0 + 2× IMX477 4056×3040 JPEG @3 fps | ~22 | ~80 |

[INFERENCE]. Raw 12-bit dual full-res (~370 MB/s) not viable [GEOMETRY]. 1 TB ≈ 60 h R0 / 12 h R1–R2. X4 footage stays on X4 microSD; `session.json` links file names.

Topics: `/livox/lidar`, `/livox/imu`, `/pano/x4/status`, `/cam{0,1}/image/compressed|camera_info|meta`, `/gnss/fix|status|raw`, `/time_reference`, `/tf_static`, `/scanner/health`, `/power/state`, `/coach/hint`, `/coach/events`, `/pano/keyframe/compressed`, `/guide/event`.

**Keyframes.** `/pano/keyframe/compressed` = downscaled JPEG (long side ≤ `keyframe_max_px`), ≤ `keyframe_hz` (default 1 Hz), stamped on the Pi clock. Consumers: web-UI thumbnails, brain-side functions (guide visual trigger, person tracking), offline annotation. Source = whichever `PanoramaSource` can deliver live frames:
- `dual_imx477`: always available.
- `x4`: **not established** that the X4 delivers a live stream (UVC or SDK preview) while recording 8K internally; UVC webcam mode may be exclusive with internal recording [BENCH G-CAM-5]. If it cannot: (a) keyframes are extracted offline from `.insv` (no live consumers in handheld mode), or (b) add a small CSI camera as `KeyframeSource` (one cable, no PCB). Choice stays open.

### 10.3 Scanner ↔ robot contract

| Topic | Type | Rate | QoS |
|---|---|---|---|
| `/scanner/points` | PointCloud2 (x,y,z,intensity,t) in `lidar_link` | 10 Hz | best_effort, depth 2 |
| `/livox/imu` | Imu | ~200 Hz | best_effort |
| `/odom_lio` (host) | Odometry | 10–50 Hz | reliable |
| `/gnss/fix`, `/gnss/status` | NavSatFix, GnssStatus | 1–10 Hz | reliable |
| `/scanner/cmd` | `trv_msgs/srv/Record` | — | service |

Middleware: rmw_zenoh over Wi-Fi/multi-host, or CycloneDDS unicast on wired LAN (EPL-2.0, accepted). Link options: E-1 Wi-Fi only (G-NET-1); E-2 USB-C PD + USB3-GbE (baseline); E-3 small GbE switch (host receives Livox UDP directly); E-4 host-direct Livox with Pi mirroring.

### 10.4 `trv_pano` — `PanoramaSource` (headless)

```python
class PanoramaSource(ABC):
    def configure(self, cfg: dict) -> None: ...
    def start(self) -> None: ...
    def stop(self) -> None: ...
    def frames(self) -> Iterator["PanoFrame"]: ...
    def camera_models(self) -> list["CameraModelSpec"]: ...
    def health(self) -> "SourceHealth": ...

@dataclass
class PanoFrame:
    stamp_ns: int; cam_id: str; encoding: str; data: bytes
    exposure_us: int; analog_gain: float; sensor_ts_ns: int; seq: int

@dataclass
class CameraModelSpec:
    model: str  # kannala_brandt | double_sphere | ocam | equirect
    width: int; height: int; params: list[float]
    valid_mask_path: str | None; serial: str
```
Optional capability on a source: `keyframes() -> Iterator[PanoFrame]` (low-rate, downscaled); `trv_pano` publishes `/pano/keyframe/compressed` from the first source that offers it, else from a `KeyframeSource` (small CSI camera) if configured.

Implementations: `Insta360UvcSource`, `Insta360SdkSource` (optional proprietary package), `InsvFileSource` (offline, gyro-aligned), `DualFisheyeCsiSource`, `BagReplaySource`. No EGL/GL/Qt sinks.

### 10.5 Recorder
States `IDLE → PREFLIGHT → RECORDING → FINALIZING → IDLE`, `FAULT` from any. Preflight: disk ≥ 20 GB, PTP |offset| < 50 µs, LiDAR packets OK, pano source OK. `session.json`: params hash, git SHAs, calib IDs, `pitch_deg`, `carrier`, `cam_variant`, `gnss_enabled`, tier histogram. systemd units: `ptp4l@eth0`, `phc2sys`, `chrony`, `gpsd`, `trv-livox`, `trv-pano`, `trv-recorder`, `trv-coach`, `trv-webui`.

### 10.6 `trv_coach`

Levels: L0 IMU + health (always); L1 poses from lightweight LIO on Pi, 5–10 Hz downsampled (if G-CPU-1 passes; else poses from robot host when docked); L2 sparse voxel map + view statistics (≤1 core, ≤1 GB, `coach_voxel_m`).

| Code | Lvl | Logic | Prompt |
|---|---|---|---|
| `MOTION_FAST_ROT` | L0 | ‖ω‖ > blur_budget_px / (px_per_deg · t_exp) | slow rotation |
| `MOTION_SHOCK` | L0 | accel/jerk spike | impact, check mount |
| `MOTION_FAST_WALK` | L1 | speed > `v_max_mps` | slow down |
| `LIO_DEGENERATE` | L1 | registration Hessian min-eigenvalue / inlier ratio low | include structure |
| `LOOP_OPEN` | L1 | path since last revisit > `loop_max_m` | revisit earlier area |
| `GEOM_HOLE` | L2 | low-density surface voxels / frontier clusters | step N m toward bearing θ |
| `VIEW_SPARSE` | L2 | per surface voxel < 3 view-direction bins, grazing > 70°, or range > `view_max_range_m` | orbit / get closer |
| `OCCLUDED_BY_OPERATOR` | L2 | persistent near returns in fixed body sector | raise scanner |
| `EXPOSURE_BAD` | L0 | clipped fraction (IMX path) | exposure |
| health | L0 | sync, disk, temp, battery, GNSS tier | status |

Blur check [GEOMETRY]: X4 at 1/100 s, 30°/s → 6.4 px; at 1/1000 s → 0.6 px.
Interfaces: `/coach/hint` (`CoachHint{stamp, severity, code, bearing_deg, distance_m, text}`), `/coach/coverage_grid` (BEV 0.2 m), `/coach/events` (recorded; used offline to mask blurred frames, weight factors, list holes). Hints rate-limited (≥5 s between voice prompts, priority queue). Libraries: Bonxai or OpenVDB (MPL-2.0, to be confirmed by `agpl-auditor`); LIO from permissive shortlist. No GPL in `trv_coach`.

### 10.6.1 `trv_guide_lite` (Pi side of the guide layer)

Runs in handheld mode without any brain. Compute is negligible (distance tests against a local database).

| Function | Logic | Output |
|---|---|---|
| POI proximity | `/gnss/fix` (tier ≥ T3) vs `config/guide/poi_<region>.sqlite`; trigger inside `poi_trigger_radius_m`, once per POI per session | `GuideEvent{kind: POI}` + voice: title, bearing, distance |
| Avoid-area | same DB, `avoid` flag or user-marked polygons; warn at `avoid_warn_radius_m`, repeat on entry | `GuideEvent{kind: AVOID}` + voice warning |
| Bookmark | button / web UI "mark this" | `GuideEvent{kind: USER}` with pose + nearest keyframe |

- `/guide/event` — `trv_msgs/GuideEvent{stamp, kind: POI|VISUAL|AVOID|USER, title, bearing_deg, distance_m, score, source_uri, text}`; recorded in the bag as scene annotations.
- POI database is built before a trip by a script (🤖) from open data extracts for the region; licences recorded by `agpl-auditor`. Every entry keeps its `source_uri`.
- Text spoken on the Pi is the stored title/summary only; no generated narration on the Pi. Visual interest detection and narration belong to the brain/cloud (see `trv_bot_brain_addendum_v1.1.md` §5) and publish on the same topic.
- Bearing is relative to walking direction (course over ground from GNSS, or LIO yaw when coach L1 is active).

### 10.7 Web UI and feedback
FastAPI + rclpy; static page on Pi AP. Shows start/stop, profile, disk h:mm, battery V/W, GNSS tier, PTP offset, sensor rates, thermals, minimap with arrow + coverage heat. **Voice prompts** via browser speech synthesis (phone/earbud), one shared queue with priority health/fault > coach > guide. Buzzer: 3 tone codes (info/warn/fault). One dim steady LED in rear blind wedge. No vibration motor on head (shares rigid body with LiDAR IMU).

### 10.8 Calibration

| Item | Tool | Note |
|---|---|---|
| X4 | equirect model, or per-lens from `.insv` | per unit |
| Fisheye 280° | Kalibr (BSD-3) DS/EUCM, basalt (BSD-3), OCam-style | RMS ≤ 0.5 px (G-CAM-2) |
| LiDAR–camera | direct_visual_lidar_calibration (`xfer_format: 0`) | SuperGlue disabled |
| LiDAR–IMU | factory offset + online estimation | |
| Time offset X4 | gyro cross-correlation + drift fit | G-CAM-1 |
| Carrier TF | CAD nominal + `pitch_deg`; hand-eye optional | G-MECH-1/3 |

### 10.9 Offline pipeline (`trv_offline`, workstation)
1. Bag → trajectory: GLIM offline + PPK GNSS factors (tier-weighted). 2. X4 `.insv` → frames, time-aligned. 3. Coloured cloud: z-buffer projection (own code). 4. Mesh: Open3D Poisson + mvs-texturing. 5. 3DGS dataset: COLMAP-format cameras/images/points3D + per-frame LiDAR depth; drop frames flagged by `/coach/events`. 6. Train: gsplat 3DGUT. 7. Optional offline VGGT experiments.

## 11. Gates

| Gate | Test | Pass |
|---|---|---|
| G-SW-1 | (A5 only) dual IMX477 on Ubuntu + RPi libcamera fork, 30 min + reboot | stable → 9a, else 9b |
| G-SYNC-1 | ptp4l HW-ts on eth0 → Mid-360S | synced, offset < 10 µs RMS |
| G-SYNC-2 | (A5) XVS dual sync | frame-start Δ < 100 µs |
| G-STO-1 | 970 EVO on Board (D), 60 MB/s × 2 h, Gen2, aux 5 V | 0 errors, < 70 °C |
| G-CPU-1 | R0/R1 recording + Pi LIO + coach L2 | CPU < 70 %, SoC < 80 °C, no LiDAR drops |
| G-PWR-1 | runtime per config | ≥ 2 h must; ≥ 4 h target (R0) |
| G-PWR-2 | USB-C PD plug/unplug while recording | Pi rail ≥ 4.9 V |
| G-CAM-1 | X4 gyro ↔ Livox IMU alignment over 2 h | residual ≤ 3 ms |
| G-CAM-2 | (A5) image circle, focus, intrinsics | on sensor; RMS ≤ 0.5 px |
| G-CAM-3 | same route 3DGS: X4 vs A5 | PSNR/LPIPS → informs D4 |
| G-CAM-4 | X4 8K on USB power 2 h | no thermal stop |
| G-CAM-5 | X4 live frames (UVC or SDK preview) while recording 8K internally | ≥1 fps usable frames without stopping or degrading the recording; else choose offline keyframes or CSI `KeyframeSource` |
| G-GNSS-1 | tier transitions out→in→out | flags correct |
| G-GNSS-2 | PPK of 20-min walk vs LIO | fix ≥ 80 % open sky; ≤ 5 cm residual |
| G-GNSS-3 | UM980 HAS convergence at known point | record time-to-0.3 m, σ |
| G-MECH-1 | Arca re-mount ×20 | ≤ 1 mm / 0.2° (2σ) |
| G-MECH-2 | tap test / IMU spectrum | no resonance < 150 Hz [INFERENCE threshold] |
| G-MECH-3 | A12-H detent re-seat ×20 | ≤ 0.2° |
| G-MECH-4 | pitch trial 0–30° walking | choose `pitch_deg` (floor hit distance, ceiling coverage, comfort) |
| G-ENV-1/2/3 | spray; closed-bay thermal; X4 boot spray | dry; SoC < 80 °C, NVMe < 70 °C; dry |
| G-NET-1 | 10 Hz cloud over Wi-Fi + zenoh | < 5 % drops, latency < 150 ms |
| G-COACH-1 | live vs offline-detected holes | ≥ 80 % flagged live |
| G-GUIDE-1 | city walk with prepared POI DB | triggers at configured radius; avoid warnings before entry; no trigger without fix |
| G-STAB-1 | indoor sharp-frame ratio / PSNR with vs without smoothing | decides A8 |
| G-LAYOUT-1 | presets A–D on the same route incl. high ceiling | choose preset for P1 (§9A.5 metrics) |
| G-MECH-5 | re-assemble a preset ×10 (grid + dowels), re-measure LiDAR–camera extrinsic | ≤ 0.5 mm / 0.2° spread; else recalibrate after every change |

Settled without test: electrical ratings, FOV/blind geometry, angular sampling, raw data rates, voltage drop, A1 bbox limits, peak power margin.

## 12. BOM (additional purchases)

| Item | Qty | Priority |
|---|---|---|
| Mid-360S 1-to-3 splitter (if not in kit) | 1 | must |
| 12→5.1 V ≥5 A buck with USB-C out; INA226; blade fuses + holders; Wago 221; rocker switch; locking inline DC pair | set | must |
| D-Tap leads: 0.3 m + coiled 1.5 m | 2 | must |
| Pi 5 Active Cooler, RTC battery | 1 each | must |
| Arca plate + clamp ×2 (handle, carrier) with stop; metal V-lock plate; belt V-plate clip | set | must |
| USB3-GbE adapter; right-angle USB-C cables | 1 / 2 | Mode B/C |
| X4 spare batteries | 2 | recommended |
| Piezo buzzer, LED + resistor, Ø3 steel dowels, M5 knob, 2 mm silicone cord, PG7 glands, hydrophobic mesh, ePTFE vent | set | must |
| PETG-CF / PETG / TPU 95A; M3, M2.5 heat-set inserts; screws | — | must |
| UM980 USB board + all-band helical antenna + SMA pigtail | 1 | A4 — recommended |
| Small CSI camera + 22-pin FFC (only if G-CAM-5 fails and live keyframes are wanted) | 1 | conditional |
| Monopod stub + belt cup | 1 | A3 |
| 22→15-pin FFC ×2 | 2 | A5 only |
| Second Insta360 X4, 4 TB SSD | 0 | not needed |

Taiwan sourcing not verified.

## 13. Open items (do not block agent start)
1. X4 caliper measurements and component weights → runbook checkpoint CP-0.
2. D4 camera decision → after G-CAM-1/3/4.
3. `pitch_deg` → after G-MECH-4.
4. Carrier details (robot plate / arm flange, payload) → after mass roll-up.
5. Confirm Mid-360S specifics: IP rating, IMU offset, range at 10 % reflectivity (38 vs 40 m in sources).
6. Layout preset and front/rear order → G-LAYOUT-1. P1 sealing concept (sunk socket + perimeter seal) needs the X4 port height only as a yes/no (port below seal line).
7. Robot interface on the guard bottom (Arca rail vs V-lock) → trv_bot thread.
8. Live keyframes with `x4` → G-CAM-5 (affects web-UI thumbnails and any live visual function in handheld mode).
9. Licence verification of unverified repos (LIV_handhold, livo-handheld, insta360_ros_driver, Bonxai/OpenVDB) by `agpl-auditor`.

## 14. Key sources
- Livox Mid-360S manual / `livox_ros_driver2` (github.com/Livox-SDK/livox_ros_driver2)
- Raspberry Pi docs: HQ Camera synchronous captures; Pi 5 power/PCIe (raspberrypi.com/documentation)
- Waveshare PCIe TO M.2 Board (D) product page (waveshare.com)
- SmallRig VB99 SE 4608 spec sheets (jbhifi.com.au, focusnordic.com, vistek.ca)
- Entaniya M12 280 product page (products.entaniya.co.jp)
- Insta360 X4 manual, CameraSDK-Cpp (github.com/Insta360Develop/CameraSDK-Cpp); Insta360 All-Weather USB Charging Cover (X5 / X4 Air) store pages
- GLIO2 paper arXiv 2610.12411 (FAST-LIO2 Mid-360 timing on Orin NX); arXiv 2508.06968 (>180° fisheye 3DGS)
- gsplat docs (docs.gsplat.studio); GLIM (github.com/koide3/glim); rko_lio (github.com/PRBonn/rko_lio); mandeye_controller (github.com/JanuszBedkowski/mandeye_controller)
- SHARE SLAM S20 manual (epotronic.com); XGRIDS Lixel K1 / L2 Pro pages (xgrids.com)
- SparkFun "What is E6 HAS?" and community HAS reports (UM980 / LG290P); u-blox PointPerfect Global; Point One Polaris coverage
