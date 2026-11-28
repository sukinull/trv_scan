"""Keep the numbers quoted in docs/design/engineering_requirements.md reproducible."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import eng_calcs as ec  # noqa: E402


def test_extrinsic_budget():
    assert ec.angle_to_px(0.05) == pytest.approx(1.07, abs=0.01)
    assert ec.angle_to_height_um(0.05, 60) == pytest.approx(52, abs=1)


def test_first_pass_spine_resonates_in_band():
    f = ec.cantilever_tip_mass_hz(ec.E_PETG_CF, ec.I_rect(44, 8), 0.265, 0.113)
    assert 30 < f < 50          # ~39 Hz: inside the band the IMU measures -> rejected structure


@pytest.mark.parametrize("E,I", [(ec.E_PETG_CF, ec.I_box(30, 2.4)), (ec.E_AL, ec.I_tube(16, 1.5)), (ec.E_AL, 2 * ec.I_tube(15, 2))])
def test_closed_sections_meet_stiffness_target(E, I):
    assert ec.cantilever_tip_mass_hz(E, I, 0.265, 0.113) >= 150


def test_isolator_sizing():
    iso = ec.isolator(0.57, 30.0)
    assert iso["k_each_n_per_mm"] == pytest.approx(5.1, abs=0.2)
    assert iso["sag_mm"] == pytest.approx(0.28, abs=0.02)
    assert ec.transmissibility(100, 30) < 0.2 and ec.transmissibility(10, 30) < 1.2
