"""Both bathrooms, drawn as they are built in Singapore flats (references: Qanvast bathroom projects): a close-coupled toilet with a
hand bidet, a floating timber vanity with an inset basin and mirror cabinets, a rain-shower riser with a hand shower, a fixed glass
panel at the master shower, and a towel rail with folded towels.

Walls: common bath x 8800-10820, y 5100-6850, with the shower behind the partition (x 9880-9980, y 6140-6850); the partition has a
niche each side. Ensuite x 10920-13160, y 5100-6850, its shower floor 40 mm lower from x 12400."""
import math
import planlib as P
import joinery as J

CB = dict(x0=8800, x1=10820, y0=5100, y1=6850)
EN = dict(x0=10920, x1=13160, y0=5100, y1=6850)


def mats(c):
    M = c.MATS
    M['ceramic'] = ('Ceramic_White', 246, 245, 242, 255); M['ceramic2'] = ('Ceramic_Seat_White', 240, 239, 236, 255)
    M['nickel'] = ('Steel_Brushed_Gunmetal', 122, 116, 108, 255); M['nickeld'] = ('Steel_Gunmetal_Shadow', 58, 55, 52, 255); M['hose'] = ('Steel_Hose_Gunmetal', 104, 99, 93, 255)
    M['showerglass'] = ('Glass_Shower_Clear', 206, 222, 217, 52); M['glassedge'] = ('Glass_Edge_Green', 148, 182, 172, 255); M['btop'] = ('Cream_Stone_Vanity_Top', 226, 220, 209, 255)
    M['bottle'] = ('Bottle_Amber_Glass', 74, 46, 28, 255); M['bottlew'] = ('Bottle_Label_Cream', 232, 224, 206, 255); M['pump'] = ('Bottle_Pump_Black', 30, 30, 31, 255)
    M['towel'] = ('Towel_Oat_Cotton', 226, 216, 198, 255); M['towel2'] = ('Towel_Clay_Cotton', 184, 158, 134, 255); M['roll'] = ('Paper_Roll_White', 244, 242, 238, 255); M['rollc'] = ('Paper_Roll_Core', 168, 140, 108, 255)
    M['bgap'] = ('Shadow_Gap_Bath', 96, 90, 82, 255); M['bristle'] = ('Toothbrush_Bristle', 236, 238, 240, 255); M['brush1'] = ('Toothbrush_Green', 120, 140, 120, 255); M['brush2'] = ('Toothbrush_Sand', 206, 180, 146, 255)


def frame(face, wall, a0):
    """Point maker for a fixture on a wall: d out from the wall, a along it (from a0), z up."""
    return {'+x': lambda d, a, z: (wall + d, a0 + a, z), '-x': lambda d, a, z: (wall - d, a0 - a, z),
            '+y': lambda d, a, z: (a0 - a, wall + d, z), '-y': lambda d, a, z: (a0 + a, wall - d, z)}[face]


def _dring(W, hw, b, f, z, n=14, r=34):
    """A toilet-shaped outline: straight back with rounded corners at depth b, elongated half-ellipse to the front at depth f."""
    ym = b + (f - b) * 0.42; pts = []
    for k in range(5): t = math.pi + math.pi / 2 * k / 4; pts.append((b + r + r * math.cos(t), -hw + r + r * math.sin(t)))
    for k in range(2 * n + 1):
        t = -math.pi / 2 + math.pi * k / (2 * n); pts.append((ym + (f - ym) * abs(math.cos(t)) ** 0.86, hw * math.copysign(abs(math.sin(t)) ** 0.94, math.sin(t))))
    for k in range(5): t = math.pi / 2 + math.pi / 2 * k / 4; pts.append((b + r + r * math.cos(t), hw - r + r * math.sin(t)))
    return [W(d, a, z) for (d, a) in pts]


def _rr(d0, d1, a0, a1, r, n=6):
    out = []
    for (cd, ca, s) in ((d1 - r, a1 - r, 0), (d0 + r, a1 - r, 90), (d0 + r, a0 + r, 180), (d1 - r, a0 + r, 270)):
        for k in range(n + 1): t = math.radians(s + 90.0 * k / n); out.append((cd + r * math.cos(t), ca + r * math.sin(t)))
    return out


