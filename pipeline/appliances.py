"""Appliances drawn like the real things: wall aircon, ceiling fan, fridge, oven, hob, sink, television, electric water tank."""
import math
import planlib as P
import joinery as J


def mats(c):
    M = c.MATS
    M.setdefault('acbody', ('Appliance_Aircon_White_Satin', 244, 245, 245, 255)); M.setdefault('acseam', ('Aircon_Panel_Seam_Grey', 176, 179, 181, 255))
    M.setdefault('acslot', ('Aircon_Outlet_Dark', 34, 36, 38, 255)); M.setdefault('fridgef', ('Fridge_Steel_Graphite', 150, 152, 154, 255))
    M.setdefault('fridgeb', ('Fridge_Body_Dark_Grey', 92, 94, 97, 255)); M.setdefault('printw', ('Printed_Marking_Light_Grey', 176, 178, 180, 255))
    M.setdefault('tvbezel', ('TV_Bezel_Dark_Metal', 58, 59, 62, 255)); M.setdefault('sinkst', ('Sink_Brushed_Steel', 178, 180, 182, 255))
    M.setdefault('sinkdk', ('Sink_Waste_Dark_Steel', 92, 94, 96, 255)); M.setdefault('machine', ('Espresso_Machine_Brushed_Steel', 142, 141, 138, 255))
    M.setdefault('apblack', ('Appliance_Black_Matt', 46, 46, 48, 255))


def frame(axis, wall, s):
    """(u along the wall, d out from it, z) -> world. axis: the coordinate the wall is fixed in."""
    return (lambda u, d, z: (wall + s * d, u, z)) if axis == 'x' else (lambda u, d, z: (u, wall + s * d, z))


def bez(pts, n=8):
    """Smooth curve through points (Catmull-Rom)."""
    out = []
    for i in range(len(pts) - 1):
        a, b, d, e = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            t = k / float(n)
            out.append(tuple(0.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3) for j in range(len(b))))
    return out + [tuple(pts[-1])]


def strip(it, F, line, u0, u1, th, m):
    """A thin curved plate: a line in (d, z) drawn out along the wall, th thick."""
    top = [(d, z) for (d, z) in line]; bot = [(d, z - th) for (d, z) in line][::-1]
    ring = top + bot
    P.sweep(it, [[F(u, d, z) for (d, z) in ring] for u in (u0, u1)], m)


def aircon(c, it, axis, wall, s, a0, a1, z0):
    """Wall-mounted indoor unit, about 225 deep and 295 high: rounded front panel, seam lines, and the flap at the bottom
    let down a little, showing the dark outlet with its upright vanes."""
    mats(c); F = frame(axis, wall, s); H, D = 295.0, 226.0
    front = bez([(190, 42), (209, 58), (221, 92), (226, 145), (225, 200), (218, 246), (202, 277), (176, 292), (150, 295)], 5)
    prof = [(0, 6), (30, 1), (60, 0), (98, 0)] + front + [(100, 295), (50, 295), (0, 295)]
    rings = []
    for (u, k) in ((a0, .955), (a0 + 1.5, .975), (a0 + 5, .992), (a0 + 11, 1), (a1 - 11, 1), (a1 - 5, .992), (a1 - 1.5, .975), (a1, .955)):
        rings.append([F(u, d * k, z0 + H / 2 + (z - H / 2) * k) for (d, z) in prof])
    P.sweep(it, rings, 'acbody')
    # outlet: dark slot in the slanted underside, vanes, flap
    b0, b1 = a0 + 42, a1 - 42
    P.sweep(it, [[F(u, 100, z0 - 1.2), F(u, 187, z0 + 39), F(u, 185, z0 + 43), F(u, 98, z0 + 3)] for u in (b0, b1)], 'acslot')
    n = 9
    for k in range(1, n):
        u = b0 + (b1 - b0) * k / n
        P.sweep(it, [[F(v, 112, z0 + 2), F(v, 176, z0 + 32), F(v, 172, z0 + 20), F(v, 118, z0 - 5)] for v in (u - 1.2, u + 1.2)], 'acseam')
    strip(it, F, bez([(204, z0 + 15), (190, z0 + 3), (168, z0 - 7), (138, z0 - 12), (110, z0 - 9), (100, z0 - 4)], 4), b0 + 2, b1 - 2, 4.5, 'acbody')
    # seams: under the front panel and just inside both ends
    dz = [(d, z) for (d, z) in front if z < 70][-1]
    strip(it, F, [(dz[0] - 6, z0 + dz[1]), (dz[0] + 1.0, z0 + dz[1] + .5)], a0 + 13, a1 - 13, 1.4, 'acseam')
    for u in (a0 + 13, a1 - 14.2): P.sweep(it, [[F(v, d * 1.003 + .3, z0 + H / 2 + (z - H / 2) * 1.004) for (d, z) in prof] for v in (u, u + 1.2)], 'acseam')
    for (k, m) in ((0, 'lightw'), (13, 'acseam'), (26, 'acseam')): P.sweep(it, [[F(a1 - 118 + k + q, d, z0 + zz) for (q, zz) in ((0, 80), (5, 80), (5, 85), (0, 85))] for d in (216, 221.8)], m)
    P.sweep(it, [[F(u, d, z0 + 295.8) for (u, d) in ((a0 + 30, 22), (a1 - 30, 22), (a1 - 30, 140), (a0 + 30, 140))], [F(u, d, z0 + 296.4) for (u, d) in ((a0 + 30, 22), (a1 - 30, 22), (a1 - 30, 140), (a0 + 30, 140))]], 'acslot')


