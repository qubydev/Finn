"""
Room + furniture builders (exec'd after lib/setkit.py and lib/propkit.py).
Room frame: floor centred on x = 0, from y = 0 (open front, where cameras live) to y = d (back wall).
Walls never cast shadows, so the sun lights the room through them.
Doors are groups whose origin is the hinge: rotate the door group's Z to open it.
"""
WALL_T = 0.12
WALL_SHADOW = globals().get("WALL_SHADOW", False)   # closed interiors set this True

def floor(name, w, d, mat, parent, z=0.0, t=0.06):
    return box(name, (w, d, t), (0, d / 2, z - t / 2), mat, parent=parent, bevel=0.0, ol=0.004)

def wall(name, x0, x1, y0, y1, h, mat, parent, openings=(), z0=0.0):
    """straight wall from (x0, y0) to (x1, y1), with openings [(centre offset along the wall, width, height, sill)]"""
    a = Vector((x0, y0)); b_ = Vector((x1, y1))
    L = (b_ - a).length
    u = (b_ - a).normalized()
    rz = math.degrees(math.atan2(u.y, u.x))
    g = group(name, (a.x, a.y, z0), rz, parent)
    cuts = sorted([(c - w / 2, c + w / 2, hh, sill) for (c, w, hh, sill) in openings])
    x = 0.0
    k = 0
    for (c0, c1, hh, sill) in cuts:
        if c0 > x:
            box('%s_s%d' % (name, k), (c0 - x, WALL_T, h), ((x + c0) / 2, 0, h / 2), mat, parent=g, bevel=0, ol=0.004, shadow=WALL_SHADOW); k += 1
        box('%s_top%d' % (name, k), (c1 - c0, WALL_T, h - hh - sill), ((c0 + c1) / 2, 0, (hh + sill + h) / 2), mat, parent=g,
            bevel=0, ol=0.004, shadow=WALL_SHADOW)
        if sill > 0:
            box('%s_sill%d' % (name, k), (c1 - c0, WALL_T, sill), ((c0 + c1) / 2, 0, sill / 2), mat, parent=g, bevel=0, ol=0.004, shadow=WALL_SHADOW)
        k += 1
        x = c1
    if x < L:
        box('%s_s%d' % (name, k), (L - x, WALL_T, h), ((x + L) / 2, 0, h / 2), mat, parent=g, bevel=0, ol=0.004, shadow=WALL_SHADOW)
    # skirting board on the room side (local -Y side for walls drawn left -> right along the back)
    return g

def skirting(name, x0, x1, y, parent, side=-1, mat='trim', rz=0):
    L = abs(x1 - x0)
    return box(name, (L, 0.02, 0.09), ((x0 + x1) / 2, y + side * (WALL_T / 2 + 0.01), 0.045), mat, parent=parent, bevel=0.003, ol=0.003)

def shell(name, w, d, h, wall_mat, floor_mat, parent, left=True, right=True, back_openings=(), left_openings=(),
          right_openings=(), ceiling='trim'):
    """floor + back wall (+ side walls). Openings are measured from the wall's start:
    back wall runs left -> right (x = -w/2 .. w/2), side walls run front -> back"""
    floor(name + '_Floor', w, d, floor_mat, parent)
    if ceiling:
        box(name + '_Ceiling', (w + 2 * WALL_T, d, 0.06), (0, d / 2, h + 0.03), ceiling, parent=parent, bevel=0, ol=0.004, shadow=WALL_SHADOW)
    wall(name + '_WallBack', -w / 2 - WALL_T / 2, w / 2 + WALL_T / 2, d + WALL_T / 2, d + WALL_T / 2, h, wall_mat, parent, back_openings)
    box(name + '_SkirtBack', (w, 0.02, 0.09), (0, d - 0.01, 0.045), 'trim', parent=parent, bevel=0.003, ol=0.003)
    if left:
        wall(name + '_WallLeft', -w / 2 - WALL_T / 2, -w / 2 - WALL_T / 2, 0, d, h, wall_mat, parent, left_openings)
        box(name + '_SkirtLeft', (0.02, d, 0.09), (-w / 2 + 0.01, d / 2, 0.045), 'trim', parent=parent, bevel=0.003, ol=0.003)
    if right:
        wall(name + '_WallRight', w / 2 + WALL_T / 2, w / 2 + WALL_T / 2, 0, d, h, wall_mat, parent, right_openings)
        box(name + '_SkirtRight', (0.02, d, 0.09), (w / 2 - 0.01, d / 2, 0.045), 'trim', parent=parent, bevel=0.003, ol=0.003)

