"""Cabinets that open. Every cabinet is built the way a carpenter would: a carcass (sides, top, bottom, back), shelves and rails inside,
drawer boxes on runners, and separate fronts in front of it, all in one place so that every plan gets the same quality.

An item keeps its fixed, always visible parts. On top of that it has
  it['inner']   what is only seen when something is open (linings, shelves, what stands on them): the app draws it only then
  it['leaves']  the parts that move: doors, drawers, flaps, sliding doors. Each is a part of its own (boxes, prisms) with its own
                'inner' (a drawer's box and contents), a 'seal' (the dark joint round it, there only while it is shut), and 'pose', how it moves.
leaves.py finds afterwards how far each one can open before it meets something, and on which side a single door is hinged."""
import math, random
import planlib as P


def mats(c):
    M = c.MATS
    for k, v in {
        'cabin': ('Cabinet_Interior', 219, 211, 198, 255), 'cabrim': ('Shadow_Gap_Cabinet', 58, 53, 48, 255), 'gola': ('Shadow_Gap_Finger_Channel', 84, 76, 68, 255), 'runner': ('Drawer_Side_Grey', 168, 168, 166, 255),
        'crock': ('Crockery_White', 240, 238, 232, 255), 'crock2': ('Crockery_Sage', 164, 172, 154, 255), 'tubw': ('Food_Box_White', 232, 233, 230, 255),
        'lidoak': ('Jar_Lid_Oak', 188, 152, 112, 255), 'jarfill': ('Jar_Dry_Goods', 206, 176, 130, 255), 'panb': ('Pan_Dark_Grey', 52, 52, 54, 255), 'potst': ('Pot_Brushed_Steel', 184, 186, 188, 255),
        'boxl': ('Storage_Box_Oat', 205, 192, 172, 255), 'boxc': ('Storage_Box_Clay', 168, 134, 112, 255), 'binb': ('Waste_Bin_Dark_Grey', 74, 76, 78, 255),
        'cl0': ('Clothes_White', 234, 231, 224, 255), 'cl1': ('Clothes_Oat', 203, 188, 164, 255), 'cl2': ('Clothes_Olive', 118, 120, 92, 255), 'cl3': ('Clothes_Navy', 58, 68, 86, 255), 'cl4': ('Clothes_Clay', 172, 118, 94, 255), 'cl5': ('Clothes_Charcoal', 72, 71, 72, 255),
        'shoew': ('Shoe_White', 232, 230, 226, 255), 'shoet': ('Shoe_Tan', 148, 104, 70, 255), 'cavity': ('Oven_Enamel_Dark', 44, 44, 47, 255), 'fridgein': ('Fridge_Inside_White', 236, 239, 241, 255), 'fglassy': ('Glass_Shelf', 214, 228, 226, 90),
    }.items(): M.setdefault(k, v)


def part(layer, name='part'):
    return {'name': name, 'layer': layer, 'boxes': {}, 'voids': {}, 'prisms': [], 'slabs': []}


def inner(it):
    if 'inner' not in it: it['inner'] = part(it['layer'], it['name'] + ' inside')
    return it['inner']


def leaf(it, kind, label, **pose):
    lf = part(it['layer'], it['name'] + ' ' + label); lf['inner'] = part(it['layer']); lf['seal'] = part(it['layer']); lf['pose'] = dict(kind=kind, label=label, **pose); lf['within'] = []
    it.setdefault('leaves', []).append(lf); return lf


def parts(it):
    """The item and everything that belongs to it, for code that recolours whole items."""
    out = [it] + ([it['inner']] if 'inner' in it else [])
    for lf in it.get('leaves', []): out += [lf, lf['inner'], lf['seal']]
    return out


class Fr:
    """The front of a cabinet: a runs along it, d goes from the front plane into the cabinet, z is up."""
    AX = {'+x': ((0, 1), (1, 0)), '-x': ((0, 1), (-1, 0)), '+y': ((1, 0), (0, 1)), '-y': ((1, 0), (0, -1))}

    def __init__(s, c, face, front=0.0, origin=None, U=None, N=None):
        s.c = c; s.face = face
        if face: s.U, s.N = s.AX[face]; s.O = (front, 0.0) if face in ('+x', '-x') else (0.0, front)
        else: s.O, s.U, s.N = origin, U, N

    def pt(s, a, d): return (s.O[0] + a * s.U[0] - d * s.N[0], s.O[1] + a * s.U[1] - d * s.N[1])

    def box(s, it, a0, a1, d0, d1, z0, z1, m):
        if a1 - a0 < .05 or d1 - d0 < .05 or z1 - z0 < .05: return
        if s.face: (x0, y0), (x1, y1) = s.pt(a0, d0), s.pt(a1, d1); s.c.B(it, x0, x1, y0, y1, z0, z1, m)
        else: s.poly(it, [(a0, d0), (a1, d0), (a1, d1), (a0, d1)], z0, z1, m)

    def pts(s, ps):
        q = [s.pt(a, d) for (a, d) in ps]
        return q if sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) > 0 else q[::-1]

    def poly(s, it, ps, z0, z1, m): s.c.PRZ(it, s.pts(ps), z0, z1, m)

    def cyl(s, it, a, d, r, z0, z1, m, n=14): x, y = s.pt(a, d); s.c.CYL(it, x, y, r, z0, z1, m, n)

    def soft(s, it, a0, a1, d0, d1, z0, z1, m, r=18, e=8):
        """Something soft or moulded, with as few triangles as will do: eased corners and an eased top edge."""
        r = min(r, (a1 - a0) / 2.1, (d1 - d0) / 2.1); e = min(e, (z1 - z0) / 2.2)
        def ring(i, z):
            A0, A1, D0, D1, q = a0 + i, a1 - i, d0 + i, d1 - i, max(1.0, r - i * .5)
            return [s.pt(a, d) + (z,) for (a, d) in ((A0 + q, D0), (A1 - q, D0), (A1, D0 + q), (A1, D1 - q), (A1 - q, D1), (A0 + q, D1), (A0, D1 - q), (A0, D0 + q))]
        P.sweep(it, [ring(0, z0), ring(0, z1 - e), ring(e * .8, z1)], m, False, True)

    def cut(s, it, a0, a1, prof, m):
        """A profile drawn in (d, z), run along the front from a0 to a1."""
        q = [[s.pt(a, d) + (z,) for (d, z) in prof] for a in (a0, a1)]; it['prisms'].append((3, (q[0], q[1]), 0, 0, m))

    def rod(s, it, ps, r, m, n=8): P.tube(it, [s.pt(a, d) + (z,) for (a, d, z) in ps], r, m, n)