def fan(c, it, cx, cy, mz, ceil=2650, rb=650):
    """DC ceiling fan with light: turned canopy, rod and motor cover, a domed opal light, three shaped and pitched blades."""
    P.lathe(it, cx, cy, ceil, [(72, 0), (74, -10), (70, -34), (52, -50), (22, -56)], 'appl', 40)
    P.tube(it, [(cx, cy, ceil - 50), (cx, cy, mz + 128)], 13, 'appl', 18)
    P.lathe(it, cx, cy, mz, [(16, 146), (30, 142), (74, 128), (112, 104), (126, 74), (126, 28), (118, 8), (112, 0)], 'appl', 48)
    P.lathe(it, cx, cy, mz, bez([(112, 0), (128, -8), (133, -22), (124, -38), (92, -49), (46, -54), (1, -55)], 4), 'lightw', 48)
    P.lathe(it, cx, cy, mz, [(113, 2), (134, -4), (136, -12), (133, -16)], 'appl', 48)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5; ca, sa = math.cos(a), math.sin(a)
        def W(r, t, z): return (cx + ca * r - sa * t, cy + sa * r + ca * t, z)
        P.sweep(it, [[W(r, t, mz + 48 + h) for (t, h) in ((-w, -3), (w, -3), (w, 5), (-w, 5))] for (r, w) in ((104, 34), (150, 26), (205, 40))], 'appl')      # blade iron
        rings = []
        for (f, w) in ((0, 44), (.03, 52), (.12, 60), (.45, 70), (.8, 68), (.92, 60), (.97, 46), (.992, 28), (1, 8)):
            r = 168 + (rb + 10 - 168) * f; pit = math.radians(13 - 5 * f); ring = []
            for j in range(18):
                th = 2 * math.pi * j / 18.0; t, h = w * math.cos(th), 4.6 * math.sin(th) * (1 if w > 30 else .7)
                ring.append(W(r, t * math.cos(pit) - h * math.sin(pit) - 6 * math.sin(f * 2.6), mz + 58 + t * math.sin(pit) + h * math.cos(pit)))
            rings.append(ring)
        P.sweep(it, rings, 'walnut')


def fridge(c, it, x0, x1, yf, yb, H=1800):
    """Four-door fridge facing -y: eased steel doors with sunk grips and a small touch panel; inside, glass shelves with food above, freezer drawers below."""
    mats(c); J.mats(c); B = c.B; xm = (x0 + x1) / 2.0; fr = J.Fr(c, '-y', yf); D = yb - yf; q = J.inner(it)
    B(it, x0 + 20, x1 - 20, yf + 50, yb - 40, 0, 45, 'metal')
    for (a, b, z0, z1) in ((x0 + 3, x0 + 45, 45, H - 6), (x1 - 45, x1 - 3, 45, H - 6), (x0 + 45, x1 - 45, 45, 92), (x0 + 45, x1 - 45, H - 54, H - 6), (x0 + 45, x1 - 45, 872, 908)): fr.box(it, a, b, 54, D, z0, z1, 'fridgeb')
    fr.box(it, x0 + 45, x1 - 45, D - 40, D, 92, H - 54, 'fridgeb')
    for (z0, z1) in ((92, 872), (908, H - 54)):                                                           # white lining
        for (a, b, d0, d1, e0, e1) in ((x0 + 45, x0 + 48, 55, D - 40, z0, z1), (x1 - 48, x1 - 45, 55, D - 40, z0, z1), (x0 + 48, x1 - 48, 55, D - 40, z0, z0 + 3), (x0 + 48, x1 - 48, 55, D - 40, z1 - 3, z1), (x0 + 48, x1 - 48, D - 43, D - 40, z0 + 3, z1 - 3)): fr.box(q, a, b, d0, d1, e0, e1, 'fridgein')
    fr.box(q, xm - 40, xm + 40, D - 47, D - 43, 1040, H - 90, 'lightw')
    for (k, z) in enumerate((908 + 190, 908 + 420, 908 + 640)):
        fr.box(q, x0 + 50, x1 - 50, 110, D - 50, z, z + 6, 'fglassy'); J.fill(c, q, fr, ('tubs', 'dry', 'tubs')[k], x0 + 60, x1 - 60, 120, D - 70, z + 6, 180)
    for (a, b) in ((x0 + 52, xm - 4), (xm + 4, x1 - 52)): fr.box(q, a, b, 96, D - 60, 915, 1085, 'fglassy'); fr.soft(q, a + 24, b - 24, 130, D - 110, 920, 1010, 'cl2', 60, 40)              # vegetable drawers
    for k in range(3): fr.box(q, x0 + 52, x1 - 52, 90, D - 60, 100 + k * 254, 340 + k * 254, 'fridgein'); fr.box(q, xm - 90, xm + 90, 86, 90, 300 + k * 254, 318 + k * 254, 'runner')      # freezer drawers
    def steel(p, a0, a1, z0, z1): P.sweep(p, [[(x, y, z) for (x, y) in P._offset(c.RRECT(a0, a1, yf, yf + 50, 10, 4), -i)] for (z, i) in ((z0, 3), (z0 + 1.5, .8), (z0 + 4, 0), (z1 - 4, 0), (z1 - 1.5, .8), (z1, 3))], 'fridgef')
    for (a0, a1, sgn) in ((x0, xm - 2.5, -1), (xm + 2.5, x1, 1)):
        for (z0, z1, g) in ((902, H - 10, (960, H - 70)), (62, 878, (120, 800))):
            def front(p, a0=a0, a1=a1, z0=z0, z1=z1, g=g, sgn=sgn):
                steel(p, a0, a1, z0, z1); e0, e1 = sorted((xm + sgn * 9, xm + sgn * 27)); B(p, e0, e1, yf - 1, yf + 1, g[0], g[1], 'acslot')                          # grip: a dark channel along the meeting edge
                if sgn < 0 and z0 > 500:
                    B(p, xm - 210, xm - 130, yf - 1.2, yf + 1, 1330, 1500, 'glassblk')
                    for z in (1365, 1405, 1445): B(p, xm - 176, xm - 164, yf - 2.4, yf - 1, z, z + 9, 'printw')
            lf = J.door(c, it, fr, a0, a1, z0, z1, None, 'a0' if sgn < 0 else 'a1', 'fridge' if z0 > 500 else 'freezer', d0=0.0, th=50.0, front=front, ang=95, gaps=(0 if sgn < 0 else 2.5, 2.5 if sgn < 0 else 0, 12 if z0 > 500 else 0, 12 if z0 < 500 else 0)); i = lf['inner']
            fr.box(i, a0 + 12, a1 - 12, 51, 60, z0 + 14, z1 - 14, 'fridgein')
            if z0 > 500:
                for z in (z0 + 60, z0 + 330, z0 + 590):
                    fr.box(i, a0 + 34, a1 - 34, 60, 128, z, z + 5, 'fridgein'); fr.box(i, a0 + 34, a1 - 34, 124, 128, z + 5, z + 62, 'fglassy'); J.fill(c, i, fr, 'clean' if z < z0 + 100 else 'jars', a0 + 38, a1 - 38, 62, 122, z + 5, 200 if z < z0 + 100 else 150)
        hx = xm + sgn * ((x1 - x0) / 2.0 - 45); B(it, hx - 32, hx + 32, yf + 14, yf + 110, H - 8, H + 8, 'fridgeb')                                                 # hinge covers