def window(name, loc, rz, parent, w=1.0, h=1.1, night=False, curtains=None):
    """window on a wall surface (loc = centre, on the room side). Faces -Y at rz=0"""
    g = group(name, loc, rz, parent)
    box(name + '_glass', (w, 0.02, h), (0, 0.01, 0), 'night_win' if night else 'sky_win', parent=g, bevel=0, ol=0, shadow=False)
    for sx in (-1, 1):
        box('%s_jamb%d' % (name, sx), (0.06, 0.06, h + 0.06), (sx * (w / 2 + 0.03) * 1.0, -0.01, 0), 'trim', parent=g, bevel=0.01, ol=0.003)
    box(name + '_head', (w + 0.12, 0.06, 0.06), (0, -0.01, h / 2 + 0.03), 'trim', parent=g, bevel=0.01, ol=0.003)
    box(name + '_sill', (w + 0.20, 0.12, 0.05), (0, -0.04, -h / 2 - 0.025), 'trim', parent=g, bevel=0.01, ol=0.003)
    box(name + '_mullion', (0.035, 0.03, h), (0, -0.005, 0), 'trim', parent=g, bevel=0.005, ol=0.002)
    box(name + '_transom', (w, 0.03, 0.035), (0, -0.005, h * 0.12), 'trim', parent=g, bevel=0.005, ol=0.002)
    if curtains:
        for sx in (-1, 1):
            box('%s_curtain%d' % (name, sx), (0.26, 0.05, h + 0.35), (sx * (w / 2 + 0.10), -0.06, 0.02), curtains,
                parent=g, bevel=0.03, ol=0.004)
        tube(name + '_rod', [(-w / 2 - 0.3, -0.07, h / 2 + 0.22), (w / 2 + 0.3, -0.07, h / 2 + 0.22)], 0.012, 'wood_dk', parent=g, ol=0.002, nu=8)
    return g

def door(name, loc, rz, parent, w=0.86, h=2.0, mat='offwhite', knob_side=1, frame=True, swing=0.0):
    """door in a wall opening. loc = opening centre at floor level, faces -Y at rz=0.
    Returns the hinge group <name>_Hinge: rotate its Z (degrees: swing) to open."""
    g = group(name, loc, rz, parent)
    if frame:
        for sx in (-1, 1):
            box('%s_jamb%d' % (name, sx), (0.07, WALL_T + 0.04, h + 0.05), (sx * (w / 2 + 0.035), 0, (h + 0.05) / 2), 'trim',
                parent=g, bevel=0.01, ol=0.003)
        box(name + '_head', (w + 0.14, WALL_T + 0.04, 0.07), (0, 0, h + 0.05), 'trim', parent=g, bevel=0.01, ol=0.003)
    hx = -knob_side * w / 2
    hinge = group(name + '_Hinge', (hx, -WALL_T / 2 + 0.03, 0), swing, g)
    box(name + '_slab', (w - 0.02, 0.045, h - 0.01), (-hx, 0, h / 2), mat, parent=hinge, bevel=0.008, ol=0.004)
    for k, (pz, ph) in enumerate(((h * 0.70, h * 0.36), (h * 0.27, h * 0.36))):
        box('%s_panel%d' % (name, k), (w * 0.62, 0.012, ph), (-hx, -0.026, pz), mat, parent=hinge, bevel=0.01, ol=0.0025)
    for sy in (-1, 1):
        ball('%s_knob%d' % (name, sy), (0.028, 0.028, 0.028), (-hx + knob_side * (w / 2 - 0.09), sy * 0.05, 1.0), 'gold',
             parent=hinge, ol=0.002)
    return hinge