# ---------------------------------------------------------------- fronts and drawer boxes
def joint(fr, lf, u0, u1, zb, zt, d0, th, gaps):
    """The joints round a front, filled dark to 1 mm behind its face: a gap of 3 mm seen at an angle shows only the lit edge of the next
    front and breaks up into dashes. gaps: how far to the next front on the left, right, below and above (0: nothing there)."""
    l, r, b, t = gaps; q = lf['seal']; e = min(1.0, th / 2.0)
    fr.box(q, u0 - (l or -3), u1 + (r or -3), d0 + th, d0 + th + 1, zb - (b or -3), zt + (t or -3), 'cabrim')
    if l: fr.box(q, u0 - l, u0, d0 + e, d0 + th, zb - b, zt + t, 'cabrim')
    if r: fr.box(q, u1, u1 + r, d0 + e, d0 + th, zb - b, zt + t, 'cabrim')
    if b: fr.box(q, u0, u1, d0 + e, d0 + th, zb - b, zb, 'cabrim')
    if t: fr.box(q, u0, u1, d0 + e, d0 + th, zt, zt + t, 'cabrim')


def door(c, it, fr, u0, u1, zb, zt, m, hinge=None, label='cupboard', d0=2.0, th=18.0, front=None, ang=100, gaps=(0, 0, 0, 0)):
    """A hinged door. hinge: 'a0' or 'a1'; None: leaves.py picks the side that opens further."""
    lf = leaf(it, 'door', label)
    if front: front(lf)
    else: fr.box(lf, u0, u1, d0, d0 + th, zb, zt, m)
    joint(fr, lf, u0, u1, zb, zt, d0, th, gaps)
    fr.box(lf['inner'], u0 + 1, u1 - 1, d0 + th, d0 + th + 2, zb + 1, zt - 1, 'cabin')
    H = {}
    for k, u, t in (('a0', u0, 1), ('a1', u1, -1)):
        T = (fr.U[0] * t, fr.U[1] * t); H[k] = (fr.pt(u, d0), 1 if T[0] * fr.N[1] - T[1] * fr.N[0] > 0 else -1)
    lf['pose'].update(ang=ang, hinges=[H[hinge]] if hinge else [H['a0'], H['a1']]); lf['front'] = (fr.pt(u0, 0), fr.pt(u1, 0), zb, zt, fr.N)
    return lf


def flap(c, it, fr, u0, u1, zb, zt, label, ang=86, d0=0.0, zh=None):
    """A door hinged along its bottom edge (oven, dishwasher)."""
    lf = leaf(it, 'flap', label); lf['pose'].update(ang=ang, p=fr.pt(u0, d0) + (zb if zh is None else zh,), axis=(fr.N[1], -fr.N[0])); lf['front'] = (fr.pt(u0, 0), fr.pt(u1, 0), zb, zt, fr.N); return lf


def slider(c, it, fr, u0, u1, zb, zt, by, label='cupboard'):
    """A sliding door: by = how far it runs along the front."""
    lf = leaf(it, 'slide', label); lf['pose'].update(s=(fr.U[0] * by, fr.U[1] * by)); lf['front'] = (fr.pt(u0, 0), fr.pt(u1, 0), zb, zt, fr.N); return lf


def drawer(c, it, fr, u0, u1, zb, zt, m, D, use=None, label='drawer', d0=2.0, th=18.0, front=None, hb=None, side='cabin', inset=14.0, top=None, gaps=(0, 0, 0, 0), within=()):
    """A drawer: front, box on runners, contents. D = how deep the box reaches; hb = height of its sides; top = clear height limit."""
    lf = leaf(it, 'drawer', label); q = lf['inner']; d1 = d0 + th + 1
    if front: front(lf)
    else: fr.box(lf, u0, u1, d0, d0 + th, zb, zt, m)
    if gaps is not None: joint(fr, lf, u0, u1, zb, zt, d0, th, gaps)
    top = zt - 8 if top is None else top; z0 = zb + 12; z1 = min(top, z0 + (hb or min(190.0, (zt - zb) * .72))); a0, a1 = u0 + inset, u1 - inset; t = 12.0
    fr.box(q, a0, a1, d1, d1 + 12, z0, z1, 'cabin'); fr.box(q, a0, a1, D - 12, D, z0, z1, 'cabin'); fr.box(q, a0 + t, a1 - t, d1 + 12, D - 12, z0, z0 + 9, 'cabin')
    for (p0, p1) in ((a0, a0 + t), (a1 - t, a1)): fr.box(q, p0, p1, d1 + 12, D - 12, z0, z1, side)
    if use: fill(c, q, fr, use, a0 + t + 4, a1 - t - 4, d1 + 18, D - 18, z0 + 9, top - z0 - 14)
    s = D - d1 - 36; lf['pose'].update(s=(fr.N[0] * s, fr.N[1] * s)); lf['front'] = (fr.pt(u0, 0), fr.pt(u1, 0), zb, zt, fr.N); lf['within'] = list(within)
    return lf


def carcass(c, it, fr, a0, a1, D, zb, zt, m, df=23.0, skip='', lining=True, fwd=3.0):
    """An open box: an outer skin in the cabinet's finish (always drawn) and a lining (drawn when something is open). skip: sides left out, of l r t b k.
    The skin comes forward (fwd) to the backs of the fronts: a slit of 2-3 mm along a corner breaks up into dashes and shimmers."""
    s, l = 13.0, 3.0; q = inner(it); dl = df; df = max(1.0, df - fwd)
    if 'l' not in skip: fr.box(it, a0, a0 + s, df, D, zb, zt, m)
    if 'r' not in skip: fr.box(it, a1 - s, a1, df, D, zb, zt, m)
    if 'b' not in skip: fr.box(it, a0 + s, a1 - s, df, D, zb, zb + s, m)
    if 't' not in skip: fr.box(it, a0 + s, a1 - s, df, D, zt - s, zt, m)
    if 'k' not in skip: fr.box(it, a0 + s, a1 - s, D - 6, D, zb + s, zt - s, m)
    if not lining: return
    df = dl
    i0, i1, j0, j1 = a0 + s, a1 - s, zb + s, zt - s
    fr.box(q, i0, i0 + l, df, D - 6, j0, j1, 'cabin'); fr.box(q, i1 - l, i1, df, D - 6, j0, j1, 'cabin'); fr.box(q, i0 + l, i1 - l, df, D - 6, j0, j0 + l, 'cabin')
    if 't' not in skip: fr.box(q, i0 + l, i1 - l, df, D - 6, j1 - l, j1, 'cabin')
    fr.box(q, i0 + l, i1 - l, D - 6 - l, D - 6, j0 + l, j1 - l, 'cabin')


# ---------------------------------------------------------------- what is kept inside
def _rnd(fr, a, z): p = fr.pt(a, 0); return random.Random(int(p[0]) * 7919 + int(p[1]) * 104729 + int(z) * 31)