def oven(c, it, x0, x1, yf, D=560):
    """Built-in oven facing -y: glass control strip with a display and two dials; a glass door with a dark window and a bar handle that drops open on
    a lit enamel oven with two racks. Every layer of the glass stands at least 1.5 mm off the one behind it: the model is stored to the
    millimetre, and two sheets in the same plane flicker."""
    mats(c); J.mats(c); B = c.B; xm = (x0 + x1) / 2.0; fr = J.Fr(c, '-y', yf); q = J.inner(it)
    def pane(p, z0, z1, m='glassblk'): P.sweep(p, [[(x, y, z) for (x, y) in ((x0 + i, yf + 20), (x0 + i, yf + i), (x1 - i, yf + i), (x1 - i, yf + 20))] for (z, i) in ((z0, 2), (z0 + 2, 0), (z1 - 2, 0), (z1, 2))], m)
    pane(it, 770, 867); fr.box(it, x0 + 2, x1 - 2, 22, D, 768, 866, 'apblack')
    for (a, b, d0, z0, z1) in ((x0 + 2, x0 + 44, 24, 233, 768), (x1 - 44, x1 - 2, 24, 233, 768), (x0 + 44, x1 - 44, 24, 233, 272), (x0 + 44, x1 - 44, 24, 722, 768), (x0 + 44, x1 - 44, D - 30, 272, 722)): fr.box(it, a, b, d0, D, z0, z1, 'apblack')
    for (a, b, d0, d1, z0, z1) in ((x0 + 44, x0 + 47, 26, D - 30, 272, 722), (x1 - 47, x1 - 44, 26, D - 30, 272, 722), (x0 + 47, x1 - 47, 26, D - 30, 272, 275), (x0 + 47, x1 - 47, 26, D - 30, 719, 722), (x0 + 47, x1 - 47, D - 33, D - 30, 275, 719)): fr.box(q, a, b, d0, d1, z0, z1, 'cavity')
    fr.cyl(q, x1 - 110, D - 90, 24, 712, 719, 'lightw', 16)
    for z in (400, 540):                                                                                  # racks, a tray on the upper one
        for a in (x0 + 52, x1 - 56): fr.box(q, a, a + 4, 60, D - 50, z, z + 4, 'potst')
        for k in range(11): d = 70 + k * (D - 140) / 10.0; fr.box(q, x0 + 56, x1 - 56, d, d + 3, z, z + 3, 'potst')
    fr.box(q, x0 + 70, x1 - 70, 80, D - 70, 544, 549, 'panb')
    for (a, b, d0, d1) in ((x0 + 70, x1 - 70, 80, 84), (x0 + 70, x1 - 70, D - 74, D - 70), (x0 + 70, x0 + 74, 84, D - 74), (x1 - 74, x1 - 70, 84, D - 74)): fr.box(q, a, b, d0, d1, 549, 566, 'panb')
    lf = J.flap(c, it, fr, x0, x1, 233, 765, 'oven', 86)
    pane(lf, 233, 765); B(lf, x0 + 62, x1 - 62, yf - 1.5, yf + 1, 300, 672, 'smoke'); fr.box(lf['inner'], x0 + 14, x1 - 14, 20, 34, 246, 752, 'apblack'); fr.box(lf['inner'], x0 + 64, x1 - 64, 34, 35.5, 300, 672, 'smoke')
    P.tube(lf, [(x0 + 55, yf - 42, 722), (x1 - 55, yf - 42, 722)], 8, 'steel', 18)
    for x in (x0 + 80, x1 - 80): P.tube(lf, [(x, yf, 722), (x, yf - 42, 722)], 6, 'steel', 14)
    B(it, xm - 62, xm + 62, yf - 1.5, yf + 1, 798, 840, 'screen')
    for k in range(3): B(it, xm - 34 + k * 26, xm - 20 + k * 26, yf - 3, yf - 1, 812, 826, 'printw')
    for x in (x0 + 95, x1 - 95):
        P.tube(it, [(x, yf, 819), (x, yf - 7, 819)], 25, 'steel', 32); P.tube(it, [(x, yf - 7, 819), (x, yf - 24, 819)], 19, 'steel', 32, 17.5); B(it, x - 1, x + 1, yf - 25.5, yf - 24, 824, 836, 'acslot')


