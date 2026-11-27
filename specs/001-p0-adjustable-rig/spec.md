# Feature Specification: P0 Adjustable Test Rig

**Feature Branch**: `001-p0-adjustable-rig`

**Created**: 2026-11-28

**Status**: Draft (first-pass CAD exists, computed only; nothing printed)

**Input**: User description: "Design the handheld scanner as adjustable modules first — tilt angle,
swappable positions, top and bottom of the handle both mountable — and do not worry about
waterproofing yet. A D-shaped guard handle with the Pi on the outside. Camera on top with nothing
above it; LiDAR below the handle, possibly inverted and tilted. Decide the layout by testing."

## Context

The scanner carries one panoramic camera (Insta360 X4, an open choice) and one LiDAR (Livox
Mid-360S). Where the two sit relative to each other decides what each of them can see, how the rig
balances in the hand, and how tall it is. Those trade-offs cannot be settled on paper, so the first
physical build is a test rig whose layout can be changed by hand between recording sessions. The
sealed, integrated product comes later and is derived from whichever layout wins.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Carry a working rig in the default layout (Priority: P1)

As the operator, I can print the parts, assemble the rig in the default layout (camera on the top
end, LiDAR inverted on the bottom end, compute on the outside of a D-shaped guard, battery on my
belt), hold it in my right hand and walk a recording route.

**Why this priority**: Without one complete, carryable rig no data can be recorded and none of the
later software features or layout comparisons can be exercised.

**Independent Test**: Assemble the default layout with the real sensors (or dummy masses), hold it
for ten minutes, and confirm from the configuration report that neither sensor's view is blocked by
the rig above the stated limits.

**Acceptance Scenarios**:

1. **Given** the printed parts and listed off-the-shelf hardware, **When** the operator follows the
   assembly order, **Then** the default layout goes together without modifying any part.
2. **Given** the assembled default layout, **When** the configuration report is generated, **Then**
   it shows no rig part inside the LiDAR's field of view and no rig part visible to the camera
   above 55° below the horizon.
3. **Given** the assembled rig without battery, **When** it is weighed, **Then** its mass is within
   10 % of the reported estimate and does not exceed 1.2 kg.
4. **Given** the rig in the right hand, **When** the operator grips normally (with a glove), **Then**
   the hand fits inside the guard and does not touch the compute tray or cables.

---

### User Story 2 - Know what a layout will do before printing it (Priority: P1)

As the operator, before I print or reassemble anything, I can ask for a report on any named layout
and see whether it blocks either sensor, how tall and heavy it is, and where its centre of mass
sits relative to my hand.

**Why this priority**: The first design pass already showed that an apparently reasonable layout
(LiDAR upright below the handle) blocks about 44 % of the LiDAR's view. Catching that on paper costs
minutes; catching it after printing costs days.

**Independent Test**: Request the report for two known layouts and check it reproduces the recorded
first-pass results (one clean, one failing) and names the offending parts.

**Acceptance Scenarios**:

1. **Given** a layout name, **When** the report is requested, **Then** it lists overall height,
   mass, centre of mass, each rig part that enters the LiDAR's view (with angles and share of the
   view), and the highest elevation at which each lens sees a rig part.
2. **Given** a layout that blocks the LiDAR, **When** the report is generated, **Then** the layout
   is marked as failing and the blocking parts are named.
3. **Given** a parameter that has not been measured, **When** a report depends on it, **Then** the
   report states which value was assumed and marks affected numbers as provisional.

---

### User Story 3 - Change the LiDAR tilt between sessions (Priority: P2)

As the operator, I can change the tilt of the sensor on either end of the handle in fixed steps
without tools beyond a knob and a pin, and return to a previous step repeatably.

**Why this priority**: Tilt decides what the LiDAR sees (general scenes vs tall interiors such as a
cathedral vault). It is the adjustment used most often and must not force a recalibration every
time if avoidable.

**Independent Test**: Set three different steps, return to the first, and compare the sensor
orientation with the first setting.