def fill(c, q, fr, use, a0, a1, d0, d1, z, H):
    """Everyday things on a shelf or in a drawer: a0..a1 wide, d0..d1 deep, standing on z, H clear above."""
    R = _rnd(fr, a0, z); W, D = a1 - a0, d1 - d0; dc = (d0 + d1) / 2.0
    if W < 90 or D < 60 or H < 25: return
    if use == 'cutlery':
        n = max(3, int(W / 95)); w = W / float(n)
        for k in range(n + 1): fr.box(q, a0 + k * w - 3, a0 + k * w + 3, d0, d1, z, z + min(46, H), 'lidoak')
        for k in range(n):
            for j in range(4): a = a0 + (k + .5) * w + (j - 1.5) * 15; fr.box(q, a - 4, a + 4, d0 + 24 + 6 * (j % 2), d0 + 205 + 8 * (j % 3), z + 3 + 2 * j, z + 6 + 2 * j, 'potst')
            fr.box(q, a0 + k * w + 3, a0 + (k + 1) * w - 3, d0 + 236, d0 + 242, z, z + min(46, H), 'lidoak')
            if D > 420: fr.box(q, a0 + (k + .3) * w, a0 + (k + .7) * w, d0 + 262, d1 - 20, z + 3, z + 24, ('lidoak', 'panb', 'crock2', 'potst')[k % 4])
    elif use in ('plates', 'bowls'):
        r = min(125.0 if use == 'plates' else 74.0, D / 2.0 - 6, W / 2.0 - 4); n = max(1, int(W / (2 * r + 14))); rows = max(1, int(D / (2 * r + 12)))
        for k in range(n):
            for j in range(rows):
                a, d = a0 + W * (k + .5) / n, d0 + D * (j + .5) / rows; m = 'crock2' if (k + j) % 3 == 1 else 'crock'; h = min(H - 14, R.choice((58, 74, 90)))
                fr.cyl(q, a, d, r * .62, z, z + h - 4, m, 10)
                for i in range(3 if use == 'plates' else 2): fr.cyl(q, a, d, r - 2 * i, z + (i + .4) * h / (3 if use == 'plates' else 2), z + (i + 1) * h / (3 if use == 'plates' else 2) - 2, m, 16 if use == 'plates' else 12)
    elif use in ('glasses', 'mugs'):
        n = max(1, int(W / 92)); rows = max(1, int(D / 96)); h = min(H - 10, 118 if use == 'glasses' else 92)
        for k in range(n):
            for j in range(rows):
                a, d = a0 + W * (k + .5) / n, d0 + D * (j + .5) / rows
                if use == 'glasses': fr.cyl(q, a, d, 31, z, z + h, 'fglassy', 9)
                else: m = ('crock', 'crock2', 'cl4')[(k + j) % 3]; fr.cyl(q, a, d, 38, z, z + h, m, 10); fr.box(q, a + 36, a + 58, d - 5, d + 5, z + h * .25, z + h * .8, m)
    elif use in ('dry', 'jars'):
        a = a0 + 6; k = R.randrange(4); r = min(45.0, D / 2.0 - 5)
        while a + 96 < a1:
            t = k % 4
            if t in (0, 1, 2): h = min(H - 16, (150, 205, 120)[t]); fr.cyl(q, a + 48, dc, r, z, z + h * .84, 'jarfill' if t != 1 else 'crock', 12); fr.cyl(q, a + 48, dc, r + 2.5, z + h * .84, z + h + 10, 'lidoak', 12); a += 104
            else:
                w = 118; h = min(H - 12, 170)
                if a + w > a1: break
                fr.box(q, a + 2, a + w - 2, dc - r, dc + r, z, z + h, ('boxl', 'cl2', 'cl4')[k % 3]); fr.box(q, a, a + w, dc - r - 2, dc + r + 2, z + h * .35, z + h * .72, 'tubw'); a += w + 9
            k += 1
    elif use == 'tubs':
        n = max(1, int(W / 175)); rows = max(1, int(D / 210)); w = W / float(n); dd = D / float(rows)
        for k in range(n):
            for j in range(rows):
                h = min(H - 12, (96, 150, 60)[(k + j) % 3]); fr.poly(q, [(a0 + k * w + p, d0 + j * dd + t) for (p, t) in ((20, 5), (w - 20, 5), (w - 5, 20), (w - 5, dd - 20), (w - 20, dd - 5), (20, dd - 5), (5, dd - 20), (5, 20))], z, z + h, 'tubw'); fr.soft(q, a0 + k * w + 3, a0 + (k + 1) * w - 3, d0 + j * dd + 3, d0 + (j + 1) * dd - 3, z + h, z + h + 9, ('crock2', 'boxl', 'cl4')[(k + 2 * j) % 3], 18, 3)
    elif use == 'pans':
        n = max(1, int(W / 285))
        for k in range(n):
            a = a0 + W * (k + .5) / n; r = min(132.0, W / n / 2.0 - 6, D / 2.0 - 40); d = d1 - r - 8
            for i in range(2 if H > 105 else 1): zz = z + 52 * i; fr.cyl(q, a, d, r - 8 * i, zz, zz + 46, 'panb', 20); fr.cyl(q, a, d, r - 8 * i - 7, zz + 46, zz + 47, 'cavity', 20)
            fr.box(q, a - 11, a + 11, d0 + 6, d - r + 4, z + 26, z + 40, 'lidoak' if k % 2 else 'panb')
    elif use == 'pots':
        n = max(1, int(W / 260))
        for k in range(n):
            a = a0 + W * (k + .5) / n; r = min(112.0, W / n / 2.0 - 26, D / 2.0 - 6); h = min(H - 38, (128, 96, 150)[k % 3]); m = ('potst', 'cl4', 'potst')[k % 3]
            fr.cyl(q, a, dc, r, z, z + h, m, 24); fr.cyl(q, a, dc, r + 3, z + h, z + h + 6, m, 24); fr.cyl(q, a, dc, r * .5, z + h + 6, z + h + 12, m, 16); fr.cyl(q, a, dc, 15, z + h + 12, z + h + 30, 'panb', 12)
            for s in (-1, 1): fr.box(q, a + s * r - 14 + s * 10, a + s * r + 14 + s * 10, dc - 34, dc + 34, z + h * .74, z + h * .74 + 12, m)
    elif use == 'spice':
        n = max(1, int(D / 74))
        for k in range(n): h = min(H - 10, R.choice((98, 118, 150, 210))); d = d0 + D * (k + .5) / n; fr.cyl(q, (a0 + a1) / 2, d, min(28, W / 2 - 3), z, z + h * .84, ('jarfill', 'cl2', 'panb', 'cl4')[k % 4], 12); fr.cyl(q, (a0 + a1) / 2, d, min(22, W / 2 - 6), z + h * .84, z + h, 'tubw', 12)
    elif use == 'bins':
        n = 2 if D > 380 else 1; dd = D / float(n)
        for k in range(n):
            e0, e1 = d0 + k * dd + 8, d0 + (k + 1) * dd - 8; h = min(H - 10, 430)
            fr.box(q, a0 + 6, a1 - 6, e0, e1, z, z + 8, 'binb')
            for (p, r_, s, t_) in ((a0 + 6, a0 + 12, e0, e1), (a1 - 12, a1 - 6, e0, e1), (a0 + 12, a1 - 12, e0, e0 + 6), (a0 + 12, a1 - 12, e1 - 6, e1)): fr.box(q, p, r_, s, t_, z + 8, z + h, 'binb')
            fr.box(q, a0 + 13, a1 - 13, e0 + 7, e1 - 7, z + h * .3, z + h * .3 + 4, 'tubw' if k else 'panb')
    elif use == 'clean':
        a = a0 + 8; k = R.randrange(3)
        while a + 84 < a1:
            h = min(H - 12, (238, 200, 268)[k % 3]); m = ('crock', 'crock2', 'cl3')[k % 3]; e = min(42.0, D / 2.0 - 3); fr.soft(q, a, a + 78, dc - e, dc + e, z, z + h * .74, m, 24, 10); fr.cyl(q, a + 39, dc, 15, z + h * .74, z + h * .9, 'tubw', 12); fr.box(q, a + 18, a + 56, dc - 9, dc + 9, z + h * .9, z + h, ('cl4', 'tubw', 'cl2')[k % 3]); a += 96; k += 1
    elif use in ('boxes', 'files', 'games', 'toys'):
        n = max(1, int(round(W / (300.0 if use != 'files' else 260.0)))); w = W / float(n); e = min(D, 380.0)
        for k in range(n):
            b0, b1 = a0 + k * w + 7, a0 + (k + 1) * w - 7; t = (k + R.randrange(3)) % 3 if use != 'boxes' else 0
            if t == 1 and H > 190:                                                                  # a row of books or files
                a = b0 + 4; j = 0
                while a + 30 < b1 - 20: bw = 22 + 9 * ((j * 5 + k) % 3); h = min(H - 14, 196 + 17 * ((j * 7 + k) % 4)); fr.box(q, a, a + bw, d0 + 8, d0 + 8 + min(e - 16, 190), z, z + h, ('cl0', 'boxc', 'cl2', 'boxl', 'cl3')[(j * 3 + k) % 5]); a += bw + 2; j += 1
            else:
                h = min(H - 16, 232 if use != 'games' else 150); m = 'boxl' if (k + int(z)) % 2 else 'boxc'; fr.box(q, b0, b1, d0 + 4, d0 + e - 4, z, z + h - 26, m); fr.box(q, b0 - 3, b1 + 3, d0 + 1, d0 + e - 1, z + h - 26, z + h, m); fr.box(q, (b0 + b1) / 2 - 34, (b0 + b1) / 2 + 34, d0 + 1.5, d0 + 5, z + h * .42, z + h * .42 + 34, 'tubw')
    elif use in ('fold', 'linen', 'knit'):
        n = max(1, int(W / 215)); w = W / float(n); e = min(D, 330.0)
        for k in range(n):
            zz = z; cnt = 0; cols = ('cl0', 'cl1', 'cl0', 'boxl') if use == 'linen' else ('cl1', 'cl3', 'cl0', 'cl2', 'cl4', 'cl5')
            while zz + 52 < z + H and cnt < (3 if use != 'knit' else 2): t = 46 + 12 * ((cnt + k) % 3); g = 3 * ((cnt * 2 + k) % 3); fr.soft(q, a0 + k * w + 7 + g, a0 + (k + 1) * w - 7 - g, d0 + 6 + g, d0 + e - 6 - g, zz, zz + t, cols[(cnt + 2 * k + R.randrange(2)) % len(cols)], 26, 15); zz += t; cnt += 1
    elif use == 'rolls':                                                                             # socks, belts, ties: small rolls side by side
        n = max(2, int(W / 104)); rows = max(1, int(D / 150))
        for k in range(n):
            for j in range(rows): a, d = a0 + W * (k + .5) / n, d0 + D * (j + .5) / rows; fr.soft(q, a - 42, a + 42, d - 60, d + 60, z, z + min(H - 6, 58), ('cl0', 'boxl', 'cl1', 'cl3', 'cl2')[(k * 3 + j) % 5], 26, 20)
    elif use == 'shoes':
        n = max(1, int(W / 215)); w = W / float(n); L = min(D - 8, 268.0)
        for k in range(n):
            for s in (-1, 1): shoe(fr, q, a0 + (k + .5) * w + s * 50, d0 + 4, L, z, min(H - 8, 96), ('shoew', 'shoet', 'panb')[(k + int(z / 180)) % 3])
    elif use == 'bags':
        w = min(105.0, W / 2.0 - 8); a = max(a0 + w + 6, a0 + W * .32); h = min(H - 60, 230); fr.cut(q, a - w, a + w, [(dc - 55, z), (dc + 55, z), (dc + 34, z + h), (dc - 34, z + h)], 'shoet'); fr.rod(q, [(a - 48, dc, z + h - 4), (a - 40, dc, z + h + 42), (a + 40, dc, z + h + 42), (a + 48, dc, z + h - 4)], 5, 'shoet')
        if W > 420: fr.soft(q, a1 - W * .4, a1 - 14, d0 + 8, d0 + 8 + min(D - 16, 150), z, z + min(H - 20, 130), 'boxl', 14, 6)
    elif use == 'night':
        fr.box(q, a0 + 14, a0 + 14 + min(150, W * .42), d0 + 12, d0 + 222 if D > 240 else d1 - 8, z, z + min(26, H), 'cl3'); fr.box(q, a0 + 15.5, a0 + 13 + min(150, W * .42), d0 + 13.5, d0 + 221 if D > 240 else d1 - 9, z + 3, z + min(23, H - 3), 'tubw')
        fr.soft(q, a1 - min(140, W * .4), a1 - 12, d0 + 14, d0 + 78, z, z + 34, 'panb', 20, 10)
        if D > 200: fr.rod(q, [(a1 - 120, d0 + 130, z + 5), (a1 - 60, d0 + 175, z + 5), (a1 - 28, d0 + 128, z + 5), (a1 - 82, d0 + 112, z + 5)], 4, 'tubw', 6)
    elif use == 'media':
        fr.soft(q, a0 + 12, a0 + min(250, W * .5), d0 + 14, d0 + 14 + min(170, D - 24), z, z + min(46, H - 4), 'panb', 10, 4)
        for k in range(2 if W > 330 else 1): fr.soft(q, a0 + W * .58 + 50 * k, a0 + W * .58 + 50 * k + 38, d0 + 18, d0 + 18 + min(158, D - 28), z, z + 19, 'cl5' if k else 'tubw', 9, 6)
        if W > 400: fr.box(q, a1 - 130, a1 - 14, d0 + 18, d0 + 18 + min(190, D - 28), z, z + min(58, H - 4), 'boxc')
    elif use == 'vanity':
        for k in range(max(1, int(W / 86))): a = a0 + 43 + 86 * k; h = min(H - 8, (112, 148, 88)[k % 3]); d = d0 + 50 + 30 * (k % 2); fr.cyl(q, a, d, 27 - 4 * (k % 2), z, z + h * .8, ('crock', 'boxl', 'crock2')[k % 3], 14); fr.cyl(q, a, d, 14, z + h * .8, z + h, ('panb', 'lidoak', 'tubw')[k % 3], 12)
    elif use == 'towels':
        n = max(1, int(W / 230)); w = W / float(n)
        for k in range(n):
            zz = z
            for j in range(3):
                if zz + 62 > z + H: break
                fr.soft(q, a0 + k * w + 8, a0 + (k + 1) * w - 8, d0 + 6, d0 + min(D - 6, 260), zz, zz + 56, ('cl0', 'cl1', 'cl0')[(j + k) % 3], 26, 22); zz += 56


