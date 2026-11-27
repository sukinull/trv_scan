# software/ (not started)

ROS 2 Jazzy workspaces will live here, one directory per workspace, isolated by licence:

| Workspace | Contents | Licence rule |
|---|---|---|
| `ws_livox/` | Livox-SDK2 + `livox_ros_driver2` | built alone; `xfer_format` set per launch file |
| `ws_trv/` | `trv_msgs`, `trv_pano`, `trv_recorder`, `trv_power`, `trv_gnss`, `trv_coach`, `trv_guide_lite`, `trv_webui` | Apache-2.0, no GPL/AGPL linkage |
| `ws_gpl/` | FAST-LIVO2 / FAST-LIO2 (optional) | GPL, separate process, topics only |

Each package is introduced by its own Spec Kit feature (see `specs/ROADMAP.md`).