**Acceptance Scenarios**:

1. **Given** the tilt mount, **When** the operator moves the pin, **Then** every 7.5° step between
   −45° and +45° can be selected and locked.
2. **Given** a selected step, **When** the mount is released and re-seated ten times, **Then** the
   orientation spread stays within 0.2° (physical gate G-MECH-3).
3. **Given** a recording session, **When** it starts, **Then** the selected layout and tilt step are
   recorded with the session.

---

### User Story 4 - Swap sensors between the ends and try other layouts (Priority: P3)

As the operator, I can move the camera or LiDAR to the other end of the handle, mount the LiDAR
upright or inverted, or fit an offset head that carries both sensors side by side, so that several
layouts can be compared on the same route.

**Why this priority**: This is what turns layout choice into a measurement. It depends on Stories 1
and 2 and on parts that are not needed for the first recordings.

**Independent Test**: Reconfigure from the default layout to one alternative and back using only the
shared interface, and generate both reports.

**Acceptance Scenarios**:

1. **Given** the handle, **When** an attachment is moved from one end to the other, **Then** it
   fits without adapters because both ends present the same interface.
2. **Given** the alternative layouts defined in the parameters, **When** their reports are
   generated, **Then** each either passes or lists what blocks it.
3. **Given** a layout that currently fails (LiDAR upright below the handle), **When** it is
   redesigned, **Then** its LiDAR view blockage drops to 5 % or less, confined to the operator's
   side.

---

### User Story 5 - Mount compute, battery and cables cleanly (Priority: P3)

As the operator, I can fix the computer stack to the outside of the guard, hang the battery on a
free end or carry it on my belt, and route the three cables that cross the tilt joint so they do
not snag or strain when the tilt changes.

**Why this priority**: Needed for comfortable field use, but the first recordings can be made with
a provisional tray and loose cable clips.

**Independent Test**: Sweep the tilt over its full range with cables connected and confirm nothing
is pulled tight or pinched; swap the battery between handle and belt.

**Acceptance Scenarios**:

1. **Given** the measured computer stack, **When** it is mounted on the tray, **Then** all its ports
   and its fan remain accessible and unobstructed.
2. **Given** connected cables, **When** the tilt is moved from −45° to +45°, **Then** no cable is
   under tension and none enters either sensor's view.
3. **Given** a free handle end, **When** the battery adapter is fitted, **Then** the battery can be
   attached and removed without tools.

### Edge Cases

- A layout needs a parameter that is still unmeasured (computer stack height, LiDAR hole pattern,
  LiDAR optical-centre height): the report proceeds with a stated provisional value; printing of
  the affected part is blocked.
- Left-handed use: the guard is mirrored by one parameter; no other part changes.
- Inverted LiDAR faces down: the rig cannot be stood on that end; setting it down must not load the
  optical window.
- A requested tilt step would drive a part into the handle, guard or cables: the report flags the
  collision.
- The camera is replaced by a different model: only the camera carriage and its parameters change.
- The LiDAR needs a heat-conducting mounting surface and clearance around it: printed plastic must
  not be the only thermal path and nothing may sit within the stated clearance.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The rig MUST provide a handle with a grip and a closed D-shaped guard for
  right-hand use, mirrorable for left-hand use by a single parameter.
- **FR-002**: The handle MUST present the same mechanical interface at its top and bottom ends,
  reversible front-to-back.
- **FR-003**: The rig MUST provide one tilt mount design usable at either end, with steps of 7.5°
  from −45° to +45°, lockable, and indexed so a step can be returned to.
- **FR-004**: The rig MUST hold the panoramic camera by its tripod thread, prevented from twisting,
  with its lenses, ports, buttons and battery door unobstructed and nothing above it.
- **FR-005**: The rig MUST hold the LiDAR on the bottom end inverted, and MUST allow it upright on
  either end, through a metal plate that carries the manufacturer's hole pattern and provides the
  thermal path.
