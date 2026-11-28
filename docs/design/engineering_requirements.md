# Engineering requirements (system level)

Scope: the mechanical behaviour that decides data quality — whether the sensors **move relative to
each other or to their calibration**, not only whether they can see. Numbers are estimates
[INFERENCE] reproduced by `tools/eng_calcs.py` (tests in `hardware/tests/test_eng_calcs.py`) unless
tagged otherwise. Verification never relies on the owner measuring with precision (see §6).

## 1. Loops: keep metrology and handling apart

| Loop | Contains | Rule |
|---|---|---|
| **Metrology loop** | LiDAR ↔ datum plate ↔ spine/rails ↔ camera seat ↔ camera | Metal or closed-section only. No printed part, elastomer, hinge or snap inside this loop. |
| **Handling loop** | grip, guard, shells, covers, compute tray, battery foot | Printed. May flex, creep and be re-printed without touching calibration. |
| **Carrier interface** | one joint between the metrology loop and whatever carries it (hand grip, robot) | The only place adjustment (tilt) and vibration isolation are allowed. |

- ER-01 The LiDAR-to-camera load path SHALL consist only of metal parts (aluminium plate, metal or
  carbon tubes/rods, metal clamps and fasteners) plus the sensors' own housings.
- ER-02 Printed parts SHALL attach to the metrology loop at **three** contact pads per interface
  (raised bosses), never by full-face contact, so an uneven printed face cannot bend the loop.
- ER-03 Every preloaded bolt that passes through plastic SHALL carry its preload metal-to-metal
  (compression limiter / spacer sleeve + washer). Printed PETG loses clamp force by creep
  [DATASHEET: published PETG bolted-joint creep study].
- ER-04 Tilt adjustment SHALL rotate the whole metrology loop as one body (LiDAR and camera
  together). A LiDAR-only tilt, if tested, is a separate preset with its own calibration.

## 2. Extrinsic stability budget (LiDAR ↔ camera)

- Sensitivity [GEOMETRY]: the X4 samples ≈ 21.3 px/deg at 8K. 0.05° ≈ 1.07 px. Across a 60 mm
  mounting base 0.05° corresponds to ≈ 52 µm of differential height.
- A **constant** misalignment is harmless: calibration absorbs it. The budget applies to **change
  after calibration**.

| Contributor to change | Mechanism | Design answer |
|---|---|---|
| Re-seating the camera (daily: battery, card) | single 1/4"-20 screw lets it yaw and rock | ER-05 kinematic seat |
| Re-assembly of a preset | clearance in holes | 2 dowel pins per interface in the metrology loop |
| Bolt torque on uneven faces | elastic distortion | ER-02 three-pad contact; metal faces |
| Creep | plastic under preload | ER-03 |
| Temperature (sun) | PETG grows ≈ 0.19 mm per 100 mm per 30 K vs ≈ 0.07 mm for aluminium | ER-01 single-material loop |
| Shock | slip at friction joints | dowels carry shear, bolts only clamp |

- ER-05 The camera seat SHALL be kinematic: a base plane (3 points), a two-point side fence and one
  end stop, with the thumbscrew (and a compliant pad opposite the fence) pushing the camera onto
  all six contacts. Target: re-seat repeatability ≤ 0.05° [BENCH G-EXT-1, by software, §6].
- ER-06 Total extrinsic change between calibrations SHALL stay ≤ 0.1° (≈ 2 px) over a field day.
  The recorder SHALL estimate the LiDAR-camera residual at session start and warn above threshold
  (software backstop; belongs to a software feature).
- ER-07 The LiDAR SHALL be bolted to a flat aluminium plate ≥ 3 mm thick with ≥ 10 000 mm² exposed
  to air and ≥ 10 mm clearance around the sensor, using its four M3 holes and its locating hole;
  nothing may load the LiDAR's top [DATASHEET: Livox Mid-360 / Mid-360S manuals].

## 3. Stiffness and resonance

- Band to protect: the LiDAR's IMU samples at ≈ 200 Hz, so motion content up to ≈ 100 Hz is used
  by LiDAR-inertial odometry; hand and gait motion sit below ≈ 20 Hz.
- ER-08 Any structure carrying a sensor SHALL have its first bending mode ≥ 150 Hz, estimated
  before printing (formula in `tools/eng_calcs.py`, later FEA) [threshold INFERENCE].

