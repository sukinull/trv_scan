"""trv_scan P0 adjustable rig - first-pass parametric parts (CadQuery).

Frame: +x forward, +y left, +z up. Origin = centre of the grip.
Right-hand D-guard sits on -y. All dimensions in mm.
Values marked PROVISIONAL are first-pass design choices that should migrate into
config/scanner_params.yaml once reviewed. Nothing here has been printed or fit-checked.
"""
import math
import cadquery as cq

# ---------------------------------------------------------------- parameters
def load_params(path):
    import yaml
    return yaml.safe_load(open(path, encoding="utf-8"))

D = dict(                       # PROVISIONAL first-pass design values
    end_block=(60.0, 44.0, 10.0),       # IF-END block on the handle (x, y, z)
    if_bolt_d=6.6, if_bolt_pitch=30.0,  # 2x 1/4"-20 clearance on the x axis
    if_dowel_d=4.1, if_dowel_y=14.0,    # 2 anti-twist dowels, symmetric -> reversible
    guard_w=20.0,                       # guard bar width along x
    tilt_base=(70.0, 50.0, 8.0),
    tilt_pivot_h=32.0,                  # pivot above IF face
    tilt_plate_gap=14.0,                # pivot -> underside of rocker plate
    tilt_plate=(70.0, 63.0, 6.0),
    tilt_ear_t=6.0, tilt_cheek_t=6.0, tilt_cheek_r=31.0, tilt_ear_r=11.0,
    detent_r=26.0, detent_step=15.0, detent_vernier=37.5, pin_d=3.1, pivot_d=5.3,
    acc_pattern=(28.0, 22.0),           # IF-ACC4: 4x M4 at (+-28, +-22)
    m4_clear=4.4, m4_insert=5.6, m3_clear=3.4, m3_insert=4.1,
    x4_deck_h=24.0, x4_deck_t=6.0, x4_lip_h=3.0, x4_lip_t=2.5, x4_fit=0.3,
    lidar_plate=(70.0, 70.0, 3.0),      # aluminium adapter plate (thermal path, carries the Livox hole pattern)
    lidar_plate_pattern=60.0,           # our own 4x M3 square pattern plate<->printed part
    lidar_clear=10.0,                   # Livox manual: >= 10 mm clearance around the sensor
    cradle_top_t=6.0, cradle_gap=12.0, cradle_foot_t=6.0,
    pi_tray=(95.0, 4.0, 66.0),          # PROVISIONAL until the Pi stack is measured
)


def _if_holes(wp, through):
    p = D["if_bolt_pitch"] / 2
    wp = wp.pushPoints([(-p, 0), (p, 0)]).hole(D["if_bolt_d"], through)
    wp = wp.pushPoints([(0, -D["if_dowel_y"]), (0, D["if_dowel_y"])]).hole(D["if_dowel_d"], through)
    return wp


# ---------------------------------------------------------------- handle frame
def handle_frame(P, right_hand=True):
    h = P["handle"]
    r = h["grip_d_mm"] / 2
    L = h["grip_len_mm"]
    gap = h["guard_hand_gap_mm"]
    bar = h["guard_bar_mm"]
    ex, ey, ez = D["end_block"]
    s = -1 if right_hand else 1
    grip = cq.Workplane("XY").circle(r).extrude(L).translate((0, 0, -L / 2))
    top = cq.Workplane("XY").box(ex, ey, ez).translate((0, 0, L / 2 + ez / 2))
    bot = cq.Workplane("XY").box(ex, ey, ez).translate((0, 0, -L / 2 - ez / 2))
    y_in = r + gap                      # inner face of the vertical bar
    y_mid = y_in + bar / 2
    vbar = cq.Workplane("XY").box(D["guard_w"], bar, L + 2 * ez).translate((0, s * y_mid, 0))
    arm_len = y_in + bar - ey / 2
    arm_y = s * (ey / 2 + arm_len / 2)
    arm_t = cq.Workplane("XY").box(D["guard_w"], arm_len, ez).translate((0, arm_y, L / 2 + ez / 2))
    arm_b = cq.Workplane("XY").box(D["guard_w"], arm_len, ez).translate((0, arm_y, -L / 2 - ez / 2))
    body = grip.union(top).union(bot).union(vbar).union(arm_t).union(arm_b)
    # IF-END holes, both ends
    body = _if_holes(body.faces(">Z").workplane(centerOption="CenterOfBoundBox", origin=(0, 0, 0)), ez + 2)
    body = _if_holes(body.faces("<Z").workplane(centerOption="CenterOfBoundBox", origin=(0, 0, 0)), ez + 2)
    # cable channel through the grip
    body = body.cut(cq.Workplane("XY").circle(5.0).extrude(L + 2 * ez + 2).translate((0, 0, -L / 2 - ez - 1)))
    # Pi tray mounting holes on the outer face of the guard (2x M3 inserts, 60 apart)
    for z in (-30, 30):
        y_start = (y_in + bar + 1) if s > 0 else (-y_in + 1)     # XZ workplane extrudes toward -y
        hole = cq.Workplane("XZ").circle(D["m3_insert"] / 2).extrude(bar + 2).translate((0, y_start, z))
        body = body.cut(hole)
    return body


