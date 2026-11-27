# trv_bot Brain, Autonomy Baseline and Guide Layer — Addendum v1.1

> Extends `trv_scan_spec_v1.0.md`. Scope: what runs where (scanner Pi / trv_bot brain / off-robot), the robot's autonomy and safety baseline, brain-host selection, the `trv_guide` layer, and ROCm migration.
> Tags: [DATASHEET] / [GEOMETRY] / [INFERENCE] / [BENCH]. 🤖 agent-unattended, 🔧 physical checkpoint.
> trv_bot chassis/drive design remains out of scope; this document only states **requirements on it**.

## 1. Agreed positions (2026-11-25)

| # | Position | Status |
|---|---|---|
| P1 | Handheld scanner: its job is complete raw capture for 3DGS + mesh. Assist functions run on the Pi when the Pi can carry them. | AGREED |
| P2 | trv_bot baseline = motion control **+ continuous self-localization (SLAM-class awareness of where it is)**. Self-localization is a safety function, not an optional feature. Remaining compute is headroom for functions to be discovered by travelling. | AGREED (revised) |
| P3 | Brain = AMD x86 handheld (detachable, carry-on). Intel excluded. Jetson is a later swappable option, not a premise. | AGREED |
| P4 | Undefined "interesting" functions are not specified now; their interfaces (keyframes, position, voice out, event log) are reserved now. | AGREED |

"Compute" in this project means usable output of the whole ecosystem (drivers, frameworks, ported models), not TFLOPS.

## 2. Autonomy layers and where they run

| Layer | Function | Inputs | Runs on | Needed for baseline |
|---|---|---|---|---|
| L-S | Reactive safety: stop on near-field obstacle, cliff, bumper, watchdog loss | near-field ToF/ultrasonic, cliff sensors, bumper | drive MCU / low-level controller, **independent of brain and of SLAM** | yes |
| L-F | Follow: where is the owner | UWB (+ vision tracking later) | Pi or brain | yes |
| L-A | Local avoidance: local costmap from `/scanner/points` | LiDAR cloud, odometry | brain (Pi in leash mode) | yes |
| L-L | Self-localization: LIO always on; map + relocalization when a map exists | LiDAR + IMU (+ wheel odom, + GNSS tier) | brain | **yes (P2)** |
| L-M | Mapping / global planning | L-L output | brain; refinement offline | optional live |
| L-G | Guide and other "interesting" functions (§5) | keyframes, GNSS, POI DB | brain + network | no |
| L-X | Heavy / CUDA-bound models | recorded data | off-robot (workstation, eGPU at rest, future Jetson cartridge) | no |

Rationale for L-L in the baseline: without a pose estimate the robot cannot respect keep-out areas, cannot tell a corridor from a road edge, and cannot know that it is lost. LIO cost on the brain is small (FAST-LIVO2 30 ms/frame on i7-10700K [DATASHEET, paper]; LIO-only is lighter), so P2 does not consume the headroom.

Localization alone is not sufficient for safety. Two items are settled by geometry and need hardware on trv_bot:
- **Near-field blind zone** [GEOMETRY]: Mid-360S cannot see the floor closer than h/tan(7°+pitch). L-S needs its own near-field sensors.
- **Negative obstacles** (stairs down, kerbs, platform edges) [GEOMETRY]: invisible to an upright/forward-pitched LiDAR until late. Downward-looking cliff sensors at the leading edge are required.

## 3. Operating modes and safe states

| Mode | Condition | Behaviour (defaults [INFERENCE], tune at gates) |
|---|---|---|
| `FULL` | brain connected, L-L healthy | `v_max = 1.4 m/s`, normal follow distance |
| `DEGRADED` | `LIO_DEGENERATE`, localization covariance above threshold, brain latency p99 over budget, or GNSS/geofence uncertain near a keep-out | `v_max = 0.6 m/s`, larger standoff, voice notice |
| `LEASH` | brain absent; Pi only (L-S + L-F + reactive L-A, no verified L-L) | `v_max = 0.5 m/s`, follow distance ≤ 1.5 m, no autonomous path planning |
| `STOP` | L-S trigger, sensor fault, watchdog timeout, localization lost > `t_lost_s` (default 2 s), tilt/lift detected | motors disabled, audible alert; manual release |

Rules:
- Mode can only be raised by a healthy-state check, lowered by any single fault.
- "Knowing it is lost" is part of self-localization: L-L publishes `trv_msgs/LocalizationHealth{state, cov_trace, degenerate, age_s}`; mode logic consumes it.
- Keep-out sources: cliff/near-field (L-S), costmap lethal cells (L-A), geofences from `trv_guide` avoid-areas and user marks (L-L + L-G).
- Pi-side LIO is unverified (G-CPU-1). Until it passes, `LEASH` assumes no pose.
- No certification is claimed; these are design intents verified by the gates in §7.

