# Feature roadmap

Features are specified one at a time with Spec Kit. Only features with a directory are specified;
the rest are placeholders so numbering and dependencies are visible.

| # | Feature | Scope | Status | Depends on |
|---|---|---|---|---|
| 001 | `p0-adjustable-rig` | Printable adjustable test rig: double-ended handle, tilt mount, X4 carriage, LiDAR mounts, configuration validator | **specified; first-pass CAD done (computed only)** | — |
| 002 | `recorder-core` | Pi 5: LiDAR driver bring-up, MCAP recording profiles, recorder state machine, session metadata | planned | hardware on bench |
| 003 | `time-sync` | chrony + PTP grandmaster to the Mid-360S, optional GNSS PPS | planned | 002 |
| 004 | `pano-source` | `PanoramaSource` abstraction, X4 control/keyframes, offline `.insv` alignment | planned | 002 |
| 005 | `web-ui-and-feedback` | Start/stop, status, minimap, voice prompts, buzzer | planned | 002 |
| 006 | `coach` | Real-time capture coaching (motion limits, coverage, loop hints) | planned | 002, 004 |
| 007 | `guide-lite` | POI proximity and avoid-area warnings from GNSS on the Pi | planned | 003 |
| 008 | `offline-pipeline` | Bag -> trajectory -> coloured cloud / mesh -> 3DGS dataset | planned | 002, 004 |
| 009 | `layout-study` | Presets A-F compared on one route (gate G-LAYOUT-1); freeze the P1 layout | planned | 001, 008 |
| 010 | `p1-integrated-enclosure` | Sealed, integrated design from the winning preset | planned | 009 |

Open system-level questions (camera platform, tilt angle, front/rear order, robot interface) are
tracked in `docs/design/system_design_spec.md` §13 and are closed by gates, not by this table.
