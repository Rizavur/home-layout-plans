"""False ceilings. One clear idea per plan and everything else flat, the way recent Singapore homes do it (see docs/ceilings.md):
the slab is at 2650, the dropped ceiling at 2550 (HDB asks for at least 2400), and light comes from hidden edges, not from rows of lamps.

A dropped area is a closed outline made of parts; an *open* part is an edge that faces a raised area and carries a hidden LED strip:
    drop(c, it, [(points, True), (points, False), ...])
A wall slot leaves 90 mm between the ceiling and a wall so that light runs down the wall:  wash(c, it, 'x', wall, side, a0, a1)"""
import math
from shapely.geometry import LineString, Polygon
import planlib as P

Z0, Z1, BED = 2550, 2650, 2560
N = 22
FALL = tuple(0.86 * (1 - (k + 0.5) / N) ** 2.0 + 0.004 for k in range(N))          # how the light fades away from a strip (fine steps read as one gradient)


def mats(c):
    for k, a in enumerate(FALL): c.MATS['gw%d' % (k + 1)] = ('Cove_Glow_%d' % (k + 1), 255, 226, 190, max(1, int(round(255 * a))))


def _ccw(pts): return sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts))) > 0


def off(line, d):
    """Offset an open polyline to its left by d."""
    out = []; n = len(line)
    for i, p in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(n - 1, i + 1)]
        n1 = _nrm(line[i - 1], p) if i else _nrm(p, b); n2 = _nrm(p, line[i + 1]) if i < n - 1 else n1
        bx, by = n1[0] + n2[0], n1[1] + n2[1]; L = math.hypot(bx, by) or 1.0; bx, by = bx / L, by / L; k = max(0.4, bx * n1[0] + by * n1[1])
        out.append((p[0] + bx * d / k, p[1] + by * d / k))
    return out


def _nrm(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1.0; return (-dy / L, dx / L)


def spline(pts, n=14):
    """Smooth curve through the points (centripetal Catmull-Rom)."""
    q = [(2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1])] + list(pts) + [(2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1])]; out = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1:i + 3]; t0 = 0.0; t1 = t0 + math.dist(p0, p1) ** 0.5; t2 = t1 + math.dist(p1, p2) ** 0.5; t3 = t2 + math.dist(p2, p3) ** 0.5
        for k in range(n):
            t = t1 + (t2 - t1) * k / n; L = lambda a, b, ta, tb: ((tb - t) / (tb - ta) * a[0] + (t - ta) / (tb - ta) * b[0], (tb - t) / (tb - ta) * a[1] + (t - ta) / (tb - ta) * b[1])
            A1, A2, A3 = L(p0, p1, t0, t1), L(p1, p2, t1, t2), L(p2, p3, t2, t3); out.append(L(L(A1, A2, t0, t2), L(A2, A3, t1, t3), t1, t2))
    return out + [tuple(pts[-1])]


def slab(c, it, outline, z0, z1, m):
    """A flat slab with any outline, hollows included (PRZ only fills convex ones properly)."""
    c.SLABH(it, P._dedupe(outline), [], z0, z1, m, m)


def set_back(outline, lines, deep, hole=None):
    """The outline pulled back from its open edges by `deep`: the part of the ceiling above the light. Returns [(outer, holes)]."""
    p = Polygon(P._dedupe(outline)).buffer(0)
    if hole: p = p.difference(Polygon(hole))
    for ln in lines: p = p.difference(LineString(P._dedupe(ln)).buffer(deep, cap_style=3, join_style=2))
    return [(list(g.exterior.coords)[:-1], [list(r.coords)[:-1] for r in g.interiors]) for g in (p.geoms if hasattr(p, 'geoms') else [p]) if g.area > 5000]


def joined(parts):
    """The open edges, with neighbours that touch joined into one line so that the corner between them is mitred."""
    out = []; prev = False
    for (pts, o) in parts:
        if o and prev and math.dist(out[-1][-1], pts[0]) < 1: out[-1] += pts[1:]
        elif o: out.append(list(pts))
        prev = o
    return out