def hob(c, it, x0, x1, y0, y1, z):
    """Induction glass, 6 mm proud with a ground edge: zone rings with centre crosses, touch controls along the front (low y)."""
    mats(c); B = c.B
    P.soft_slab(c, it, c.RRECT(x0, x1, y0, y1, 8, 3), z, z + 6, 'glassblk', 2.5, 2, False); zz = z + 6.4
    dx, dy = (x1 - x0) / 4.0, (y1 - y0) / 4.0
    for (u, v, r) in ((-1, .55, 88), (1, .55, 72), (-1, -.55, 72), (1, -.55, 100)):
        x, y = (x0 + x1) / 2 + u * dx * 1.05, (y0 + y1) / 2 + 26 + v * dy * 1.7
        P.tube(it, [(x + r * math.cos(2 * math.pi * k / 48.0), y + r * math.sin(2 * math.pi * k / 48.0), zz) for k in range(49)], .9, 'printw', 5)
        B(it, x - 9, x + 9, y - .7, y + .7, zz - .2, zz + .1, 'printw'); B(it, x - .7, x + .7, y - 9, y + 9, zz - .2, zz + .1, 'printw')
    yc = y0 + 34; xm = (x0 + x1) / 2
    B(it, xm - 95, xm + 95, yc - 1, yc + 1, zz - .2, zz + .1, 'printw')
    for k in range(-5, 6): B(it, xm + k * 19 - .7, xm + k * 19 + .7, yc + 4, yc + (11 if k % 5 == 0 else 8), zz - .2, zz + .1, 'printw')
    for x in (xm - 150, xm - 122, xm + 122, xm + 150): P.tube(it, [(x + 7 * math.cos(2 * math.pi * k / 20.0), yc + 7 * math.sin(2 * math.pi * k / 20.0), zz) for k in range(21)], .8, 'printw', 5)


def sink(c, it, x0, x1, y0, y1, ztop, depth=195):
    """Undermount steel bowl: rounded corners, coved bottom, waste with a strainer. Open at the top."""
    mats(c); out = []
    for (z, i, r) in ((ztop, 0, 34), (ztop - depth + 34, 5, 32), (ztop - depth + 14, 9, 30), (ztop - depth + 4, 17, 26), (ztop - depth, 32, 20)): out.append([(x, y, z) for (x, y) in c.RRECT(x0 + i, x1 - i, y0 + i, y1 - i, r, 6)])
    P.sweep(it, out, 'sinkst', False, True)
    x, y, z = (x0 + x1) / 2, y1 - 120, ztop - depth
    P.lathe(it, x, y, z, [(58, .6), (56, 2.4), (50, 1.4), (44, .4)], 'sinkst', 40, False, False); P.lathe(it, x, y, z, [(45, .5), (40, .9), (1, 1.1)], 'sinkdk', 32)
    for k in range(8): P.tube(it, [(x + 22 * math.cos(k * math.pi / 4), y + 22 * math.sin(k * math.pi / 4), z + 1), (x + 22 * math.cos(k * math.pi / 4), y + 22 * math.sin(k * math.pi / 4), z + 1.8)], 4, 'acslot', 10)


def tv(c, it, o, R, f, w, z0, z1, back=30, mount=None):
    """Slim television. o = middle of its front face (plan), R = its width direction, f = the way it faces."""
    mats(c); h = w / 2.0
    def W(u, z, t): return (o[0] + u * R[0] + t * f[0], o[1] + u * R[1] + t * f[1], z)
    face = c.RRECT(-h, h, z0, z1, 5, 3)
    P.sweep(it, [[W(u, z, t) for (u, z) in P._offset(face, -i)] for (t, i) in ((0, 1.2), (-1.5, 0), (-10, 0), (-12, 2))], 'tvbezel')
    g = c.RRECT(-h + 5, h - 5, z0 + 12, z1 - 5, 2, 2); P.sweep(it, [[W(u, z, t) for (u, z) in g] for t in (0, .7)], 'screen')
    P.sweep(it, [[W(u, z, t) for (u, z) in ((-14, z0 + 3), (14, z0 + 3), (14, z0 + 8), (-14, z0 + 8))] for t in (0, .5)], 'acslot')
    hb = c.RRECT(-h * .72, h * .72, z0 + 20, z0 + (z1 - z0) * .62, 14, 3)
    if back > 13: P.sweep(it, [[W(u, z, t) for (u, z) in P._offset(hb, -i)] for (t, i) in ((-12, 0), (-back + 3, 2), (-back, 8))], 'tvbezel')


def tank(c, it, T, L=640.0):
    """40-litre electric storage heater, 640 x 380 x 400: T(u along, d out from the wall, z up from its middle) -> world."""
    R, D = 185.0, 205.0
    end = [(math.sin(q * math.pi / 28), .5 - .11 * (1 - math.cos(q * math.pi / 28))) for q in range(0, 15)]; end[0] = (.01, .5)            # domed ends
    prof = [(r, -k) for (r, k) in end] + [(r, k) for (r, k) in end[::-1]]
    P.sweep(it, [[T(k * L, D + R * r * math.cos(2 * math.pi * j / 48.0), R * r * math.sin(2 * math.pi * j / 48.0)) for j in range(48)] for (r, k) in prof], 'appl')
    for k in (-.4, .4): P.sweep(it, [[T(k * L + q, D + (R + .5) * math.cos(2 * math.pi * j / 48.0), (R + .5) * math.sin(2 * math.pi * j / 48.0)) for j in range(48)] for q in (-.8, .8)], 'acseam')
    for (u) in (-190, 190):
        P.sweep(it, [[T(u + a, d, z) for (a, z) in ((-18, -120), (18, -120), (18, 120), (-18, 120))] for d in (0, 24)], 'steel')
    P.tube(it, [T(L * .5 - 1, D, 0), T(L * .5 + 12, D, 0)], 66, 'metal', 36); P.tube(it, [T(L * .5 + 12, D, 0), T(L * .5 + 20, D, 0)], 20, 'steel', 24)