# ---- furniture --------------------------------------------------------------------------------
def bed(name, loc, rz, parent, w=1.0, L=2.0, blanket='blue', pillow='white', frame='wood'):
    """headboard at local +Y; mattress top z ~ 0.48"""
    g = group(name, loc, rz, parent)
    box(name + '_frame', (w + 0.06, L + 0.04, 0.26), (0, 0, 0.17), frame, parent=g, bevel=0.02, ol=0.005)
    box(name + '_mattress', (w, L, 0.20), (0, 0, 0.38), 'white', parent=g, bevel=0.05, ol=0.005)
    box(name + '_blanket', (w + 0.04, L * 0.66, 0.06), (0, -L * 0.17, 0.47), blanket, parent=g, bevel=0.03, ol=0.005)
    box(name + '_pillow', (w * 0.72, 0.36, 0.13), (0, L / 2 - 0.26, 0.52), pillow, parent=g, bevel=0.05, ol=0.004)
    box(name + '_head', (w + 0.10, 0.07, 0.90), (0, L / 2 + 0.035, 0.45), frame, parent=g, bevel=0.03, ol=0.005)
    return g

def desk(name, loc, rz, parent, w=1.2, d=0.6, h=0.68, mat='wood_lt', drawers=True):
    g = group(name, loc, rz, parent)
    box(name + '_top', (w, d, 0.04), (0, 0, h - 0.02), mat, parent=g, bevel=0.01, ol=0.004)
    for sx in (-1, 1):
        box('%s_leg%d' % (name, sx), (0.05, d - 0.06, h - 0.04), (sx * (w / 2 - 0.04), 0, (h - 0.04) / 2), mat, parent=g, bevel=0.01, ol=0.003)
    if drawers:
        box(name + '_drawers', (0.40, d - 0.08, h - 0.10), (w / 2 - 0.26, 0, (h - 0.08) / 2 + 0.02), mat, parent=g, bevel=0.01, ol=0.004)
        for k in range(3):
            z = 0.12 + (h - 0.22) * (k + 0.5) / 3
            box('%s_handle%d' % (name, k), (0.10, 0.02, 0.018), (w / 2 - 0.26, -(d - 0.08) / 2 - 0.01, z), 'metal', parent=g, bevel=0.004, ol=0.0015)
    return g