def band(c, it, line, d0, d1, z0, z1, m):
    """A strip between two offsets of an open line, in short pieces so that curves stay true."""
    a, b = off(line, d0), off(line, d1)
    for i in range(len(a) - 1): c.PRZ(it, [a[i], a[i + 1], b[i + 1], b[i]], z0, z1, m)


def strip(c, it, line, side, reach=420, zs=Z1, lip=Z0, deep=90):
    """The hidden light along an open edge: LED on the lip, a lit back face and the wash on the slab. side +1: the raised area is on the left."""
    s = side; L = sum(math.dist(a, b) for a, b in zip(line, line[1:])); it['_cove_mm'] = it.get('_cove_mm', 0) + L
    band(c, it, line, -s * (deep - 34), -s * (deep - 12), lip + 38, lip + 42, 'led'); band(c, it, line, -s * (deep - 2), -s * (deep + 1), lip + 38, zs, 'cove')
    w = reach / float(len(FALL))
    for k in range(len(FALL)): band(c, it, line, s * w * k - (s * deep if k == 0 else 0), s * w * (k + 1), zs - 2.5, zs - 1.5, 'gw%d' % (k + 1))


def drop(c, it, parts, z0=Z0, z1=Z1, reach=420, deep=90):
    """A dropped ceiling whose open edges glow. parts: (points, open?) in order round the outline."""
    mats(c); flat = [p for (pts, _) in parts for p in pts]
    if not _ccw(flat): parts = [(pts[::-1], o) for (pts, o) in parts[::-1]]; flat = [p for (pts, _) in parts for p in pts]
    if not any(o for (_, o) in parts): slab(c, it, flat, z0, z1, 'fceil'); return
    slab(c, it, flat, z0, z0 + 38, 'fceil')                                                    # the lip you see
    open_ = joined(parts)
    for (a, h) in set_back(flat, open_, deep): c.SLABH(it, a, h[0] if h else [], z0 + 38, z1, 'fceil', 'fceil')                  # set back above it
    for pts in open_: strip(c, it, pts, -1, reach, z1, z0, deep)                                                # counter-clockwise: the room side is on the left


def wash(c, it, axis, wall, side, a0, a1, zt=Z1, zc=Z0, drop_=1000, gap=90, proud=6, k0=1):
    """Light down a wall from a 90 mm slot. axis: the wall is x = wall or y = wall; side: +1 if the room is on the greater side."""
    mats(c); it['_cove_mm'] = it.get('_cove_mm', 0) + abs(a1 - a0); n = len(FALL); h = drop_ / float(n)
    def box(d0, d1, z0, z1, m):
        u0, u1 = sorted((wall + side * d0, wall + side * d1)); (c.B(it, u0, u1, a0, a1, z0, z1, m) if axis == 'x' else c.B(it, a0, a1, u0, u1, z0, z1, m))
    box(gap + 4, gap + 24, zc + 40, zc + 44, 'led'); box(gap - 3, gap, zc + 12, zt, 'cove')
    for k in range(n - k0 + 1): box(proud, proud + 1, zc - h * k - (h if k else h), zc - h * k + (zt - zc if k == 0 else 0), 'gw%d' % (k + k0))


def line_light(c, it, a, b, w=28, z=Z0):
    """A slim recessed linear light flush with the ceiling, with a soft edge."""
    mats(c); L = math.dist(a, b); it['_cove_mm'] = it.get('_cove_mm', 0) + L; ln = [a, b]
    band(c, it, ln, -w / 2.0 - 3, w / 2.0 + 3, z - 1.6, z - 0.4, 'white'); band(c, it, ln, -w / 2.0, w / 2.0, z - 3, z - 1.6, 'lightw')
    e = w / 2.0 + 5
    for k in range(10):
        for s in (-1, 1): band(c, it, ln, s * (e + 11 * k), s * (e + 11 * (k + 1)), z - 1.4, z - 0.9, 'gw%d' % (13 + k))