def drape(it, foot, head, y0, y1, ztop, zhem, m, seed=0.0, over=26.0, puff=7.0, closed_foot=True, roll=24.0, swap=False):
    """A cover laid over a bed: gently puffed and creased on top, falling over both sides (and over the foot) in soft folds.
    foot, head: x of the two ends (either may be the larger); y0..y1: the mattress; ztop / zhem: its top and the hem."""
    s = 1.0 if head > foot else -1.0; L = abs(head - foot); H = ztop - zhem; r = min(46.0, H * .45); w = (y1 - y0)
    def top(t, y):                                                                        # t: distance from the foot
        q = (y - y0) / w; t = foot + s * t                                                # by place, so that covers lying on each other crease together
        return puff * (.55 * math.sin(t / 178.0 + seed) * math.sin(y / 205.0 + 1.7 * seed) + .30 * math.sin((t + .55 * y) / 97.0 + seed) + .16 * math.sin((t - 1.3 * y) / 53.0 + 2 * seed)) \
            + puff * 1.3 * math.sin(math.pi * min(1.0, max(0.0, q))) - puff * .5
    def fold(t, f, side): t = foot + s * t; return f * (6.5 * math.sin(t / 71.0 + seed + side) + 4.0 * math.sin(t / 37.0 + 2.1 * seed + 2 * side))      # f: 0 at the edge, 1 at the hem
    st = [(-1, 0.0)]                                                                      # (drop angle or none, t)
    rows = []
    if closed_foot:
        for zf in (0.0, .35, .7): rows.append((-over - 5 * (1 - zf), zhem + (ztop - r - zhem) * zf))
        for a in (30, 60): rows.append((-over + r * (1 - math.cos(math.radians(a))) , ztop - r + r * math.sin(math.radians(a))))
        t = -over + r
    else: rows += [(0.0, ztop - 9), (4.0, ztop - 2)]; t = 14.0
    n = max(6, int((L - t - 40) / 62.0))
    for k in range(n + 1): rows.append((t + (L - 34 - t) * k / n, None))
    rows += [(L - 14, ztop - 6), (L - 3, ztop - roll * .55), (L, ztop - roll)]
    rings = []
    for (t, cap) in rows:
        x = foot + s * t; line = []
        cz = 1e9 if cap is None else cap
        for side in (0, 1):
            sg = -1.0 if side == 0 else 1.0; ye = y0 if side == 0 else y1; pts = []
            for k in (0, .33, .7, 1):
                z = zhem + (H - r) * k; pts.append((ye + sg * (over + fold(t, min(1.0, .1 + (ztop - r - z) / 230.0), side)), z + (4 * math.sin(t / 88.0 + side) if k == 0 else 0)))
            for a in (25, 50, 75): pts.append((ye + sg * (over - r * (1 - math.cos(math.radians(a)))), ztop - r + r * math.sin(math.radians(a)) + .4 * top(t, ye)))
            line.append(pts)
        ny = max(8, int(w / 95.0)); ya, yb = y0 - over + r, y1 + over - r
        mid = [(ya + (yb - ya) * k / ny, ztop + top(t, ya + (yb - ya) * k / ny)) for k in range(ny + 1)]
        out = [(y, min(z, cz)) for (y, z) in line[0] + mid + line[1][::-1]]
        if cap is not None and closed_foot and t < 0:                                     # the foot falls in folds as well
            g = 1 - (cap - zhem) / max(1.0, H)
            pts3 = [(x - s * (g * (6 * math.sin(y / 74.0 + seed) + 4 * math.sin(y / 41.0 + 2 * seed))), y, z) for (y, z) in out]
        else: pts3 = [(x, y, z) for (y, z) in out]
        zi = min(ztop - 26, cz - 4)
        pts3 += [(x, y1 + over - 12, max(zhem + 4, zi - 40)), (x, y1 - 20, max(zhem + 2, zi)), (x, y0 + 20, max(zhem + 2, zi)), (x, y0 - over + 12, max(zhem + 4, zi - 40))]
        rings.append(pts3)
    if swap: rings = [[(y, x, z) for (x, y, z) in r_] for r_ in rings][::-1]                # bed lying along y
    P.sweep(it, rings, m)


def bedding(it, foot, head, y0, y1, ztop, hem, part=.70, throw=True, turn='linen2', turn_w=190.0, puff=7.0, over=26.0, swap=False, turn_hem=None, quilt='duvet'):
    """Quilt over the foot end of a bed, its top edge folded back, and a throw across the foot."""
    L = abs(head - foot); s = 1 if head > foot else -1; sd = (foot + y0) % 7
    drape(it, foot, foot + s * L * part, y0, y1, ztop, hem, quilt, sd, over, puff, swap=swap)
    if turn: drape(it, foot + s * (L * part - turn_w), foot + s * (L * part + 6), y0, y1, ztop + 10, turn_hem or min(ztop - 60, hem + 90), turn, sd, over + 6, puff, False, 24, swap)
    if throw: drape(it, foot + s * 130, foot + s * (130 + min(430, L * .22)), y0, y1, ztop + 8, min(ztop - 50, hem + 50), 'throw', sd, over + 7, puff, False, 14, swap)


