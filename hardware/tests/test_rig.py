"""Computed checks for the P0 rig. Run from the repository root: `make test`."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "hardware", "cad"))
sys.argv = ["build.py", os.path.join(ROOT, "config", "scanner_params.yaml"), os.path.join(ROOT, "hardware", "out")]

import build as b  # noqa: E402
import parts as pt  # noqa: E402

P = b.P


def _bbox(shape):
    bb = shape.val().BoundingBox()
    return bb.xlen, bb.ylen, bb.zlen


@pytest.mark.parametrize("name,gen", [
    ("handle_frame", lambda: pt.handle_frame(P)),
    ("tilt_base", pt.tilt_base),
    ("tilt_rocker", pt.tilt_rocker),
    ("x4_carriage", lambda: pt.x4_carriage(P)),
    ("lidar_seat", pt.lidar_seat),
    ("drop_cradle", lambda: pt.drop_cradle(P)[0]),
    ("pi_tray", lambda: pt.pi_tray(P)),
])
def test_part_fits_printer(name, gen):
    assert max(_bbox(gen())) <= P["print"]["part_bbox_max_mm"], name


def test_tilt_stack_height_is_reported():
    assert pt.tilt_stack_h() == pytest.approx(52.0)


def _report(preset):
    items, info = b.build(preset)
    return b.validate(preset, items, info)


def test_preset_f_does_not_block_lidar():
    rep = _report("F_dumbbell_inverted")
    assert rep["lidar_fov_intrusions"] == {}


def test_preset_f_camera_clear_above_minus_55():
    rep = _report("F_dumbbell_inverted")
    for lens in rep["camera"].values():
        assert lens["highest_occluder_elevation_deg"] < -55.0


def test_preset_f_mass_and_height_budget():
    rep = _report("F_dumbbell_inverted")
    assert rep["mass_total_g"] <= P["layout"]["head_mass_max_g"]
    assert abs(rep["com_mm"][2]) <= 40.0


def test_preset_e_is_known_to_fail():
    """Baseline to beat (spec SC-009): the first drop-cradle design blocks the LiDAR."""
    rep = _report("E_dumbbell_upright")
    blocked = sum(v["fov_cells_pct"] for v in rep["lidar_fov_intrusions"].values())
    assert blocked > 5.0
