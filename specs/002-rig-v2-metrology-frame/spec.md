# Feature Specification: Field-Test Rig v2 — Metrology Frame and Tolerance-Absorbing Design

**Feature Branch**: `002-rig-v2-metrology-frame`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "The first rig is at my own level: basic extrusions, the LiDAR is
blocked too much, the battery position is a problem, the LiDAR mount will float. I want industrial
thinking — vibration, and LiDAR/X4 extrinsic errors caused by uneven joint faces — with snap-fits,
locks, part splits, twist locks, print reinforcement and lightweighting, a comfortable grip with
recesses for fabric or silicone pads. Do not ask me to measure; I only have calipers. Leave
adjustment room, open bigger holes, mount dynamically, combine existing models."

## Context

Feature 001 produced a block-level massing model and a configuration validator. Review showed its
sensor supports would resonate inside the band the LiDAR's motion sensor measures, its sensor
mounts could shift after calibration, and it had no real joints, splits or print-aware detail.
This feature replaces the rig's mechanical concept while keeping the validator. The governing
analysis is in `docs/design/engineering_requirements.md`; the working method is in
`docs/design/DESIGN_RULES.md`; reusable elements are in `docs/design/design_elements.md`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Sensors that stay where calibration left them (Priority: P1)

As the operator, I calibrate the LiDAR and camera once and can then carry, bump, re-seat the
camera and leave the rig in the sun without the relationship between the two sensors changing
enough to blur coloured point clouds or 3DGS training.

**Why this priority**: Every downstream result depends on this. A rig that looks finished but
drifts is worse than a crude one that holds.

**Independent Test**: Re-seat the camera ten times and record a short clip each time; software
compares the LiDAR-camera alignment across the ten clips.

**Acceptance Scenarios**:

1. **Given** a calibrated rig, **When** the camera is removed and re-seated ten times, **Then** the
   alignment estimated by software varies by no more than 0.05°.
2. **Given** a calibrated rig, **When** it is used for a field day including knocks and sun,
   **Then** alignment change stays within 0.1°.
3. **Given** the design, **When** the load path between LiDAR and camera is traced, **Then** it
   passes only through metal parts and the sensors themselves.
4. **Given** any printed part touching that path, **When** its contact is inspected, **Then** it
   bears on three pads, and no bolt clamps plastic directly.

---

### User Story 2 - Both sensors see what they need (Priority: P1)

As the operator, I get full LiDAR coverage except a narrow wedge behind me, and the camera sees
straight up and all around, so ceilings and vaults are captured.

**Why this priority**: The first rig failed this in one layout and compromised it in another.

**Independent Test**: The configuration report for the chosen layout.

**Acceptance Scenarios**:

1. **Given** the chosen layout, **When** the report is generated, **Then** rig parts block 0 % of
   the LiDAR view outside one rear wedge no wider than 25°.
2. **Given** the chosen layout, **When** the camera occlusion is computed, **Then** nothing of the
   rig is visible above the horizon in any direction other than that rear wedge, and the zenith is
   clear.
3. **Given** three candidate layouts, **When** they are presented, **Then** the owner chooses from
   pictures with a comparison table, not from code.

---

### User Story 3 - A rig that goes together without measuring (Priority: P1)

As an owner with only calipers, I can assemble the rig because every uncertain dimension is
absorbed by the design, and every fit is chosen by trying printed samples.

**Why this priority**: The owner cannot supply precise measurements; a design that needs them
cannot be built.

**Independent Test**: Walk through the assembly guide and list every step that needs a number from
the owner; the list must be empty apart from "which sample fits".

**Acceptance Scenarios**:

1. **Given** a part whose mating object has no vendor geometry, **When** the design holds it,
   **Then** it does so by clamping, slots, pads or adjustable stops with at least ±2 mm of
   accommodation.
2. **Given** any press, slide, snap or insert fit, **When** it is first used, **Then** a sample
   ladder exists and the owner's choice is recorded in the parameters.
3. **Given** a sensor hole pattern, **When** it must be transferred to metal, **Then** a printed
   jig locates on existing holes so no marking-out by measurement is needed.

---

### User Story 4 - Stiff where it matters, light elsewhere (Priority: P2)

As the operator, the sensor supports do not ring or sway, and the rig is as light as the stiffness
and drop requirements allow.

**Independent Test**: First-mode estimate per support before printing; tap test recorded by the
LiDAR's motion sensor after assembly.

**Acceptance Scenarios**:

1. **Given** each sensor support, **When** its first bending mode is estimated, **Then** it is at
   least 150 Hz.
2. **Given** the assembled rig, **When** tapped, **Then** the recorded spectrum shows no peak below
   150 Hz attributable to a sensor support.
3. **Given** the full rig with battery, **When** weighed, **Then** it is no heavier than 1.65 kg,
   and each printed part states how it was lightened.

---

### User Story 5 - Real product detail: splits, joints, grip (Priority: P2)

As the operator, the printed parts split along sensible lines, locate and lock positively, come
apart for service with one tool or none, and the grip is comfortable for an hour with recesses for
soft pads.

**Independent Test**: Review by a second agent acting as a mechanical engineer; a one-hour carry.

**Acceptance Scenarios**:

1. **Given** every pair of mating printed parts, **When** inspected, **Then** it has a locating
   feature separate from its fastener.
2. **Given** the service cover and the battery, **When** removed, **Then** no tool is needed for
   the battery and at most one for the cover.