def microwave(c, it, x0, x1, z0, z1, yf, D=400):
    """Built-in microwave facing +y: slim frame, glass door with a dark window that swings open on a pale oven with a glass plate, control strip
    with display, dial and keys."""
    mats(c); J.mats(c); mx = lambda x: x0 + x1 - x                                          # drawn mirrored: controls end up on the right as you face it
    B = lambda it, a, b, *r: c.B(it, mx(b), mx(a), *r); TU = lambda it, pts, *r: P.tube(it, [(mx(x), y, z) for (x, y, z) in pts], *r)
    xp = x0 + max(96.0, (x1 - x0) * .2); fr = J.Fr(c, '+y', yf); q = J.inner(it); u0, u1 = mx(x1 - 12), mx(xp + 2)
    def pane(p, a, b, m, y, i=2):
        P.sweep(p, [[(x, yy, z) for (x, z) in P._offset(c.RRECT(mx(b), mx(a), z0 + 12, z1 - 12, 5, 3), -k)] for (yy, k) in ((y - 14, 0), (y - 1.5, 0), (y, i))], m)
    for (a, b, c0, c1) in ((x0, x1, z0, z0 + 9), (x0, x1, z1 - 9, z1), (x0, x0 + 9, z0, z1), (x1 - 9, x1, z0, z1)): B(it, a, b, yf - 14, yf - 3, c0, c1, 'steel')
    fr.box(it, u1 + 4, mx(x0), 16, D, z0, z1, 'acslot')                                      # behind the controls
    for (a, b, d0, e0, e1) in ((mx(x1), u0 + 26, 16, z0, z1), (u0 + 26, u1 + 4, 16, z0, z0 + 40), (u0 + 26, u1 + 4, 16, z1 - 40, z1), (u0 + 26, u1 + 4, D - 14, z0 + 40, z1 - 40)): fr.box(it, a, b, d0, D, e0, e1, 'apblack')
    for (a, b, d0, d1, e0, e1) in ((u0 + 26, u0 + 29, 17, D - 14, z0 + 40, z1 - 40), (u1 + 1, u1 + 4, 17, D - 14, z0 + 40, z1 - 40), (u0 + 29, u1 + 1, 17, D - 14, z0 + 40, z0 + 43), (u0 + 29, u1 + 1, 17, D - 14, z1 - 43, z1 - 40), (u0 + 29, u1 + 1, D - 17, D - 14, z0 + 43, z1 - 43)): fr.box(q, a, b, d0, d1, e0, e1, 'fridgein')
    fr.cyl(q, (u0 + u1) / 2 + 14, D / 2.0, min(150, D / 2.0 - 30), z0 + 50, z0 + 56, 'fglassy', 32); fr.cyl(q, (u0 + u1) / 2 + 14, D / 2.0, 40, z0 + 56, z0 + 146, 'crock2', 16)
    def front(p):
        pane(p, xp + 2, x1 - 12, 'glassblk', yf); w = c.RRECT(mx(x1 - 46), mx(xp + 40), z0 + 52, z1 - 52, 14, 4)
        P.sweep(p, [[(x, y, z) for (x, z) in w] for y in (yf - 1, yf + 1.5)], 'smoke')         # the window stands 1.5 mm proud: level with the glass it flickered
        TU(p, [(xp + 20, yf + 26, z0 + 40), (xp + 20, yf + 26, z1 - 40)], 6, 'steel', 14)
        for z in (z0 + 58, z1 - 58): TU(p, [(xp + 20, yf - 1, z), (xp + 20, yf + 26, z)], 5, 'steel', 12)
    lf = J.door(c, it, fr, u0, u1, z0 + 12, z1 - 12, None, 'a0', 'microwave', d0=0.0, th=14.0, front=front, ang=95); fr.box(lf['inner'], u0 + 30, u1 - 40, 16, 18, z0 + 50, z1 - 50, 'smoke')
    pane(it, x0 + 12, xp - 2, 'glassblk', yf); xm = (x0 + 12 + xp - 2) / 2.0; H = z1 - z0
    B(it, xm - 28, xm + 28, yf - 1, yf + 1.5, z1 - 76, z1 - 50, 'screen')
    TU(it, [(xm, yf, z0 + H * .52), (xm, yf + 16, z0 + H * .52)], 21, 'steel', 28)
    for k in range(2):
        for d in (-16, 16): B(it, xm + d - 9, xm + d + 9, yf - 1, yf + 1.5, z0 + 48 + k * 26, z0 + 60 + k * 26, 'tvbezel')


def nightstand(c, it, x0, x1, y0, y1, body='greige', top=None):
    """Floating bedside table: eased top over two drawers with a shadow gap, glow underneath. The drawers face the room."""
    mats(c); J.mats(c); face = '-x' if x0 > 10000 else '+x'; fr = J.Fr(c, face, x0 if face == '-x' else x1); D = x1 - x0
    J.carcass(c, it, fr, y0, y1, D, 232, 512, body, df=20.0)
    fr.box(it, y0 + 13, y1 - 13, 44, 46, 360, 382, 'acslot'); fr.box(it, y0 + 13, y1 - 13, 44, 46, 494, 500, 'acslot')
    for (z0, z1, u) in ((232, 368, 'linen'), (374, 500, 'night')): J.drawer(c, it, fr, y0, y1, z0, z1, body, D - 24, u, d0=0.0, th=18.0, top=z1 - 14, inset=20)
    P.soft_slab(c, it, c.RRECT(x0 - 4, x1 + 4, y0 - 4, y1 + 4, 8, 3), 512, 532, top or body, 5, 2)


def _plate(it, x, y, z, R, tilt, m='ceramic'):
    """A dinner plate standing on its rim in a rack: turned about the x axis through its centre, leaning back by tilt (radians)."""
    prof = [(0.0, 0.0), (0.60 * R, 0.0), (0.70 * R, 2.5), (0.97 * R, 14.0), (R, 15.5), (0.985 * R, 17.5), (0.70 * R, 6.5), (0.58 * R, 4.0), (0.0, 4.0)]
    ca, sa = math.cos(tilt), math.sin(tilt)
    P.sweep(it, [[(x + h * ca - r * math.sin(q) * sa, y + r * math.cos(q), z + h * sa + r * math.sin(q) * ca) for q in [2 * math.pi * k / 40 for k in range(40)]] for (r, h) in prof], m)