def pairs(pts, d=58):
    """Downlights in twos: (x, y, 'x' or 'y')."""
    return [(x + (s * d if ax == 'x' else 0), y + (s * d if ax == 'y' else 0)) for (x, y, ax) in pts for s in (-1, 1)]


def ring(cx, cy, rx, ry, n=64, e=1.0):
    return [(cx + rx * math.copysign(abs(math.cos(t)) ** e, math.cos(t)), cy + ry * math.copysign(abs(math.sin(t)) ** e, math.sin(t))) for t in [2 * math.pi * k / n for k in range(n)]]


def tray(c, it, outer_parts, hole, z0=Z0, z1=Z1, reach=360, wood=None, deep=90):
    """A dropped ceiling with one recess (a closed outline) that glows from its edge, optionally lined in timber."""
    mats(c); c.MATS['boards'] = ('Walnut_Ceiling_Boards', 176, 146, 116, 255); parts = outer_parts; flat = [p for (pts, _) in parts for p in pts]
    if not _ccw(flat): parts = [(pts[::-1], o) for (pts, o) in parts[::-1]]; flat = [p for (pts, _) in parts for p in pts]
    hole = P._dedupe(hole); hole = hole if _ccw(hole) else hole[::-1]; raw = c.SLABH
    raw(it, P._dedupe(flat), hole, z0, z0 + 38, 'fceil', 'fceil'); open_ = joined(parts)
    for (a, h) in set_back(flat, open_, deep, P._offset(hole, deep + 2)): raw(it, a, h[0] if h else [], z0 + 38, z1, 'fceil', 'fceil')
    raw(it, P._offset(hole, deep + 2), P._offset(hole, deep), z0 + 38, z1, 'cove', 'cove')
    raw(it, P._offset(hole, deep - 12), P._offset(hole, deep - 34), z0 + 38, z0 + 42, 'led', 'led'); it['_cove_mm'] = it.get('_cove_mm', 0) + sum(math.dist(a, b) for a, b in zip(hole, hole[1:] + hole[:1]))
    w = reach / float(len(FALL)); zs = z1
    if wood:
        inner = P._offset(hole, deep); c.PRZ(it, inner, z1 - 5, z1 - 3, 'charcoal'); x0, x1, y0, y1 = P.bbox(inner); v = y0; zs = z1 - 16
        while v < y1:
            piece = P._clip(P._clip(inner, 1, v, True), 1, min(y1, v + 112), False)
            if len(piece) >= 3 and P._area(piece) > 400: c.PRZ(it, P._dedupe(piece), z1 - 16, z1 - 5, wood)
            v += 116
    for k in range(len(FALL)): raw(it, P._offset(hole, deep if k == 0 else -w * k), P._offset(hole, -w * (k + 1)), zs - 2.5, zs - 1.5, 'gw%d' % (k + 1), 'gw%d' % (k + 1))
    for pts in open_: strip(c, it, pts, -1, 420, z1, z0, deep)


def panel(c, it, outline, z0=Z0, z1=Z1, t=46, reach=330):
    """A panel hung under the slab, with light spilling from behind its edge all round."""
    mats(c); o = P._dedupe(outline); o = o if _ccw(o) else o[::-1]; raw = c.SLABH
    P.soft_slab(c, it, o, z0, z0 + t, 'fceil', 6, 2); c.PRZ(it, P._offset(o, -150), z0 + t, z1, 'fceil'); it['_cove_mm'] = it.get('_cove_mm', 0) + sum(math.dist(a, b) for a, b in zip(o, o[1:] + o[:1]))
    raw(it, P._offset(o, -92), P._offset(o, -116), z0 + t, z0 + t + 4, 'led', 'led'); w = reach / float(len(FALL))
    for k in range(len(FALL)): raw(it, P._offset(o, w * (k + 1)), P._offset(o, w * k - (150 if k == 0 else 0)), z1 - 2.5, z1 - 1.5, 'gw%d' % (k + 1), 'gw%d' % (k + 1))