### 3.1 Human override — emergency stop (AGREED 2026-11-25)

Principle: stopping the robot must never depend on the robot's or an AI's own judgement. A human-operated stop path exists outside all software in §2.

| Element | Requirement |
|---|---|
| On-robot E-stop button | Red latching button, reachable and visible to **bystanders**, not only the owner. Acts in hardware on the motor power/enable line; no brain, Pi or ROS process in the path. |
| Remote stop | Owner-carried signal (candidate: button on the UWB tag or a dedicated fob). |
| Fail-safe polarity | Run-permit is an actively held signal (heartbeat). Loss of heartbeat, out-of-range, dead tag battery, or cable break = stop. Never "send a message to stop". |
| Leash limit | Owner–robot distance above `leash_max_m` or tag not seen for `t_tag_lost_s` → stop (covers "walked away / lost"). |
| Stop behaviour on slopes | Power removal alone can let the robot roll on a ramp. Drive must hold when unpowered (normally-engaged brake or non-backdrivable gearing), or use a controlled stop followed by power removal. To be chosen with the drive design [BENCH G-SAFE-5]. |
| Release | Manual, at the robot, by a person. No remote or automatic re-arm. |
| Software view | E-stop state is published (`/safety/estop`) and recorded; software may request a stop but cannot override or clear one. |

Other safety mechanisms (speed/mass energy limits, bumper force, lights/sound to signal intent, behaviour around children/animals, who may command the robot) are **open for discussion** and not specified here.

## 4. Brain host

### 4.1 Why a detachable x86 handheld
- Airline rule [DATASHEET, IATA/FAA guidance]: smart baggage is accepted as checked baggage only with the lithium battery removed and carried in the cabin; installed-battery exception limited to 2.7 Wh; spare batteries never in checked baggage. → Drive battery, VB99 SE and the brain leave the suitcase together; detachability is required anyway.
- Handheld = finished enclosure, cooling, battery (acts as UPS), screen and controls (teleop, debug). Jetson dev-kit carriers need custom enclosure/mount work to survive transport; kept as a later cartridge option.

### 4.2 Selection criteria (ordered)
1. **RAM ≥ 32 GB** (soldered; iGPU shares it; only non-upgradable limit for VLM size). 16 GB excluded.
2. AMD APU with ROCm-validated iGPU. ROCm 10.2 (2026-11-18) lists validated gfx1103 (Radeon 700M family, incl. 780M) support across HIP, PyTorch, vLLM on Linux [DATASHEET].
3. USB4 or OCuLink (eGPU at rest, fast link to scanner).
4. Linux (Ubuntu 24.04 + Jazzy) hardware support confirmed for the exact model (Wi-Fi, suspend, fan control) [BENCH].
5. Battery removable or device carried in cabin; sustained power mode selectable (15–30 W class preferred on robot power).

| Candidate class | Note |
|---|---|
| Ryzen 7 8840U handheld, 32 GB | Baseline candidate. Classical SLAM not the limit; shared CPU/iGPU power cap is (G-HOST-1). |
| Ryzen AI Max (Strix Halo) handheld, e.g. GPD Win 5, 32/64/128 GB, external battery | Headroom option; 55–75 W nominal range, can be lowered; robot power budget must be recomputed. From ~US$1,450 [DATASHEET, press]. |
| Jetson Orin (AGX / Nano) | Deferred; only if an on-robot, real-time, CUDA-bound function is identified. |
| Intel | Excluded (user decision). |

### 4.3 Buy-after-measure
- Record bags with the scanner first (station, mall, open plaza with crowd).
- Qualify a host by replaying at 1× with workload sets: W1 LIO; W2 + Nav2 local costmap; W3 + person tracking; W4 + VLM keyframes at 0.2–0.5 Hz.
- A borrowed laptop with the same APU is a valid proxy for W1–W4 before purchase.

## 5. `trv_guide` (L-G) — reserved interfaces

Purpose: while wandering without preparation, notice things worth attention and say why; warn about places to avoid; make the noticed things well captured.

| Function | Mechanism | Compute | Network |
|---|---|---|---|
| POI proximity ("a place with a story") | GNSS tier ≥ T3 + offline POI extract (e.g. OpenStreetMap / Wikidata dumps per trip region) → distance/bearing trigger | negligible (Pi-capable) | none in field |
| Avoid-areas | same DB with `avoid` flag + user marks → voice warning; on trv_bot becomes a geofence (mode `DEGRADED` near, keep-out inside) | negligible | none |
| Visual interest trigger | small VLM on keyframes (0.1–1 Hz): "is this distinctive / of an era?" → score + short tag | brain iGPU; Pi cannot carry it [INFERENCE] | none |
| Narration | retrieval over POI text + larger model | cloud/phone when online; queued when offline | optional |
| Capture coupling | interest event → `trv_coach` hint "orbit this object" → better 3DGS coverage of the interesting thing | — | — |

