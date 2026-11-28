# Feature roadmap

Features are specified one at a time with Spec Kit. Only features with a directory are specified;
the rest are placeholders so numbering and dependencies are visible.

| # | Feature | Scope | Status | Depends on |
|---|---|---|---|---|
| 001 | `p0-adjustable-rig` | Massing model, double-ended handle concept, configuration validator | first pass done (computed only); mechanical concept superseded by 002; validator reused | — |
| 002 | `rig-v2-metrology-frame` | Rig redesign: metal metrology frame, kinematic seats, tolerance-absorbing printed shell, staged design method | **specified; active** | 001 validator |
| 003 | `recorder-core` | Pi 5: LiDAR driver bring-up, MCAP recording profiles, recorder state machine, session metadata | planned | hardware on bench |
| 004 | `time-sync` | chrony + PTP grandmaster to the Mid-360S, optional GNSS PPS | planned | 003 |
| 005 | `pano-source` | `PanoramaSource` abstraction, X4 control/keyframes, offline `.insv` alignment | planned | 003 |
| 006 | `extrinsic-monitor` | Estimate LiDAR-camera alignment residual per session; re-seat repeatability tool (ER-06, G-EXT-1) | planned | 003, 005 |
| 007 | `web-ui-and-feedback` | Start/stop, status, minimap, voice prompts, buzzer | planned | 003 |
| 008 | `coach` | Real-time capture coaching | planned | 003, 005 |
| 009 | `guide-lite` | POI proximity and avoid-area warnings | planned | 004 |
| 010 | `offline-pipeline` | Bag -> trajectory -> coloured cloud / mesh -> 3DGS dataset | planned | 003, 005 |
| 011 | `layout-study` | Presets compared on one route; freeze the P1 layout | planned | 002, 010 |
| 012 | `p1-integrated-enclosure` | Sealed, integrated design from the winning preset | planned | 011 |

Open system-level questions (camera platform, tilt angle, front/rear order, robot interface) are
tracked in `docs/design/system_design_spec.md` §13 and are closed by gates, not by this table.