| Structure (265 g at 113 mm) | EI (N·m²) | First mode | Verdict |
|---|---|---|---|
| Printed plate 8 × 44 mm (first-pass drop-cradle spine) | 7.5 | ≈ 39 Hz | **rejected** — resonates in band |
| Printed closed box 30 × 30, wall 2.4 mm | 136 | ≈ 164 Hz | ok |
| Aluminium tube Ø16 × 1.5 mm | 125 | ≈ 158 Hz | ok |
| Pair of Ø15 × 2 mm aluminium rods (camera-rail style) | 244 | ≈ 220 Hz | ok |

- ER-09 Cantilevered printed structures SHALL be closed sections with ribs/gussets at the root and
  inside fillets on the load path; open thin plates are not allowed as sensor supports.

## 4. Vibration and shock

- Do **not** isolate between LiDAR and camera (ER-01). Do **not** remove motion below ≈ 20 Hz: it
  is the signal.
- What to attenuate: content above ≈ 100 Hz (aliases into the IMU, wobbles a rolling-shutter
  image). Main source: wheels on pavement when robot-mounted. Hand carry is already low-passed by
  the arm.
- ER-10 Vibration isolation, if used, SHALL sit only at the carrier interface and SHALL be part of
  the **carrier adapter** (robot mount), not of the scanner head. Handheld default: rigid.
- ER-11 Isolator sizing (starting point): 0.57 kg head, natural frequency 30–40 Hz, damping ratio
  ≥ 0.15 → ≈ 20 N/mm total (≈ 5 N/mm per mount ×4), static sag ≈ 0.3 mm, attenuation above
  ≈ 42 Hz (×0.14 at 100 Hz). Cost: amplification ×1.7–3.5 between 20 and 30 Hz, so the frequency
  and damping are tunable parameters, to be chosen from recorded spectra [BENCH G-VIB-1].
- ER-12 The LiDAR window and the camera lenses SHALL be protected from a 1 m drop by structure that
  lies outside both fields of view (collar below the window band, bumpers, set-down feet).

## 5. Layout consequences (inputs to the rig-v2 feature)

- LiDAR at the top of the head; every other part either below its −7° edge or inside one rear
  azimuth wedge ≤ 25° that the operator's body already blocks.
- Camera on a slim rear spine, on or near the LiDAR's vertical axis and above its +52° edge, so
  the camera's zenith is clear and the LiDAR falls into the camera's nadir zone
  [GEOMETRY; confirm with the validator].
- Commercial practice for this LiDAR: fixed forward tilt of the head (SHARE SLAM S20 manual: 25°;
  a Livox case study: 20°) [DATASHEET]. Tilt presets: 0 / 15 / 20 / 25°.
- Battery (595 g, heaviest item) as a foot under the grip on an off-the-shelf mini V-lock plate:
  low centre of mass, stands on a table, short D-Tap lead.
- Mass expectation with battery ≈ 1.55–1.65 kg [INFERENCE]; commercial Mid-360-class units are
  ≈ 1.0–1.1 kg with a smaller battery → lightweighting matters.

## 6. Verification without precision measurement

The owner has calipers only. No requirement may depend on reading better than ± 0.5 mm.

| Need | How it is verified instead |
|---|---|
| Fits and clearances | Printed go/no-go ladders: the owner reports **which step fits**, not a dimension |
| Unknown or variable part sizes | Geometry that absorbs them: slots, oversize holes + washers, clamps, shims, compliant pads, adjustable stops |
| Sensor hole patterns | Vendor STEP/drawing; printed drill jig that registers on existing holes; match-drilling |
| Flatness of a seat | Three-pad contact; optional bedding (shim tape / epoxy) instead of a flat face |
| Extrinsic repeatability (G-EXT-1) | Software: re-seat the camera 10×, record 20 s each, compare the calibration residual / estimated extrinsic |
| Resonance (ER-08) | Tap test recorded by the LiDAR IMU or a phone; the agent reads the spectrum |
| Vibration (G-VIB-1) | IMU spectra from bags: hand carry vs rolling; a phone accelerometer for content above 100 Hz |
| Mass / balance | Kitchen scale ± a few grams is enough; balance by hanging test |