def dish_rack(c, it, x0, x1, y0, y1, z0, z1):
    """Two-tier dish rack of stainless wire, hung between the sides of an open cabinet bay over the sink: plates on edge between
    their wires, bowls and a chopping board below; glasses and mugs upside down on the shelf above; a lip along both fronts.
    Open underneath: the water falls into the sink."""
    mats(c); M = c.MATS; M['rackw'] = ('Steel_Dish_Rack_Wire', 196, 198, 200, 255); M['tumbler'] = ('Glass_Tumbler', 214, 226, 226, 70); M['mugs'] = ('Ceramic_Mug_Sage', 158, 166, 148, 255); M['mugc'] = ('Ceramic_Mug_Clay', 186, 134, 108, 255); M['bowl'] = ('Ceramic_Bowl_Cream', 236, 229, 216, 255)
    W = lambda pts, r=2.2, n=6: P.tube(it, pts, r, 'rackw', n)
    ya, yb = y0 + 22, y1 - 12; mid = z0 + 286                                               # the plate tier's front and back, and the height of the glass shelf
    def tier(z, front, step):
        for y in (ya, yb): W([(x0, y, z), (x1, y, z)], 4.2, 10)
        W([(x0 + 3, ya, z + front), (x1 - 3, ya, z + front)], 4.2, 10)                      # lip
        n = int((x1 - x0 - 20) / step)
        for k in range(n + 1): x = x0 + 10 + k * (x1 - x0 - 20) / n; W([(x, ya, z + front), (x, ya - 1, z + 4), (x, ya + 6, z), (x, yb, z)])
        for x in (x0, x1 - 3): c.B(it, x, x + 3, ya - 8, yb + 4, z - 14, z + front + 6, 'rackw')     # side plates, screwed to the cabinet
    tier(z0 + 16, 42, 26.0); tier(mid, 34, 22.0)
    # wires that hold the plates: a row of hoops at the back and one in front
    px0, px1 = x0 + 62, x0 + 330; n = 9
    for k in range(n + 1):
        x = px0 + k * (px1 - px0) / n
        for y in (ya + 92, yb - 62): W([(x, y - 26, z0 + 16), (x, y - 26, z0 + 66), (x, y - 14, z0 + 78), (x, y + 14, z0 + 78), (x, y + 26, z0 + 66), (x, y + 26, z0 + 16)])
    for k in range(n): R = 118.0 if k < 5 else 90.0; _plate(it, px0 + (k + 0.32) * (px1 - px0) / n, (ya + yb) / 2.0 + 4, z0 + 20 + R, R, 0.10)
    # a chopping board on edge at the left, bowls upside down at the right, cutlery in a steel cup
    P.soft_slab(c, it, c.RRECT(x0 + 22, x0 + 40, ya + 14, yb - 14, 4, 2), z0 + 20, z0 + 236, 'oaktab' if 'oaktab' in M else 'oak', 3, 2)
    for (bx, by, r, m, cnt) in ((x0 + 404, ya + 92, 66, 'bowl', 3), (x0 + 404, yb - 74, 58, 'mugs', 2), (x0 + 508, yb - 78, 60, 'ceramic', 2)):
        for j in range(cnt): P.lathe(it, bx, by, z0 + 20 + 15 * j, [(r, 0), (r + 1, 2), (r * 0.93, 24), (r * 0.72, 46), (r * 0.42, 56), (r * 0.40, 62), (r * 0.34, 62), (r * 0.33, 57), (0, 57)], m, 36, False, True)
    cx, cy = x0 + 512, ya + 62; P.lathe(it, cx, cy, z0 + 18, [(0, 0), (38, 0), (40, 3), (40, 118), (37.5, 118), (37.5, 5), (0, 5)], 'rackw', 30, False, False)
    for (dx, dy, h, t) in ((-14, -8, 196, 0), (8, 12, 204, 1), (16, -12, 188, 0), (-6, 16, 200, 2)):
        a, b = (cx + dx * 0.5, cy + dy * 0.5, z0 + 26), (cx + dx * 1.5, cy + dy * 1.5, z0 + h); P.tube(it, [a, b], 3.0, 'steel', 8)
        if t == 0: P.sweep(it, [[(b[0] + 13 * s * math.cos(q), b[1] + 3.2 * math.sin(q), b[2] + e) for q in [2 * math.pi * k / 16 for k in range(16)]] for (e, s) in ((-4, 0.25), (6, 0.8), (20, 1.0), (34, 0.75), (42, 0.2))], 'steel')
        else: c.B(it, b[0] - 7, b[0] + 7, b[1] - 1.2, b[1] + 1.2, b[2] - 4, b[2] + (40 if t == 1 else 34), 'steel')
    # the shelf above: tumblers and mugs upside down
    z = mid + 5
    for k in range(4):
        for (j, y) in enumerate((ya + 62, yb - 74)): x = x0 + 58 + 78 * k + 14 * j; P.lathe(it, x, y, z, [(35, 0), (35.6, 1.5), (30.5, 98), (28, 100), (0, 100)], 'tumbler', 30, False, True)
    for (k, m) in ((0, 'mugs'), (1, 'mugc'), (2, 'bowl')):
        x, y = x0 + 382 + 76 * (k % 3), ya + 70 + 26 * (k % 2); P.lathe(it, x, y, z, [(37, 0), (38.5, 2), (39, 60), (37, 84), (33, 88), (0, 88)], m, 32, False, True)
        P.tube(it, [(x + 36, y + 6, z + 20), (x + 56, y + 14, z + 26), (x + 60, y + 15, z + 46), (x + 52, y + 12, z + 64), (x + 36, y + 6, z + 68)], 4.6, m, 10)
    for (k, m) in ((0, 'ceramic'), (1, 'ceramic')): x = x0 + 420 + 84 * k; P.lathe(it, x, yb - 56, z, [(37, 0), (38.5, 2), (39, 60), (37, 84), (33, 88), (0, 88)], m, 32, False, True)


def turned(c, it, cx, cy, build):
    """Draw something made to face +y so that it faces -x instead: build(tmp) draws it about (0, 0); its +x runs to +y in the room."""
    T2 = lambda x, y: (cx - y, cy + x); T3 = lambda q: T2(q[0], q[1]) + (q[2],); turn = lambda v: (-v[1], v[0])
    def move(src, dst):
        for m, bs in src['boxes'].items():
            for b in bs: (xa, ya), (xb, yb) = T2(b[0], b[2]), T2(b[1], b[3]); dst['boxes'].setdefault(m, []).append(tuple([min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)] + list(b[4:])))
        for (ax, pts, a0, a1, m) in src['prisms']:
            if ax == 2: q = [T2(u, v) for (u, v) in pts]
            elif ax == 3: q = tuple([T3(v) for v in r] for r in pts)
            elif ax == 4: q = ([[T3(v) for v in r] for r in pts[0]], pts[1], pts[2])
            else: raise ValueError(ax)
            dst['prisms'].append((ax, q, a0, a1, m))
    tmp = J.part('', it['name']); build(tmp); move(tmp, it)
    if 'inner' in tmp: move(tmp['inner'], J.inner(it))
    for lf in tmp.get('leaves', []):
        new = J.leaf(it, lf['pose']['kind'], lf['pose']['label']); po = dict(lf['pose'])
        if 'hinges' in po: po['hinges'] = [(T2(*p), s) for (p, s) in po['hinges']]
        if 'p' in po: po['p'] = T3(po['p'])
        for k in ('s', 'axis'): po.update({k: turn(po[k])} if k in po else {})
        new['pose'] = po; f = lf['front']; new['front'] = (T2(*f[0]), T2(*f[1]), f[2], f[3], turn(f[4])); move(lf, new); move(lf['inner'], new['inner'])


