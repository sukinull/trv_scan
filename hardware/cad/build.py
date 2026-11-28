"""Build presets E / F of the P0 rig, export parts, run first-pass validator, render previews.
Usage: python3 build.py <scanner_params.yaml> <out_dir>
"""
import sys, os, math, json
import numpy as np
import cadquery as cq
import parts as pt

PARAMS, OUT = sys.argv[1], sys.argv[2]
P = pt.load_params(PARAMS)
D = pt.D
os.makedirs(OUT + "/step", exist_ok=True); os.makedirs(OUT + "/stl", exist_ok=True); os.makedirs(OUT + "/report", exist_ok=True)

OC_ABOVE_BASE = P["lidar"].get("oc_above_base_mm") or 47.0      # from the vendor STEP via params; 47.0 only if the key is missing
OC_PROVISIONAL = P["lidar"].get("oc_above_base_mm") is None
HAND_R = P["drop_cradle"]["hand_radius_mm"]
L = P["handle"]["grip_len_mm"]; EZ = D["end_block"][2]
Z_TOP = L / 2 + EZ; Z_BOT = -Z_TOP
FOV = P["lidar"]["fov_v_deg"]


def rot_y(shape, deg, about):
    return shape.rotate((about[0], 0, about[2]), (about[0], 1, about[2]), deg) if abs(deg) > 1e-9 else shape


def flip_down(shape):
    """Turn a part modelled with +z 'away from handle' into the bottom-end orientation."""
    return shape.rotate((0, 0, 0), (1, 0, 0), 180)


def build(preset):
    cfg = P["head_config"]["presets"][preset]
    items = []   # (name, shape, kind, mass_g or None)  kind: printed | component | proxy
    items.append(("handle_frame_rh", pt.handle_frame(P), "printed", None))
    items.append(("pi_tray", pt.pi_tray(P), "printed", None))
    hy = -(P["handle"]["grip_d_mm"] / 2 + P["handle"]["guard_hand_gap_mm"] + P["handle"]["guard_bar_mm"] + D["pi_tray"][1] + 6 + 15)
    items.append(("pi_stack_proxy", cq.Workplane("XY").box(85, 30, 56).translate((0, hy, 0)), "component", 170.0))
    items.append(("hand_proxy", cq.Workplane("XY").circle(HAND_R).extrude(100).translate((0, 0, -50)), "proxy", 0.0))

    # ---- top end
    top = cfg["top"]
    info = {}
    if top["attach"] == "x4":
        car = pt.x4_carriage(P).translate((0, 0, Z_TOP))
        z_base = Z_TOP + D["x4_deck_h"] + D["x4_deck_t"]
        cam = pt.x4_dummy(P).translate((0, 0, z_base))
        if top.get("x4_yaw_deg", 0):
            car = car.rotate((0, 0, 0), (0, 0, 1), top["x4_yaw_deg"]); cam = cam.rotate((0, 0, 0), (0, 0, 1), top["x4_yaw_deg"])
        items += [("x4_carriage", car, "printed", None), ("x4", cam, "component", float(P["x4"]["mass_g"]))]
        info["x4_base_z"] = z_base
        info["lens_z"] = z_base + P["x4"]["lens_center_from_base_mm"]
        info["top_z"] = z_base + P["x4"]["body_h_mm"]
    # ---- bottom end
    bot = cfg["bottom"]
    if bot["attach"] == "lidar":
        tilt = float(bot["tilt_deg"])
        base = flip_down(pt.tilt_base()).translate((0, 0, Z_BOT))
        piv = (0.0, 0.0, Z_BOT - D["tilt_pivot_h"])
        rocker = flip_down(pt.tilt_rocker()).translate(piv)
        face_z = piv[2] - D["tilt_plate_gap"] - D["tilt_plate"][2]      # rocker face (pointing down) at tilt 0
        bz = P["lidar"]["body_mm"][2]; plt = D["lidar_plate"][2]
        group = [("tilt_rocker_bottom", rocker, "printed", None)]
        if bot.get("lidar_inverted"):
            seat = flip_down(pt.lidar_seat()).translate((0, 0, face_z))
            plate = flip_down(pt.lidar_plate()).translate((0, 0, face_z - 6))
            lid = flip_down(pt.lidar_dummy(P)).translate((0, 0, face_z - 6 - plt))
            oc = np.array([0, 0, face_z - 6 - plt - OC_ABOVE_BASE]); up = np.array([0, 0, -1.0])
            group += [("lidar_seat", seat, "printed", None), ("lidar_plate_alu", plate, "component", 40.0), ("lidar", lid, "component", float(P["lidar"]["mass_g"]))]
            low_z = face_z - 6 - plt - bz
        else:
            cr, ci = pt.drop_cradle(P)
            cradle = flip_down(cr).translate((0, 0, face_z))
            lid_base_z = face_z - ci["lidar_base"]
            lid = pt.lidar_dummy(P).translate((0, 0, lid_base_z))
            plate = pt.lidar_plate().translate((0, 0, lid_base_z - plt))
            oc = np.array([0, 0, lid_base_z + OC_ABOVE_BASE]); up = np.array([0, 0, 1.0])
            group += [("drop_cradle", cradle, "printed", None), ("lidar_plate_alu", plate, "component", 40.0), ("lidar", lid, "component", float(P["lidar"]["mass_g"]))]
            low_z = face_z - ci["depth"]
        # apply tilt about the pivot (positive = forward edge down)
        th = math.radians(tilt); R = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
        pv = np.array(piv)
        oc = pv + R @ (oc - pv); up = R @ up
        group = [(n, rot_y(s, tilt, piv), k, m) for n, s, k, m in group]
        items.append(("tilt_base_bottom", base, "printed", None)); items += group
        info.update(lidar_oc=oc.tolist(), lidar_up=up.tolist(), low_z=low_z, tilt=tilt)
    return items, info