def shoe(fr, q, a, d, L, z, H, m):
    """One shoe, toe to the front: a sole and an upper."""
    out = lambda e: [(a + s * (x - e * (1 if x > 0 else 0)), d + y * L) for s, pts in ((1, ((0, .02), (22, .05), (36, .17), (40, .33), (33, .56), (32, .8), (22, .97), (0, 1))), (-1, ((22, .97), (32, .8), (33, .56), (40, .33), (36, .17), (22, .05)))) for (x, y) in pts]
    fr.poly(q, out(0), z, z + 13, 'crock' if m != 'panb' else 'binb')
    fr.cut(q, a - 32, a + 32, [(d + L * .05, z + 13), (d + L * .97, z + 13), (d + L * .96, z + H * .95), (d + L * .56, z + H * .86), (d + L * .38, z + H * .58), (d + L * .12, z + H * .42)], m)


def shelf(q, fr, a0, a1, d0, d1, z, m='cabin'): fr.box(q, a0, a1, d0, d1, z, z + 18, m)


def hang(c, q, fr, a0, a1, d0, d1, z0, z1, seed=0):
    """A rail with clothes on hangers."""
    R = random.Random(seed); zr = z1 - 62; dc = (d0 + d1) / 2.0; half = min(212.0, (d1 - d0) / 2.0 - 12)
    fr.rod(q, [(a0, dc, zr), (a1, dc, zr)], 12, 'runner', 10); a = a0 + 34
    while a < a1 - 34:
        t = R.choice((20, 26, 32)); L = min(zr - 60 - z0 - 40, R.choice((640, 700, 760, 940))); m = 'cl%d' % R.choice((0, 1, 1, 2, 3, 3, 4, 5, 5)); zs = zr - 50; w = half - R.choice((0, 8, 18))
        fr.rod(q, [(a, dc, zs + 6), (a, dc, zr - 6), (a, dc + 13, zr + 12), (a, dc, zr + 17)], 2.2, 'runner', 5)
        fr.cut(q, a - t / 2.0, a + t / 2.0, [(dc - w, zs - 66), (dc - 62, zs), (dc + 62, zs), (dc + w, zs - 66), (dc + w * .94, zs - L), (dc - w * .94, zs - L)], m); a += t + R.choice((14, 20, 26))