def pi_tray(P, right_hand=True):
    h = P["handle"]
    s = -1 if right_hand else 1
    y_out = h["grip_d_mm"] / 2 + h["guard_hand_gap_mm"] + h["guard_bar_mm"]
    tx, ty, tz = D["pi_tray"]
    plate = cq.Workplane("XY").box(tx, ty, tz).translate((0, s * (y_out + ty / 2), 0))
    px, pz = P["compute"]["pi5_hole_pattern_mm"]
    for sx in (-1, 1):
        for sz in (-1, 1):
            post = cq.Workplane("XZ").circle(3.0).extrude(6.0).translate((sx * px / 2, 0, sz * pz / 2))
            post = post.translate((0, s * (y_out + ty) + (6.0 if s > 0 else 0.0), 0))
            plate = plate.union(post)
    for z in (-30, 30):
        hole = cq.Workplane("XZ").circle(D["m3_clear"] / 2).extrude(ty + 14).translate((0, s * y_out + (ty + 7 if s > 0 else 7), z))
        plate = plate.cut(hole)
    return plate


# ---------------------------------------------------------------- tilt mount
def tilt_base():
    """Bolts to IF-END; local origin = IF face centre, +z away from the handle."""
    bx, by, bz = D["tilt_base"]
    ph = D["tilt_pivot_h"]
    base = cq.Workplane("XY").box(bx, by, bz).translate((0, 0, bz / 2))
    base = _if_holes(base.faces(">Z").workplane(origin=(0, 0, 0)), bz + 2)
    et = D["tilt_ear_t"]
    er = D["tilt_ear_r"]
    for sy in (-1, 1):
        y0 = sy * (by / 2 - et / 2)
        col = cq.Workplane("XY").box(2 * er, et, ph - bz).translate((0, y0, bz + (ph - bz) / 2))
        disc = cq.Workplane("XZ").circle(er).extrude(et).translate((0, y0 + et / 2, ph))
        base = base.union(col).union(disc)
    base = base.cut(cq.Workplane("XZ").circle(D["pivot_d"] / 2).extrude(by + 2).translate((0, by / 2 + 1, ph)))
    # detent holes on R=detent_r below the pivot, drilled 8 deep from both side faces
    a = -45.0
    while a <= 45.001:
        x = D["detent_r"] * math.sin(math.radians(a))
        z = ph - D["detent_r"] * math.cos(math.radians(a))
        for sy in (-1, 1):
            yy = by / 2 + 0.01 if sy > 0 else -by / 2 + 8.0
            base = base.cut(cq.Workplane("XZ").circle(D["pin_d"] / 2).extrude(8.01).translate((x, yy, z)))
        a += D["detent_step"]
    return base