# ---------------------------------------------------------------- shared outlines (x to the west, y to the north)
YP = 1560                                                                     # the ceiling stops here: curtains hang from the slab behind it


def pocket(x0, x1): return ([(x0, YP), (x1, YP)], True)                       # the window edge, lit from behind the lip


def beam_glow(c, it, x0, x1):
    """The light of the curtain pocket on the face of the window beam behind it."""
    for k in range(4, N): c.B(it, x0, x1, 1381, 1382, Z1 - 24 * (k - 3), Z1 - 24 * (k - 4), 'gw%d' % (k + 1))


def east(ye=6700):
    """The side towards the dining room: a clear recess round the wall-mounted aircon at y 4000-4900, then along the beam."""
    return [(5550, YP), (5550, 3950), (5290, 3950), (5290, 4950), (5550, 4950), (5550, ye)]


def plain():
    return P.CEIL == 'plain'


def dining(c, wall_light=False, lights=((6100, 4180, 'x'), (7550, 4180, 'x'), (7880, 5950, 'y'))):
    it = c.item('False_Ceiling_Dining_Flat', 'False_Ceiling'); g = 90 if wall_light and not plain() else 0
    drop(c, it, [([(5850, 3900), (7920, 3900), (7920, 5000), (8400 - g, 5000), (8400 - g, 6700), (5850, 6700)], False)])
    if g: wash(c, it, 'x', 8400, -1, 5012, 6694, proud=34, drop_=820)
    c.downlights(it, pairs(lights), Z0)


def bedrooms(c, proud=12):
    """Flat, with light running down the wall behind each bed and a few lamps by the wardrobes and the door."""
    rooms = (('False_Ceiling_Bedroom3', [(5850, 350), (8400, 350), (8400, 3530), (7440, 3530), (7440, 3200), (6240, 3200), (6240, 2300), (5850, 2300)], 5850, 1, (354, 2296), ((7950, 700, 'x'), (6600, 2900, 'x'), (8050, 2650, 'y'))),
             ('False_Ceiling_Bedroom2', [(8700, 350), (11350, 350), (11350, 3200), (9700, 3200), (9700, 3530), (8700, 3530)], 11350, -1, (354, 3196), ((9150, 700, 'x'), (9150, 2650, 'y'), (10500, 2920, 'x'))),
             ('False_Ceiling_Master', [(11450, 350), (13750, 350), (13750, 1247), (14350, 1247), (14350, 4400), (12400, 4400), (12400, 5000), (10550, 5000), (10550, 3900), (11450, 3900)], 14350, -1, (1251, 4396), ((11900, 700, 'x'), (11750, 2650, 'y'), (12700, 4120, 'x'), (11100, 4450, 'x'))))
    for (nm, o, wall, side, (a0, a1), dl) in rooms:
        it = c.item(nm, 'False_Ceiling'); cut = [(x + side * 90 if x == wall else x, y) for (x, y) in o]
        slab(c, it, cut, BED, Z1, 'fceil'); wash(c, it, 'x', wall, side, a0, a1, zc=BED, drop_=900, proud=proud, k0=5); c.downlights(it, pairs(dl), BED)


# ---------------------------------------------------------------- one idea per plan
def plan(c, key, **k):
    if plain() and key != 'i': return flat_hall(c, key, **k)
    return {'a': one_curve, 'b': wall_light, 'c': soft_corner, 'd': timber_tray, 'e': one_oval, 'f': light_lines, 'g': floating_panel, 'h': one_dish, 'i': follows_joinery}[key](c, **k)