# ---------------------------------------------------------------- what goes behind which door
USES = {  # clear height between shelves, what stands on them in turn
    'plates': (300, ('plates', 'bowls', 'glasses', 'mugs')), 'dry': (285, ('dry', 'tubs', 'jars')), 'coffee': (265, ('mugs', 'dry', 'glasses', 'plates')), 'clean': (360, ('clean', 'linen', 'boxes')), 'store': (430, ('boxes', 'tubs', 'boxes')),
    'files': (330, ('files', 'boxes')), 'games': (300, ('games', 'files')), 'cups': (250, ('mugs', 'glasses')), 'living': (345, ('games', 'files', 'boxes')), 'hall': (330, ('bags', 'boxes', 'games')), 'shoes': (185, ('shoes',)), 'toys': (300, ('toys', 'games')), 'linen': (330, ('linen', 'boxes')), 'loft': (900, ('boxes',)), 'bath': (190, ('vanity', 'towels')),
}


def use_of(name, zb, H, depth):
    if H <= 560 and zb >= 1990: return 'loft'
    n = name.lower()
    for keys, u in ((('wardrobe', 'master_tall'), 'wardrobe'), (('shoe',), 'shoes'), (('yard',), 'clean'), (('shelter',), 'store'), (('larder', 'pantry', 'sideboard'), 'dry'), (('coffee',), 'coffee'), (('kitchen',), 'plates'),
                    (('nook_wall', 'study', 'desk'), 'files'), (('nook',), 'linen'), (('ledge',), 'toys'), (('foyer',), 'shoes' if zb < 1200 and depth >= 300 else 'hall'), (('living', 'joinery', 'tv', 'storage'), 'living')):
        if any(k in n for k in keys): return u
    return 'store'