def sample(shape, spacing=3.0):
    pts = []
    for s in shape.solids().vals():
        v, tris = s.tessellate(0.3)
        V = np.array([[p.x, p.y, p.z] for p in v])
        for a, b, c in tris:
            A, B, C = V[a], V[b], V[c]
            area = 0.5 * np.linalg.norm(np.cross(B - A, C - A))
            n = max(1, int(area / (spacing * spacing)))
            r = np.random.rand(n, 2); m = r.sum(1) > 1; r[m] = 1 - r[m]
            pts.append(A + r[:, :1] * (B - A) + r[:, 1:] * (C - A))
        pts.append(V)
    return np.vstack(pts)


def validate(preset, items, info):
    np.random.seed(0)
    rep = {"preset": preset}
    dens = 1.25 * 0.6 / 1000.0                       # g/mm3: PETG-CF x shell+infill factor (estimate)
    rows = []; m_tot = 0.0; mom = np.zeros(3)
    for n, s, k, m in items:
        if k == "proxy": continue
        sol = s.val() if len(s.solids().vals()) == 1 else cq.Compound.makeCompound(s.solids().vals())
        c = cq.Shape.centerOfMass(sol)
        mass = m if m is not None else sol.Volume() * dens
        rows.append((n, k, round(mass, 1))); m_tot += mass; mom += mass * np.array([c.x, c.y, c.z])
    extra = 60 + 80                                  # fasteners + cables (estimate)
    m_tot += extra
    rep["mass_rows"] = rows + [("fasteners_cables_est", "component", extra)]
    rep["mass_total_g"] = round(m_tot, 0)
    rep["com_mm"] = [round(float(x), 1) for x in (mom / m_tot)]
    if "top_z" in info and "low_z" in info:
        rep["overall_height_mm"] = round(info["top_z"] - info["low_z"], 1)
    # ---- LiDAR FOV intrusion
    oc = np.array(info["lidar_oc"]); up = np.array(info["lidar_up"])
    intr = {}
    for n, s, k, m in items:
        if n in ("lidar", "lidar_plate_alu", "lidar_seat"): continue
        pts = sample(s); d = pts - oc; rng = np.linalg.norm(d, axis=1)
        el = np.degrees(np.arcsin(np.clip(d @ up / np.maximum(rng, 1e-6), -1, 1)))
        az = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
        msk = (el > FOV[0]) & (el < FOV[1]) & (rng > 20)
        if msk.any():
            # blocked share of the FOV band, on a 2 deg grid
            cells = set(zip((az[msk] // 2).astype(int), (el[msk] // 2).astype(int)))
            band = (360 / 2) * ((FOV[1] - FOV[0]) / 2)
            intr[n] = dict(el_min=round(float(el[msk].min()), 1), el_max=round(float(el[msk].max()), 1),
                           az_min=round(float(az[msk].min()), 0), az_max=round(float(az[msk].max()), 0),
                           fov_cells_pct=round(100 * len(cells) / band, 2))
    rep["lidar_fov_intrusions"] = intr
    # ---- camera occlusion (world elevation of anything seen by either lens)
    if "lens_z" in info:
        t = P["x4"]["body_t_mm"] / 2 + P["x4"]["lens_protrusion_mm"]
        cam = {}
        for sy, lname in ((1, "lens_left"), (-1, "lens_right")):
            c0 = np.array([0, sy * t, info["lens_z"]]); axis = np.array([0, sy, 0.0])
            worst = {}
            for n, s, k, m in items:
                if n in ("x4",): continue
                pts = sample(s); d = pts - c0; rng = np.linalg.norm(d, axis=1)
                off = np.degrees(np.arccos(np.clip(d @ axis / np.maximum(rng, 1e-6), -1, 1)))
                el = np.degrees(np.arcsin(np.clip(d[:, 2] / np.maximum(rng, 1e-6), -1, 1)))
                msk = off < 100.0
                if msk.any(): worst[n] = round(float(el[msk].max()), 1)
            cam[lname] = dict(highest_occluder_elevation_deg=max(worst.values()) if worst else None, by_part=worst)
        rep["camera"] = cam
    return rep


def render(items, path, title):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    col = {"printed": "#8a8a86", "component": "#7F77DD", "proxy": None}
    special = {"x4": "#D85A30", "lidar": "#534AB7", "pi_stack_proxy": "#1D9E75", "lidar_plate_alu": "#c9c9c9"}
    fig = plt.figure(figsize=(12, 8))
    for i, (elev, azim, lab) in enumerate(((0, -90, "side (forward = right)"), (0, 0, "front"), (18, -55, "3/4"))):
        ax = fig.add_subplot(1, 3, i + 1, projection="3d")
        for n, s, k, m in items:
            c = special.get(n, col[k])
            if c is None: continue
            for sol in s.solids().vals():
                v, tris = sol.tessellate(0.4)
                V = np.array([[p.x, p.y, p.z] for p in v])
                ax.add_collection3d(Poly3DCollection(V[np.array(tris)], facecolor=c, edgecolor="#00000022", linewidths=0.2, alpha=1.0))
        ax.set_xlim(-130, 130); ax.set_ylim(-130, 130); ax.set_zlim(-230, 250)
        ax.set_box_aspect((260, 260, 480), zoom=1.35); ax.view_init(elev=elev, azim=azim); ax.set_axis_off(); ax.set_title(lab, fontsize=10)
    fig.suptitle(title, fontsize=12); fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


def export_parts():
    cr, _ = pt.drop_cradle(P)
    plist = {"handle_frame_rh": pt.handle_frame(P), "pi_tray": pt.pi_tray(P), "tilt_base": pt.tilt_base(),
             "tilt_rocker": pt.tilt_rocker(), "x4_carriage": pt.x4_carriage(P), "lidar_seat": pt.lidar_seat(),
             "drop_cradle": cr, "lidar_plate_alu_drill_template": pt.lidar_plate()}
    lines = []
    for n, s in plist.items():
        f = f"{OUT}/step/{n}.step"
        cq.exporters.export(s, f); cq.exporters.export(s, f"{OUT}/stl/{n}.stl")
        back = cq.importers.importStep(f)                       # re-import in the same process
        v0, v1 = s.val().Volume(), back.val().Volume()
        b0, b1 = s.val().BoundingBox(), back.val().BoundingBox()
        dv = abs(v1 - v0) / v0 * 100
        db = max(abs(b0.xlen - b1.xlen), abs(b0.ylen - b1.ylen), abs(b0.zlen - b1.zlen))
        ok = dv < 0.1 and db < 0.05 and max(b0.xlen, b0.ylen, b0.zlen) <= P["print"]["part_bbox_max_mm"]
        lines.append(f"| {n} | {b0.xlen:.1f} x {b0.ylen:.1f} x {b0.zlen:.1f} | {v0/1000:.1f} | {dv:.4f} | {'PASS' if ok else 'FAIL'} |")
    return lines


if __name__ == "__main__":
    part_lines = export_parts()
    md = ["# trv_scan P0 - first-pass CAD report (computed, nothing printed or measured)", "",
          f"Params: `{os.path.basename(PARAMS)}` spec_version {P['meta']['spec_version']}", "",
          "## Parts (STEP re-import check, bbox <= %d mm)" % P["print"]["part_bbox_max_mm"], "",
          "| Part | bbox mm | volume cm3 | re-import dV % | check |", "|---|---|---|---|---|"] + part_lines + [""]
    if OC_PROVISIONAL:
        md += [f"**LiDAR optical-centre height is PROVISIONAL ({OC_ABOVE_BASE} mm above base, not from the Livox drawing).** FOV numbers below move with it.", ""]
    for preset in ("E_dumbbell_upright", "F_dumbbell_inverted"):
        items, info = build(preset)
        rep = validate(preset, items, info)
        asm = cq.Assembly()
        for n, s, k, m in items:
            if k != "proxy": asm.add(s, name=n)
        asm.save(f"{OUT}/step/assembly_{preset}.step")
        render(items, f"{OUT}/report/preview_{preset}.png", f"{preset} (first pass)")
        json.dump(rep, open(f"{OUT}/report/{preset}.json", "w"), indent=1)
        md += [f"## Preset {preset}", "",
               f"- LiDAR tilt {info['tilt']} deg; overall height {rep.get('overall_height_mm')} mm",
               f"- Mass (battery on belt) {rep['mass_total_g']:.0f} g; COM x,y,z = {rep['com_mm']} mm from grip centre", "",
               "| Item | kind | g |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a, b, c in rep["mass_rows"]] + ["",
               "LiDAR FOV intrusions (sensor-frame elevation, deg; azimuth 0 = forward, +-180 = rear, -90 = right):", "",
               "| Part | el min | el max | az min | az max | % of FOV band |", "|---|---|---|---|---|---|"]
        md += [f"| {n} | {v['el_min']} | {v['el_max']} | {v['az_min']} | {v['az_max']} | {v['fov_cells_pct']} |" for n, v in rep["lidar_fov_intrusions"].items()] or ["| none | | | | | |"]
        md += ["", "Camera: highest world elevation at which any rig part is visible, per lens:", ""]
        for ln, v in rep["camera"].items():
            md += [f"- {ln}: {v['highest_occluder_elevation_deg']} deg  ({v['by_part']})"]
        md += [""]
    open(f"{OUT}/report/first_pass_report.md", "w").write("\n".join(md))
    print("\n".join(md))