Interfaces (reserved now):
- In: `/gnss/fix`, `/gnss/status`, `/pano/keyframe/compressed` (1 Hz max, downscaled), `/odom_lio`.
- Out: `/guide/event` — `trv_msgs/GuideEvent{stamp, kind: POI|VISUAL|AVOID, title, bearing_deg, distance_m, score, source_uri, text}`; recorded in the bag as scene annotations for post-processing.
- Voice through the existing web-UI speech channel (shared priority queue with `trv_coach`; safety > coach > guide).
- `config/guide/poi_<region>.sqlite` prepared before a trip (🤖 script).

Rules: narration must be grounded in retrieved sources and carry `source_uri`; un-sourced model text is labelled as a guess. POI data licences recorded by `agpl-auditor` (ODbL / CC0 expected).

Handheld-only mode: POI proximity + avoid warnings run on the Pi; visual trigger is deferred to the brain or done on recorded keyframes afterwards.

## 6. ROCm migration tiers

| Tier | Case | Effort | Verification |
|---|---|---|---|
| M1 | Pure PyTorch model | usually none: ROCm PyTorch is upstreamed and uses the `cuda` device API | run + compare outputs vs CPU reference |
| M2 | Model with custom CUDA extensions (`.cu` ops) | port with HIPIFY, rebuild; per-extension fixes | unit tests per op vs CPU reference |
| M3 | TensorRT engines, NVIDIA-only libraries | no equivalent → replace implementation (ONNX Runtime / MIGraphX / Vulkan back-ends) or move to L-X | re-validate accuracy |

- Agent can do code changes and read build errors 🤖; every tier needs execution on the real AMD device 🔧 (no AMD GPU in the agent sandbox).
- Known caution: a 2026 llama.cpp report shows vision output on a 780M Vulkan back-end differing from CUDA for some images → always compare against a CPU reference on a fixed image set (G-ROCM-1).

## 7. New gates

| Gate | Test | Pass |
|---|---|---|
| G-SAFE-1 | Reactive stop with brain unplugged / process killed | stop within `d_stop` at `v_max` of each mode; no dependence on brain |
| G-SAFE-2 | Cliff/stairs-down and kerb approach at each mode speed | stop before edge, 20/20 |
| G-SAFE-3 | Induce localization loss (cover LiDAR, featureless area) | `LocalizationHealth` flags within 1 s; mode drops; `STOP` after `t_lost_s` |
| G-SAFE-4 | Dense pedestrian flow (recorded bag + live) | no contact; minimum clearance logged; LIO stays healthy or mode degrades correctly |
| G-SAFE-5 | E-stop (button, remote, heartbeat loss, leash limit) at `v_max`, flat and on a ramp, with brain and Pi powered off | stops and holds in every case; cannot be cleared by software |
| G-HOST-1 | W1–W4 concurrent, 30 min, robot power mode | LIO p99 < 80 ms, no drops, no thermal throttle |
| G-HOST-2 | Person tracking + small VLM on iGPU | fps and latency recorded; outputs match CPU reference |
| G-ROCM-1 | Fixed image/text set, ROCm vs CPU | identical within tolerance |
| G-UWB-1 | UWB range/bearing bias in crowd (body blocking) | bias and dropout statistics → decide vision fusion |
| G-GUIDE-1 | City walk: POI triggers and avoid warnings | correct trigger distance; zero un-sourced narration presented as fact |
| G-LIO-CROWD | Open plaza + dense crowd bag through LIO candidates | drift vs loop closure; informs L-L choice (LIO vs LIVO vs VI) |

## 8. Requirements passed to trv_bot design (out of scope here)
- Removable drive battery (airline rule); brain and scanner detach without tools.
- Low-level controller with watchdog implementing L-S independently.
- Hardware E-stop chain per §3.1 (button + held run-permit signal), acting on motor power/enable; drive holds position when unpowered.
- Near-field ring sensing + leading-edge cliff sensors + bumper.
- Wheel odometry published to the brain.
- UWB anchors (baseline limited by suitcase width → bearing precision is a measured quantity, G-UWB-1).
- Single-cable brain link (USB4/USB-C: power + Ethernet) and one cable to the scanner.
- Mass input from scanner: head ≈ 1.05–1.2 kg, COM/inertia from CAD report.

## 9. Open (by design)
- Which "interesting" functions exist beyond §5 — to be learned from trips.
- L-L algorithm family (LIO / LIVO / VI) — after G-LIO-CROWD.
- Brain model — after G-HOST-1/2 on a proxy machine.
- Jetson cartridge — only if a real-time CUDA-bound on-robot function appears.