def inside(c, it, fr, a0, a1, D, zb, zt, use, doors, m, df=26.0):
    """Fit out one compartment (clear of its linings)."""
    q = inner(it); H = zt - zb; seed = int(fr.pt(a0, 0)[0] + 3 * fr.pt(a0, 0)[1])
    if use in ('hang', 'fold'):                                                            # wardrobe: drawers at the foot, then a rail or shelves
        n = (2 if use == 'hang' else 3) if H > 1500 else 0; hd = 176.0; zz = zb
        for k in range(n): drawer(c, it, fr, a0 + 3, a1 - 3, zz + 3, zz + hd - 16, 'cabin', min(D - 26, 520), ('fold', 'rolls', 'knit')[(k + (1 if use == 'fold' else 0)) % 3], 'drawer', d0=df + 24, th=16, hb=112, inset=10, top=zz + hd - 22, gaps=None, within=doors); zz += hd
        if n: shelf(q, fr, a0, a1, df + 20, D - 9, zz); zz += 18
        if use == 'hang': hang(c, q, fr, a0, a1, df + 10, D - 10, zz, zt, seed)
        else:
            k = max(1, int(round((zt - zz) / 345.0))); g = (zt - zz) / float(k)
            for j in range(k):
                if j: shelf(q, fr, a0, a1, df + 20, D - 9, zz + j * g - 9)
                fill(c, q, fr, ('fold', 'knit', 'linen', 'fold', 'bags')[(j + seed) % 5], a0 + 8, a1 - 8, df + 34, D - 30, zz + j * g + (9 if j else 0), g - 26)
        return
    gap, what = USES[use]; k = max(1, int(round(H / float(gap)))); g = H / float(k)
    for j in range(k):
        if j: shelf(q, fr, a0, a1, df + 14, D - 9, zb + j * g - 9)
        fill(c, q, fr, what[(j + seed // 7) % len(what)], a0 + 8, a1 - 8, df + 24, D - 20, zb + j * g + (9 if j else 0), g - 26)


# ---------------------------------------------------------------- the cabinets of the plans
def curved_end(c, it, fr, out, R, inw, D, levels, m, kick=None, d0=2.0):
    """The free end of a cabinet, turned in a quarter circle: a fixed piece from out (its outer edge) over R towards inw (+1 or -1 along the front).
    levels: (from, to) heights, so that its joints meet those of the fronts; kick: (z0, z1, recess, material) of the plinth."""
    def outline(o):
        pts = [(out + inw * (R - (R - o) * math.sin(q)), d0 + R - (R - o) * math.cos(q)) for q in [math.pi / 2 * k / 12 for k in range(13)]]
        return pts + [(out + inw * o, D), (out + inw * R, D)]
    for k, (a, b) in enumerate(levels):
        fr.poly(it, outline(0.0), a, b, m)
        if k: fr.poly(it, outline(3.0), levels[k - 1][1], a, 'cabrim')
    x = [fr.pt(out, d0 + R), fr.pt(out + inw * R, D)]; it.setdefault('_ext', []).append((x[0][0], x[1][0], x[0][1], x[1][1], levels[0][0], levels[-1][1]))      # counts towards the cabinet's length
    if min(z for z, _ in levels) < 200: it['_curves'] = it.get('_curves', 0) + 1             # counted for the estimate, once a corner
    if kick: fr.poly(it, outline(kick[2]), kick[0], kick[1], kick[3])


def cabinet(c, it, face, a0, a1, front, depth, z0, z1, ndoors, m='white', kick=100, tiers=None, handle=None, hm='steel', gap=3, base=None, use=None, kinds=None, swing='pairs', round0=0, round1=0):
    """A run of handleless push-to-open cabinets. tiers: heights at which the fronts part. A low row of fronts wider than high is drawers.
    use: what is kept in it (USES, 'wardrobe', or a drawer's contents); kinds: 'door' or 'drawer' for each tier, if not plain from its shape;
    swing=None: every door is hinged on whichever side opens further, instead of in pairs."""
    mats(c); fr = Fr(c, face, front); zc = z0 + kick
    lv = [zc] + (tiers or []) + [z1]; lv = [(lv[t] + (gap if t else 0), lv[t + 1]) for t in range(len(lv) - 1)]; pl = (z0, zc, 60.0 if base is None else 40.0, m if base is None else base) if kick > 0 else None
    if round0: curved_end(c, it, fr, a0, round0, 1, depth, lv, m, pl); a0 += round0
    if round1: curved_end(c, it, fr, a1, round1, -1, depth, lv, m, pl); a1 -= round1
    if kick > 0: fr.box(it, a0, a1, 60 if base is None else 40, depth, z0, zc, m if base is None else base)
    zs = [zc] + (tiers or []) + [z1]; L = (a1 - a0 - gap * (ndoors - 1)) / float(ndoors)
    for t in range(len(zs) - 1):
        zb, zt = zs[t] + (gap if t else 0), zs[t + 1]; h = zt - zb; kind = kinds[t] if kinds else 'drawer' if h <= 330 and L > h * 1.15 and zb < 900 else 'door'
        u = use_of(it['name'], zb, h, depth) if use is None or (use == 'wardrobe' and h <= 560) else use
        carcass(c, it, fr, a0, a1, depth, zs[t], zt, m); i0, i1, j0, j1 = a0 + 16, a1 - 16, zs[t] + 16, zt - 16; edges = [round(a0 + i * (L + gap)) for i in range(ndoors)]; ends = [e - gap for e in edges[1:]] + [a1 - (2 if round1 else 0)]
        if round0: edges[0] += 2                                                          # a joint to the curved end
        g2 = 2.0; gp = lambda i: (g2 if i or round0 else 0, g2 if i < ndoors - 1 or round1 else 0, gap if t else 0, 0)
        if kind == 'drawer':
            for i, u0 in enumerate(edges):
                if i: fr.box(inner(it), u0 - gap / 2.0 - 8, u0 - gap / 2.0 + 8, 23, depth - 9, j0, j1, 'cabin')
                drawer(c, it, fr, u0, ends[i], zb, zt, m, min(depth - 24, 520), (('media', 'games', 'tubs', 'knit') if u in ('living', 'store') else (u,))[i % (4 if u in ('living', 'store') else 1)], top=zt - 22, inset=20, gaps=gp(i))
            continue
        split = h > 1200 or u in ('wardrobe', 'hang', 'fold') or L > 620                      # tall doors: a compartment each; low pairs share one
        ds = [door(c, it, fr, u0, ends[i], zb, zt, m, None if ndoors == 1 or not swing or (ndoors % 2 and i == ndoors - 1) else ('a1' if i % 2 else 'a0'), 'wardrobe' if u == 'wardrobe' else 'cupboard', gaps=gp(i)) for i, u0 in enumerate(edges)]
        comps = [[i] for i in range(ndoors)] if split else [list(range(i, min(i + 2, ndoors))) for i in range(0, ndoors, 2)]
        for n, co in enumerate(comps):
            b0 = i0 if co[0] == 0 else edges[co[0]] - gap / 2.0 + 8; b1 = i1 if co[-1] == ndoors - 1 else edges[co[-1]] + L + gap / 2.0 - 8
            if co[0]: fr.box(inner(it), b0 - 16, b0, 23, depth - 9, j0, j1, 'cabin')
            inside(c, it, fr, b0, b1, depth, j0, j1, ('hang', 'fold')[(n + int(a0 / 100)) % 2] if u == 'wardrobe' else u, [ds[i] for i in co], m)


GOLA = 30.0      # finger channel above every kitchen base front


def rows3(zc, z1):
    """The one drawer pattern of every kitchen: a shallow top drawer for cutlery and tools over two deep ones for plates and pots, so the
    lines run through from unit to unit."""
    H = z1 - zc; t = round(H * .215); d = (H - t) / 2.0; return [(zc, zc + d), (zc + d, zc + 2 * d), (zc + 2 * d, z1)]


def krun(c, it, face, front, depth, z0, z1, kick, segs, hpos, base='mortar_k', m='greige', carcass_=True, round0=0, **kw):
    """A kitchen run. Each segment: (from, to, kind[, contents]); kind: drawers, door, door2, sink, pull (one tall front pulling a frame out),
    dish (integrated dishwasher), skip (an appliance goes there)."""
    if 'carcass' in kw: carcass_ = kw['carcass']
    mats(c); fr = Fr(c, face, front); a0, a1 = segs[0][0], segs[-1][1]; zc = z0 + kick; D = depth
    if round0:                                                                           # curved free end; the first unit gives up its width
        lo = zc if hpos == 'top' else zc - 20; curved_end(c, it, fr, a0, round0, 1, D, [(lo, z1)], m, (z0, zc, 40.0, base) if kick > 0 else None)
        a0 += round0; segs = [(a0,) + tuple(segs[0][1:])] + list(segs[1:])
    if kick > 0: fr.box(it, a0, a1, 40, D, z0, zc, base)
    for k, seg in enumerate(segs):
        s0, s1, kind = seg[:3]; use = seg[3] if len(seg) > 3 else None
        if kind == 'skip': continue
        carcass(c, it, fr, s0, s1, D, zc, z1, m, skip='t' if kind == 'sink' or not carcass_ else '', fwd=0.0)
        g0, g1 = s0, s1                                                                   # the finger channel runs between the end panels, which reach the fronts
        if k == 0 or segs[k - 1][2] == 'skip': fr.box(it, s0, s0 + 13, 20, 23, zc, z1, m); g0 += 13
        if k == len(segs) - 1 or segs[k + 1][2] == 'skip': fr.box(it, s1 - 13, s1, 20, 23, zc, z1, m); g1 -= 13
        if hpos == 'top': fr.box(it, g0, g1, 21.5, 23, z1 - GOLA - 5, z1, 'gola')          # finger channel under the worktop, in one piece across the units
        u0, u1 = s0 + 1, s1 - 2; gl, gr = 2 if (k and segs[k - 1][2] != 'skip') or (not k and round0) else 0, 2 if k < len(segs) - 1 and segs[k + 1][2] != 'skip' else 0          # joints of 3 mm: whole millimetres, or the stored model makes some 2 and some 4; low = GOLA if hpos == 'top' else 0
        if kind in ('drawers', 'drawers4'):
            for r, (zb, zt) in enumerate(rows3(zc, z1)):
                if r < 2: fr.box(it, g0, g1, 21.5, 23, zt - GOLA - 5, zt + 6, 'gola')
                drawer(c, it, fr, u0, u1, zb + (3 if r else 0), zt - GOLA, m, min(D - 20, 540), (use or ('pots', 'plates', 'cutlery'))[r], side='runner', top=zt - GOLA - 12, gaps=(gl, gr, 0, 0))
        elif kind in ('pull',):
            lf = drawer(c, it, fr, u0, u1, zc, z1 - GOLA, m, min(D - 20, 540), None, 'pull-out', side='runner', hb=60, inset=14, gaps=(gl, gr, 0, 0))
            tiers = 1 if use == 'bins' else 3; top = z1 - GOLA - 20; g = (top - zc - 20) / float(tiers)
            for j in range(tiers):
                zz = zc + 21 + j * g
                if j:
                    fr.box(lf['inner'], u0 + 16, u1 - 16, 30, min(D - 20, 540) - 8, zz - 8, zz, 'runner')
                    for a in (u0 + 15, u1 - 18): fr.box(lf['inner'], a, a + 3, 30, min(D - 20, 540) - 8, zz + 44, zz + 48, 'runner')
                fill(c, lf['inner'], fr, use or 'spice', u0 + 28, u1 - 28, 42, min(D - 20, 540) - 18, zz, g - 14)
        elif kind == 'dish': dishwasher(c, it, fr, s0, s1, D, zc, z1, m, (gl, gr, 0, 0))
        elif kind == 'flat': fr.box(it, u0, u1, 2, 20, zc, z1, m)
        else:
            n = 2 if kind in ('door2', 'sink') else 1; w = (s1 - s0 - 3 * (n - 1)) / float(n); lo, hi = (zc, z1 - GOLA) if hpos == 'top' else (zc - 20, z1); ds = []
            for i in range(n): p0 = round(s0 + i * (w + 3)) + (1 if i == 0 else 0); p1 = round(s0 + i * (w + 3) + w) - (2 if i == n - 1 else 0); ds.append(door(c, it, fr, p0, p1, lo, hi, m, None if n == 1 else ('a1' if i else 'a0'), gaps=(2 if i else gl, 2 if i < n - 1 else gr, 0, 0)))
            if kind == 'sink': sink_base(c, it, fr, s0 + 16, s1 - 16, D, zc + 16, z1); continue
            inside(c, it, fr, s0 + 16, s1 - 16, D, zc + 16, z1 - (22 if hpos == 'top' else 16), use or use_of(it['name'], zc, 1000, D), ds, m, df=36.0 if hpos == 'top' else 26.0)


def sink_base(c, it, fr, a0, a1, D, zb, zt):
    """Under the bowl: the waste and trap, a bottle rack and cleaning things."""
    q = inner(it); am = (a0 + a1) / 2.0; dm = D * .62; z = zt - 200
    fr.rod(q, [(am, dm, z), (am, dm, z - 120), (am, dm + 20, z - 158), (am, dm + 52, z - 158), (am, dm + 66, z - 120), (am, dm + 66, z - 90), (am, D - 12, z - 90)], 20, 'tubw', 12); fr.cyl(q, am, dm, 34, z - 40, z, 'tubw', 16)
    fill(c, q, fr, 'clean', a0 + 10, am - 60, 60, 240, zb, 300); fr.soft(q, am + 60, a1 - 16, 60, 250, zb, zb + 150, 'binb', 20, 6); fr.soft(q, am + 70, a1 - 26, 72, 238, zb + 120, zb + 182, 'cl1', 24, 18)


def dishwasher(c, it, fr, s0, s1, D, zc, z1, m, gaps=(0, 0, 0, 0)):
    """Fully integrated: a front like the others, a steel tub with two racks behind it."""
    q = inner(it); lf = flap(c, it, fr, s0 + 1.5, s1 - 1.5, zc, z1 - GOLA, 'dishwasher', 84, 2.0)
    fr.box(lf, s0 + 1, s1 - 2, 2, 20, zc, z1 - GOLA, m); joint(fr, lf, s0 + 1, s1 - 2, zc, z1 - GOLA, 2.0, 18.0, gaps); p = lf['inner']
    fr.box(p, s0 + 12, s1 - 12, 21, 44, zc + 14, z1 - GOLA, 'potst'); fr.box(p, s0 + 60, s1 - 60, 44, 46, zc + 250, zc + 420, 'runner'); fr.box(p, s0 + 40, s1 - 40, 43, 45, z1 - GOLA - 46, z1 - GOLA - 12, 'panb')
    for (a, b) in ((s0 + 16, s0 + 24), (s1 - 24, s1 - 16)): fr.box(q, a, b, 26, D - 14, zc + 16, z1 - 34, 'potst')
    fr.box(q, s0 + 24, s1 - 24, D - 22, D - 14, zc + 16, z1 - 34, 'potst'); fr.box(q, s0 + 24, s1 - 24, 26, D - 14, zc + 16, zc + 24, 'potst'); fr.box(q, s0 + 24, s1 - 24, 26, D - 14, z1 - 40, z1 - 34, 'potst')
    for z in (zc + 78, zc + 372):
        for a in (s0 + 34, s1 - 38): fr.box(q, a, a + 4, 60, D - 40, z, z + 60, 'runner')
        for d in (58, D - 42): fr.box(q, s0 + 34, s1 - 34, d, d + 4, z + 54, z + 58, 'runner')
        for k in range(9): a = s0 + 40 + k * (s1 - s0 - 84) / 8.0; fr.box(q, a, a + 3, 60, D - 40, z, z + 4, 'runner')
    for k in range(9): a = s0 + 78 + k * 48; fr.cut(q, a, a + 6, [(130 + 118 * (1 + math.cos(t * math.pi / 8)), zc + 204 + 118 * math.sin(t * math.pi / 8)) for t in range(16)], 'crock' if k % 3 else 'crock2')
    for k in range(5):
        for j in range(3): fr.cyl(q, s0 + 96 + k * 98, 130 + j * 130, 36, zc + 378, zc + 474, 'fglassy' if (k + j) % 2 else 'crock', 12)


def fronts(c, it, fr, ys, zs, m, D, uses, gap=12.0, th=18.0, kinds='drawer', top=None):
    """A block of handleless fronts, columns between ys and rows between zs, parted by a finger gap; each drawer (or door) opens."""
    n = len(ys) - 1
    for j in range(len(zs) - 1):
        za, zb = zs[j] + (gap if j else 0), zs[j + 1]
        for i in range(len(ys) - 1):
            u0, u1 = round(ys[i]) + (1 if i else 0), round(ys[i + 1]) - (2 if i < len(ys) - 2 else 0)
            if kinds == 'drawer': drawer(c, it, fr, u0, u1, za, zb, m, D, uses[j % len(uses)], d0=0.0, th=th, top=zb - 14, inset=20, gaps=(2 if i else 0, 2 if i < n - 1 else 0, 0, 0))
            else: door(c, it, fr, u0, u1, za, zb, m, None if len(ys) == 2 or (len(ys) % 2 == 0 and i == len(ys) - 2) else ('a1' if i % 2 else 'a0'), d0=0.0, th=th, gaps=(2 if i else 0, 2 if i < n - 1 else 0, 0, 0))
        if j: fr.box(it, ys[0], ys[-1], th + 1.5, th + 2.5, zs[j] - 6, zs[j] + gap + 6, 'reveal')


def console(c, it, fr, a0, a1, n, D, zb, zt, m, reed, round0=False, round1=False, corner=130.0, uses=('media', 'games', 'tubs', 'knit')):
    """A low television console with fluted fronts: n drawers between its (rounded) ends. reed(part, a from, a to) draws the flutes."""
    mats(c); b0, b1 = a0 + (corner if round0 else 0), a1 - (corner if round1 else 0)
    carcass(c, it, fr, b0, b1, D, zb, zt, m, df=21.0); w = (b1 - b0) / float(n)
    for k in range(n):
        u0, u1 = round(b0 + k * w) + (1 if k else 0), round(b0 + (k + 1) * w) - (2 if k < n - 1 else 0)
        if k: fr.box(inner(it), b0 + k * w - 8, b0 + k * w + 8, 22, D - 9, zb + 16, zt - 16, 'cabin')
        def fronted(p, u0=u0, u1=u1): fr.box(p, u0, u1, 0, 18, zb + 2, zt - 2, m); reed(p, u0, u1)
        drawer(c, it, fr, u0, u1, zb + 2, zt - 2, m, D - 24, uses[k % len(uses)], d0=0.0, th=18.0, front=fronted, top=zt - 24, inset=20, gaps=(2 if k else 0, 2 if k < n - 1 else 0, 0, 0))


def bedside(c, it, x0, x1, y0, y1, rows, body, face_m=None, pull=None, shell=None, th=16.0, margin=2.0):
    """The drawers of a bedside table, facing the room. rows: (from, to) heights, top first; pull(part, frame, middle, z0, z1) draws the handle."""
    mats(c); face = '-x' if x0 > 10000 else '+x'; fr = Fr(c, face, x0 if face == '-x' else x1); D = x1 - x0; z0, z1 = shell or (rows[-1][0] - 4, rows[0][1] + 4)
    carcass(c, it, fr, y0, y1, D, z0, z1, body, df=th + 2)
    for k, (a, b) in enumerate(rows):
        def front(p, a=a, b=b):
            fr.box(p, y0 + margin, y1 - margin, 0, th, a, b, face_m or body)
            if pull: pull(p, fr, (y0 + y1) / 2.0, a, b)
        drawer(c, it, fr, y0 + margin, y1 - margin, a, b, None, D - 18, ('night', 'linen')[k % 2], d0=0.0, th=th, front=front, hb=min(110.0, (b - a) * .68), top=b - 8, inset=15)


# ---------------------------------------------------------------- for the exporter
def faces(L, p):
    """{material: [(outline, holes)]} of a part in the exporter's frame (y negated). Boxes one by one: no merging needed inside a cabinet."""
    out = {}
    for m, bs in p['boxes'].items():
        o = out.setdefault(m, [])
        for (x0, x1, y0, y1, z0, z1) in bs:
            y0, y1 = -y0, -y1
            for q in (((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)), ((x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)), ((x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)),
                      ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)), ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), ((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0))): o.append((q, []))
    r, f = L['item_faces'](dict(p, boxes={}, voids={}), None, None)
    for m, fs in f.items(): out.setdefault(m, []).extend((q[3], q[4]) for q in fs)
    return out


