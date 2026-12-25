import appliances as A
import math
import joinery as JN, planlib as P, blocks as K, views_common as VC, plan_j as J, ceilings as CL
# Plan K – latte arches. A close copy of a published home of the same flat type (five photos: TV wall, dining alcove,
# kitchen front, kitchen, sofa wall). Sizes were scaled off the photos against the shell: the sofa wall (4.8 m), the alcove wall
# (1.7 m) and the kitchen front (one 950 door bay + three equal bays) all match this unit.


def latte_mats(c):
    """Palette: warm beige walls and ceilings, latte matt laminate, smoked-oak fluting, pale grey marble, brass lines."""
    M = c.MATS
    M['greige'] = ('Joinery_Latte_Matt', 220, 203, 186, 255)
    M['fceil'] = ('False_Ceiling_Latte_White', 255, 245, 232, 255)
    M['sintered'] = ('Cream_Stone_Taupe_Worktop', 204, 186, 166, 255)
    M['walltex'] = ('Wall_Paint_Cream_Textured', 235, 225, 208, 255)
    M['mocha'] = ('Wall_Paint_Mocha', 186, 167, 151, 255)
    M['linenp'] = ('Wall_Panel_Linen_Latte', 206, 190, 171, 255)
    M['stonep'] = ('TV_Panel_Cream_Stone', 243, 235, 222, 255)
    M['slat'] = ('Slat_Oak_Pale', 232, 212, 186, 255)
    M['smoked'] = ('Slat_Oak_Smoked', 212, 191, 170, 255)
    M['smokedd'] = ('Panel_Oak_Smoked_Deep', 150, 130, 112, 255)
    M['oakl'] = ('Chair_Oak_Latte', 206, 182, 154, 255)
    M['oaktab'] = ('Table_Base_Oak_Latte', 200, 177, 152, 255)
    M['tabtop'] = ('Cream_Stone_Table_Top', 250, 238, 220, 255)
    M['chairf'] = ('Dining_Chair_Fabric_Oat', 242, 227, 208, 255)
    M['sofa'] = ('Sofa_Boucle_Oat', 226, 208, 186, 255)
    M['sofa2'] = ('Sofa_Cushion_Boucle_Oat', 230, 213, 192, 255)
    M['pilp'] = ('Pillow_Fabric_Marled_Grey', 176, 166, 156, 255)
    M['roset'] = ('Travertine_Rose_Beige', 202, 180, 158, 255)
    M['bronzed'] = ('Bronze_Burnished_Drum', 122, 108, 94, 255)
    M['archw'] = ('Kitchen_Frame_White_Aluminium', 252, 248, 241, 255)
    M['archg'] = ('Kitchen_Pane_Latte_Lacquer', 216, 199, 180, 255)
    M['petal'] = ('Paper_Shade_Washi', 252, 246, 236, 255)
    M['blossom'] = ('Blossom_Ivory', 255, 242, 220, 255)
    M['plant'] = ('Plant_Leaf_Green', 118, 130, 92, 255)
    M['reveal'] = M.get('reveal', ('Shadow_Gap_Dark', 60, 54, 48, 255))


def arch_pts(cy, zs, rx, rz, n=36):
    return [(cy + rx * math.cos(math.pi * k / n), zs + rz * math.sin(math.pi * k / n)) for k in range(n + 1)]


def arch_band(c, it, axis, plane0, plane1, cu, zs, r0, r1, m, z_foot=None, n=36):
    """Arched band between radii r0 and r1 (pairs rx, rz), standing on axis 'x' (runs along x) or 'y'; optional straight legs to z_foot."""
    def P3(u, z, p): return (u, p, z) if axis == 'x' else (p, u, z)
    a = arch_pts(cu, zs, r0[0], r0[1], n); b = arch_pts(cu, zs, r1[0], r1[1], n)
    if z_foot is not None:
        a = [(a[0][0], z_foot)] + a + [(a[-1][0], z_foot)]; b = [(b[0][0], z_foot)] + b + [(b[-1][0], z_foot)]
    for k in range(len(a) - 1):
        q = [a[k], b[k], b[k + 1], a[k + 1]]
        it['prisms'].append((3, ([P3(u, z, plane0) for (u, z) in q], [P3(u, z, plane1) for (u, z) in q]), 0, 0, m))


def arch_bay(c, it, x0, x1, z0, z1, rail=None, fr=34, mu=20, y0=6737, y1=6773, rmu=20):
    """One bay of the kitchen front: white slim frame, a half-round arch with a centre mullion, a rail at the springing."""
    B = c.B; xm = (x0 + x1) / 2.0; rx = (x1 - x0) / 2.0 - fr; rz = min(rx, z1 - fr - z0 - 200); zs = z1 - fr - rz
    B(it, x0, x0 + fr, y0, y1, z0, z1, 'archw'); B(it, x1 - fr, x1, y0, y1, z0, z1, 'archw')
    B(it, x0 + fr, x1 - fr, y0, y1, z1 - fr, z1, 'archw'); B(it, x0 + fr, x1 - fr, y0, y1, z0, z0 + fr, 'archw')
    B(it, x0 + fr, x1 - fr, y0 + 4, y1 - 4, zs - mu / 2, zs + mu / 2, 'archw')
    if rail: B(it, x0 + fr, x1 - fr, y0 + 4, y1 - 4, rail - rmu / 2, rail + rmu / 2, 'archw')
    zt = zs + rz - 10
    for (a, b) in ([(z0 + fr, rail - rmu / 2), (rail + rmu / 2, zs - mu / 2)] if rail else [(z0 + fr, zs - mu / 2)]) + [(zs + mu / 2, zt)]:
        B(it, xm - mu / 2, xm + mu / 2, y0 + 4, y1 - 4, a, b, 'archw')
    arch_band(c, it, 'x', y0 + 4, y1 - 4, xm, zs, (rx - 22, rz - 22), (rx, rz), 'archw')
    B(it, x0 + fr, x1 - fr, 6751, 6759, z0 + fr, z1 - fr, 'archg')
    return zs


FOLD_X0, FOLD_X1, FOLD_N, FOLD_Y = 4950, 7830, 6, (6737, 6773)      # folding arched windows: run, leaves, faces (doors.py hangs them)