def loft(it, W, secs, m, cap0=True, cap1=True):
    """Rounded-rectangle sections (d0, d1, a0, a1, r, z) joined into one smooth body."""
    P.sweep(it, [[W(d, a, z) for (d, a) in _rr(d0, d1, a0, a1, r)] for (d0, d1, a0, a1, r, z) in secs], m, cap0, cap1)


def toilet(it, face, wall, cy):
    W = frame(face, wall, cy); D = lambda *q: _dring(W, *q)
    # bowl and skirted foot in one piece
    P.sweep(it, [D(108, 70, 500, 0), D(110, 66, 506, 6), D(106, 66, 500, 60), D(108, 66, 506, 150), D(122, 62, 540, 225), D(150, 56, 604, 290), D(172, 50, 652, 340), D(182, 46, 676, 372), D(184, 46, 682, 390), D(181, 49, 678, 397)], 'ceramic')
    # seat and soft-close lid
    P.sweep(it, [D(180, 196, 676, 399), D(184, 192, 681, 403), D(184, 192, 681, 412), D(181, 195, 678, 415)], 'ceramic2')
    P.sweep(it, [D(181, 194, 679, 418), D(185, 190, 684, 423), D(185, 190, 684, 432), D(180, 195, 678, 440), D(160, 214, 650, 443.5)], 'ceramic2')
    for a in (-78, 78): P.tube(it, [W(186, a - 22, 428), W(186, a + 22, 428)], 11, 'ceramic2', 14)
    # cistern, a little narrower at the foot, with an overhanging lid and a two-part push button
    loft(it, W, [(14, 176, -168, 168, 34, 388), (10, 182, -176, 176, 36, 420), (8, 188, -184, 184, 38, 600), (8, 190, -186, 186, 38, 758)], 'ceramic')
    loft(it, W, [(6, 193, -189, 189, 40, 760), (3, 198, -194, 194, 42, 765), (3, 198, -194, 194, 42, 782), (6, 194, -190, 190, 40, 789), (22, 178, -174, 174, 30, 792)], 'ceramic')
    ring = lambda r, z: [W(100 + r * math.cos(2 * math.pi * k / 28), r * math.sin(2 * math.pi * k / 28), z) for k in range(28)]
    P.sweep(it, [ring(27, 791), ring(27, 795), ring(25, 797)], 'nickel'); P.tube(it, [W(76, 6, 797.5), W(124, 6, 797.5)], 0.9, 'nickeld', 6)
    # stop valve and feed hose
    P.tube(it, [W(0, 205, 210), W(46, 205, 210)], 9, 'nickel', 12); P.tube(it, [W(0, 205, 210), W(5, 205, 210)], 24, 'nickel', 20); P.tube(it, [W(46, 205, 210), W(46, 236, 210)], 7, 'nickel', 10)
    P.tube(it, [W(40, 205, 218), W(44, 204, 270), W(52, 190, 330), W(60, 168, 372), W(62, 158, 392)], 6, 'hose', 10)


def hand_bidet(it, face, wall, a):
    W = frame(face, wall, a)
    P.tube(it, [W(0, 0, 560), W(6, 0, 560)], 24, 'nickel', 20); P.tube(it, [W(6, 0, 560), W(44, 0, 560)], 10, 'nickel', 12); P.tube(it, [W(30, 0, 575), W(30, 0, 640)], 13, 'nickel', 14, 11)
    P.tube(it, [W(30, 0, 640), W(33, 0, 668), W(52, 0, 684), W(70, 0, 680)], 11, 'nickel', 14, 15)
    P.tube(it, [W(30, 0, 575), W(31, 3, 470), W(40, 12, 350), W(56, 34, 268), W(66, 62, 262), W(58, 84, 330), W(44, 70, 440), W(40, 34, 530), W(42, 6, 552)], 6.5, 'hose', 10)


