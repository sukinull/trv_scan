# trv_scan Constitution

Project: a handheld, robot-mountable panoramic LiDAR scanner that records raw material for
3D Gaussian Splatting and metric meshes, and outputs a real-time point cloud for navigation.

## Core Principles

### I. Measured, computed and inferred are never mixed (NON-NEGOTIABLE)
Every number in a spec, plan, report or commit message carries its origin:
`[DATASHEET]`, `[GEOMETRY]` (follows from geometry/physics), `[INFERENCE]` (estimate) or
`[BENCH]` (needs a physical test, with a gate ID). Agents work in sandboxes and cannot perceive
hardware: an agent result is "computed", never "measured". Anything that "can only be measured"
is by definition an open, tunable parameter with a named go/no-go gate — not a verdict and not a
silent assumption. Unmeasured parameters are `null`; an agent that needs a `null` value stops and
asks for the physical checkpoint instead of guessing.

### II. One source of truth for parameters
All dimensions, thresholds, variants and presets live in `config/scanner_params.yaml`. CAD,
URDF/TF generation, validators and software read from it; nothing is hand-typed twice. First-pass
design constants that still live in code must be marked PROVISIONAL and migrate into the file once
reviewed. Calibration results are bound to a physical sensor serial and a preset id and are never
carried over to another camera or configuration.

### III. Parametric, modular, interface-stable
CAD is parametric code (CadQuery or build123d). Core modules contain everything needed for capture
and for the navigation point cloud; auxiliary modules attach through named interfaces (`IF-*`) and
never change core extrinsics. Interfaces change only by an explicit, recorded decision. Something
that can be solved by re-deriving a parameter (extrinsics, adapter geometry, camera swap) is routine
parameterised design, not a blocker.

### IV. Open parameters stay open; branches are pruned by experiment
The panoramic camera platform is an OPEN parameter until the owner closes it; code targets the
`PanoramaSource` abstraction and `cam_variant`. Layout presets, tilt angles and host hardware are
chosen by measurement on recorded data ("buy and build after measuring"), not by prior belief.
Generic heuristics are not stated as pros/cons unless justified against this stack's use case.
Disagreement must name a concrete blocker (confirmed technical limit, patent, manufacturing
barrier). A discarded branch is a successful experiment. Before adding a subsystem, check whether a
simpler mechanism already meets the requirement.

### V. Licence hygiene and isolation (NON-NEGOTIABLE)
No AGPL dependencies. GPL-2.0/3.0 components (e.g. FAST-LIVO2, FAST-LIO2, ORB-SLAM3) are allowed
only as isolated processes in their own workspace, communicating over topics, never linked or
copied into permissively licensed packages. VGGT and similar models are offline-only, never in the
runtime path. `livox_ros_driver2` builds in its own workspace. Third-party model files with unknown
licences are not committed; only numbers extracted from them are.

### VI. Agent autonomy has explicit boundaries
Every task is labelled unattended (agent can finish alone) or physical checkpoint (human +
hardware). Agents halt on: a needed `null` parameter, an unverified or incompatible licence, a
check that still fails after two parameter-level fixes, any step needing hardware, or a change that
would alter an `IF-*` interface, the constitution or a recorded decision. Safety design intent is
never presented as certification.

### VII. Verifiable artifacts
Generated geometry is exported (STEP + mesh), re-imported in the same process and compared
(volume/bounding box) before it is reported as done. Each configuration is checked by the
configuration validator (LiDAR field-of-view intrusion, camera occlusion, mass/centre of mass,
collisions) before anything is printed. Software is tested by replaying recorded bags before
hardware runs. Nodes run headless.

### VIII. Design around uncertainty — the owner is not a metrology lab
The owner has calipers only. No design, assembly step or verification may depend on a real-world
dimension known better than ±0.5 mm. Unknown or variable dimensions are absorbed by the design
(slots, oversize holes, clamps, shims, compliant pads, adjustable stops); fits are chosen from
printed go/no-go ladders; hole patterns are transferred with jigs; behaviour is verified by
software on recorded data. Vendor geometry and bought hardware are preferred over new geometry.
Asking the owner to measure precisely is a design failure, not a checkpoint.

### IX. The metrology loop is metal and separate
The load path between sensors that share a calibration consists only of metal (or equivalent
closed-section) members. Printed parts form the handling shell, touch the metrology loop on three
pads, and never carry bolt preload directly. Adjustment and vibration isolation live at a single
carrier interface. Sensor supports are sized by an estimated first mode, not by appearance.

## Engineering Constraints

- Language: English for all specs, code and technical artifacts; Traditional Chinese for
  conversation with the owner.
- Printer envelope: Bambu Lab A1, parts ≤ 250 mm per axis; PETG / PETG-CF / TPU; threads that carry
  load go through metal.
- Target stack: Ubuntu 24.04 + ROS 2 Jazzy; Raspberry Pi 5 records and keeps time; real-time LIO
  for navigation runs on the robot host.
- No custom PCBs where off-the-shelf parts suffice.
- Regions: world-wide travel; China/HK regulatory handling out of scope.
- Robot-side topics (trv_bot chassis, drive, safety, brain) are a separate workstream; this
  repository only holds the shared interface documents under `docs/interfaces/`.

## Development Workflow

- Requirements are planned with Spec Kit: one directory per feature under `specs/NNN-name/`
  (`spec.md` → `plan.md` → `tasks.md`), one branch per feature with the same name.
- `docs/design/system_design_spec.md` is the system-level design record (decision register,
  geometry, gates). A feature spec refines it; when they disagree the feature spec wins for that
  feature and the design record is updated in the same change.
- Gate results are written to `docs/gates/G-<ID>.md` using the template there.
- A feature is not "done" until its computed checks pass and its physical gates are either passed
  or explicitly listed as pending with an owner.

## Governance

This constitution overrides other practice documents in this repository. Amendments are made by a
commit that changes this file, states the reason, and bumps the version (MAJOR: principle removed
or redefined; MINOR: principle or section added; PATCH: clarification). Reviews of specs, plans and
changes check compliance with the principles above; deviations are recorded in the plan's
Complexity Tracking table with a justification. Runtime guidance for agents is in `AGENTS.md`.

**Version**: 1.1.0 | **Ratified**: 2026-11-28 | **Last Amended**: 2026-11-28 (added VIII, IX at the owner's request)