def tilt_rocker():
    """Rotating part; local origin = pivot axis centre. Plate is on +z."""
    px, py, pt = D["tilt_plate"]
    g = D["tilt_plate_gap"]
    by = D["tilt_base"][1]
    ct = D["tilt_cheek_t"]
    cr = D["tilt_cheek_r"]
    plate = cq.Workplane("XY").box(px, py, pt).translate((0, 0, g + pt / 2))
    ax, ay = D["acc_pattern"]
    plate = plate.faces(">Z").workplane(origin=(0, 0, 0)).pushPoints(
        [(ax, ay), (ax, -ay), (-ax, ay), (-ax, -ay)]).hole(D["m4_clear"], pt + 2)
    plate = plate.faces(">Z").workplane(origin=(0, 0, 0)).hole(12.0, pt + 2)  # cable / thumbscrew pass-through
    body = plate
    for sy in (-1, 1):
        y_face = sy * (by / 2 + 0.5)
        yc = y_face + (ct if sy > 0 else 0.0)
        disc = cq.Workplane("XZ").circle(cr).extrude(ct).translate((0, yc, 0))
        web = cq.Workplane("XY").box(2 * cr, ct, g).translate((0, y_face + sy * ct / 2, g / 2))
        cheek = disc.union(web)
        cheek = cheek.cut(cq.Workplane("XZ").circle(D["pivot_d"] / 2).extrude(ct + 2).translate((0, yc + 1, 0)))
        for ang in (0.0, D["detent_vernier"]):          # vernier: hole B gives the 7.5 deg half steps
            x = D["detent_r"] * math.sin(math.radians(ang))
            z = -D["detent_r"] * math.cos(math.radians(ang))
            cheek = cheek.cut(cq.Workplane("XZ").circle(D["pin_d"] / 2).extrude(ct + 2).translate((x, yc + 1, z)))
        body = body.union(cheek)
    return body


def tilt_stack_h():
    return D["tilt_pivot_h"] + D["tilt_plate_gap"] + D["tilt_plate"][2]