3. **Given** the grip, **When** held for an hour, **Then** the operator rates comfort at least 4 of
   5, and pads sit flush in their recesses.
4. **Given** the design review, **When** complete, **Then** no critical or major finding is open.

---

### User Story 6 - Quiet ride on a robot (Priority: P3)

As the operator, when the rig rides on a rolling carrier, high-frequency shake is reduced before
it reaches the sensors, without softening the rig in the hand.

**Independent Test**: Compare motion-sensor spectra hand-carried vs rolling, with and without the
isolating adapter.

**Acceptance Scenarios**:

1. **Given** the handheld configuration, **When** inspected, **Then** there is no elastic element
   between sensors, nor between sensors and grip.
2. **Given** the robot adapter, **When** fitted, **Then** isolation exists only at that single
   interface and its stiffness can be changed by swapping standard mounts.

### Edge Cases

- The camera model changes: only the camera seat changes; the rest of the metrology frame stays.
- A bought part differs from its listed dimensions: slots and clamps absorb it; if not, the report
  names the limit.
- LiDAR mounted inverted below the grip (the earlier preset F) must remain possible on the same
  frame.
- The rig is set down or dropped: neither optical surface touches the ground.
- A hot car or direct sun: no calibrated joint relies on plastic under load.
- Left-handed use: grip and guard mirror by one parameter.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The LiDAR-to-camera load path MUST be metal throughout (see ER-01).
- **FR-002**: Printed parts MUST meet that path on three pads per interface (ER-02).
- **FR-003**: Preload of any bolt through plastic MUST be carried by metal (ER-03).
- **FR-004**: The camera seat MUST locate the camera on six contacts and be operable without tools
  (ER-05).
- **FR-005**: The LiDAR MUST mount on a metal plate meeting the manufacturer's thickness, exposed
  area and clearance guidance, with nothing loading its top (ER-07).
- **FR-006**: Tilt adjustment MUST move both sensors together and offer 0 / 15 / 20 / 25° (ER-04).
- **FR-007**: Every sensor support MUST be a closed section or metal member with an estimated first
  mode of at least 150 Hz (ER-08, ER-09).
- **FR-008**: The battery MUST attach as a foot below the grip on standard quick-release hardware
  with a safety catch, and the rig MUST stand on it.
- **FR-009**: The layout MUST confine all LiDAR-visible structure to one rear wedge of at most 25°.
- **FR-010**: No assembly or adjustment step MAY require the owner to measure more precisely than
  ±0.5 mm; unknown dimensions MUST be absorbed by adjustable or compliant features.
- **FR-011**: Every new fit MUST come with a printed sample ladder and a place to record the
  owner's choice.
- **FR-012**: Each printed part MUST have a stated split line, print orientation, locating
  features, fastening method and lightening method.
- **FR-013**: The grip MUST have an oval section, a back-angle chosen from at least two printed
  options, recesses for adhesive pads, a control under the index finger and a lanyard point.
- **FR-014**: Compute and storage MUST be reachable through a service cover and have a defined
  cooling air path.
- **FR-015**: Optical surfaces MUST be protected in a 1 m drop by structure outside both fields of
  view.
- **FR-016**: Vibration isolation MUST exist only in the carrier (robot) adapter (ER-10).
- **FR-017**: Existing bought hardware and vendor geometry MUST be preferred over new printed
  geometry wherever they meet the requirement, and the choice recorded.
- **FR-018**: Each design stage MUST end with pictures the owner can judge and, where a decision is
  needed, two or three illustrated options with a recommendation.
- **FR-019**: A second-agent engineering review MUST precede any print request.

### Key Entities

- **Metrology frame**: datum plate, spine/rails, camera seat — the parts that hold calibration.
- **Handling shell**: grip, guard, body shells, covers, battery foot.
- **Carrier adapter**: the single interface to hand grip or robot; holds tilt and (robot only)
  isolation.
- **Fit ladder**: a printed set of graded samples for one type of fit.
- **Decision sheet**: an image with options and a comparison table for the owner.
- **Design element**: a reusable bought part, vendor model or library joint.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Camera re-seat repeatability, estimated by software over ten re-seats, is 0.05° or
  better.
- **SC-002**: LiDAR view blocked outside a 25° rear wedge is 0 %.
- **SC-003**: The camera sees no rig part above the horizon outside that wedge; zenith clear.
- **SC-004**: Every sensor support has an estimated first mode of 150 Hz or more.
- **SC-005**: The assembly guide contains zero steps requiring a measurement finer than ±0.5 mm.
- **SC-006**: Total mass with battery is 1.65 kg or less; centre of mass within 25 mm of the grip
  axis.
- **SC-007**: The engineering review ends with zero open critical or major findings.
- **SC-008**: Battery swap takes under 15 seconds without tools; camera removal under 20 seconds.
- **SC-009**: Grip comfort after a one-hour carry is rated 4 of 5 or better.
- **SC-010**: Every printed part prints on the available printer without supports on visible faces.

## Assumptions

- Sensors, computer and battery are those of feature 001; the camera remains an open choice.
- The owner can buy common camera-rig and fastener hardware and have a small aluminium plate cut or
  drill it with a printed jig.
- Sealing against water is still out of scope.
- Software that estimates alignment from recorded data is delivered by a later feature; until then
  SC-001 is checked with the existing calibration tool.
- All stiffness, mass and vibration figures are estimates until tested.