OUT = {                                                                        # north and west edges of the living and hall ceiling, per plan
    'a': [(5550, 6700), (3740, 6700), (3740, 6300), (290, 6300)],
    'c': [(5550, 6700), (3740, 6700), (3740, 6300), (2080, 6300), (2080, 4300), (290, 4300)],
    'd': [(5550, 6700), (3740, 6700), (3740, 6300), (2080, 6300)] + [(1880 + 200 * math.cos(math.radians(t)), 6042 + 200 * math.sin(math.radians(t))) for t in range(0, -91, -11)] + [(290, 5842)],
    'e': [(5550, 6700), (3740, 6700), (3740, 6420), (2600, 6420), (2600, 6300), (290, 6300)],
    'f': [(5550, 6700), (3740, 6700), (3740, 6300), (296, 6300), (296, 4400), (650, 4400), (650, 3538), (296, 3538)],
    'g': [(5550, 6700), (3740, 6700), (3740, 6300), (2080, 6300)],
    'h': [(5110, 6700), (3740, 6700), (3740, 6300), (290, 6300)],
}
WEST = {'a': 290, 'c': 290, 'd': 290, 'e': 290, 'f': 296, 'g': 2080, 'h': 290}
FLATDL = {'x': ((1300, 4500, 'x'), (3000, 4500, 'x'), (4700, 5500, 'y'), (4300, 6250, 'x'))}


def _edge(key):
    o = OUT[key]; e = east(o[0][1]); return e if o[0][0] == 5550 else e[:-2] + [(o[0][0], 4950)]


def flat_hall(c, key, **k):
    if key == 'b': return wall_light(c, slots=False, **k)
    x0 = WEST[key]; it = c.item('False_Ceiling_Living_and_Hall_Flat', 'False_Ceiling')
    drop(c, it, [pocket(x0, 5550), (_edge(key)[1:] + OUT[key], False)]); beam_glow(c, it, x0, 5550)
    if key == 'g': _maid_room(c); it = c.item('False_Ceiling_Hall_Lights', 'False_Ceiling')          # as many items as the drawn design, so the rest of the flat still lines up
    c.downlights(it, pairs([(x0 + 900, 2000, 'x'), (4700, 2000, 'x'), (x0 + 900, 3900, 'x'), (4700, 3800, 'x'), (3000, 4900, 'x'), (4500, 5500, 'y'), (4200, 6400, 'x')]), Z0)
    if key == 'g': _study_g(c)


def one_curve(c):
    """Plan A: the ceiling sweeps once from the TV wall to the window: raised over the room, lower over the sofa and the dining table."""
    it = c.item('False_Ceiling_One_Long_Curve', 'False_Ceiling')
    cv = spline([(290, 4150), (1250, 4230), (2300, 4200), (3300, 3900), (4050, 3300), (4430, 2480), (4560, YP)])
    drop(c, it, [(cv, True), ([(4560.01, YP), (5550, YP)], True), (_edge('a')[1:] + OUT['a'] + [(290, 4150.01)], False)], reach=460); beam_glow(c, it, 4560, 5550)
    c.downlights(it, pairs([(5080, 2150, 'y'), (5080, 3450, 'y'), (2950, 4560, 'x'), (620, 5900, 'y'), (1950, 5950, 'x'), (4550, 5600, 'y'), (4150, 6420, 'x')]), Z0)


def wall_light(c, slots=True, sw=(3350, 3500)):
    """Plan B: a flat ceiling that stops just short of the TV wall and the lounge wall, so light runs down both."""
    g = 90 if slots else 0; SW0, SW1 = sw
    it = c.item('False_Ceiling_Study', 'False_Ceiling'); drop(c, it, [pocket(250, 2250), ([(2250, SW0), (250, SW0)], False)]); beam_glow(c, it, 250, 2250); c.downlights(it, pairs([(700, 2100, 'x'), (1700, 2100, 'x'), (1250, 3150, 'x')]), Z0)
    it = c.item('False_Ceiling_Living_with_Wall_Light', 'False_Ceiling')
    drop(c, it, [pocket(2400 + g, 5550), (east()[1:] + [(3740, 6700), (3740, 6420), (2600, 6420), (2600, 6300), (290 + g, 6300), (290 + g, SW1), (2250, SW1), (2250, 3870), (2400 + g, 3870)], False)]); beam_glow(c, it, 2400, 5550)
    if slots: wash(c, it, 'x', 2400, 1, YP, 3866, proud=30); wash(c, it, 'x', 290, 1, SW1 + 4, 6296, proud=40, drop_=800)
    c.downlights(it, pairs([(3250, 2050, 'x'), (4900, 2050, 'x'), (5000, 3650, 'y'), (3400, 4250, 'x'), (1700, 4000, 'x'), (1700, 5800, 'x'), (4500, 5500, 'y'), (4200, 6400, 'x')]), Z0)