- **FR-006**: The rig MUST keep the manufacturer's stated clearance around the LiDAR free of parts.
- **FR-007**: The rig MUST provide a mount for the computer stack on the outer face of the guard.
- **FR-008**: The rig MUST allow the battery to be carried off the rig and connected by one cable,
  and MUST allow it to be attached to a free handle end.
- **FR-009**: A configuration report MUST be producible for every named layout, containing overall
  height, mass, centre of mass, LiDAR view blockage per part, and camera occlusion per lens.
- **FR-010**: The report MUST mark a layout as failing when any rig part other than an explicitly
  allowed one enters the LiDAR's view, and MUST name the parts.
- **FR-011**: Every part MUST fit the available printer's build envelope and be exported in an
  exchange format and a printable mesh format, with an automatic export/re-import consistency check.
- **FR-012**: All dimensions MUST come from the shared parameter file; values not yet measured MUST
  be visibly provisional and MUST block printing of the parts that depend on them.
- **FR-013**: Layouts MUST be named presets; the active preset and tilt step MUST be recorded with
  every recording session, and calibration results MUST be stored per camera serial and preset.
- **FR-014**: Environmental sealing is explicitly NOT required in this feature.
- **FR-015**: The rig MUST reserve an attachment pad on the guard for a future carrier (robot)
  interface without populating it.
- **FR-016**: Threads that carry load (camera, clamps) MUST be metal; printed threads MUST NOT carry
  sensor loads.

### Key Entities

- **Preset**: a named layout — what is attached to each handle end, orientation, tilt step,
  battery location.
- **Part**: a printable component with a generator, exported files, bounding box, estimated mass.
- **Interface**: a named mechanical pattern shared between parts (handle end, accessory pattern).
- **Parameter**: a value in the shared parameter file with an origin (official, model-derived,
  measured, provisional).
- **Configuration report**: the computed assessment of one preset.
- **Gate report**: the record of one physical test.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The default layout's report shows 0 % of the LiDAR's view blocked by rig parts.
- **SC-002**: In the default layout no rig part is visible to either camera lens above 55° below
  the horizon.
- **SC-003**: The assembled default layout without battery weighs no more than 1.2 kg, and the
  measured mass is within 10 % of the report.
- **SC-004**: The centre of mass of the default layout lies within 40 mm of the grip centre along
  the grip axis.
- **SC-005**: Every printable part fits within 250 mm on each axis and passes the export/re-import
  check with less than 0.1 % volume difference.
- **SC-006**: The operator can change the tilt step in under one minute and re-seat a step within
  0.2° (ten repetitions).
- **SC-007**: The operator can switch from the default layout to one alternative layout in under
  fifteen minutes using only the shared interface.
- **SC-008**: Reports for at least the two dumbbell layouts are reproducible from a clean checkout
  with one command.
- **SC-009**: After redesign, the upright-below-handle layout blocks no more than 5 % of the LiDAR's
  view.
- **SC-010**: Overall height of the default layout is reduced from the first-pass 420 mm to 400 mm
  or less.

## Assumptions

- The camera is the Insta360 X4 for this feature; overall body dimensions are official values and
  finer features come from a hand-modelled reference accurate to about ±0.5 mm.
- The LiDAR's optical-centre height above its base is provisionally 47 mm until read from the
  manufacturer's drawing; view-related results move with it.
- The LiDAR's mounting-hole pattern is taken from the manufacturer's drawing by whoever drills the
  metal adapter plate; it is not modelled yet.
- The computer stack height is unmeasured; the tray is a placeholder until it is.
- The printer is a Bambu Lab A1 with PETG / PETG-CF / TPU.
- The battery rides on the operator's belt in the dumbbell layouts because both handle ends are
  occupied.
- Mass estimates use part volume with an assumed fill factor and are not measurements.
- Software, recording, calibration procedures and the layout comparison itself are separate
  features (see `specs/ROADMAP.md`).
