"""Engineering estimates behind docs/design/engineering_requirements.md.

All results are ESTIMATES [INFERENCE]: textbook formulas with assumed material values.
Run: python tools/eng_calcs.py
"""
import math

E_PETG_CF = 4.0e9      # Pa, assumed in-plane modulus of printed PETG-CF (varies 2.5-6 GPa with print settings)
E_AL = 69e9            # Pa, 6061 aluminium
G = 9.81


def angle_to_px(angle_deg, px_per_deg=21.3):
    return angle_deg * px_per_deg


def angle_to_height_um(angle_deg, base_mm):
    return math.tan(math.radians(angle_deg)) * base_mm * 1000.0


def I_rect(b_mm, h_mm):
    """Second moment of area of a solid rectangle bending about the axis parallel to b (mm^4)."""
    return b_mm * h_mm ** 3 / 12.0


def I_box(outer_mm, wall_mm):
    inner = outer_mm - 2 * wall_mm
    return (outer_mm ** 4 - inner ** 4) / 12.0


def I_tube(od_mm, wall_mm):
    idm = od_mm - 2 * wall_mm
    return math.pi / 64.0 * (od_mm ** 4 - idm ** 4)


def cantilever_tip_mass_hz(E_pa, I_mm4, mass_kg, length_m):
    """First bending frequency of a massless cantilever with a tip mass."""
    k = 3.0 * E_pa * (I_mm4 * 1e-12) / length_m ** 3
    return math.sqrt(k / mass_kg) / (2 * math.pi)


def isolator(mass_kg, fn_hz, n_mounts=4):
    k_total = mass_kg * (2 * math.pi * fn_hz) ** 2
    return dict(k_total_n_per_mm=k_total / 1000.0, k_each_n_per_mm=k_total / 1000.0 / n_mounts,
                sag_mm=G / (2 * math.pi * fn_hz) ** 2 * 1000.0, isolation_starts_hz=math.sqrt(2) * fn_hz)


def transmissibility(f_hz, fn_hz, zeta=0.15):
    r = f_hz / fn_hz
    return math.sqrt((1 + (2 * zeta * r) ** 2) / ((1 - r * r) ** 2 + (2 * zeta * r) ** 2))


def thermal_growth_mm(alpha_per_k, length_mm, dT_k):
    return alpha_per_k * length_mm * dT_k


if __name__ == "__main__":
    print("Extrinsic budget: 0.05 deg = %.2f px on the X4 (21.3 px/deg) = %.0f um across a 60 mm base"
          % (angle_to_px(0.05), angle_to_height_um(0.05, 60)))
    m, L = 0.265, 0.113
    print("\nFirst bending mode, 265 g at the end of a 113 mm cantilever:")
    for name, E, I in (("printed plate 8 x 44 (first-pass drop cradle spine)", E_PETG_CF, I_rect(44, 8)),
                       ("printed closed box 30 x 30, wall 2.4", E_PETG_CF, I_box(30, 2.4)),
                       ("aluminium tube d16 x 1.5", E_AL, I_tube(16, 1.5)),
                       ("pair of aluminium rods d15 x 2 (camera-rail style)", E_AL, 2 * I_tube(15, 2))):
        print("  %-52s EI = %6.1f N.m2   f1 = %5.0f Hz" % (name, E * I * 1e-12, cantilever_tip_mass_hz(E, I, m, L)))
    iso = isolator(0.57, 30.0)
    print("\nIsolator for a 0.57 kg sensor head at 30 Hz: %.1f N/mm total, %.1f N/mm per mount (x4), sag %.2f mm, isolates above %.0f Hz"
          % (iso["k_total_n_per_mm"], iso["k_each_n_per_mm"], iso["sag_mm"], iso["isolation_starts_hz"]))
    for f in (10, 20, 30, 60, 100, 200):
        print("  transmissibility at %3d Hz (zeta 0.15): %.2f" % (f, transmissibility(f, 30.0)))
    print("\nThermal growth over 100 mm for +30 K: PETG %.2f mm, aluminium %.2f mm"
          % (thermal_growth_mm(65e-6, 100, 30), thermal_growth_mm(23e-6, 100, 30)))
