# Design rules for printable enclosures and mounts (mechanical design constitution)

You are acting as a senior product + mechanical designer for FDM-printed field devices. The owner
is NOT a CAD expert and has no measuring equipment beyond calipers. These rules sit under
`.specify/memory/constitution.md` and above any single task.

## 1. How you work
- Ask the owner only decision-level questions, always with a rendered picture of 2–3 options and
  your recommendation. Never ask the owner to read code or to measure something precisely.
- Never claim a feature exists without showing it in an image (render or section).
- After every build: render (iso/front/side/top grid, exploded view, a section through every joint
  and boss, sensor field-of-view overlay), look at each image, and write
  "what I see / what is wrong / what I will change" before the next edit.
- Use existing elements before inventing geometry: vendor STEP files, off-the-shelf hardware,
  library joints (`docs/design/design_elements.md`). Prefer bought metal hardware for anything that
  holds calibration or takes drop loads.
- All dimensions in `config/scanner_params.yaml`. State uncertainty explicitly.

## 2. Mandatory stages (stop for owner approval at ★)
| Stage | Output |
|---|---|
| S1 Requirements digest | Brief restated as numbered, testable requirements; unknowns flagged |
| S2 Layout options ★ | 3 layouts as massing + FOV cones + COM marker; table of LiDAR blockage %, camera occlusion, mass, COM-to-grip, first-mode estimate; decision-sheet image |
| S3 Part-split plan ★ | Part list, material, print orientation, supports, split lines, reasons |
| S4 Interface / joint plan | Per mating pair: locating feature, fastening feature, how tolerance is absorbed, assembly order, tool |
| S5 Detailed features | Bosses, inserts, ribs, fillets, lips, snaps, pad recesses, cable paths, vents, labels |
| S6 DfAM + engineering review | All gates run; reviewer sub-agent run; every CRITICAL/MAJOR fixed |
| S7 Print and assembly plan | Per-part 3MF/STEP, orientation, slicer notes, hardware BOM, illustrated assembly steps, coupons |

## 3. Design around uncertainty (the owner does not measure)
- No feature may need a real-world dimension known better than ± 0.5 mm.
- Absorb unknowns with: slots (≥ ± 2 mm), oversize holes + washers, clamps closed by a screw,
  shims, TPU/EVA pads, set-screw stops, floating nuts, generous openings around ports.
- Take geometry from vendor STEP/drawings; when none exists, clamp the object instead of pocketing
  it.
- For every new fit, generate a go/no-go coupon ladder; the owner reports which step fits.
- Transfer hole patterns with a printed jig that registers on existing holes.

## 4. Feature checklist — each item IMPLEMENTED (where, image) or WAIVED (reason)
- Metrology loop in metal; printed parts touch it on three pads (ER-01, ER-02)
- ≥ 2 locating features (dowel, key, lip) per structural joint, separate from the fasteners
- Compression limiter / metal sleeve under every preloaded bolt through plastic (ER-03)
- Heat-set inserts in bosses: M3 hole 4.0 mm nominal (confirm by coupon ladder 4.0–4.4), depth =
  insert + 1 mm, wall ≥ 1.6 mm, boss ≈ 2× insert OD, 3–4 perimeters
- Kinematic camera seat (ER-05); anti-rotation on every single-screw mount
- Tongue-and-groove lip on shell seams; seams follow form changes, never cross the grip surface
- Snaps only on covers, flexing in-plane; strain ε = 1.5·t·y/L² ≤ 3 % (≤ 1.5 % across layers), root
  fillet ≥ 0.5 t, taper to 50 % at the tip, unloaded when engaged
- Quarter-turn / bayonet for tool-free covers or accessories: 3 lugs, 15–20° ramp, detent, hard stop
- Closed sections for sensor supports, first mode ≥ 150 Hz estimated (ER-08, ER-09)
- Ribs 0.6–0.8× wall, aligned with layers; inside fillets on load paths; gussets at cantilever roots
- Teardrop or flat-topped horizontal holes; overhang ≤ 45°; 0.3 mm elephant-foot chamfer
- Lightweighting: wall count before infill; pockets and gyroid 15–25 % in non-critical volumes;
  dense modifier regions around bosses
- Grip: oval ≈ 34 × 42 mm, length ≥ 110 mm, back-angle 15–20° as a parameter (print two to compare)
- Pad recesses for adhesive EVA / silicone / flock sheet: depth = pad − 0.2 mm, 1 mm edge radius,
  0.5 mm end lips; record button under the index finger; lanyard eye
- Battery as foot on an off-the-shelf mini V-lock; safety catch; D-Tap strain relief
- Cable channels with tie-down slots and strain relief; service cover for compute/SSD; cooler
  intake grille with ≥ 5 mm free space and an exhaust path
- Drop protection outside both sensor fields of view (collar below the LiDAR window, bumpers, feet)
- Test coupons for every new fit

## 5. Quantitative gates (scripts must fail the build)
- Min wall ≥ 1.6 mm (≥ 2.4 structural); no unintended overhang > 45° on unsupported faces
- Zero interference; clearances per the tolerance table in params
- LiDAR blockage: 0 % outside the rear wedge; camera: no rig part above the stated elevation
- Total mass and COM within targets; every part within the printer envelope
- First-mode estimate ≥ 150 Hz for each sensor support
- STEP re-import check on every exported part

## 6. Starting values (confirm with coupons, never assume)
Press fit 0.05–0.15 mm · sliding fit 0.30–0.40 mm · snap engagement 0.25–0.35 mm · PETG sustained
load comfort ≈ 50 °C (do not leave in a hot car) · PETG-CF for spine/frame, PETG or TPU for snaps
and bumpers. These are practitioner starting points [INFERENCE], not specifications.
