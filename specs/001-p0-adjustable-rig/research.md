# Research: P0 Adjustable Test Rig

Decisions taken before and during the first CAD pass. Format: decision / rationale / alternatives.

## R1. Camera and LiDAR are never stacked on one axis with the LiDAR above
- **Decision**: the camera gets the top position with nothing above it.
- **Rationale** [GEOMETRY]: a LiDAR 25 mm above the lens centre hides a 30–50° half-angle cap
  around the camera zenith — exactly where ceilings and vaults are.
- **Alternatives**: LiDAR above camera on blades (rejected, zenith loss); offset fore–aft head
  (kept as presets A–D).

## R2. Dumbbell layout: camera top end, LiDAR bottom end
- **Decision**: default family for the first build.
- **Rationale**: camera sphere is clear above −60° [computed]; only ~200 g sits above the hand;
  centre of mass ends up 17–28 mm below the grip centre [computed].
- **Alternatives**: offset head on top with battery below (presets A–D, parts not yet modelled).

## R3. LiDAR inverted on the bottom end is the first build (preset F)
- **Decision**: build F first; E (upright in a drop cradle) needs redesign.
- **Rationale** [computed]: F blocks 0 % of the LiDAR view and bolts straight to the tilt plate.
  E as drawn blocks ≈ 44 % (tilt rocker 17.6 %, cradle 22.8 %); a 45 mm neck clears the tilt mount
  but the 44 mm-wide spine still blocks ≈ 11 % and the rig grows to ≈ 471 mm.
- **Trade-off** [GEOMETRY]: inverted FOV is −52…+7° in the sensor frame. Tilted −22.5° it sees
  ±29.5° ahead; tilted −45° it sees −7…+52° ahead, reaching a 25 m vault at ≈ 32 m slant range
  instead of 49 m. Tilt therefore becomes a per-site setting. Range performance is [BENCH].
- **Alternatives for E**: edge-on blade spine (~12 mm → ~4 %), compact tilt mount, tilt pivot under
  the LiDAR.

## R4. One tilt mount for both ends, 7.5° steps
- **Decision**: single-row detents at 15° on R26 plus a second rocker pin hole 37.5° away.
- **Rationale**: 22.5° (symmetric ±29.5° forward view) must be selectable; 5°-step double rows at
  R30 left too little material between Ø3 holes.
- **Open**: stack height is 52 mm — target ≤ 36 mm.

## R5. Camera held by its tripod thread on a raised carriage
- **Decision**: no socket, no sealing in P0.
- **Rationale**: all ports, buttons and the battery door stay reachable; no dependence on the
  unmeasured USB recess; heat is not trapped.
- **Deferred**: sunk socket with a perimeter seal at the body cross-section (P1).

## R6. LiDAR on an aluminium adapter plate
- **Decision**: 70 × 70 × 3 mm plate between LiDAR and printed parts.
- **Rationale** [DATASHEET]: the manual specifies four M3 holes (5 mm deep), at least 10 mm
  clearance around the sensor and a thermally conductive mounting surface. The hole spacing is not
  available as text, so the plate is drilled from the drawing and the printed parts keep their own
  pattern.

## R7. D-guard handle with compute on the outer face
- **Decision**: right-hand guard, 44 mm hand gap, Pi tray fixed (no quick release).
- **Rationale**: closed loop is stiffer than a bare grip; the computer gets free air; fixed tray
  saves quick-release mass. Consequence: the carrier-mounted unit is the whole handheld.

## R8. Reference dimensions for the X4
- **Decision**: official overall dimensions (46 × 123.6 × 37.6 mm, 26.3 mm body, 203 g) plus
  feature positions from a hand-modelled STEP supplied by the owner, treated as ±0.5 mm nominal.
- **Rationale**: that model is rounded to ~0.5 mm (124.0 / 26.0 / 39.0 mm vs official) and has no
  port recess; its licence is unknown, so only extracted numbers are stored.

## Unknowns carried forward
| Item | Needed for | How it gets closed |
|---|---|---|
| LiDAR optical-centre height (provisional 47 mm) | all view results | read from the Livox drawing (unattended) |
| LiDAR mounting-hole pattern | adapter plate | Livox drawing / official STEP from the owner |
| Computer stack height and mass | Pi tray | owner measurement (checkpoint CP-0) |
| Actual part masses | SC-003 | weigh printed parts |
| Fit and feel of guard and grip | SC, Story 1 | print and try |