ROOMS = [  # (name, x0, x1, y0, y1): the first that holds the middle of the front
    ('Household shelter', -200, 1840, 6440, 8760), ('Service yard', 7862, 9400, 6900, 9400), ('Kitchen', 3960, 7862, 6690, 9400), ('Foyer', 1840, 3990, 6290, 8900), ('Common bathroom', 8760, 10860, 5040, 6900), ('Ensuite', 10880, 13200, 5040, 6900),
    ('Bedroom 3', 5560, 8480, 0, 3860), ('Bedroom 2', 8480, 11400, 0, 3860), ('Master bedroom', 11300, 14600, 0, 5040), ('Corridor', 8410, 11300, 3860, 5040), ('Dining', 5560, 8420, 3860, 6710), ('Living room', 0, 5560, 0, 6700)]
OWN_ROOMS = {'plan_a': [('Study', 5660, 8420, 5010, 6710)], 'plan_h': [('Study', 5660, 8420, 5010, 6710)], 'plan_b': [('Study', 0, 2300, 0, 3480)], 'plan_c': [('Study', 0, 2080, 4300, 6300)], 'plan_f': [('Study', 0, 2080, 4420, 6300)],
             'plan_g': [('Study', 0, 2080, 4390, 6300), ('Maid room', 0, 2080, 0, 4350)], 'plan_e': []}


def room(plan, x, y, name=''):
    if 'pantry' in name.lower() or 'coffee' in name.lower(): return 'Dining'
    for (n, x0, x1, y0, y1) in OWN_ROOMS.get(plan, []) + ROOMS:
        if x0 <= x <= x1 and y0 <= y <= y1: return n
    return 'Other'