def soft_corner(c):
    """Plan C: a lower border along the TV wall and the hall, meeting in one big rounded corner; raised over the sofas and the window."""
    it = c.item('False_Ceiling_Soft_L_Border', 'False_Ceiling'); X, Y, R = 4560, 3640, 900
    cv = [(290, Y), (1500, Y)] + [(X - R + R * math.sin(math.radians(t)), Y - R + R * math.cos(math.radians(t))) for t in range(0, 91, 5)] + [(X, YP)]
    drop(c, it, [(cv, True), ([(X + 0.01, YP), (5550, YP)], True), (_edge('c')[1:] + OUT['c'] + [(290, Y + 0.01)], False)], reach=440); beam_glow(c, it, X, 5550)
    c.downlights(it, pairs([(5080, 2150, 'y'), (5080, 3450, 'y'), (900, 3970, 'x'), (2700, 4150, 'x'), (2600, 5700, 'x'), (4500, 5500, 'y'), (4200, 6400, 'x')]), Z0)


def timber_tray(c):
    """Plan D: one large rounded recess lined in walnut boards over the seating; everything else flat."""
    it = c.item('False_Ceiling_Walnut_Lined_Tray', 'False_Ceiling'); hole = c.RRECT(1050, 4750, 1960, 3800, 420, 12)
    tray(c, it, [pocket(290, 5550), (_edge('d')[1:] + OUT['d'], False)], hole, wood='boards'); beam_glow(c, it, 290, 5550)
    c.downlights(it, pairs([(640, 2050, 'y'), (640, 3650, 'y'), (5150, 2150, 'y'), (5150, 3500, 'y'), (1100, 4750, 'x'), (2900, 4700, 'x'), (2900, 5800, 'x'), (4650, 5600, 'y'), (4200, 6400, 'x')]), Z0)


def one_oval(c, cx=2880, cy=3350):
    """Plan E: a single soft oval over the U-shaped lounge, centred on the coffee table and the fan."""
    it = c.item('False_Ceiling_One_Oval', 'False_Ceiling')
    tray(c, it, [pocket(290, 5550), (_edge('e')[1:] + OUT['e'], False)], ring(cx, cy, 1760, 1240, 72, 0.86), reach=440); beam_glow(c, it, 290, 5550)
    c.downlights(it, pairs([(900, 1950, 'x'), (4950, 1950, 'x'), (5000, 3600, 'y'), (700, 4900, 'y'), (2300, 5500, 'x'), (4500, 5500, 'y'), (4200, 6400, 'x')]), Z0)


def light_lines(c):
    """Plan F: a flat ceiling with two slim light lines running from the window to the study nook and the hall."""
    it = c.item('False_Ceiling_Two_Light_Lines', 'False_Ceiling'); drop(c, it, [pocket(296, 5550), (_edge('f')[1:] + OUT['f'], False)]); beam_glow(c, it, 296, 5550)
    line_light(c, it, (1230, 1950), (1230, 5950)); line_light(c, it, (4880, 1950), (4880, 6350))
    c.downlights(it, pairs([(2400, 4750, 'x'), (3700, 4750, 'x'), (2400, 5950, 'x'), (4100, 6400, 'x')]), Z0)


def _maid_room(c):
    it = c.item('False_Ceiling_Maid_Room', 'False_Ceiling'); drop(c, it, [pocket(290, 1980), ([(1980, 4300), (290, 4300)], False)]); beam_glow(c, it, 290, 1980); c.downlights(it, pairs([(1130, 2100, 'x'), (1130, 3900, 'x')]), Z0)