def chair(name, loc, rz, parent, mat='wood', seat=0.42):
    """backrest at local +Y; sit facing -Y"""
    g = group(name, loc, rz, parent)
    box(name + '_seat', (0.42, 0.40, 0.04), (0, 0, seat), mat, parent=g, bevel=0.01, ol=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('%s_leg%d%d' % (name, sx, sy), (0.035, 0.035, seat), (sx * 0.17, sy * 0.16, seat / 2), mat, parent=g, bevel=0.005, ol=0.002)
    box(name + '_back', (0.42, 0.04, 0.42), (0, 0.18, seat + 0.24), mat, parent=g, bevel=0.012, ol=0.003)
    return g

def table_round(name, loc, parent, r=0.55, h=0.68, mat='wood'):
    g = group(name, loc, 0, parent)
    cyl(name + '_top', r, 0.04, (0, 0, h - 0.02), mat, parent=g, ol=0.004)
    cyl(name + '_post', 0.05, h - 0.06, (0, 0, (h - 0.04) / 2 + 0.02), mat, parent=g, ol=0.003)
    cyl(name + '_foot', 0.26, 0.04, (0, 0, 0.02), mat, parent=g, ol=0.003)
    return g

def table_rect(name, loc, rz, parent, w=1.2, d=0.6, h=0.42, mat='wood'):
    g = group(name, loc, rz, parent)
    box(name + '_top', (w, d, 0.05), (0, 0, h - 0.025), mat, parent=g, bevel=0.012, ol=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('%s_leg%d%d' % (name, sx, sy), (0.05, 0.05, h - 0.05), (sx * (w / 2 - 0.06), sy * (d / 2 - 0.06), (h - 0.05) / 2),
                mat, parent=g, bevel=0.008, ol=0.002)
    return g

def couch(name, loc, rz, parent, w=2.1, mat='teal', cushion=None):
    """backrest at local +Y; seat top z ~ 0.46"""
    cushion = cushion or mat
    g = group(name, loc, rz, parent)
    box(name + '_base', (w, 0.86, 0.30), (0, 0, 0.22), mat, parent=g, bevel=0.05, ol=0.005)
    box(name + '_back', (w, 0.22, 0.52), (0, 0.33, 0.58), mat, parent=g, bevel=0.08, ol=0.005)
    for sx in (-1, 1):
        box('%s_arm%d' % (name, sx), (0.20, 0.86, 0.44), (sx * (w / 2 - 0.10), 0, 0.40), mat, parent=g, bevel=0.07, ol=0.005)
    n = 3 if w > 1.6 else 2
    cw = (w - 0.40) / n
    for k in range(n):
        x = -w / 2 + 0.20 + cw * (k + 0.5)
        box('%s_cushion%d' % (name, k), (cw - 0.02, 0.62, 0.12), (x, -0.08, 0.42), cushion, parent=g, bevel=0.05, ol=0.004)
        box('%s_backcush%d' % (name, k), (cw - 0.04, 0.14, 0.36), (x, 0.17, 0.66), cushion, parent=g, bevel=0.06, ol=0.004)
    for k, (bx, c) in enumerate(((-w / 2 + 0.34, 'yellow'), (w / 2 - 0.34, 'pink'))):
        box('%s_pillow%d' % (name, k), (0.30, 0.12, 0.30), (bx, 0.08, 0.64), c, rot=(0, 0, 0), parent=g, bevel=0.06, ol=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('%s_foot%d%d' % (name, sx, sy), 0.025, 0.07, (sx * (w / 2 - 0.1), sy * 0.34, 0.035), 'wood_dk', parent=g, ol=0)
    return g

def shelf(name, loc, rz, parent, w=0.9, h=1.8, d=0.32, mat='wood_lt', n=5, books=True):
    """bookshelf with its back on local +Y"""
    g = group(name, loc, rz, parent)
    for sx in (-1, 1):
        box('%s_side%d' % (name, sx), (0.03, d, h), (sx * (w / 2 - 0.015), 0, h / 2), mat, parent=g, bevel=0.005, ol=0.003)
    box(name + '_back', (w, 0.02, h), (0, d / 2 - 0.01, h / 2), mat, parent=g, bevel=0, ol=0.002)
    cols = ['red', 'blue', 'green', 'yellow', 'purple', 'orange', 'teal', 'pink', 'navy']
    for k in range(n):
        z = 0.03 + (h - 0.06) * k / (n - 1)
        box('%s_board%d' % (name, k), (w - 0.04, d - 0.02, 0.03), (0, 0, z), mat, parent=g, bevel=0.004, ol=0.002)
        if books and k < n - 1:
            x = -w / 2 + 0.06
            j = 0
            while x < w / 2 - 0.14:
                bw = 0.035 + 0.03 * _r(k * 31 + j)
                bh = (h / (n - 1)) * (0.55 + 0.3 * _r(k * 17 + j))
                box('%s_book%d_%d' % (name, k, j), (bw, d * 0.75, bh), (x + bw / 2, -0.02, z + 0.015 + bh / 2), cols[(k * 3 + j) % 9],
                    parent=g, bevel=0.004, ol=0.0015)
                x += bw + 0.004; j += 1
                if _r(k * 7 + j) > 0.85:
                    x += 0.08
    return g

def lamp_desk(name, loc, rz, parent, mat='teal'):
    g = group(name, loc, rz, parent)
    cyl(name + '_base', 0.08, 0.02, (0, 0, 0.01), mat, parent=g, ol=0.002)
    tube(name + '_arm', [(0, 0, 0.02), (0.02, 0, 0.25), (0.14, 0, 0.36)], 0.010, mat, parent=g, ol=0.002, nu=8)
    cyl(name + '_shade', 0.05, 0.09, (0.17, 0, 0.32), mat, r2=0.085, rot=(0, -150, 0), parent=g, ol=0.003)
    return g

def lamp_floor(name, loc, parent, shade='glow'):
    g = group(name, loc, 0, parent)
    cyl(name + '_base', 0.16, 0.03, (0, 0, 0.015), 'dgrey', parent=g, ol=0.003)
    cyl(name + '_pole', 0.015, 1.45, (0, 0, 0.75), 'dgrey', parent=g, ol=0.002)
    cyl(name + '_shade', 0.20, 0.28, (0, 0, 1.50), shade, r2=0.14, parent=g, ol=0.004)
    return g

def rug(name, loc, parent, w=2.0, d=1.4, mat='carpet', round_=False):
    if round_:
        return cyl(name, w / 2, 0.012, (loc[0], loc[1], 0.006), mat, parent=parent, ol=0.003, n=48)
    return box(name, (w, d, 0.012), (loc[0], loc[1], 0.006), mat, parent=parent, bevel=0.004, ol=0.003)

def poster(name, loc, rz, parent, w=0.5, h=0.7, mat='purple', art='star'):
    """wall poster (loc on the wall surface, facing -Y at rz=0)"""
    g = group(name, loc, rz, parent)
    box(name + '_paper', (w, 0.006, h), (0, -0.003, 0), mat, parent=g, bevel=0, ol=0.003)
    if art == 'star':
        ball(name + '_art', (w * 0.28, 0.004, w * 0.28), (0, -0.007, h * 0.08), 'yellow', parent=g, ol=0.002, nu=5, nv=4)
    elif art == 'stripes':
        for k in range(3):
            box('%s_s%d' % (name, k), (w * 0.8, 0.004, h * 0.08), (0, -0.007, -h * 0.25 + h * 0.25 * k), 'white', parent=g, bevel=0, ol=0)
    elif art == 'circle':
        cyl(name + '_art', w * 0.3, 0.004, (0, -0.007, h * 0.05), 'orange', rot=(90, 0, 0), parent=g, ol=0.002)
    return g

def frame_pic(name, loc, rz, parent, w=0.35, h=0.28, mat='wall_blu'):
    g = group(name, loc, rz, parent)
    box(name + '_frame', (w, 0.03, h), (0, -0.015, 0), 'wood_dk', parent=g, bevel=0.005, ol=0.002)
    box(name + '_art', (w - 0.06, 0.004, h - 0.06), (0, -0.032, 0), mat, parent=g, bevel=0, ol=0)
    ball(name + '_sun', (0.03, 0.002, 0.03), (w * 0.18, -0.035, h * 0.12), 'yellow', parent=g, ol=0)
    return g

def plant(name, loc, parent, h=0.9):
    g = group(name, loc, 0, parent)
    cyl(name + '_pot', 0.15, 0.28, (0, 0, 0.14), 'orange', r2=0.18, parent=g, ol=0.004)
    for k in range(6):
        a = 2 * math.pi * k / 6
        ball('%s_leaf%d' % (name, k), (0.09, 0.05, h * 0.3), (0.10 * math.cos(a), 0.10 * math.sin(a), 0.28 + h * 0.3),
             'green', rot=(math.degrees(0.4 * math.sin(a)), math.degrees(-0.4 * math.cos(a)), 0), parent=g, ol=0.003)
    return g

def ceiling_lamp(name, loc, parent):
    g = group(name, loc, 0, parent)
    ball(name + '_globe', (0.20, 0.20, 0.10), (0, 0, 0), 'glow', parent=g, ol=0.004, shadow=False)
    return g

def wall_clock(name, loc, rz, parent, hh=7, mm=0):
    g = group(name, loc, rz, parent)
    cyl(name + '_face', 0.16, 0.04, (0, -0.02, 0), 'white', rot=(90, 0, 0), parent=g, ol=0.004)
    cyl(name + '_rim', 0.17, 0.03, (0, -0.012, 0), 'red', rot=(90, 0, 0), parent=g, ol=0.003)
    for k, (ang, L, w) in enumerate((((hh % 12) / 12 * 360 + mm / 2, 0.08, 0.012), (mm / 60 * 360, 0.12, 0.008))):
        a = math.radians(ang)
        box('%s_hand%d' % (name, k), (w, 0.005, L), (math.sin(a) * L / 2, -0.043, math.cos(a) * L / 2), 'ink',
            rot=(0, ang, 0), parent=g, bevel=0, ol=0)
    return g