# ---------------------------------------------------------------- X4 carriage
def x4_carriage(P):
    """Bolts straight onto IF-END (or a rocker). Local origin = mounting face centre, +z up.
    Deck is raised so the 1/4-20 thumbscrew can be reached from front/back."""
    x4 = P["x4"]
    w, t = x4["body_w_mm"], x4["body_t_mm"]      # X4: width along x, thickness along y (lenses face +-y)
    dh, dt = D["x4_deck_h"], D["x4_deck_t"]
    deck = cq.Workplane("XY").box(70, 52, dt).translate((0, 0, dh + dt / 2))
    for sy in (-1, 1):
        wall = cq.Workplane("XY").box(70, 8, dh).translate((0, sy * 22, dh / 2))
        deck = deck.union(wall)
    f = D["x4_fit"]
    lt, lh = D["x4_lip_t"], D["x4_lip_h"]
    lip = (cq.Workplane("XY").rect(w + 2 * f + 2 * lt, t + 2 * f + 2 * lt).rect(w + 2 * f, t + 2 * f)
           .extrude(lh).translate((0, 0, dh + dt)))
    deck = deck.union(lip)
    deck = deck.cut(cq.Workplane("XY").box(20, t + 2 * f + 2 * lt + 2, lh + 1).translate((0, 0, dh + dt + lh / 2 + 0.5)))  # finger/cable notches
    deck = deck.cut(cq.Workplane("XY").circle(D["if_bolt_d"] / 2).extrude(dt + 2).translate((0, 0, dh - 1)))
    ax, ay = D["acc_pattern"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            deck = deck.cut(cq.Workplane("XY").circle(D["m4_insert"] / 2).extrude(8).translate((sx * ax, sy * ay, 0)))
    # IF-END bolts pass between the walls when mounted directly on the handle: add a floor strip
    floor = cq.Workplane("XY").box(60, 36, 5).translate((0, 0, 2.5))
    floor = _if_holes(floor.faces(">Z").workplane(origin=(0, 0, 0)), 7)
    return deck.union(floor)


def x4_dummy(P):
    """Envelope of the camera for checks/renders only (not a printed part)."""
    x4 = P["x4"]
    w, t, h = x4["body_w_mm"], x4["body_t_mm"], x4["body_h_mm"]
    body = cq.Workplane("XY").box(w, t, h).edges("|Y").fillet(x4["corner_r_mm"]).translate((0, 0, h / 2))
    zc = x4["lens_center_from_base_mm"]
    for sy in (-1, 1):
        dome = cq.Workplane("XZ").circle(x4["lens_ring_d_mm"] / 2).extrude(x4["lens_protrusion_mm"])
        dome = dome.translate((0, sy * t / 2 + (x4["lens_protrusion_mm"] if sy > 0 else 0), zc))
        body = body.union(dome)
    return body


# ---------------------------------------------------------------- LiDAR parts
def lidar_dummy(P):
    bx, by, bz = P["lidar"]["body_mm"]
    return cq.Workplane("XY").box(bx, by, bz).edges("|Z").fillet(8).translate((0, 0, bz / 2))


def lidar_plate():
    px, py, pt = D["lidar_plate"]
    pl = cq.Workplane("XY").box(px, py, pt).translate((0, 0, pt / 2))
    q = D["lidar_plate_pattern"] / 2
    return pl.faces(">Z").workplane(origin=(0, 0, 0)).pushPoints([(q, q), (q, -q), (-q, q), (-q, -q)]).hole(D["m3_clear"], pt + 2)


def lidar_seat():
    """Printed seat for the inverted / top-end case. Origin = rocker-side face, +z toward the LiDAR."""
    s = cq.Workplane("XY").box(70, 70, 6).translate((0, 0, 3))
    ax, ay = D["acc_pattern"]
    q = D["lidar_plate_pattern"] / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            s = s.cut(cq.Workplane("XY").circle(D["m4_insert"] / 2).extrude(7).translate((sx * ax, sy * ay, -0.5)))
            s = s.cut(cq.Workplane("XY").circle(D["m3_insert"] / 2).extrude(7).translate((sx * q, sy * q, -0.5)))
    return s


def drop_cradle(P):
    """LiDAR upright at the bottom end. Origin = face that bolts to the bottom rocker, +z pointing DOWN
    in the assembly (the caller flips it). Spine on the rear (-x)."""
    bz = P["lidar"]["body_mm"][2]
    half = P["lidar"]["body_mm"][0] / 2
    tt, gap, ft = D["cradle_top_t"], D["cradle_gap"], D["cradle_foot_t"]
    pt = D["lidar_plate"][2]
    sw = P["drop_cradle"]["spine_w_mm"]
    x_sp = -(half + D["lidar_clear"] + sw / 2)
    depth = tt + gap + bz + pt + ft
    top = cq.Workplane("XY").box(35 - (x_sp - sw / 2), 56, tt).translate(((35 + x_sp - sw / 2) / 2, 0, tt / 2))
    foot = cq.Workplane("XY").box(35 - (x_sp - sw / 2), 70, ft).translate(((35 + x_sp - sw / 2) / 2, 0, depth - ft / 2))
    spine = cq.Workplane("XY").box(sw, 44, depth).translate((x_sp, 0, depth / 2))
    body = top.union(foot).union(spine)
    for z0, z1 in ((tt, tt + 22), (depth - ft - 22, depth - ft)):      # gussets
        g = cq.Workplane("XY").box(14, 6, z1 - z0).translate((x_sp + sw / 2 + 7, 0, (z0 + z1) / 2))
        body = body.union(g)
    ax, ay = D["acc_pattern"]
    q = D["lidar_plate_pattern"] / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            body = body.cut(cq.Workplane("XY").circle(D["m4_insert"] / 2).extrude(tt + 1).translate((sx * ax, sy * ay, -0.5)))
            body = body.cut(cq.Workplane("XY").circle(D["m3_clear"] / 2).extrude(ft + 2).translate((sx * q, sy * q, depth - ft - 1)))
    body = body.cut(cq.Workplane("XY").circle(6).extrude(tt + 2).translate((0, 0, -1)))
    return body, dict(depth=depth, lidar_top=tt + gap, lidar_base=tt + gap + bz)