def arch_fold_leaves(c, it, z0, z1, fr=30, ms=13):
    """The three arches as six folding leaves: each arch is split at its centre bar, so every leaf carries half an arch
    and is only 480 wide (folded, the stack stays over the 600 counter)."""
    B = c.B; w = (FOLD_X1 - FOLD_X0) / float(FOLD_N); (y0, y1) = FOLD_Y
    rx = w - fr; rz = min(rx, z1 - fr - z0 - 200); zs = z1 - fr - rz
    for b in range(FOLD_N // 2):
        xm = FOLD_X0 + (2 * b + 1) * w
        for s in (-1, 1):
            X = lambda u: xm + s * u                                                       # u from the centre bar outwards
            def bx(u0, u1, ya, yb, za, zb, m): B(it, min(X(u0), X(u1)), max(X(u0), X(u1)), ya, yb, za, zb, m)
            bx(1, ms, y0, y1, z0, z1, 'archw'); bx(w - fr, w - 1, y0, y1, z0, z1, 'archw')
            bx(ms, w - fr, y0, y1, z0, z0 + fr, 'archw'); bx(ms, w - fr, y0, y1, z1 - fr, z1, 'archw')
            bx(ms, w - fr, y0 + 4, y1 - 4, zs - 10, zs + 10, 'archw')
            n = 18; arc = lambda r_, z_: [(ms + (r_ - ms) * math.cos(math.pi / 2 * k / n), zs + z_ * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
            a, o = arc(rx - 22, rz - 22), arc(rx, rz)
            for k in range(n):
                q = [a[k], o[k], o[k + 1], a[k + 1]]
                if s < 0: q = q[::-1]
                it['prisms'].append((3, ([(X(u), y0 + 4, z) for (u, z) in q], [(X(u), y1 - 4, z) for (u, z) in q]), 0, 0, 'archw'))
            bx(ms, w - fr, 6751, 6759, z0 + fr, z1 - fr, 'archg')
    for (ya, yb) in ((y0 - 9, y0), (y1, y1 + 9)): B(it, FOLD_X0 + 8, FOLD_X0 + 20, ya, yb, 1180, 1330, 'archw')      # slim pull on the leading leaf


def petal(c, it, cx, cy, cz, a, b, rot, amp, dish):
    """Thin plaster petal: an oval sheet with a gentle double wave, 10 mm at the rim and thicker at the heart."""
    n = 40; R = []
    def ring(t, side):
        out = []
        for k in range(n):
            th = 2 * math.pi * k / n; u, v = a * t * math.cos(th), b * t * math.sin(th)
            z = amp * t * t * math.sin(2 * th + 0.6) + dish * t * t + side * (5 + 17 * (1 - t * t))
            out.append((cx + u * math.cos(rot) - v * math.sin(rot), cy + u * math.sin(rot) + v * math.cos(rot), cz + z))
        return out
    ts = [0.04, 0.25, 0.45, 0.62, 0.78, 0.9, 0.97, 1.0]
    P.sweep(it, [ring(t, 1) for t in ts] + [ring(t, -1) for t in reversed(ts)], 'petal')


def oak_chair(c, it, cx, cy, back):
    """Dining chair of the reference: round tapered oak legs, the rear pair running up to a curved upholstered back pad."""
    bd = {'-y': (0, -1), '+y': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[back]; px, py = -bd[1], bd[0]
    W = lambda s, f, z: (cx + px * s + bd[0] * f, cy + py * s + bd[1] * f, z)          # s sideways, f towards the back
    for s in (-1, 1):
        P.tube(it, [W(s * 212, -205, 0), W(s * 196, -188, 425)], 11, 'oakl', 12, 17)
        P.tube(it, [W(s * 222, 236, 0), W(s * 205, 196, 430), W(s * 200, 222, 640), W(s * 192, 250, 745)], 12, 'oakl', 12, 14)
        P.tube(it, [W(s * 196, -188, 408), W(s * 205, 192, 408)], 11, 'oakl', 10)
    P.tube(it, [W(-196, -188, 408), W(196, -188, 408)], 11, 'oakl', 10)
    P.soft_slab(c, it, c.RRECT(cx - 235, cx + 235, cy - 228, cy + 228, 110, 8), 425, 500, 'chairf', 34, 4)
    rings = []; m = 18
    for k in range(m + 1):                                                              # pad: elliptical section swept along a shallow arc
        t = -1 + 2.0 * k / m; th = t * math.radians(44); taper = max(0.12, (1 - abs(t) ** 3.2)) ** 0.5
        o = (330 * math.sin(th), 238 - 330 * (1 - math.cos(th)))
        nx, nf = math.sin(th), math.cos(th)
        rings.append([W(o[0] + 24 * taper * math.cos(a) * nx, o[1] + 24 * taper * math.cos(a) * nf, 708 + 86 * taper * math.sin(a)) for a in [2 * math.pi * j / 16 for j in range(16)]])
    P.sweep(it, rings, 'chairf')


def living_fan(c, cx, cy):
    """White three-blade fan of the reference: short rod, small round hub with a light, swept organic blades."""
    it = c.item('Ceiling_Fan_White_Swept_Blades_with_Light', 'Lighting'); Z = 2300
    P.lathe(it, cx, cy, 2590, [(24, 0), (62, 22), (66, 60), (0, 60)], 'archw', 32); c.CYL(it, cx, cy, 13, Z + 60, 2600, 'archw', 16)
    P.lathe(it, cx, cy, Z, [(0, -2), (78, 0), (104, 18), (108, 44), (80, 74), (20, 92)], 'archw', 40); c.CYL(it, cx, cy, 76, Z - 12, Z, 'lightw', 32)
    for b in range(3):
        a0 = math.radians(20 + 120 * b); rings = []
        for k in range(15):
            t = k / 14.0; r = 70 + 590 * t; a = a0 + 0.34 * t * t; w = (52 + 46 * math.sin(math.pi * min(1, t * 1.05) ** 0.8)) * (1 if t < 0.86 else max(0.12, math.sqrt(1 - ((t - 0.86) / 0.142) ** 2))); z = Z + 42 + 26 * math.sin(math.pi * t * 0.9)
            ux, uy = -math.sin(a), math.cos(a); ox, oy = cx + r * math.cos(a), cy + r * math.sin(a)
            rings.append([(ox + ux * w * math.cos(q), oy + uy * w * math.cos(q), z + 0.24 * w * math.cos(q) + 5 * math.sin(q)) for q in [2 * math.pi * j / 14 for j in range(14)]])
        P.sweep(it, rings, 'archw')


def boxy_sofa(c, it, x_front, cy, W, D):
    """Wide 3-seater facing the TV (+x): square eased arms to the floor, deep seats, loose back cushions, piled pillows."""
    T = c.LF('+x', x_front, cy); LP, RRECT = c.LP, c.RRECT; F = (1.0, 0.0); Rv = (0.0, 1.0, 0.0)
    u0, u1, A = -W / 2.0, W / 2.0, 235
    P.soft_slab(c, it, LP(T, RRECT(u0 + A - 20, u1 - A + 20, -D + 20, -25, 40, 5)), 25, 300, 'sofa', 25, 3)
    P.soft_slab(c, it, LP(T, RRECT(u0 + 10, u1 - 10, -D, -D + 230, 60, 5)), 25, 690, 'sofa', 60, 4)
    for (a, b) in ((u0, u0 + A), (u1 - A, u1)): P.soft_slab(c, it, LP(T, RRECT(a, b, -D, 0, 50, 5)), 25, 635, 'sofa', 45, 4)
    n = 3; L = (W - 2 * A) / n
    for i in range(n):
        a = u0 + A + i * L
        P.soft_slab(c, it, LP(T, RRECT(a + 4, a + L - 4, -D + 235, -8, 60, 5)), 300, 465, 'sofa2', 50, 4)
        o = T(a + L / 2.0, -D + 325); P.cushion3d(c, it, (o[0], o[1], 660), Rv, P._vec_tilt(F, 12), L - 10, 430, 210, 'sofa2', 0.35, 0.015)
    for (u, v, sz, m, tilt) in ((u0 + A + 170, 500, 450, 'pilp', 20), (u0 + A + 400, 600, 470, 'sofa', 24), (u0 + A + 700, 560, 400, 'sofa2', 22),
                                (u1 - A - 170, 500, 460, 'sofa2', 20), (u1 - A - 330, 620, 420, 'pilp', 24), (u1 - A - 640, 540, 430, 'sofa', 20)):
        o = T(u, -D + v); P.cushion3d(c, it, (o[0], o[1], 455 + sz / 2.0 - 12), Rv, P._vec_tilt(F, tilt), sz, sz, 150, m, 0.55)


def sprigs(c, it, x, y, z, H, n, m='plant'):
    """Loose olive-like sprigs from a vase mouth at (x, y, z): thin arching stems with paired leaves."""
    for k in range(n):
        a = 2.399963 * k; R = H * (0.32 + 0.38 * ((k * 7) % 5) / 4.0); h = H * (0.72 + 0.28 * ((k * 3) % 4) / 3.0)
        f = lambda t: (x + R * math.cos(a) * t ** 1.6, y + R * math.sin(a) * t ** 1.6, z - 60 + (h + 60) * t - 0.18 * H * t ** 3)
        P.tube(it, [f(j / 5.0) for j in range(6)], 2.2, 'oaktab', 5, 1.2)
        for j in range(3, 11):
            t = j / 10.0; q = f(t); s = 1 if j % 2 else -1; b = a + s * 1.25
            P.ellipsoid(it, q[0] + 17 * math.cos(b), q[1] + 17 * math.sin(b), q[2] + 5, 17 if abs(math.cos(b)) > 0.7 else 9, 17 if abs(math.cos(b)) <= 0.7 else 9, 5, m, 8, 4)


def kitchen_front_k(c):
    """The kitchen front, on the old wall line (y 6700-6800): a door in the existing doorway and folding panels over a half
    wall, with a counter behind. Two finishes, one face plane (y 6737) from the floor to the beam: the arched frames of the
    reference, with the half wall framed like the door, or plain latte laminate."""
    B, WM = c.B, K.WM; H, ZL = 940, 972; (Y0, Y1) = FOLD_Y; w = (FOLD_X1 - FOLD_X0) / float(FOLD_N)
    it = c.item('Kitchen_Arched_Glass_Front_Half_Wall', 'Kitchen')
    B(it, 4940, 7840, Y0 + 18, 6800, 0, H, 'walltex'); B(it, 4940, 7840, Y0 + 18, 6808, H, ZL - 4, 'sintered')      # half wall and its stone sill
    # ---- finish 1: arched frames
    LA = 'Kitchen_Front_Arch'
    it = c.item('Kitchen_Arched_Glass_Windows_x3', LA)
    B(it, 4940, 7840, 6731, 6779, 2234, 2254, 'archw')                                   # head track, then jambs from floor to track
    B(it, 4940, 4949, Y0, Y1, 0, 2234, 'archw'); B(it, 7831, 7840, Y0, Y1, 0, 2234, 'archw')
    B(it, 7834, 7840, 6700, Y0, 0, 2250, 'archw')                                        # covers the old wall end
    it = c.item('Kitchen_Arched_Folding_Leaves_x6', 'Kitchen_Arch_Windows'); arch_fold_leaves(c, it, ZL, 2230)
    it = c.item('Kitchen_Half_Wall_Framed_Panels_matching_Door', LA)
    for b in range(FOLD_N // 2):                                                         # same stiles, centre bars and bottom rail as the door, in line with the leaves above
        xa, xb = FOLD_X0 + 2 * b * w, FOLD_X0 + 2 * (b + 1) * w; xm = (xa + xb) / 2.0
        B(it, xa + 1, xa + 30, Y0, Y0 + 16, 0, ZL - 4, 'archw'); B(it, xb - 30, xb - 1, Y0, Y0 + 16, 0, ZL - 4, 'archw')
        B(it, xa + 30, xb - 30, Y0, Y0 + 16, 0, 38, 'archw'); B(it, xm - 13, xm + 13, Y0, Y0 + 16, 38, ZL - 4, 'archw')
        B(it, xa + 30, xb - 30, Y0 + 14, Y0 + 18, 38, ZL - 4, 'archg')
    it = c.item('Kitchen_Arched_Door_Frame', LA)
    B(it, 3990, 4024, Y0, Y1, 0, 2254, 'archw'); B(it, 4906, 4940, Y0, Y1, 0, 2254, 'archw'); B(it, 4024, 4906, Y0, Y1, 2216, 2254, 'archw')
    it = c.item('Kitchen_Arched_Glass_Door', 'Kitchen_Arch_Door')
    arch_bay(c, it, 4026, 4904, 8, 2212, rail=ZL + 15, fr=30, rmu=30)                    # its rail runs in line with the bottom rail of the folding leaves
    for (ya, yb) in ((6712, 6722), (6788, 6798)): B(it, 4846, 4858, ya, yb, 1050, 1330, 'archw')
    for z in (1070, 1310): B(it, 4848, 4856, 6722, 6788, z - 5, z + 5, 'archw')
    # ---- finish 2: plain laminate, flat slabs with 3 mm joints and recessed pulls
    LP_ = 'Kitchen_Front_Plain'
    it = c.item('Kitchen_Plain_Laminate_Half_Wall_Panels', LP_)
    B(it, 4940, 7840, Y0 + 15, Y0 + 18, 0, ZL - 4, 'reveal')
    for k in range(FOLD_N): B(it, FOLD_X0 + k * w + 1.5, FOLD_X0 + (k + 1) * w - 1.5, Y0, Y0 + 15, 4, ZL - 4, WM)
    it = c.item('Kitchen_Plain_Laminate_Frame', LP_)
    B(it, 4940, 7840, 6731, 6779, 2234, 2254, WM); B(it, 4940, 4949, Y0, Y1, 0, 2234, WM); B(it, 7831, 7840, Y0, Y1, 0, 2234, WM)
    B(it, 7834, 7840, 6700, Y0, 0, 2250, WM)                                             # covers the old wall end
    B(it, 3990, 4024, Y0, Y1, 0, 2254, WM); B(it, 4906, 4940, Y0, Y1, 0, 2254, WM); B(it, 4024, 4906, Y0, Y1, 2234, 2254, WM)
    it = c.item('Kitchen_Plain_Laminate_Folding_Leaves_x6', 'Kitchen_Plain_Windows')
    for k in range(FOLD_N): B(it, FOLD_X0 + k * w + 1.5, FOLD_X0 + (k + 1) * w - 1.5, Y0, Y1, ZL, 2231, WM); B(it, FOLD_X0 + k * w + 0.1, FOLD_X0 + (k + 1) * w - 0.1, Y0 + 14, Y0 + 22, ZL - 4, 2234, 'reveal')      # rebated edges: no light through the joints
    for (ya, yb) in ((Y0 - 1, Y0 + 1), (Y1 - 1, Y1 + 1)): B(it, FOLD_X0 + 26, FOLD_X0 + 42, ya, yb, 1050, 1330, 'reveal')
    it = c.item('Kitchen_Plain_Laminate_Door', 'Kitchen_Plain_Door')
    B(it, 4027, 4903, Y0, Y1, 8, 2231, WM)
    for (ya, yb) in ((Y0 - 1, Y0 + 1), (Y1 - 1, Y1 + 1)): B(it, 4860, 4876, ya, yb, 1050, 1330, 'reveal')
    # counter along the partition, worktop just under the window sills
    it = c.item('Kitchen_Counter_along_Arched_Windows', 'Kitchen')
    c.krun(it, '+y', 7400, 600, 0, 870, 150, [(4960, 5540, 'drawers', ('plates', 'bowls', 'cutlery')), (5540, 6120, 'drawers', ('tubs', 'tubs', 'linen')), (6120, 6700, 'drawers', ('pots', 'pans', 'cutlery')), (6700, 7280, 'drawers', ('dry', 'jars', 'mugs')), (7280, 7840, 'skip')], 'top', round0=100)      # four equal units
    fm = JN.Fr(c, '+y', 7400); JN.carcass(c, it, fm, 7280, 7840, 600, 150, 870, WM, df=22.0); B(it, 7280, 7840, 6800, 7340, 0, 150, WM); fm.box(it, 7293, 7827, 22, 590, 330, 334, WM)
    JN.drawer(c, it, fm, 7281, 7838, 150, 328, WM, 540, 'pans', side='runner', top=322, gaps=(3, 0, 0, 0)); A.microwave(c, it, 7283, 7837, 334, 866, 7400)   # built-in microwave
    it = c.item('Sintered_Stone_Top_Partition_Counter', 'Kitchen'); c.PRZ(it, K.top_round(4948, 7840, 6808, 7420, 120, 0), 870, 900, 'sintered')
    it = c.item('Kitchen_Cup_and_Saucer', 'Decor')
    P.lathe(it, 6300, 7325, 900, [(30, 0), (72, 8), (76, 12), (28, 10)], 'ceramic', 28); P.lathe(it, 6300, 7325, 910, [(24, 0), (38, 20), (43, 58), (39, 58), (32, 14)], 'ceramic', 24)
    it = c.item('Kitchen_Linear_Ceiling_Light', 'Lighting'); B(it, 5100, 7300, 7990, 8080, 2596, 2650, 'lightw')


def living_k(c):
    B, PRZ, RRECT, ARC, WM = c.B, c.PRZ, c.RRECT, c.ARC, K.WM
    ZC, ZT = 2550, 2556                                                                   # ceiling border underside; wall panels run a few mm into it
    # ---- TV wall (bedroom 3 side, x 5550, facing -x): from the corridor corner (y 3900) to the curtains
    YA, YB = 1500, 3900; X = 5550
    it = c.item('TV_Feature_Wall_Pale_Marble_Slats_Brass_Lines', 'Furniture')
    B(it, X - 6, X, YA, YB, 0, ZT, 'walltex')                                             # cream textured ground
    Z0, Z1, Y0 = 712, 2255, 1730
    B(it, X - 46, X - 18, Y0, YB, Z0, Z1, 'stonep'); B(it, X - 18, X - 6, Y0 + 60, YB - 20, Z0 + 50, Z1 - 50, 'smokedd')   # stone panel floated off the wall
    B(it, X - 17, X - 9, Y0 + 20, YB - 6, Z1 - 12, Z1 - 3, 'led'); B(it, X - 17, X - 9, Y0 + 20, YB - 6, Z0 + 3, Z0 + 12, 'led')     # light washes the wall above and below it
    
    CL.mats(c)
    for k in range(CL.N):                                                                 # the light fades out on the wall
        for (za, zb) in ((Z1 + 6 * k, Z1 + 6 * k + 6), (Z0 - 6 * k - 6, Z0 - 6 * k)): B(it, X - 7.4, X - 6.4, Y0, YB - 795, za, zb, 'gw%d' % (k + 1))
    for y in (3541, 3640, 2314): B(it, X - 48, X - 45, y - 5, y + 5, Z0, Z1, 'gold')
    for (za, zb) in ((Z1 + 4, ZT), (400, Z0 - 4)):                                        # pale oak slats above and below, at the corridor end
        B(it, X - 14, X - 6, YB - 795, YB, za, zb, 'slat'); y = YB - 795.0
        while y < YB - 18: B(it, X - 40, X - 14, y, y + 20, za, zb, 'slat'); y += 36.1
    it = c.item('TV_65_inch', 'Furniture'); A.tv(c, it, (X - 92, 2600), (0, 1), (-1, 0), 1450, 945, 1775, 34); B(it, X - 58, X - 46, 2350, 2850, 1200, 1500, 'metal')
    it = c.item('TV_Console_Latte_Louvred', 'Furniture')
    XF, R = 5140, 130
    body = [(X, 1400), (X, YB)] + ARC(XF + 14 + R, YB - R, R, 90, 180, 14) + [(XF + 14, 1400)]
    fr = JN.Fr(c, '-x', XF); ys = [1424, 1956, 2560, 3164, 3768]; fr.box(it, 1400, ys[4], 16, 410, 0, 34, WM); JN.carcass(c, it, fr, 1400, ys[4], 410, 34, 372, WM, df=17.0)
    PRZ(it, [(X, ys[4])] + body[1:-1] + [(XF + 14, ys[4])], 0, 372, WM)                     # rounded end, fixed
    top = [(X, 1392), (X, YB)] + ARC(XF + R, YB - R, R, 90, 180, 14) + [(XF, 1392)]
    P.soft_slab(c, it, top, 372, 398, WM, 5, 2)
    def louvres(it, a, b):
        for (p, q) in ((a, a + 22), (b - 22, b)): B(it, XF, XF + 14, p, q, 36, 362, WM)
        z = 40.0
        while z < 350:                                                                    # tilted louvres
            it['prisms'].append((3, ([(XF + 14, a + 22, z), (XF, a + 22, z + 6), (XF, a + 22, z + 34), (XF + 14, a + 22, z + 40)],
                                     [(XF + 14, b - 22, z), (XF, b - 22, z + 6), (XF, b - 22, z + 34), (XF + 14, b - 22, z + 40)]), 0, 0, WM)); z += 46
    for k in range(4):                                                                    # four drawers, the two in the middle louvred
        a, b = ys[k] + (2 if k else 0), ys[k + 1] - 2; JN.drawer(c, it, fr, a, b, 36, 362, WM, 390, ('games', 'media', 'media', 'files')[k], d0=0.0, th=14.0, top=346, inset=22, hb=150, front=(lambda p, a=a, b=b: louvres(p, a, b)) if k in (1, 2) else None)
        if k: fr.box(JN.inner(it), ys[k] - 8, ys[k] + 8, 18, 400, 50, 356, 'cabin')
    it = c.item('TV_Console_Brass_Pebbles', 'Decor')
    for (dx, y, r) in ((0, 3560, 48), (-20, 3470, 34)): P.ellipsoid(it, 5330 + dx, y, 398 + r * 0.8, r, r * 1.15, r * 0.82, 'gold', 24, 12)
    P.ellipsoid(it, 5330, 3560, 398 + 78 + 26, 34, 40, 27, 'gold', 24, 12)
    # ---- sofa wall (west, x 250): linen panels with two brass lines, a fluted bay between light lines
    it = c.item('West_Wall_Linen_Panels_Fluted_Bay', 'Furniture')
    F0, F1, F2 = 4540, 5700, 6004
    for (a, b) in ((YA, 2673), (2679, 3371), (3377, F0 - 6), (F1 + 8, F2 - 6), (F2 + 6, 6300)):
        for (za, zb) in ((0, 2134), (2140, ZT)): B(it, 250, 284, a, b, za, zb, 'linenp')
    B(it, 250, 262, YA, 6300, 2130, 2144, 'reveal')
    for y in (2676, 3374): B(it, 250, 288, y - 4, y + 4, 0, ZT, 'gold')
    for y in (F0, F1 + 1, F2): B(it, 256, 276, y - 6, y + 6, 0, ZT, 'led')
    B(it, 250, 262, F0 + 7, F1 - 6, 0, ZT, 'smokedd'); y = F0 + 26.0
    while y < F1 - 14:
        c.PRZ(it, [(262, y + 15)] + [(262 + 21 * math.sin(math.pi * k / 6), y + 15 * math.cos(math.pi * k / 6)) for k in range(1, 6)] + [(262, y - 15)], 0, ZT, 'smoked'); y += 36.4
    # ---- sofa, two bronze-drum tables, sprigs and books
    it = c.item('Living_Boxy_Boucle_Sofa_3_Seater', 'Furniture'); boxy_sofa(c, it, 1330, 2850, 2560, 1030)
    it = c.item('Living_Coffee_Table_Organic_Stone_Bronze', 'Furniture'); tx, ty = 2150, 3010
    P.soft_slab(c, it, P.blob(tx, ty, 365, 590, 0.9, 0.09, 64), 352, 392, 'roset', 16, 3)
    P.sweep(it, [[(tx + 190 * math.cos(2 * math.pi * k / 48), ty + 235 * math.sin(2 * math.pi * k / 48), z) for k in range(48)] for z in (0, 352)], 'bronzed')
    it = c.item('Living_Side_Table_Round_Bronze', 'Furniture'); sx, sy = 2330, 2030
    P.lathe(it, sx, sy, 0, [(135, 0), (135, 455)], 'bronzed', 48); P.lathe(it, sx, sy, 455, [(258, 0), (272, 8), (272, 22), (264, 28), (0, 28)], 'bronzed', 56); P.lathe(it, sx, sy, 483, [(256, 0), (256, 2), (0, 2)], 'roset', 56)
    it = c.item('Living_Coffee_Table_Books_Vase_Sprigs', 'Decor')
    B(it, tx - 110, tx + 100, ty + 90, ty + 360, 392, 420, 'artbg'); B(it, tx - 98, tx + 92, ty + 100, ty + 345, 420, 444, 'white')
    P.lathe(it, tx - 5, ty + 215, 444, [(22, 0), (33, 14), (36, 48), (33, 48), (26, 10)], 'ceramic', 24)
    P.vase(it, tx + 30, ty - 190, 392, 68, 170, 'ceramic'); sprigs(c, it, tx + 30, ty - 190, 560, 340, 9)
    K.curtain_set(c, 'Curtains_Living', 'Curtains_Living', 290, 5550, ((1395, 1430), (1445, 1490)), 2540, 20)
    c.MATS['blackout'] = (c.MATS['blackout'][0], 186, 173, 158, 255)
    living_fan(c, 2950, 3200)
    # ---- one dropped border round living and hall with a round-cornered cove, downlights in pairs
    it = c.item('False_Ceiling_Living_Hall_Border_with_Cove', 'False_Ceiling')
    c.SLABH(it, [(245, 1510), (5555, 1510), (5555, 6706), (3745, 6706), (3745, 8250), (1850, 8250), (1850, 6300), (245, 6300)], RRECT(860, 4940, 2090, 5760, 380, 12), ZC, 2650, 'fceil', 'cove')
    c.downlights(it, [(x, y + d) for (x, ys_) in ((5240, (1980, 3180, 4400, 5600)), (560, (1870, 3810, 5450))) for y in ys_ for d in (-65, 65)] +
                     [(x + d, 6050) for x in (1500, 3300, 4400) for d in (-65, 65)] + [(2685 + d, 7350) for d in (-65, 65)], ZC)


def dining_k(c):
    B, RRECT, WM = c.B, c.RRECT, K.WM
    XW, ZB, CY, R, ZS = 8400, 820, 5850, 748, 1180                                       # alcove wall x 8400, sideboard 820 high, arch radius 748 springing at 1180
    it = c.item('Dining_Arch_Fluted_Alcove_Mocha_Wall', 'Furniture')
    B(it, XW - 8, XW, 5000, 6700, ZB, 2550, 'mocha'); B(it, 8690, 8700, 3900, 5000, 2250, 2650, 'mocha')
    CL.mats(c)
    for k in range(CL.N): arch_band(c, it, 'y', XW - 10, XW - 9, CY, ZS, (R + 8 * k,) * 2, (R + 8 * k + 8,) * 2, 'gw%d' % (k + 1), ZB)          # the light fades out on the wall
    arch_band(c, it, 'y', XW - 34, XW - 12, CY, ZS, (R - 7, R - 7), (R, R), 'led', ZB)
    pts = [(CY + R - 8, ZB)] + arch_pts(CY, ZS, R - 8, R - 8) + [(CY - R + 8, ZB)]
    it['prisms'].append((3, ([(XW - 8, u, z) for (u, z) in pts], [(XW - 16, u, z) for (u, z) in pts]), 0, 0, 'smokedd'))
    y = CY - R + 22.0
    while y < CY + R - 30:
        d = max(abs(y - CY), abs(y + 24 - CY)); zt = ZS + math.sqrt(max(0.0, (R - 10) ** 2 - d * d))
        B(it, XW - 44, XW - 16, y, y + 24, ZB, zt, 'smoked'); y += 40.4
    it = c.item('Dining_Sideboard_Smoked_Oak_Dry_Pantry', 'Furniture')
    B(it, 8110, XW, 5100, 6700, 0, 80, 'smokedd'); fr = JN.Fr(c, '-x', 8050); JN.carcass(c, it, fr, 5100, 6700, XW - 8050, 80, 800, 'smoked', df=20.0)
    JN.curved_end(c, it, fr, 5000, 100, 1, XW - 8050, [(80, 800)], 'smoked', (0, 80, 60.0, 'smokedd'), 0.0)      # round corner towards the corridor
    ds = [JN.door(c, it, fr, 5103 + k * 399, 5103 + k * 399 + 396, 84, 796, 'smoked', 'a1' if k % 2 else 'a0', d0=0.0, gaps=(3, 3 if k < 3 else 0, 0, 0)) for k in range(4)]
    for k in (0, 1): JN.inside(c, it, fr, 5116 + k * 792, 5892 + k * 792, XW - 8050, 96, 784, 'dry', ds[2 * k:2 * k + 2], 'smoked')
    fr.box(JN.inner(it), 5892, 5908, 22, XW - 8050 - 9, 96, 784, 'cabin')
    c.PRZ(it, K.top_round(8042, XW, 4994, 6700, 0, 106), 800, ZB, 'oaktab')
    # table: cream boat-shaped top on one tapered oval oak drum
    cx, cy = 6450, 5590
    it = c.item('Dining_Table_Oval_Cream_Stone_Oak_Drum', 'Furniture')
    n = 72; out = []
    for k in range(n):
        t = 2 * math.pi * k / n; q = lambda v, e: math.copysign(abs(v) ** e, v); out.append((cx + 950 * q(math.cos(t), 0.62), cy + 450 * q(math.sin(t), 0.72)))
    P.soft_slab(c, it, out, 712, 748, 'tabtop', 15, 3); c.PRZ(it, P._offset(out, -45), 700, 712, 'tabtop')
    rr = lambda a, b, z: [(cx + a * math.cos(2 * math.pi * k / 60), cy + b * math.sin(2 * math.pi * k / 60), z) for k in range(60)]
    P.sweep(it, [rr(345, 262, 0), rr(338, 256, 60), rr(300, 226, 330), rr(268, 200, 560), rr(258, 192, 700)], 'oaktab')
    it = c.item('Dining_Chairs_Oat_Oak_x6', 'Furniture')
    for x in (5880, 6450, 7020): oak_chair(c, it, x, cy - 610, '-y'); oak_chair(c, it, x, cy + 610, '+y')
    it = c.item('Dining_Centrepiece_Ivory_Blossoms', 'Decor'); vx = cx - 60
    P.lathe(it, vx, cy, 748, [(48, 0), (70, 8), (76, 30), (76, 170), (66, 200), (54, 206), (48, 200), (48, 60)], 'ceramic', 36)
    for k in range(120):
        a = 2.399963 * k; f = (k + 0.5) / 120.0; ph = math.acos(1 - 1.35 * f); rad = 150 + 26 * ((k * 5) % 4) / 3.0
        p = (vx + rad * 1.15 * math.sin(ph) * math.cos(a), cy + rad * 1.15 * math.sin(ph) * math.sin(a), 1035 + rad * 0.82 * math.cos(ph))
        P.ellipsoid(it, p[0], p[1], p[2], 24 + 7 * (k % 3), 24 + 5 * ((k + 1) % 3), 13 + 4 * (k % 2), 'blossom', 9, 5)
        if k % 5 == 0: P.tube(it, [(vx, cy, 930), ((vx + p[0]) / 2, (cy + p[1]) / 2, 990), p], 2.2, 'oaktab', 5)
    it = c.item('Dining_Pendant_Two_Plaster_Petals', 'Lighting'); lx = cx - 40
    petal(c, it, lx - 40, cy, 1800, 255, 185, 0.35, 34, 38); petal(c, it, lx + 50, cy + 10, 1610, 225, 160, -0.5, 40, -30)
    for (dx, dy, z) in ((-40, 0, 1812), (50, 10, 1622)):
        P.tube(it, [(lx + dx, cy + dy, z), (lx + dx, cy + dy, 2550)], 2.2, 'gold', 6); c.CYL(it, lx + dx, cy + dy, 34, z - 46, z - 33, 'lightw', 20)
    B(it, lx - 90, lx + 100, cy - 30, cy + 40, 2532, 2550, 'gold')
    it = c.item('False_Ceiling_Dining_Flat', 'False_Ceiling')
    c.SLABH(it, [(5845, 3895), (7920, 3895), (7920, 5000), (8405, 5000), (8405, 6706), (5845, 6706)], [], 2550, 2650, 'fceil', 'fceil')
    c.downlights(it, [(6400, 4200), (7500, 4200), (7850, 5300), (7850, 6200)], 2550)


def foyer_k(c):
    """Main door side: K.foyer without its shoe bench wall, which becomes three tall doors with a rounded end and an open oak
    corner niche, as in the reference. The DB box (y 7550-8250) stays reachable behind the third door."""
    B, WM = c.B, K.WM
    drop = ('Foyer_Shoe_Bench_Curved', 'Foyer_Shoe_Cabinet_with_Grab_and_Go_Niche', 'Foyer_DB_Box_Access_Door', 'Foyer_Entry_Runner_Rug')
    c.ITEMS[:] = [i for i in c.ITEMS if i['name'] not in drop]
    XF, XW, R, YA, YB = 3290, 3740, 110, 6700, 7206
    corner = lambda o: [(XW, YA + o), (XW, YB), (XF + o, YB)] + c.ARC(XF + R, YA + R, R - o, 180, 270, 14)
    it = c.item('Foyer_Tall_Cabinets_Rounded_End_Oak_Corner_Niche', 'Furniture')
    c.PRZ(it, corner(45), 0, 80, WM); fr = JN.Fr(c, '-x', XF); E = YA + R + 2
    for (z0, z1, ks) in ((80, 985, [(80, 985)]), (1350, 2648, [(1350, 2134), (2137, 2648)])):                          # rounded end fixed, doors on the flat part
        P.soft_slab(c, it, [(XW, YA), (XW, E), (XF, E)] + c.ARC(XF + R, YA + R, R, 180, 270, 14), z0, z1, WM, 3, 2, False)
        for (e0, e1) in ks:
            JN.carcass(c, it, fr, E, YB, XW - XF, e0, e1, WM, df=20.0); lf = JN.door(c, it, fr, E + 1.5, YB - 1.5, e0, e1, WM, 'a0', d0=0.0, gaps=(1.5, 1.5, 3 if e0 > 2000 else 0, 0))
            JN.inside(c, it, fr, E + 16, YB - 16, XW - XF, e0 + 16, e1 - 16, 'shoes' if e0 < 1000 else 'hall' if e1 < 2300 else 'loft', [lf], WM)
    c.PRZ(it, corner(6), 985, 1003, 'oakl'); c.PRZ(it, corner(6), 1332, 1350, 'oakl')          # niche floor and ceiling
    B(it, XW - 18, XW, YA + 4, YB, 1003, 1332, 'oakl'); B(it, XF + 6, XW, YB - 18, YB, 1003, 1332, 'oakl')
    B(it, XW - 34, XW - 22, YA + 20, YB - 24, 1326, 1332, 'led'); B(it, XF + 40, XW - 40, YB - 34, YB - 22, 1326, 1332, 'led')
    B(it, XF + 45, XW, YB, 7530, 0, 80, WM); JN.carcass(c, it, fr, YB, 7530, XW - XF, 80, 2648, WM, df=20.0)           # second carcass
    B(it, XF + 18, XF + 200, 7530, 7548, 0, 2648, WM); B(it, XF + 18, XF + 200, 8232, 8250, 0, 2648, WM); B(it, XF + 45, XF + 60, 7548, 8232, 0, 80, WM)   # clear of the DB box
    dl = [JN.door(c, it, fr, a, b, 84, 2646, WM, h, d0=0.0, gaps=(1.5, 1.5, 0, 0)) for (a, b, h) in ((YB + 3, 7726, 'a0'), (7729, 8247, 'a1'))]
    JN.inside(c, it, fr, YB + 16, 7514, XW - XF, 96, 2632, 'hall', dl[:1], WM)
    it = c.item('Foyer_Kitchen_Pier_Panel', 'Furniture'); B(it, 3740, 3990, 6692, 6700, 0, 2650, WM)
    it = c.item('Foyer_Niche_Stoneware', 'Decor')
    P.lathe(it, 3560, 6960, 1003, [(46, 0), (66, 20), (62, 90), (34, 160), (30, 196), (38, 206), (30, 200)], 'ceramic', 32); P.lathe(it, 3540, 6815, 1003, [(60, 0), (78, 18), (58, 90), (34, 126), (38, 134), (30, 128)], 'ceramic', 32)


def build(c):
    B, PRZ, RRECT = c.B, c.PRZ, c.RRECT
    latte_mats(c); K.fixtures(c)
    living_k(c); dining_k(c)
    K.foyer(c, 'flush'); foyer_k(c); K.curtains_bed(c, True); K.bedrooms(c, br3='study')
    # ---- Bedroom 3 as the study: 2 x 1000 standing desks facing the window ----
    it = c.item('Bedroom3_Study_Two_Standing_Desks_Facing_Window', 'Furniture')
    for cx in (6450, 7550): P.sdesk(c, it, '-y', 1000, cx, 1000, 585); c.station(it, '-y', cx, 1000, 585)
    it = c.item('Bedroom3_Study_Chairs_x2', 'Furniture'); c.chair2(it, '-y', 6450, 1400); c.chair2(it, '-y', 7550, 1400)
    it = c.item('Bedroom3_Study_Rug', 'Decor'); PRZ(it, RRECT(6100, 7900, 1150, 2250, 100, 6), 0, 8, 'rug1'); PRZ(it, RRECT(6200, 7800, 1250, 2150, 80, 6), 8, 10, 'rug2')
    n0 = len(c.ITEMS); K.fans_ac(c, (2950, 3200)); c.ITEMS[:] = [i for i in c.ITEMS if i['name'] != 'Ceiling_Fan_with_Light_Living_near_Sofas']      # replaced by living_fan
    c.MATS['fanw'] = ('Fan_Blade_Matt_White', 238, 236, 231, 255)
    for it in c.ITEMS[n0:]:                                                            # white blades, as in the reference
        if 'Fan' in it['name']: it['prisms'] = [(a, p_, z0, z1, 'fanw' if m == 'walnut' else m) for (a, p_, z0, z1, m) in it['prisms']]
    K.lights(c, ((8400, 8050), (9300, 4450), (10800, 4450), (9300, 5800), (12000, 5800), (925, 7600)))
    K.ceil_rooms(c); K.led(c, [])
    K.kitchen_common(c, stack=True, stack_lay='Yard_Laundry_Stack'); K.yard_laundry_split(c); K.yard_laundry_north(c); kitchen_front_k(c); K.yard_baths(c)
    # ---- Helper's mattress in the service yard: JIJI.SG OKEMIA foldable mattress, 700 x 1800 x 50 mm in four 450 mm
    # sections, with its pillow. By day it folds to 700 x 450 x 200 and stands under the counter beside the dryer.
    it = c.item('Yard_Foldable_Mattress_Folded_under_Counter', 'Yard_Mattress_Day')
    for k in range(4): P.soft_slab(c, it, c.RRECT(8560, 9255, 7000, 7450, 25, 3), k * 50, k * 50 + 49, 'matf', 15, 2)   # clear of the hose on the east skirting
    P.soft_slab(c, it, c.RRECT(8610, 9205, 7040, 7400, 60, 4), 200, 300, 'linen2', 40, 3)
    def okemia(it, x0, x1, y0, pillow_at_y0):
        y1 = y0 + 1800
        for k in range(4):
            a, b = y0 + k * 450 + (2 if k else 0), y0 + (k + 1) * 450 - (2 if k < 3 else 0)
            P.soft_slab(c, it, c.RRECT(x0, x1, a, b, 25, 3), 0, 50, 'matf', 15, 2)
        if pillow_at_y0: P.soft_slab(c, it, c.RRECT(x0 + 60, x1 - 60, y0 + 30, y0 + 380, 60, 4), 50, 160, 'linen2', 45, 3)
        else: P.soft_slab(c, it, c.RRECT(x0 + 60, x1 - 60, y1 - 380, y1 - 30, 60, 4), 50, 160, 'linen2', 45, 3)
        return y1
    # Dryer under the counter, standard washer (600 deep) on the floor: head at the washer, legs under the counter
    # (bay x 8550-9290, 870 high). The yard leaves 1735 mm, so the last 65 mm at the feet turns up against the north
    # wall. Between the box-up and the wall the head end has 660 mm, so the mattress is squeezed 40 mm there.
    it = c.item('Yard_Mattress_700x1800_Head_at_Washer_Feet_Turned_up_under_Counter', 'Yard_Mattress_Night_Split')
    y1 = 8688
    for k in range(4):
        a, b = y1 - (k + 1) * 450 + (2 if k < 3 else 0), y1 - k * 450 - (2 if k else 0)
        P.soft_slab(c, it, c.RRECT(8598, 9258, max(a, 7008), b, 25, 3), 0, 50, 'matf', 15, 2)
    c.B(it, 8610, 9250, 6980, 7008, 0, 115, 'matf')                                              # the end turned up at the wall
    P.soft_slab(c, it, c.RRECT(8658, 9200, y1 - 380, y1 - 30, 60, 4), 50, 160, 'linen2', 45, 3)  # pillow at the washer
    A.drape(it, 7012, 7900, 8634, 9226, 92, 52, 'duvet', 1.0, 0, 5, swap=True)
    # Washer and dryer stacked in the corner: the stack leaves 1675 mm from the north wall, 125 mm short of the 1800 mm
    # mattress, so its last section folds up against the stack. Head under the counter.
    it = c.item('Yard_Mattress_700x1800_Head_under_Counter_Last_Section_Folded', 'Yard_Mattress_Night')
    for k in range(3):
        a, b = 6965 + k * 450 + (2 if k else 0), 6965 + (k + 1) * 450 - 2
        P.soft_slab(c, it, c.RRECT(8580, 9280, a, b, 25, 3), 0, 50, 'matf', 15, 2)
    P.soft_slab(c, it, c.RRECT(8580, 9280, 8318, 8635, 25, 3), 0, 50, 'matf', 15, 2)        # last section, two layers
    P.soft_slab(c, it, c.RRECT(8580, 9280, 8318, 8635, 25, 3), 50, 100, 'matf', 15, 2)
    P.soft_slab(c, it, c.RRECT(8640, 9220, 6995, 7345, 60, 4), 50, 160, 'linen2', 45, 3)
    import network; network.draw(c, 'k')
    K.power_common(c, [('x', 5503, -1, 3000, 1300, True), ('x', 5503, -1, 2200, 1300), ('x', 288, 1, 1620, 300), ('x', 288, 1, 4300, 300), ('x', 8356, -1, 6620, 1000), ('x', 8550, -1, 3100, 650), ('x', 7836, -1, 7325, 1005)])
    K.trunking_common(c, [])
    J._post(c)
    c.MATS['blackout'] = (c.MATS['blackout'][0], 186, 173, 158, 255)
NO_CEIL_VARIANTS = True      # one border with a round-cornered cove, as in the reference
NO_PLANT = True              # the reference has sprigs on the coffee table, no floor plant
GROUPS = [('Kitchen front', [('', 'Arched white frames, as in the reference', ['Kitchen_Front_Plain', 'Kitchen_Plain_Windows', 'Kitchen_Plain_Door']),
                             ('.plain', 'Plain laminate, no arches', ['Kitchen_Front_Arch', 'Kitchen_Arch_Windows', 'Kitchen_Arch_Door'])]),
          *VC.YARD,
          VC.BR2, VC.BED_WINDOWS]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – TV wall, dining alcove and corridor', (420, 4390, 1600), (5550, 3750, 1230), 74, ''),
 ('Living – TV wall and dining, wide', (520, 5200, 1600), (6500, 4500, 1200), 88, ''),
 ('Living – sofa wall', (5250, 3500, 1450), (250, 3560, 1230), 80, ''),
 ('Living – TV wall straight on', (1500, 2750, 1300), (5550, 2750, 1200), 78, ''),
 ('Entrance and dining – corner niche and kitchen front', (2150, 3900, 1600), (4500, 7000, 1230), 76, '', '', {'d:Kitchen folding panels': False}),
 ('Dining – lit arch and petal pendants', (4500, 4900, 1500), (8400, 5750, 1200), 64, ''),
 ('Dining – kitchen front', (5300, 4100, 1550), (6300, 6700, 1150), 78, '', '', {'d:Kitchen folding panels': False}),
 ('Dining – kitchen panels folded open', (5300, 4100, 1550), (6300, 6700, 1150), 78, '', '', {'d:Kitchen folding panels': True}),
 ('Dining – kitchen front in plain laminate', (5300, 4100, 1550), (6300, 6700, 1150), 78, '', '.plain', {'d:Kitchen folding panels': False}),
 ('Dining – plain laminate panels folded open', (5300, 4100, 1550), (6300, 6700, 1150), 78, '', '.plain', {'d:Kitchen folding panels': True}),
 ('Kitchen – front panels folded open, from inside', (4600, 8400, 1600), (7100, 6700, 1200), 78, '', '', {'d:Kitchen folding panels': True}),
 ('Kitchen – front panels from inside', (7450, 7850, 1600), (4000, 7450, 1200), 74, '', '', {'d:Kitchen folding panels': False}),
 ('Kitchen – hob wall and yard door', (4350, 7350, 1600), (7600, 8900, 1100), 80, ''),
 ('Foyer – tall cabinets and corner niche', (2350, 5900, 1550), (3600, 7300, 1200), 76, ''),
 ('Bedroom 3 study – desks facing window', (7950, 3150, 1650), (6700, 500, 1000), 85, ''),
 ('Bedroom 3 study – from window side', (8300, 650, 1700), (6500, 2700, 800), 85, ''),
] + VC.YARD_VIEWS + [v for v in VC.tail(False) if 'bench' not in v[0]]
LABELS = VC.COMMON_LABELS + [('Living', 2900, 2600), ('Dining', 6450, 5600), ('Sideboard', 8220, 5850), ('Bedroom 3 = study', 7000, 2000)]
DIMS = [((9285, 6980), (9285, 8780), 'Helper mattress 700 × 1800'), ((5850, 1400), (8550, 1400), 'Bedroom 3 width 2700'), ((5500, 5080), (7400, 5080), 'Table 1900 × 900'),
        ((1330, 2850), (5458, 2850), 'Sofa → TV ≈ 4130'), ((4940, 6620), (7840, 6620), 'Arched windows 3 × 967')]
INFO = ("Plan K – latte arches. The TV wall is on the bedroom 3 side: a pale marble panel floated between light lines, brass inlays, oak slats at the corridor end and a long louvred console. "
        "The sofa wall opposite has linen panels with brass lines and a fluted bay between light lines. The dining alcove has a lit arch of fluted smoked oak over a sideboard that serves as the dry pantry; "
        "an oval cream table on an oak drum seats six under two plaster petal pendants. The kitchen front is an arched glass door in the existing doorway and three arched windows over a half wall framed like the door, with a counter behind; plain laminate without arches is the other option. The panels above the half wall are six slim leaves that fold back over the counter and stack at the yard end, opening the kitchen to the dining table. "
        "Tall cabinets by the main door end in a rounded corner with an open oak niche. Beige marble-look 600 × 1200 tiles, warm beige walls. Bedroom 3 is the study and the helper's foldable mattress is in the yard, as in Plan D. "
        "HDB hands the flat over with an open kitchen, so the half wall and folding panels are new and nothing is hacked. Power points and trunking are indicative.")
# the shell's own surfaces in this plan's palette
FLOOR_MATS = {'Floor_Homogeneous_Cream_600x600': ('Floor_Homogeneous_Latte_Marble_600x1200', 224, 206, 184, 255),
              'Floor_Kitchen_Tile_600x600': ('Floor_Kitchen_Tile_Taupe_600x600', 178, 165, 150, 255),
              'Mortar_Base_Kitchen_Tile': ('Mortar_Base_Taupe_Kitchen', 178, 165, 150, 255),
              'Wall_Paint_White': ('Wall_Paint_Latte', 233, 221, 206, 255), 'Ceiling_Paint_White': ('Ceiling_Paint_Latte_White', 242, 234, 224, 255),
              'Wall_Kitchen_Tile_300x600': ('Wall_Kitchen_Tile_Stone_Beige', 218, 212, 202, 255),
              'Main_Door_Woodgrain_Greige_Laminate': ('Main_Door_Oak_Smoked', 150, 130, 112, 255), 'Door_Matt_Greige_Lacquer': ('Door_Walnut_Smoked', 112, 98, 88, 255),
              'Door_Frame_White': ('Door_Frame_Latte', 208, 192, 174, 255)}
