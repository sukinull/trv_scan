# Interfaces shared with the trv_bot workstream (frozen unless both sides agree)

| Interface | Definition |
|---|---|
| Mechanical | `IF-END` / `IF-DATUM`: 38 mm Arca-Swiss plate, end-stop + 2 symmetric anti-twist pins; with compute on the handle, the carrier-mounted unit is the whole handheld; a pad with 2x 1/4"-20 metal inserts is reserved on the guard bottom |
| Mass | Handheld without battery about 1.13 kg [INFERENCE, first-pass CAD]; COM and inertia come from the validator report |
| Power | Scanner self-powered (VB99 SE via D-Tap); a carrier may feed USB-C PD <= 65 W into the battery |
| Data | `/scanner/points` (PointCloud2, 10 Hz), `/livox/imu`, `/gnss/fix`, `/gnss/status`, `/tf_static`, `/scanner/cmd`; the Pi is PTP grandmaster / chrony server |
| Link | USB3-GbE or Wi-Fi + rmw_zenoh |
| Guide | `/pano/keyframe/compressed` (<= 1 Hz), `/guide/event`, shared voice queue (health > coach > guide) |

Robot-side design (chassis, drive, safety, brain host) is documented in
`trv_bot_brain_addendum.md` for reference and is developed elsewhere.