def _study_g(c):
    it = c.item('False_Ceiling_Study', 'False_Ceiling'); drop(c, it, [([(290, 4400), (1980, 4400), (1980, 6300), (290, 6300)], False)]); c.downlights(it, pairs([(700, 4750, 'x'), (1550, 4750, 'x'), (1130, 5950, 'x')]), Z0)


def floating_panel(c):
    """Plan G: the slab stays as it is and one rounded panel floats under it, lit from behind its edge."""
    it = c.item('False_Ceiling_Floating_Panel', 'False_Ceiling'); panel(c, it, c.RRECT(2560, 5090, 1900, 3960, 260, 10)); c.downlights(it, pairs([(2880, 2200, 'x'), (4770, 2200, 'x'), (2880, 3680, 'x'), (4770, 3680, 'x')]), Z0)
    _maid_room(c)
    it = c.item('False_Ceiling_Hall_Flat', 'False_Ceiling'); e = [(5290, 4400), (5290, 4950), (5550, 4950), (5550, 6700), (3740, 6700), (3740, 6300), (2080, 6300)]
    drop(c, it, [([(2080, 4400), (5290, 4400)], True), (e[1:], False)], reach=380); c.downlights(it, pairs([(2900, 4750, 'x'), (2900, 5900, 'x'), (4500, 5500, 'y'), (4200, 6400, 'x')]), Z0)
    _study_g(c)


def one_dish(c, cx=1700, cy=4950, r=880):
    """Plan H: plain and flat, with one shallow round dish that marks the dining table."""
    it = c.item('False_Ceiling_Flat_with_One_Dish', 'False_Ceiling')
    tray(c, it, [pocket(290, 5550), (_edge('h')[1:] + OUT['h'], False)], ring(cx, cy, r, r, 64), reach=360); beam_glow(c, it, 290, 5550)
    c.downlights(it, pairs([(900, 2050, 'x'), (4900, 2050, 'x'), (900, 3700, 'x'), (4900, 3500, 'y'), (3400, 4500, 'x'), (3500, 5900, 'x'), (4650, 5600, 'y'), (4200, 6400, 'x')]), Z0)


def follows_joinery(c):
    """Plan I: flat, with a line of light that follows the front of the tall cabinets and turns round their curved end."""
    it = c.item('False_Ceiling_Light_along_the_Joinery', 'False_Ceiling'); g, R = 70, 80
    front = [(650, 5842 - g), (2000, 5842 - g)] + [(2000 + (R + g) * math.cos(math.radians(t)), 5922 + (R + g) * math.sin(math.radians(t))) for t in range(-80, 1, 10)] + [(2080 + g, 6300)]
    e = east()[1:] + [(3740, 6700), (3740, 6300)]
    if plain(): drop(c, it, [pocket(296, 5550), (e + [(2080, 6300), (2080, 5842), (650, 5842), (650, 3538), (296, 3538)], False)])
    else:
        drop(c, it, [pocket(296, 5550), (e, False), (front[::-1], True), ([(650, 5842 - g - .01), (650, 3538), (296, 3538)], False)], reach=60)
        fr = [(652, 5842), (2000, 5842)] + [(2000 + R * math.cos(math.radians(t)), 5922 + R * math.sin(math.radians(t))) for t in range(-80, 1, 10)] + [(2080, 6298)]
        for k in range(N): band(c, it, fr, -3, -4, Z0 - 40 * (k + 1), Z0 - 40 * k + (100 if k == 0 else 0), 'gw%d' % (k + 1))
    beam_glow(c, it, 296, 5550)
    c.downlights(it, pairs([(1100, 2050, 'x'), (4800, 2050, 'x'), (1200, 3800, 'x'), (4800, 3700, 'x'), (3000, 4700, 'x'), (3000, 5900, 'x'), (4500, 5500, 'y'), (4200, 6400, 'x')]), Z0)