def rice_cooker(it, x, y, z):
    P.lathe(it, x, y, z, [(88, 0), (112, 6), (126, 40), (130, 110), (128, 168), (120, 178), (118, 182), (112, 206), (70, 224), (0, 228)], 'appl', 48)
    P.lathe(it, x, y, z + 172, [(130.5, 0), (131, 4), (130.5, 8)], 'steel', 48, False, False); P.tube(it, [(x, y - 30, z + 226), (x, y - 26, z + 240), (x, y + 26, z + 240), (x, y + 30, z + 226)], 7, 'apblack', 10)


def air_fryer(c, it, x, y, z):
    """Faces -x."""
    P.soft_slab(c, it, c.RRECT(x - 140, x + 140, y - 130, y + 130, 60, 8), z + 6, z + 320, 'apblack', 36, 5)
    P.soft_slab(c, it, c.RRECT(x - 146, x - 120, y - 104, y + 104, 10, 4), z + 26, z + 170, 'appl', 8, 3); P.tube(it, [(x - 150, y, z + 60), (x - 186, y, z + 64), (x - 188, y, z + 128), (x - 150, y, z + 132)], 9, 'apblack', 12)
    P.lathe(it, x - 40, y, z + 319, [(46, 0), (46, 2), (0, 2)], 'screen', 36)


def kettle(it, x, y, z):
    P.lathe(it, x, y, z, [(74, 0), (78, 4), (78, 16), (74, 20), (72, 24), (70, 90), (58, 178), (50, 188), (46, 196), (20, 204), (10, 214), (0, 215)], 'steel', 40)
    P.tube(it, [(x, y + 62, z + 150), (x, y + 112, z + 158), (x, y + 116, z + 90), (x, y + 74, z + 58)], 9, 'apblack', 12); P.tube(it, [(x, y - 54, z + 128), (x, y - 78, z + 160), (x, y - 92, z + 176)], 13, 'steel', 12, 7)


def espresso(c, it, ex, ey, z, hopper=True):
    """Home espresso machine facing -x: front edge at ex, centred on ey, standing on z. Drip tray, control panel with two dials, group
    head with its handle, steam wand; the bean hopper on top needs 520 mm of height, without it 410 mm."""
    B, CYL = c.B, c.CYL
    B(it, ex, ex + 330, ey - 165, ey + 165, z + 8, z + 50, 'machine'); B(it, ex + 8, ex + 130, ey - 145, ey + 145, z + 50, z + 56, 'metal')     # base and drip tray
    B(it, ex + 150, ex + 330, ey - 165, ey + 165, z + 50, z + 300, 'machine'); B(it, ex + 30, ex + 330, ey - 165, ey + 165, z + 300, z + 410, 'machine')   # column and head
    B(it, ex + 26, ex + 30, ey - 150, ey + 150, z + 320, z + 395, 'metal')             # control fascia
    for d in (-110, 110): P.tube(it, [(ex + 28, ey + d, z + 358), (ex + 12, ey + d, z + 358)], 18, 'machine', 14)
    CYL(it, ex + 90, ey - 30, 32, z + 240, z + 300, 'machine', 20); CYL(it, ex + 90, ey - 30, 36, z + 220, z + 242, 'metal', 20)                 # group head and basket
    P.tube(it, [(ex + 60, ey - 30, z + 230), (ex - 55, ey - 30, z + 220)], 11, 'metal', 12)                                                    # portafilter handle
    P.tube(it, [(ex + 80, ey + 115, z + 300), (ex + 60, ey + 122, z + 200), (ex + 45, ey + 126, z + 95)], 5, 'machine', 8)                      # steam wand
    if hopper: CYL(it, ex + 200, ey - 70, 62, z + 410, z + 510, 'glassblk', 24); CYL(it, ex + 200, ey - 70, 66, z + 510, z + 522, 'metal', 24)


def water_dispenser(c, it, ex, ey, z):
    """Counter-top hot and cold water dispenser facing -x: drip tray from ex, body behind it, a short spout."""
    P.soft_slab(c, it, c.RRECT(ex + 60, ex + 370, ey - 115, ey + 115, 45, 6), z, z + 390, 'white', 12, 3)
    c.B(it, ex, ex + 70, ey - 95, ey + 95, z, z + 16, 'white')
    P.tube(it, [(ex + 65, ey, z + 305), (ex + 25, ey, z + 305), (ex + 25, ey, z + 260)], 13, 'machine', 12)


def laundry_basket(c, it, x, y):
    """Round woven laundry basket, 400 across and 520 high, with a towel over the rim."""
    P.lathe(it, x, y, 0, [(168, 0), (176, 10), (196, 500), (200, 520), (186, 520), (182, 500), (164, 60), (0, 60)], 'linen2', 40)
    for z in (90, 180, 270, 360, 450): P.lathe(it, x, y, z, [(178 + z * 0.036, 0), (182 + z * 0.036, 6), (178 + z * 0.036, 12)], 'linen2', 40)
    P.soft_slab(c, it, c.RRECT(x - 120, x + 120, y - 120, y + 120, 90, 6), 420, 515, 'towel', 40, 4)
    P.soft_slab(c, it, c.RRECT(x - 90, x + 130, y - 60, y + 110, 70, 6), 510, 560, 'towel2', 24, 4)