def roll_holder(it, face, wall, a, z=700):
    W = frame(face, wall, a)
    P.tube(it, [W(0, 84, z), W(5, 84, z)], 22, 'nickel', 20); P.tube(it, [W(5, 84, z), W(66, 84, z), W(74, 78, z), W(76, 68, z), W(76, -72, z)], 7, 'nickel', 12)
    ring = lambda r, u: [W(76 + r * math.cos(2 * math.pi * k / 32), u, z - 12 + r * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    P.sweep(it, [ring(19, -52), ring(53, -52), ring(55, -50), ring(55, 50), ring(53, 52), ring(19, 52)], 'roll', False, False); P.sweep(it, [ring(20, -52), ring(20, 52)], 'rollc', False, False)
    P.sweep(it, [[W(131, u, z - 12), W(131, u, z - 60), W(130, u, z - 104), W(129, u, z - 104), W(130, u, z - 60), W(130, u, z - 12)] for u in (-50, 50)], 'roll')


def towel(it, W, a0, a1, d, z, lf, lb, m, t=9.0):
    """A cotton towel folded in three and hung over a rail at depth d, height z: front drop lf, back drop lb, soft ripples and rolled hems."""
    rings = []; n = max(10, int((a1 - a0) / 26.0)); R = 13.0
    for i in range(n + 1):
        u = i / float(n); a = a0 + (a1 - a0) * u; e = 0.35 + 0.65 * min(1.0, 5 * min(u, 1 - u)) ** 0.5; tt = t * e
        wf = lambda s: 3.4 * s * math.sin(2 * math.pi * (1.6 * u + 0.12)) + 1.7 * s * math.sin(2 * math.pi * (3.7 * u + 0.4)); hem = 2.6 * math.sin(2 * math.pi * (0.8 * u + 0.2))
        mid = [(d + R + 2 + wf(1.0), z - lf + hem), (d + R + 1.5 + wf(0.75), z - lf * 0.72), (d + R + 1 + wf(0.5), z - lf * 0.40), (d + R + wf(0.2), z - lf * 0.12)]
        mid += [(d + R * math.cos(q), z + R * math.sin(q)) for q in (0.0, math.pi * 0.25, math.pi * 0.5, math.pi * 0.75, math.pi)]
        mid += [(d - R - 0.5, z - lb * 0.3), (d - R - 1 + 0.4 * wf(0.5), z - lb * 0.7), (d - R - 1 + 0.4 * wf(1.0), z - lb - hem)]
        off = []
        for k, q in enumerate(mid):
            p0, p1 = mid[max(0, k - 1)], mid[min(len(mid) - 1, k + 1)]; dx, dz = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dz) or 1; off.append((dz / L, -dx / L))
        out = [(q[0] + o[0] * tt, q[1] + o[1] * tt) for q, o in zip(mid, off)]; inn = [(q[0] - o[0] * tt * 0.25, q[1] - o[1] * tt * 0.25) for q, o in zip(mid, off)]
        rings.append([W(p[0], a, p[1]) for p in out + inn[::-1]])
    P.sweep(it, rings, m)


def towel_rail(it, face, wall, a, w=560, z=1420):
    W = frame(face, wall, a); h = w / 2.0
    for s in (-1, 1):
        P.tube(it, [W(0, s * h, z), W(6, s * h, z)], 24, 'nickel', 22); P.tube(it, [W(6, s * h, z), W(74, s * h, z)], 8, 'nickel', 14); P.tube(it, [W(66, s * h, z), W(80, s * h, z)], 11, 'nickel', 16)
    P.tube(it, [W(73, -h, z), W(73, h, z)], 8, 'nickel', 16)
    towel(it, W, -h + 46, -h + 46 + 0.50 * w, 73, z, 520, 430, 'towel'); towel(it, W, h - 46 - 0.24 * w, h - 40, 73, z, 330, 270, 'towel2', 7.0)


def bottles(it, x, y, z, k=2, dx=0, dy=1):
    """Refillable soap and shampoo bottles with pumps."""
    for i in range(k):
        px, py = x + dx * 78 * i, y + dy * 78 * i; h = 132 if i % 2 == 0 else 150
        P.lathe(it, px, py, z, [(28, 0), (31, 3), (31, h - 26), (27, h - 12), (14, h), (13, h + 6)], 'bottle', 28); P.lathe(it, px, py, z, [(31.6, h * 0.24), (31.6, h * 0.66)], 'bottlew', 28, False, False)
        P.lathe(it, px, py, z + h + 4, [(15, 0), (15, 14), (5, 15), (5, 34), (10, 35), (10, 41), (0, 42)], 'pump', 18); P.tube(it, [(px, py, z + h + 41), (px - 30 * dy, py - 30 * dx, z + h + 40), (px - 36 * dy, py - 36 * dx, z + h + 34)], 3.6, 'pump', 8)


def shower(it, face, wall, a, ztop=2060, reach=360):
    W = frame(face, wall, a)
    for s in (-75, 75): P.tube(it, [W(0, s, 1020), W(5, s, 1020)], 31, 'nickel', 24); P.tube(it, [W(5, s, 1020), W(44, s, 1020)], 13, 'nickel', 14)
    P.tube(it, [W(56, -112, 1020), W(56, 112, 1020)], 21, 'nickel', 24)                                             # thermostatic bar with a handle each end
    for s in (-1, 1): P.tube(it, [W(56, s * 114, 1020), W(56, s * 152, 1020)], 23, 'nickel', 24, 22); P.tube(it, [W(56, s * 112, 1020), W(56, s * 115, 1020)], 19, 'nickeld', 20)
    arc = [W(56 + (reach - 56) * (1 - math.cos(q)) * 0.0 + 56 * 0 + 60 * (1 - math.cos(q)), 0, ztop - 60 + 60 * math.sin(q)) for q in [math.pi / 2 * k / 6 for k in range(7)]]
    P.tube(it, [W(56, 0, 1038), W(56, 0, 1500), W(56, 0, ztop - 60)] + arc[1:] + [W(reach, 0, ztop)], 11, 'nickel', 16)
    P.tube(it, [W(0, 0, ztop - 210), W(5, 0, ztop - 210)], 24, 'nickel', 20); P.tube(it, [W(5, 0, ztop - 210), W(56, 0, ztop - 210)], 8, 'nickel', 12)
    x, y, _ = W(reach, 0, 0)
    P.tube(it, [W(reach, 0, ztop), W(reach, 0, ztop - 34)], 12, 'nickel', 14); P.lathe(it, x, y, ztop - 52, [(118, 0), (124, 3), (125, 8), (118, 12), (34, 19), (16, 24)], 'nickel', 48)
    P.lathe(it, x, y, ztop - 52.6, [(112, 0), (112, 0.5)], 'nickeld', 40)
    for r, n in ((22, 6), (46, 12), (70, 18), (94, 24)):
        for k in range(n): q = 2 * math.pi * k / n; P.lathe(it, x + r * math.cos(q), y + r * math.sin(q), ztop - 54, [(2.6, 0), (3.2, 1.6)], 'ceramic2', 6)
    # hand shower on its slider, with a hose hanging in a loop
    P.tube(it, [W(56, 0, 1500), W(56, 0, 1546)], 17, 'nickel', 18); P.tube(it, [W(56, 0, 1523), W(92, 0, 1530)], 11, 'nickel', 14)
    P.tube(it, [W(84, 0, 1470), W(94, 0, 1540), W(112, 0, 1620)], 11, 'nickel', 14, 12)
    hd = [W(112, 0, 1618), W(118, 0, 1650), W(128, 0, 1668)]; P.tube(it, hd, 14, 'nickel', 16, 24)
    ring = lambda r, s: [W(128 + s * 0.94 + r * 0.34 * math.cos(2 * math.pi * k / 30), r * math.sin(2 * math.pi * k / 30), 1668 - s * 0.34 + r * 0.94 * math.cos(2 * math.pi * k / 30)) for k in range(30)]
    P.sweep(it, [ring(24, -8), ring(46, 0), ring(48, 9), ring(45, 13)], 'nickel'); P.sweep(it, [ring(40, 13.2), ring(40, 13.8)], 'nickeld')
    P.tube(it, [W(56, 40, 1000), W(60, 44, 900), W(72, 58, 720), W(88, 84, 610), W(104, 104, 590), W(112, 112, 660), W(106, 88, 900), W(96, 44, 1200), W(86, 10, 1400), W(84, 0, 1472)], 6.5, 'hose', 12)


def floor_trap(c, it, x, y, z=1, s=75):
    c.B(it, x - s, x + s, y - s, y + s, z, z + 1.5, 'nickel')
    for k in range(5): v = x - s + 22 + k * (2 * s - 44) / 4.0; c.B(it, v - 4, v + 4, y - s + 18, y + s - 18, z + 1.5, z + 2, 'nickeld')


def vanity(c, it, face, wall, a0, a1, depth, ma0, ma1, mz0, mz1, doors, wood='walnut'):
    """Floating vanity (a0..a1 along the wall) with an inset basin, and mirror cabinets above an open lit shelf (ma0..ma1)."""
    run = lambda d0, d1, u0, u1: {'+x': (wall + d0, wall + d1, u0, u1), '-x': (wall - d1, wall - d0, u0, u1), '+y': (u0, u1, wall + d0, wall + d1), '-y': (u0, u1, wall - d1, wall - d0)}[face]
    def box(d0, d1, u0, u1, z0, z1, m): x0, x1, y0, y1 = run(d0, d1, u0, u1); c.B(it, x0, x1, y0, y1, z0, z1, m)
    pt = {'+x': lambda d, u: (wall + d, u), '-x': lambda d, u: (wall - d, u), '+y': lambda d, u: (u, wall + d), '-y': lambda d, u: (u, wall - d)}[face]
    am = (a0 + a1) / 2.0; D = depth
    fr = J.Fr(c, face, wall + (D if face in ('+x', '+y') else -D)); J.carcass(c, it, fr, a0, a1, D - 4, 380, 690, wood, df=23.0, skip='t')                  # carcass, open at the top for the basin
    for u in (a0, a1 - 18): box(4, D - 22, u, u + 18, 690, 806, wood)
    box(D - 40, D - 24, a0 + 4, a1 - 4, 690, 822, 'bgap'); box(4, 20, a0 + 18, a1 - 18, 690, 806, wood)               # the finger groove shows as a dark line under the top
    n = 2; w = (a1 - a0) / float(n)
    for k in range(n): J.drawer(c, it, fr, a0 + k * w + (1.5 if k else 0), a0 + (k + 1) * w - (1.5 if k < n - 1 else 0), 380, 800, wood, D - 60, ('towels', 'vanity')[k % 2], d0=3.0, th=18.0, hb=170, top=676, inset=22, gaps=(1.5 if k else 0, 1.5 if k < n - 1 else 0, 0, 0))
    q_ = J.inner(it); fr.box(q_, am - 8, am + 8, 23, D - 14, 396, 690, 'cabin')
    box(60, 80, a0 + 40, a1 - 40, 374, 380, 'led')
    bw, bd = min(250.0, (a1 - a0) / 2.0 - 150), 165.0; dc = D * 0.5 + 26                                            # basin half-width, half-depth and centre
    hole = lambda e, r, n=6: [pt(dc + p[0], am + p[1]) for p in _rr(-bd + e, bd - e, -bw + e, bw - e, r, n)]
    outer = [pt(0, a0), pt(D, a0), pt(D, a1), pt(0, a1)]
    c.SLABH(it, outer, hole(0, 46), 822, 850, 'btop', 'btop'); box(D - 1, D + 1, a0, a1, 822, 850, 'btop')
    P.sweep(it, [[(x, y, z) for (x, y) in hole(e, r)] for (e, r, z) in ((-7, 53, 829), (0, 47, 826), (3, 46, 800), (12, 52, 742), (34, 60, 716), (90, 66, 709), (140, 24, 706))], 'ceramic', False, True)
    q = pt(dc - 10, am); P.lathe(it, q[0], q[1], 706.5, [(24, 0), (27, 2), (24, 4), (16, 5), (14, 3)], 'nickel', 26)
    box(0, 9, a0, a1, 850, 940, 'btop')                                                                              # upstand
    P.basin_mixer(it, face, am, wall + (D if face in ('+x', '+y') else -D), D, m='nickel')
    # mirror cabinets: one flat run of mirror doors, a slim timber body, an open stone shelf under them
    dm, zb = 150, mz0 + 170; mw = (ma1 - ma0) / float(doors)
    fm = J.Fr(c, face, wall + (dm if face in ('+x', '+y') else -dm)); J.carcass(c, it, fm, ma0, ma1, dm, zb, mz1, wood, df=7.0)
    for k in range(doors):
        e0, e1 = ma0 + k * mw, ma0 + (k + 1) * mw; pair = doors % 2 == 0 or k < doors - 1
        lf = J.door(c, it, fm, e0 + (1.5 if k else 0), e1 - (1.5 if k < doors - 1 else 0), zb, mz1, 'mirror', ('a1' if k % 2 else 'a0') if pair else None, 'mirror cabinet', d0=0.0, th=4.0, ang=100, gaps=(1.5 if k else 0, 1.5 if k < doors - 1 else 0, 0, 0))
        J.inside(c, it, fm, e0 + (16 if k == 0 else 8), e1 - (16 if k == doors - 1 else 8), dm - 2, zb + 16, mz1 - 16, 'bath', [lf], wood, df=0.0)
        if k: fm.box(J.inner(it), e0 - 8, e0 + 8, 7, dm - 9, zb + 16, mz1 - 16, 'cabin')
    box(0, dm, ma0, ma1, mz0, mz0 + 22, 'btop'); box(30, 44, ma0 + 20, ma1 - 20, zb - 5, zb, 'led'); box(20, 34, ma0 + 20, ma1 - 20, mz0 - 5, mz0, 'led')
    for u in (ma0, ma1 - 18): box(0, dm - 6, u, u + 18, mz0 + 22, zb, wood)
    z = mz0 + 22; s = 1 if a1 >= a0 else -1
    q = pt(70, am + 210); P.lathe(it, q[0], q[1], z, [(30, 0), (36, 6), (37, 80), (34, 82), (32, 76), (30, 12)], 'btop', 28)              # tumbler with two brushes
    for (e, m, t) in ((-9, 'brush1', -16), (10, 'brush2', 18)):
        P0, P1 = pt(70 + e, am + 210 + e), pt(76 + e, am + 210 + e + t); P.tube(it, [(P0[0], P0[1], z + 14), (P1[0], P1[1], z + 132)], 3.4, m, 8); P.tube(it, [(P1[0], P1[1], z + 118), (P1[0], P1[1], z + 138)], 5.4, 'bristle', 8)
    q = pt(74, am - 230); P.lathe(it, q[0], q[1], z, [(27, 0), (34, 8), (34, 46), (14, 66), (13, 80)], 'smoke', 28)                        # reed diffuser
    for (e, f) in ((-16, 10), (4, 22), (20, -8), (-4, -20)): t = pt(74 + e * 0.8, am - 230 + f); P.tube(it, [(q[0], q[1], z + 30), (t[0], t[1], z + 138)], 1.5, 'oak', 5)
    dv = {'+x': (0, 1), '-x': (0, 1), '+y': (1, 0), '-y': (1, 0)}[face]; q = pt(150, am + bw + 70)
    if am + bw + 110 < a1 - 20 or True: P.lathe(it, q[0], q[1], 850, [(28, 0), (31, 3), (31, 106), (27, 120), (14, 132), (13, 138)], 'bottle', 28); P.lathe(it, q[0], q[1], 850, [(31.6, 30), (31.6, 86)], 'bottlew', 28, False, False); P.lathe(it, q[0], q[1], 986, [(15, 0), (15, 14), (5, 15), (5, 34), (10, 35), (10, 41), (0, 42)], 'pump', 18)


def glass_panel(c, it, x, y0, y1, z0, z1, kind='clear'):
    """Fixed glass at the master shower, in a slim channel at the wall and floor, with a bar back to the wall. kind 'reeded': fine vertical
    flutes on the shower side, 15 mm apart, which break up drips and spots."""
    if kind == 'clear': c.B(it, x - 4, x + 4, y0, y1 - 8, z0 + 10, z1, 'showerglass')
    else:                                                                                 # one sheet, flat towards the room, a row of half rounds towards the shower
        n = int((y1 - 8 - y0) / 15.0); p = (y1 - 8 - y0) / float(n); ring = [(x - 4, y1 - 8), (x - 4, y0)]
        for k in range(n): ring += [(x + 0.5 + 4.5 * math.sin(math.pi * j / 6.0), y0 + (k + 0.5 - 0.5 * math.cos(math.pi * j / 6.0)) * p) for j in range(0 if k == 0 else 1, 7)]
        P.sweep(it, [[(u, v, z) for (u, v) in ring] for z in (z0 + 10, z1)], 'showerreed', False, False)
    c.B(it, x - 4.4, x + 4.4, y0 - 1.5, y0, z0 + 10, z1, 'glassedge'); c.B(it, x - 4.4, x + 4.4, y0, y1 - 8, z1, z1 + 1.5, 'glassedge')
    c.B(it, x - 11, x + 11, y1 - 16, y1, z0, z1 + 2, 'nickel'); c.B(it, x - 11, x + 11, y0, y1 - 16, z0, z0 + 14, 'nickel')
    P.tube(it, [(x, y0 + 60, z1 - 14), (EN['x1'], y0 + 60, z1 - 14)], 9, 'nickel', 14); P.tube(it, [(EN['x1'] - 5, y0 + 60, z1 - 14), (EN['x1'], y0 + 60, z1 - 14)], 20, 'nickel', 18); c.B(it, x - 13, x + 13, y0 + 42, y0 + 78, z1 - 30, z1 + 3, 'nickel')


def shower_screens(c):
    """Three ways to screen the master shower, each on its own layer (the app shows one): reeded glass, a low tiled wall with a short pane
    of reeded glass on it, and plain clear glass."""
    M = c.MATS; X, Y0, Y1 = 12392, 5960, EN['y1']
    M['showerreed'] = ('Glass_Fluted_Shower', 222, 232, 230, 110); M['screenwall'] = ('Wall_Toilet_Tile_300x600', 205, 206, 207, 255)
    glass_panel(c, c.item('Ensuite_Shower_Glass_Reeded', 'Shower_Screen_Reeded'), X, Y0, Y1, 0, 2050, 'reeded')
    glass_panel(c, c.item('Ensuite_Shower_Glass_Clear', 'Shower_Screen_Clear'), X, Y0, Y1, 0, 2050)
    it = c.item('Ensuite_Shower_Low_Wall_and_Glass', 'Shower_Screen_Low_Wall'); H = 1000
    c.B(it, X - 52, X + 48, Y0, Y1, -40, H, 'screenwall'); P.soft_slab(c, it, [(X - 58, Y0 - 6), (X + 54, Y0 - 6), (X + 54, Y1), (X - 58, Y1)], H, H + 20, 'btop', 4, 2)
    glass_panel(c, it, X, Y0, Y1, H + 20, 2050, 'reeded')


def fittings(c, bare=False):
    """Everything in both bathrooms (bare: only what Plan 0 is handed over with)."""
    mats(c)
    it = c.item('Common_Bath_WC', 'Sanitary'); toilet(it, '-x', CB['x1'], 5480)
    it = c.item('Ensuite_WC', 'Sanitary'); toilet(it, '+x', EN['x0'], 6400)
    if bare: return
    it = c.item('Common_Bath_Vanity_3_Mirror_Cabinets_with_Display_Ledge', 'Sanitary'); vanity(c, it, '-y', CB['y1'], 8804, 9878, 460, 8804, 9878, 1150, 2230, 3)
    it = c.item('Ensuite_Vanity_5_Mirror_Cabinets_with_Display_Ledge', 'Sanitary'); vanity(c, it, '+x', EN['x0'], 5104, 6060, 440, 5104, 6846, 1150, 2230, 5)
    it = c.item('Common_Bath_Shower_Set', 'Sanitary'); shower(it, '-x', CB['x1'], 6500)
    it = c.item('Ensuite_Shower_Set', 'Sanitary'); shower(it, '-y', EN['y1'], 12800)
    shower_screens(c)
    it = c.item('Bath_Fittings', 'Sanitary')
    hand_bidet(it, '-x', CB['x1'], 5820); hand_bidet(it, '+x', EN['x0'], 6700)
    roll_holder(it, '+y', CB['y0'], 10260); roll_holder(it, '-y', EN['y1'], 11560)
    floor_trap(c, it, 10420, 6240); floor_trap(c, it, 12900, 6250, -39); floor_trap(c, it, 9340, 5700)
    it = c.item('Bath_Towels', 'Decor')
    towel_rail(it, '+x', CB['x0'], 6080, 520, 1650)                                                                  # behind the solid partition, out of reach of the shower
    towel_rail(it, '+y', EN['y0'], 12790, 560, 1650)                                                                 # on the end wall facing the shower, 1.4 m from the shower head
    bottles(it, 9945, 6400, 1262, 3)                                                                                 # in the niche by the shower
    it = c.item('Ensuite_Shower_Shelf', 'Sanitary'); P.soft_slab(c, it, [(13030, 6846), (13030, 6420), (13160, 6420), (13160, 6846)], 1090, 1112, 'btop', 6, 2); bottles(it, 13096, 6560, 1112, 3)
