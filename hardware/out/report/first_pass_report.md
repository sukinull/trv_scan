# trv_scan P0 - first-pass CAD report (computed, nothing printed or measured)

Params: `scanner_params.yaml` spec_version 1.2

## Parts (STEP re-import check, bbox <= 250 mm)

| Part | bbox mm | volume cm3 | re-import dV % | check |
|---|---|---|---|---|
| handle_frame_rh | 60.0 x 92.0 x 145.0 | 206.9 | 0.0000 | PASS |
| pi_tray | 95.0 x 10.0 x 66.0 | 25.7 | 0.0000 | PASS |
| tilt_base | 70.0 x 50.0 x 43.0 | 35.2 | 0.0000 | PASS |
| tilt_rocker | 70.0 x 63.0 x 62.0 | 57.8 | 0.0000 | PASS |
| x4_carriage | 70.0 x 52.0 x 33.0 | 58.9 | 0.0000 | PASS |
| lidar_seat | 70.0 x 70.0 x 6.0 | 28.5 | 0.0000 | PASS |
| drop_cradle | 85.4 x 70.0 x 87.0 | 93.2 | 0.0000 | PASS |
| lidar_plate_alu_drill_template | 70.0 x 70.0 x 3.0 | 14.6 | 0.0000 | PASS |

## Preset E_dumbbell_upright

- LiDAR tilt 22.5 deg; overall height 437.6 mm
- Mass (battery on belt) 1176 g; COM x,y,z = [-9.9, -16.3, -27.6] mm from grip centre

| Item | kind | g |
|---|---|---|
| handle_frame_rh | printed | 155.1 |
| pi_tray | printed | 19.3 |
| pi_stack_proxy | component | 170.0 |
| x4_carriage | printed | 44.2 |
| x4 | component | 203.0 |
| tilt_base_bottom | printed | 26.4 |
| tilt_rocker_bottom | printed | 43.4 |
| drop_cradle | printed | 69.9 |
| lidar_plate_alu | component | 40.0 |
| lidar | component | 265.0 |
| fasteners_cables_est | component | 140 |

LiDAR FOV intrusions (sensor-frame elevation, deg; azimuth 0 = forward, +-180 = rear, -90 = right):

| Part | el min | el max | az min | az max | % of FOV band |
|---|---|---|---|---|---|
| handle_frame_rh | 47.2 | 51.9 | -82.0 | -66.0 | 0.24 |
| pi_tray | 44.6 | 52.0 | -111.0 | -94.0 | 0.51 |
| pi_stack_proxy | 39.8 | 52.0 | -105.0 | -60.0 | 1.45 |
| hand_proxy | 51.6 | 52.0 | -180.0 | 179.0 | 0.34 |
| tilt_rocker_bottom | 35.3 | 52.0 | -178.0 | 178.0 | 15.08 |
| drop_cradle | -6.6 | 52.0 | -180.0 | 180.0 | 21.47 |

Camera: highest world elevation at which any rig part is visible, per lens:

- lens_left: -69.2 deg  ({'handle_frame_rh': -74.7, 'hand_proxy': -70.1, 'x4_carriage': -69.2, 'tilt_base_bottom': -78.7, 'tilt_rocker_bottom': -78.5, 'drop_cradle': -75.3, 'lidar_plate_alu': -77.2, 'lidar': -78.2})
- lens_right: -60.7 deg  ({'handle_frame_rh': -68.8, 'pi_tray': -67.3, 'pi_stack_proxy': -60.7, 'hand_proxy': -70.1, 'x4_carriage': -69.2, 'tilt_base_bottom': -78.7, 'tilt_rocker_bottom': -78.5, 'drop_cradle': -75.3, 'lidar_plate_alu': -77.2, 'lidar': -78.2})

## Preset F_dumbbell_inverted

- LiDAR tilt -22.5 deg; overall height 419.6 mm
- Mass (battery on belt) 1128 g; COM x,y,z = [5.9, -17.0, -17.0] mm from grip centre

| Item | kind | g |
|---|---|---|
| handle_frame_rh | printed | 155.1 |
| pi_tray | printed | 19.3 |
| pi_stack_proxy | component | 170.0 |
| x4_carriage | printed | 44.2 |
| x4 | component | 203.0 |
| tilt_base_bottom | printed | 26.4 |
| tilt_rocker_bottom | printed | 43.4 |
| lidar_seat | printed | 21.4 |
| lidar_plate_alu | component | 40.0 |
| lidar | component | 265.0 |
| fasteners_cables_est | component | 140 |

LiDAR FOV intrusions (sensor-frame elevation, deg; azimuth 0 = forward, +-180 = rear, -90 = right):

| Part | el min | el max | az min | az max | % of FOV band |
|---|---|---|---|---|---|
| none | | | | | |

Camera: highest world elevation at which any rig part is visible, per lens:

- lens_left: -69.5 deg  ({'handle_frame_rh': -74.5, 'hand_proxy': -70.1, 'x4_carriage': -69.5, 'tilt_base_bottom': -78.7, 'tilt_rocker_bottom': -78.5, 'lidar_seat': -78.0, 'lidar_plate_alu': -78.0, 'lidar': -78.3})
- lens_right: -60.7 deg  ({'handle_frame_rh': -68.8, 'pi_tray': -67.3, 'pi_stack_proxy': -60.7, 'hand_proxy': -70.1, 'x4_carriage': -69.6, 'tilt_base_bottom': -78.7, 'tilt_rocker_bottom': -78.5, 'lidar_seat': -78.0, 'lidar_plate_alu': -78.0, 'lidar': -78.3})
