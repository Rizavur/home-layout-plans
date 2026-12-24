import os
# Shared building blocks for the layout plans (browser-viewer rebuild).
import math
class Ctx:
    pass

def _offset(pts, d):
    """Offset a closed polygon by d mm (d > 0 grows it, d < 0 shrinks it), mitred and clamped."""
    n = len(pts); ar = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sg = 1 if ar > 0 else -1; out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        def nrm(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1.0
            return (dy / L * sg, -dx / L * sg)
        n1, n2 = nrm(p0, p1), nrm(p1, p2); bx, by = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx, by)
        if bl < 1e-6: bx, by, bl = n1[0], n1[1], 1.0
        bx, by = bx / bl, by / bl; cosh = max(0.35, bx * n1[0] + by * n1[1])
        out.append((round(p1[0] + bx * d / cosh, 1), round(p1[1] + by * d / cosh, 1)))
    return out

def _dedupe(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 0.5: out.append(p)
    if len(out) > 2 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 0.5: out.pop()
    return out

CEIL = 'wave'      # false-ceiling concept: 'wave' (default) or the name of a ceil_<name>.py module
def pip(pt, poly):
    """Point-in-polygon test."""
    x, y = pt; ins = False; n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: ins = not ins
    return ins

def bbox(poly):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; return min(xs), max(xs), min(ys), max(ys)

def cove(c, raw, it, outer, hole, z0, z1, wall_gap=True):
    """Standard recessed cove: the dropped ceiling `outer` (underside z0) with one recess `hole` up to z1.
    Builds the 50 mm lip, hidden LED pocket, light wash on the recessed soffit and the shadow gap at the walls."""
    outer, hole = _dedupe(outer), _dedupe(hole)
    it.setdefault('_holes', []).append(hole)
    zl = z0 + 50
    raw(it, outer, hole, z0, zl, 'fceil', 'fceil')                    # lip (white edge, no glow)
    raw(it, outer, _offset(hole, 80), zl, z1, 'fceil', 'cove')        # glowing back face of the light pocket
    raw(it, _offset(hole, 60), _offset(hole, 25), zl, zl + 4, 'led', 'led')   # LED strip lying on the lip
    import ceilings as CL; CL.mats(c); w = 340.0 / CL.N                          # light wash on the soffit, fading smoothly
    for k in range(CL.N): raw(it, _offset(hole, 80 if k == 0 else -w * k), _offset(hole, -w * (k + 1)), z1 - 2.5, z1 - 1.5, 'gw%d' % (k + 1), 'gw%d' % (k + 1))
    if wall_gap: raw(it, outer, _offset(outer, -15), z0 - 2, z0, 'reveal', 'reveal')      # shadow gap line at the walls

def fceil_slab(c, _orig, it, outer, hole, z0, z1, m, mh):
    if m != 'fceil' or mh != 'cove' or not hole:
        return _orig(it, outer, hole, z0, z1, m, mh)
    n0 = len(it.get('_holes', []))
    if CEIL not in ('wave', 'plain'):
        import importlib
        importlib.import_module('ceil_' + CEIL).build(c, _orig, it, _dedupe(outer), _dedupe(hole), z0, z1)
    else:
        cove(c, _orig, it, outer, hole, z0, z1)
    # optional timber slats lining the recess (own layer, switched on/off in the viewer)
    wood_recess(c, it['name'], it.get('_holes', [])[n0:], z1)


def _clip(poly, axis, val, keep_above):
    """Clip a polygon to one side of the line x = val (axis 0) or y = val (axis 1)."""
    out = []
    inside = (lambda p: p[axis] >= val) if keep_above else (lambda p: p[axis] <= val)
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        if inside(b):
            if not inside(a): out.append(_cross(a, b, axis, val))
            out.append(b)
        elif inside(a): out.append(_cross(a, b, axis, val))
    return out

def _cross(a, b, axis, val):
    t = (val - a[axis]) / ((b[axis] - a[axis]) or 1e-9)
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def _area(poly):
    return abs(sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))) / 2

def wood_recess(c, name, holes, z1, slat=80, gap=15):
    """Timber slats (80 mm, 15 mm dark gaps) lining each ceiling recess, running along its long side."""
    if not holes: return
    it = c.item(name + '_Wood_Slats', 'Ceiling_Wood')
    for h in holes:
        inner = _offset(_dedupe(h), -30)
        if len(inner) < 3 or _area(inner) < 40000: continue
        c.PRZ(it, inner, z1 - 6, z1 - 4, 'charcoal')                        # dark backing seen through the gaps
        x0, x1, y0, y1 = bbox(inner)
        axis = 1 if (x1 - x0) >= (y1 - y0) else 0                          # slats run along the long side
        lo, hi = (y0, y1) if axis == 1 else (x0, x1)
        v = lo
        while v < hi:
            piece = _clip(_clip(inner, axis, v, True), axis, min(hi, v + slat), False)
            if len(piece) >= 3 and _area(piece) > 400: c.PRZ(it, _dedupe(piece), z1 - 14, z1 - 6, 'walnut')
            v += slat + gap

def trimless_downlights(c, it, pts, z):
    for (x, y) in pts:
        if any(pip((x, y), _offset(h, 110)) for h in it.get('_holes', [])): continue      # would hang in a recess
        c.CYL(it, x, y, 42, z - 2, z, 'reveal', 20); c.CYL(it, x, y, 34, z - 3, z - 2, 'lightw', 20)

STYLE = 'lux'      # furniture family: lux | japandi | scandi | midcentury | industrial | classic
def _sty(name):
    """Return the furniture builder `name` from style_<STYLE>.py, or None to use the default (lux) one."""
    if STYLE == 'lux': return None
    import importlib
    return getattr(importlib.import_module('style_' + STYLE), name, None)

def dining_pendant(c, it, x0, x1, yc):
    """Pendant over the dining table: spans x0..x1 at y=yc, hangs from the 2550 false ceiling, underside ~1645."""
    f = _sty('dining_pendant')
    if f: return f(c, it, x0, x1, yc)
    c.PRZ(it, c.RRECT(x0, x1, yc - 25, yc + 25, 25, 4), 1650, 1690, 'brass'); c.B(it, x0 + 20, x1 - 20, yc - 17, yc + 17, 1645, 1650, 'lightw')
    for x in (x0 + (x1 - x0) * 0.34, x0 + (x1 - x0) * 0.88):
        c.CYL(it, x, yc, 3, 1690, 2550, 'metal', 6)

def bedside_pendant(c, it, cx, cy):
    f = _sty('bedside_pendant')
    if f: return f(c, it, cx, cy)
    CYL = c.CYL
    CYL(it, cx, cy, 45, 2550, 2560, 'gold', 16); CYL(it, cx, cy, 4, 1330, 2550, 'metal', 8); CYL(it, cx, cy, 35, 1300, 1330, 'gold', 16)
    for (z0, z1, rr) in ((1100, 1130, 70), (1130, 1170, 105), (1170, 1240, 122), (1240, 1280, 105), (1280, 1300, 70)): CYL(it, cx, cy, rr, z0, z1, 'lightw', 20)


def _ring(cx, cy, z, r, n=20):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z) for k in range(n)]

def _frustum(it, cx, cy, z0, r0, z1, r1, m, n=20):
    _loft(it, _ring(cx, cy, z0, r0, n), _ring(cx, cy, z1, r1, n), m)

def bedside_sconce(c, it, wx, cy, side=-1, z=1250):
    """Wall-mounted bedside light. wx = wall face x, side = direction into the room (-1 = towards smaller x).
    The style follows the active furniture family."""
    CYL, B = c.CYL, c.B
    S = STYLE
    plate, armm = {'japandi': ('oak', 'oak'), 'scandi': ('white', 'oak'), 'midcentury': ('brass', 'brass'),
                   'industrial': ('blksteel', 'blksteel'), 'classic': ('brass', 'brass')}.get(S, ('gold', 'gold'))
    reach = 190; sx = wx + side * reach                         # shade centre x
    # wall plate (rounded, in the y-z plane)
    c.PR3(it, c.RRECT(-42, 42, -70, 70, 40, 5), (wx, cy, z + 120), (0, 1, 0), (0, 0, 1), (side, 0, 0), 0, 14, plate)
    # arm: horizontal rod out from the plate, then a short drop to the shade
    a0, a1 = sorted((wx + side * 14, sx)); B(it, a0, a1, cy - 6, cy + 6, z + 114, z + 126, armm)
    CYL(it, sx, cy, 6, z + 60, z + 126, armm, 8)
    if S == 'japandi':        # small paper cylinder lantern
        _frustum(it, sx, cy, z - 110, 62, z - 95, 74, 'paper'); _frustum(it, sx, cy, z - 95, 74, z + 35, 74, 'paper'); _frustum(it, sx, cy, z + 35, 74, z + 55, 60, 'paper')
        CYL(it, sx, cy, 30, z + 55, z + 62, 'oak', 12)
    elif S == 'scandi':       # white metal dome facing down
        _frustum(it, sx, cy, z - 70, 100, z - 20, 90, 'white'); _frustum(it, sx, cy, z - 20, 90, z + 30, 55, 'white'); _frustum(it, sx, cy, z + 30, 55, z + 60, 18, 'white')
        CYL(it, sx, cy, 92, z - 66, z - 62, 'lightw', 20)
    elif S == 'midcentury':   # opal globe with a brass cap
        for (z0, z1, r) in ((-95, -75, 45), (-75, -45, 78), (-45, 0, 92), (0, 30, 80), (30, 50, 52)): CYL(it, sx, cy, r, z + z0, z + z1, 'lightw', 18)
        CYL(it, sx, cy, 34, z + 50, z + 62, 'brass', 14)
    elif S == 'industrial':   # black metal cone shade
        _frustum(it, sx, cy, z - 80, 105, z + 30, 40, 'blksteel'); CYL(it, sx, cy, 40, z + 30, z + 62, 'blksteel', 14)
        CYL(it, sx, cy, 96, z - 76, z - 72, 'lightw', 20)
    elif S == 'classic':      # pleated empire fabric shade with brass trim
        _frustum(it, sx, cy, z - 90, 105, z + 40, 70, 'artbg', 28); CYL(it, sx, cy, 106, z - 94, z - 88, 'brass', 28)
        CYL(it, sx, cy, 98, z - 86, z - 82, 'lightw', 20); CYL(it, sx, cy, 18, z + 40, z + 62, 'brass', 10)
    else:                     # modern lux: opal cylinder with champagne-brass rings
        CYL(it, sx, cy, 62, z - 100, z + 50, 'lightw', 20); CYL(it, sx, cy, 66, z - 104, z - 96, 'gold', 20); CYL(it, sx, cy, 66, z + 46, z + 62, 'gold', 20)


def wall_aircon(c, it, face, wall, a0, a1, z0=2180):
    """Wall-mounted aircon. face = direction the unit blows ('-x', '+x', '-y', '+y'); wall = the wall-face coordinate; a0..a1 = span along the wall."""
    import appliances as A; A.aircon(c, it, face[1], wall, -1 if face[0] == '-' else 1, a0, a1, z0)

def bladeless_fan(c, it, x, y, tx, ty):
    """Free-standing bladeless tower fan (about 1.05 m tall) at (x, y), facing the point (tx, ty)."""
    dx, dy = tx - x, ty - y; L = math.hypot(dx, dy) or 1.0; dx, dy = dx / L, dy / L
    c.CYL(it, x, y, 120, 0, 70, 'charcoal', 28); c.CYL(it, x, y, 110, 70, 80, 'steel', 28)      # round base
    c.CYL(it, x, y, 52, 80, 270, 'white', 20)                                                     # motor body
    U, V, W = (-dy, dx, 0), (0, 0, 1), (dx, dy, 0)
    a, b, t, n = 95, 390, 32, 36                                                                    # loop: half-width, half-height, ring width
    O = (x - dx * 15, y - dy * 15, 270 + b)
    ring = lambda k, r: (r[0] * math.cos(2 * math.pi * k / n), r[1] * math.sin(2 * math.pi * k / n))
    for k in range(n):
        quad = [ring(k, (a, b)), ring(k + 1, (a, b)), ring(k + 1, (a - t, b - t)), ring(k, (a - t, b - t))]
        c.PR3(it, quad, O, U, V, W, 0, 60, 'white')
    c.CYL(it, x, y, 14, 262, 272, 'lightw', 10)                                                  # status light

def setup(L, LQ):
    c = Ctx()
    for k, v in L.items(): setattr(c, k, v)
    for k, v in LQ.items(): setattr(c, k, v)
    import appliances as A; c.nightstand = lambda it, x0, x1, y0, y1: A.nightstand(c, it, x0, x1, y0, y1); c.fan = lambda it, cx, cy, mz, ceil=2650, rb=650: A.fan(c, it, cx, cy, mz, ceil, rb)
    M = L['MATS']
    M['onyx'] = ('Onyx_Backlit_Honey', 238, 214, 168, 255)
    M['artm'] = ('Art_Marble_Gold_Vein', 232, 229, 223, 255)
    M['artw'] = ('Art_Abstract_Sand_Wash', 214, 196, 170, 255)
    M['power'] = ('Power_Point_White', 250, 250, 250, 255)
    M['pwrred'] = ('Switch_Neon_Red', 196, 52, 44, 255)
    M['pwrmark'] = ('Power_Point_Marker_Orange', 240, 120, 40, 255)
    M['trunk'] = ('Aircon_Trunking_Indicative', 120, 170, 230, 255)
    M['acoustic'] = ('Acoustic_Panel_Felt_Greige', 160, 152, 142, 255)
    M['wallk'] = ('Wall_Paint_White', 243, 243, 241, 255)
    M['pil1'] = ('Cushion_Linen_Taupe', 196, 182, 160, 255)
    M['matf'] = ('Foldable_Mattress_Fabric_Grey', 170, 174, 176, 255)
    M['pil2'] = ('Cushion_Velvet_Caramel', 132, 118, 104, 255)
    M['towel'] = ('Towel_Oat_Cotton', 226, 216, 198, 255)
    M['sculpt'] = ('Sculpture_Bronze', 140, 105, 70, 255)
    M['display'] = ('Monitor_Display_Blue_Grey', 46, 62, 86, 255)
    M['leather2'] = ('Leather_Cognac_Dining', 146, 132, 118, 255)
    M['boucle_g'] = ('Boucle_Sage_Green', 178, 168, 154, 255)
    M['mustard'] = ('Bedding_Mustard_Stripe', 198, 186, 168, 255)
    M['leather3'] = ('Leather_Cognac_Piping', 100, 90, 80, 255)
    M['glow1'] = ('Cove_Wash_Warm', 255, 238, 212, 255)
    M['glow2'] = ('Cove_Wash_Soft', 252, 246, 236, 255)
    M['reveal'] = ('Shadow_Gap_Reveal', 112, 110, 106, 255)
    _sl = c.SLABH; c.SLABH = lambda it, o, h, z0, z1, m, mh: fceil_slab(c, _sl, it, o, h, z0, z1, m, mh)
    c.downlights = lambda it, pts, z: trimless_downlights(c, it, pts, z)
    c.station = lambda it, face, cx, cy, D: station3(c, it, face, cx, cy, D)
    M['alu'] = ('Aluminium_Anodised_Silver', 190, 192, 196, 255)
    M['keycap'] = ('Keycap_PBT_Charcoal', 52, 53, 57, 255)
    M['rubber'] = ('Rubber_Black_Matt', 30, 30, 32, 255)
    M['mousepad'] = ('Desk_Mat_Felt_Grey', 92, 94, 97, 255)
    c.puff = lambda it, poly, z0, z1, m, crown=12, d=14: soft_slab(c, it, poly, z0, z1, m, max(crown, d) * 1.2, 3, False)
    c.chair2 = lambda it, face, cx, cy: (_sty('chair2') or office_chair)(c, it, face, cx, cy)
    M['blksteel'] = ('Black_Steel_Powdercoat', 34, 34, 36, 255)
    M['cane'] = ('Rattan_Cane_Natural', 206, 176, 128, 255)
    M['paper'] = ('Paper_Shade_Washi', 250, 244, 228, 255)
    M['oakd'] = ('Oak_Smoked_Mid', 150, 112, 76, 255)
    c.sofa2 = lambda *a, **k: (_sty('sofa') or sofa3)(c, *a, **k)
    _ns = c.nightstand
    c.nightstand = lambda it, x0, x1, y0, y1: (_sty('nightstand')(c, it, x0, x1, y0, y1) if _sty('nightstand') else _ns(it, x0, x1, y0, y1))
    return c

# ---------- small helpers ----------
def aircon2(c, it, axis, wall, s, a0, a1, z0=2300):
    import appliances as A; A.aircon(c, it, axis, wall, s, a0, a1, z0)

ART_FAMILIES = ('arch', 'forms', 'horizon', 'stones', 'curve')


def painting(c, it, axis, plane, side, a0, a1, z0, z1, mat='artm'):
    """Framed modern abstract on a wall: thin natural-oak frame, ivory canvas, a composition of layered shapes in sand,
    terracotta, sage and charcoal. axis='x' -> wall plane x=plane, canvas spans y a0..a1; side = direction into the room.
    Canvases on one wall share a family (a pair reads as a diptych); the one further along is mirrored."""
    B = c.B; M = c.MATS
    M.setdefault('art_sand', ('Art_Paint_Warm_Sand', 206, 184, 150, 255))
    M.setdefault('art_terra', ('Art_Paint_Terracotta', 176, 112, 84, 255))
    M.setdefault('art_sage', ('Art_Paint_Sage', 146, 156, 132, 255))
    M.setdefault('art_char', ('Art_Paint_Charcoal', 72, 68, 64, 255))
    M.setdefault('frameoak', ('Frame_Oak_Natural', 194, 158, 116, 255))
    t, f = 32, 18
    canvas = 'artbg' if mat in ('artm', 'artw') else mat
    p0, p1 = sorted([plane, plane + side * t]); q0, q1 = sorted([plane, plane + side * (t - 6)])
    if axis == 'x':
        bx = lambda u0, u1, zz0, zz1, m, pa=p0, pb=p1: B(it, pa, pb, u0, u1, zz0, zz1, m)
    else:
        bx = lambda u0, u1, zz0, zz1, m, pa=p0, pb=p1: B(it, u0, u1, pa, pb, zz0, zz1, m)
    bx(a0, a1, z0, z0 + f, 'frameoak'); bx(a0, a1, z1 - f, z1, 'frameoak')
    bx(a0, a0 + f, z0 + f, z1 - f, 'frameoak'); bx(a1 - f, a1, z0 + f, z1 - f, 'frameoak')
    bx(a0 + f, a1 - f, z0 + f, z1 - f, canvas, q0, q1)
    # composition, in canvas mm: u along the wall from the canvas edge, z up
    U0, U1, Z0, Z1 = a0 + f + 6, a1 - f - 6, z0 + f + 6, z1 - f - 6
    W, H = U1 - U0, Z1 - Z0
    fam = ART_FAMILIES[(int(round(plane / 50.0)) * 7 + (3 if axis == 'x' else 0) + (1 if side > 0 else 0)) % len(ART_FAMILIES)]
    mid = (a0 + a1) / 2.0
    flip = (mid % 2400) > 1200                                     # alternate panels mirror, so a pair reads as one piece
    face = plane + side * (t - 6)
    def shape(pts, m, layer):
        q = [((U1 - (x - U0)) if flip else x, z) for (x, z) in pts]
        if axis == 'x':
            c.PR3(it, q, (face, 0, 0), (0, 1, 0), (0, 0, 1), (side, 0, 0), layer * 1.5, layer * 1.5 + 1.5, m)
        else:
            c.PR3(it, q, (0, face, 0), (1, 0, 0), (0, 0, 1), (0, side, 0), layer * 1.5, layer * 1.5 + 1.5, m)
    def circle(cu, cz, r, m, layer, n=40, a_0=0.0, a_1=2 * math.pi):
        pts = [(cu + r * math.cos(a_0 + (a_1 - a_0) * k / n), cz + r * math.sin(a_0 + (a_1 - a_0) * k / n)) for k in range(n + (0 if a_1 - a_0 >= 2 * math.pi - 1e-6 else 1))]
        shape(pts, m, layer)
    def ellipse(cu, cz, rx, rz, m, layer, n=40):
        shape([(cu + rx * math.cos(2 * math.pi * k / n), cz + rz * math.sin(2 * math.pi * k / n)) for k in range(n)], m, layer)
    S = min(W, H)
    if fam == 'arch':
        aw = W * 0.42; ac = U0 + W * 0.40; ab = Z0 + H * 0.10; at = Z0 + H * 0.62
        shape([(ac - aw / 2, ab), (ac + aw / 2, ab), (ac + aw / 2, at)] + [(ac + aw / 2 * math.cos(math.pi * k / 24), at + aw / 2 * math.sin(math.pi * k / 24)) for k in range(1, 24)] + [(ac - aw / 2, at)], 'art_sand', 1)
        circle(U0 + W * 0.74, Z0 + H * 0.76, S * 0.09, 'art_terra', 2)
        shape([(U0 + W * 0.12, Z0 + H * 0.10), (U0 + W * 0.88, Z0 + H * 0.10), (U0 + W * 0.88, Z0 + H * 0.10 + 5), (U0 + W * 0.12, Z0 + H * 0.10 + 5)], 'art_char', 2)
    elif fam == 'forms':
        b1 = blob(U0 + W * 0.38, Z0 + H * 0.40, W * 0.26, H * 0.28, 0.4, 0.14, 48); shape(b1, 'art_sage', 1)
        b2 = blob(U0 + W * 0.62, Z0 + H * 0.62, W * 0.22, H * 0.24, 1.7, 0.12, 48); shape(b2, 'art_sand', 2)
        ellipse(U0 + W * 0.30, Z0 + H * 0.78, S * 0.06, S * 0.05, 'art_terra', 3)
    elif fam == 'horizon':
        shape([(U0, Z0), (U1, Z0), (U1, Z0 + H * 0.38), (U0, Z0 + H * 0.38)], 'art_sand', 1)
        shape([(U0, Z0 + H * 0.38), (U1, Z0 + H * 0.38), (U1, Z0 + H * 0.38 + 8), (U0, Z0 + H * 0.38 + 8)], 'art_terra', 2)
        circle(U0 + W * 0.64, Z0 + H * 0.38 + 8, S * 0.20, 'art_sage', 1, 30, 0.0, math.pi)
    elif fam == 'stones':
        cu = U0 + W * 0.5
        ellipse(cu, Z0 + H * 0.24, S * 0.30, S * 0.11, 'art_char', 1)
        ellipse(cu + S * 0.03, Z0 + H * 0.24 + S * 0.19, S * 0.22, S * 0.09, 'art_sand', 1)
        ellipse(cu - S * 0.02, Z0 + H * 0.24 + S * 0.34, S * 0.13, S * 0.07, 'art_terra', 1)
    else:   # 'curve': one broad brushed sweep and a dot
        cu, cz, r0, r1 = U0 + W * 0.30, Z0 + H * 0.18, S * 0.42, S * 0.50
        outer = [(cu + r1 * math.cos(math.radians(a)), cz + r1 * math.sin(math.radians(a))) for a in range(-5, 96, 5)]
        inner = [(cu + r0 * math.cos(math.radians(a)), cz + r0 * math.sin(math.radians(a))) for a in range(95, -6, -5)]
        shape(outer + inner, 'art_char', 1)
        circle(U0 + W * 0.72, Z0 + H * 0.70, S * 0.07, 'art_terra', 2)


def pillow(c, it, cx, cy, w, d, z0, h, m, along='y'):
    """Soft pillow: one smooth surface, flattened where it rests on the mattress, full at mid-height, rounded over the top.
    Footprint w (across the bed) x d, height h."""
    hw, hd = (d / 2.0, w / 2.0) if along == 'y' else (w / 2.0, d / 2.0)
    R = min(w, d) * 0.45
    prof = [(0.00, 0.30), (0.10, 0.08), (0.30, 0.0), (0.50, 0.03), (0.68, 0.14), (0.82, 0.32), (0.92, 0.55), (0.98, 0.80), (1.0, 0.97)]
    rings = []
    for (t, f) in prof:
        ins = R * f
        r = max(6.0, min(hw, hd) * 0.84 - ins * 0.6)
        poly = c.RRECT(cx - hw + ins, cx + hw - ins, cy - hd + ins, cy + hd - ins, min(r, min(hw, hd) - ins - 1), 6)
        rings.append([(q[0], q[1], z0 + h * t) for q in poly])
    sweep(it, rings, m)

def bed2(c, it, x0, x1, y0, y1, head, npil, deco=True):
    f = _sty('bed')
    if f and head in ('+x', '-x'): return f(c, it, x0, x1, y0, y1, head, npil, deco)
    if head in ('+x', '-x'): return bed3(c, it, x0, x1, y0, y1, head, npil, deco)
    """Bed with a simple low upholstered headboard and natural pillows. head: '+x','-x','+y','-y' = side of headboard."""
    B = c.B; RRECT = c.RRECT; PRZ = c.PRZ
    hb = 70
    if head in ('+x', '-x'):
        hx0, hx1 = (x1 - hb, x1) if head == '+x' else (x0, x0 + hb)
        bx0, bx1 = (x0, x1 - hb) if head == '+x' else (x0 + hb, x1)
        PRZ(it, RRECT(hx0, hx1, y0 - 20, y1 + 20, 30, 4), 0, 1050, 'headb')
        B(it, bx0 + 60, bx1 - 60, y0 + 60, y1 - 60, 0, 120, 'metal')
        PRZ(it, RRECT(bx0, bx1, y0, y1, 40, 4), 120, 330, 'headb')
        PRZ(it, RRECT(bx0 + 10, bx1 - 10, y0 + 12, y1 - 12, 60, 5), 330, 540, 'linen')
        L = bx1 - bx0
        if head == '+x':
            PRZ(it, RRECT(bx0 - 20, bx0 + L * 0.7, y0 - 20, y1 + 20, 30, 4), 400, 575, 'duvet'); PRZ(it, RRECT(bx0 + L * 0.06, bx0 + L * 0.3, y0 - 25, y1 + 25, 25, 4), 575, 600, 'throw')
            px = bx1 - 300; px2 = bx1 - 470
        else:
            PRZ(it, RRECT(bx1 - L * 0.7, bx1 + 20, y0 - 20, y1 + 20, 30, 4), 400, 575, 'duvet'); PRZ(it, RRECT(bx1 - L * 0.3, bx1 - L * 0.06, y0 - 25, y1 + 25, 25, 4), 575, 600, 'throw')
            px = bx0 + 300; px2 = bx0 + 470
        W = y1 - y0; pw = (W - 80) / float(npil)
        for i in range(npil):
            cy = y0 + 40 + pw * (i + 0.5)
            pillow(c, it, px, cy, pw - 40, 420, 540, 170, 'linen2', 'y')
            if deco: pillow(c, it, px2, cy, min(pw - 120, 450), 300, 555, 150, 'pil1' if i % 2 == 0 else 'pil2', 'y')
    else:
        import appliances as A
        hy0, hy1 = (y1 - hb, y1) if head == '+y' else (y0, y0 + hb)
        by0, by1 = (y0, y1 - hb) if head == '+y' else (y0 + hb, y1)
        PRZ(it, RRECT(x0 - 20, x1 + 20, hy0, hy1, 30, 4), 0, 1050, 'headb')
        B(it, x0 + 60, x1 - 60, by0 + 60, by1 - 60, 0, 120, 'metal')
        PRZ(it, RRECT(x0, x1, by0, by1, 40, 4), 120, 330, 'headb')
        PRZ(it, RRECT(x0 + 12, x1 - 12, by0 + 10, by1 - 10, 60, 5), 330, 540, 'linen')
        L = by1 - by0
        if head == '+y':
            A.bedding(it, by0, by1, x0, x1, 575, 318, .70, deco, swap=True); py = by1 - 300; py2 = by1 - 470
        else:
            A.bedding(it, by1, by0, x0, x1, 575, 318, .70, deco, swap=True); py = by0 + 300; py2 = by0 + 470
        W = x1 - x0; pw = (W - 80) / float(npil)
        for i in range(npil):
            cx = x0 + 40 + pw * (i + 0.5)
            sy = 1.0 if head == '+y' else -1.0; F = (0.0, -sy, 0.0); U = (-sy, 0.0, 0.0); hy = by1 if head == '+y' else by0
            cushion3d(c, it, (cx, hy - sy * 95, 735), U, _vec_tilt(F, 20), pw - 40, 430, 150, 'linen2', 0.5)
            cushion3d(c, it, (cx, hy - sy * 215, 712), U, _vec_tilt(F, 27), pw - 60, 400, 140, 'linen2', 0.5)
            if deco: cushion3d(c, it, (cx, hy - sy * 335, 690), U, _vec_tilt(F, 32), min(pw - 120, 430), 300, 120, 'pil1' if i % 2 == 0 else 'pil2', 0.5)

def sdesk(c, it, face, front, ca, W, D=585):
    """Standing desk (shown at sitting height 750). front = user edge coordinate; ca = centre along the wall."""
    T = c.LF(face, *( (front, ca) if face in ('+x', '-x') else (ca, front) ))
    c.puff(it, c.LP(T, c.RRECT(-W / 2.0, W / 2.0, 0, D, 18, 3)), 722, 750, 'oak', 3, 3)
    for u in (-W / 2.0 + 90, W / 2.0 - 90):
        c.PRZ(it, c.LP(T, c.RRECT(u - 35, u + 35, D / 2.0 - 30, D / 2.0 + 30, 8, 2)), 40, 705, 'metal')
        c.PRZ(it, c.LP(T, c.RRECT(u - 26, u + 26, D / 2.0 - 22, D / 2.0 + 22, 6, 2)), 300, 706, 'steel')
        c.PRZ(it, c.LP(T, c.RRECT(u - 35, u + 35, 30, D - 30, 14, 3)), 0, 40, 'metal')
    c.PRZ(it, c.LP(T, c.RRECT(-W / 2.0 + 90, W / 2.0 - 90, D / 2.0 - 30, D / 2.0 + 30, 6, 2)), 690, 722, 'metal')
    p = T(W / 2.0 - 160, 80); c.B(it, p[0] - 30, p[0] + 30, p[1] - 30, p[1] + 30, 750, 756, 'charcoal')

def floor_lamp(c, it, x, y):
    f = _sty('floor_lamp')
    if f: return f(c, it, x, y)
    # oak tripod with a linen drum shade
    c.MATS.setdefault('frameoak', ('Frame_Oak_Natural', 194, 158, 116, 255))
    for k in range(3):
        a = 2 * math.pi * k / 3.0 + 0.5
        tube(it, [(x + 260 * math.cos(a), y + 260 * math.sin(a), 0), (x + 30 * math.cos(a), y + 30 * math.sin(a), 1150)], 14, 'frameoak', 10, 11)
    c.CYL(it, x, y, 14, 1150, 1420, 'frameoak', 10)
    c.CYL(it, x, y, 230, 1400, 1720, 'artbg', 36); c.CYL(it, x, y, 214, 1396, 1400, 'lightw', 30)

def lounge_chair(c, it, cx, cy, face_deg, body='cush', base='walnut'):
    """Low curved lounge chair; face_deg = direction the sitter faces (plan degrees, 0=+x, 90=+y)."""
    f = _sty('lounge_chair')
    if f: return f(c, it, cx, cy, face_deg, body, base)
    a = math.radians(face_deg)
    fx, fy = math.cos(a), math.sin(a)
    for k in range(4):
        ang = a + math.pi / 4 + k * math.pi / 2
        c.CYL(it, cx + 260 * math.cos(ang), cy + 260 * math.sin(ang), 18, 0, 120, 'gold', 10)
    seat = [(cx + 380 * math.cos(2 * math.pi * k / 28), cy + 380 * math.sin(2 * math.pi * k / 28)) for k in range(28)]
    c.PRZ(it, seat, 120, 300, base); c.puff(it, seat, 300, 430, body, 16, 14)
    th = math.degrees(a) + 180
    bc = (cx - fx * 40, cy - fy * 40)
    outer = c.ARC(bc[0], bc[1], 420, th - 95, th + 95, 18); inner = c.ARC(bc[0], bc[1], 300, th + 95, th - 95, 18)
    c.PRZ(it, outer + inner, 300, 760, body)
    o2 = c.ARC(bc[0], bc[1], 420, th - 70, th + 70, 14); i2 = c.ARC(bc[0], bc[1], 320, th + 70, th - 70, 14)
    c.PRZ(it, o2 + i2, 760, 800, body)

def power_point(c, it, axis, plane, side, a, z, data=False):
    B = c.B
    if axis == 'x':
        x0, x1 = sorted([plane, plane + side * 10]); x2, x3 = sorted([plane + side * 10, plane + side * 14])
        B(it, x0, x1, a - 43, a + 43, z - 43, z + 43, 'power'); B(it, x2, x3, a - 18, a + 18, z - 18, z + 18, 'pwrmark')
        if data: B(it, x0, x1, a + 50, a + 136, z - 43, z + 43, 'power'); B(it, x2, x3, a + 80, a + 106, z - 13, z + 13, 'trunk')
    elif axis == 'y':
        y0, y1 = sorted([plane, plane + side * 10]); y2, y3 = sorted([plane + side * 10, plane + side * 14])
        B(it, a - 43, a + 43, y0, y1, z - 43, z + 43, 'power'); B(it, a - 18, a + 18, y2, y3, z - 18, z + 18, 'pwrmark')
        if data: B(it, a + 50, a + 136, y0, y1, z - 43, z + 43, 'power'); B(it, a + 80, a + 106, y2, y3, z - 13, z + 13, 'trunk')
    else:  # floor box at (plane, a)
        B(it, plane - 60, plane + 60, a - 60, a + 60, 0, 6, 'steel'); B(it, plane - 20, plane + 20, a - 20, a + 20, 6, 9, 'pwrmark')

def trunking(c, it, pts, z=2570):
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        if x0 == x1: c.B(it, x0 - 45, x0 + 45, min(y0, y1) - 45, max(y0, y1) + 45, z, z + 60, 'trunk')
        else: c.B(it, min(x0, x1) - 45, max(x0, x1) + 45, y0 - 45, y0 + 45, z, z + 60, 'trunk')

def bifold(c, it, x0, x1, yc, z0, z1, n, state, stack_end='+x', glass='glass'):
    """Bi-fold glass partition along x at y=yc. state 'closed' = drawn across; 'open' = folded stack at one end."""
    B = c.B
    w = (x1 - x0) / float(n); t = 22; fr = 28
    if state == 'closed':
        for i in range(n):
            a = x0 + i * w + (1 if i else 0); b = x0 + (i + 1) * w   # 1 mm joints: each panel stays its own piece
            B(it, a, b, yc - t / 2, yc + t / 2, z0, z0 + fr, 'metal'); B(it, a, b, yc - t / 2, yc + t / 2, z1 - fr, z1, 'metal')
            B(it, a, a + fr, yc - t / 2, yc + t / 2, z0 + fr, z1 - fr, 'metal'); B(it, b - fr, b, yc - t / 2, yc + t / 2, z0 + fr, z1 - fr, 'metal')
            B(it, a + fr, b - fr, yc - 4, yc + 4, z0 + fr, z1 - fr, glass)
            hz = (z0 + z1) / 2.0
            if i % 2 == 1: B(it, a + 6, a + 20, yc + t / 2, yc + t / 2 + 25, hz - 120, hz + 120, 'gold')
    else:
        for i in range(n):
            xx = (x1 - 10 - i * (t + 8)) if stack_end == '+x' else (x0 + 10 + i * (t + 8))
            a, b = sorted([xx, xx - t if stack_end == '+x' else xx + t])
            y0, y1 = yc - t / 2, yc - t / 2 + w - 10
            B(it, a, b, y0, y1, z0, z0 + fr, 'metal'); B(it, a, b, y0, y1, z1 - fr, z1, 'metal')
            B(it, a, b, y0, y0 + fr, z0 + fr, z1 - fr, 'metal'); B(it, a, b, y1 - fr, y1, z0 + fr, z1 - fr, 'metal')
            B(it, a + 7, b - 7, y0 + fr, y1 - fr, z0 + fr, z1 - fr, glass)

def blob(cx, cy, a, b, ph, amp, n=48):
    return [(cx + a * (1 + amp * (0.6 * math.sin(2 * (2 * math.pi * k / n) + ph) + 0.4 * math.sin(3 * (2 * math.pi * k / n) + 2 * ph))) * math.cos(2 * math.pi * k / n),
             cy + b * (1 + amp * (0.6 * math.sin(2 * (2 * math.pi * k / n) + ph) + 0.4 * math.sin(3 * (2 * math.pi * k / n) + 2 * ph))) * math.sin(2 * math.pi * k / n)) for k in range(n)]

def ppebble(c, it, cx, cy, a, b, ph, ztop, mtop, mbase, fl=True):
    f = _sty('coffee_table')
    if f: return f(c, it, cx, cy, a, b, ztop)
    top = blob(cx, cy, a, b, ph, 0.08, 56)
    c.PRZ(it, top, ztop - 38, ztop, mtop); c.PRZ(it, c.inset(top, 8), ztop - 42, ztop - 38, 'gold')
    base = blob(cx, cy, a * 0.62, b * 0.62, ph, 0.08, 40); c.PRZ(it, base, 0, ztop - 42, mbase)
    if fl:
        for (x, y) in base: c.CYL(it, x, y, 16, 0, ztop - 42, mbase + '2', 8)

def rbox(c, it, cx, cy, L, T, ang, z0, z1, m, du=0.0, dv=0.0):
    """Box rotated in plan: length L along angle ang (deg), thickness T, offset du (along) / dv (across) from centre."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    ox, oy = cx + ux * du + vx * dv, cy + uy * du + vy * dv
    pts = [(ox + ux * su * L / 2 + vx * sv * T / 2, oy + uy * su * L / 2 + vy * sv * T / 2) for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    c.PRZ(it, pts, z0, z1, m)

def wallbed_folded(c, it, x0, x1, y0, y1):
    B = c.B
    B(it, x0, x1, y0, y1, 0, 60, 'charcoal'); B(it, x0 + 20, x1, y0, y0 + 20, 60, 2170, 'greige'); B(it, x0 + 20, x1, y1 - 20, y1, 60, 2170, 'greige')
    B(it, x0 + 20, x1, y0, y1, 2150, 2170, 'greige'); B(it, x0, x0 + 22, y0 + 3, y1 - 3, 60, 2147, 'greige')
    B(it, x0 - 4, x0, y0 + 60, y1 - 60, 1150, 1170, 'gold')
    for z in (700, 1400): B(it, x0 - 2, x0, y0 + 20, y1 - 20, z, z + 3, 'charcoal')
    wallbed_top(c, it, x0, x1, y0, y1)

def wallbed_top(c, it, x0, x1, y0, y1):
    """Push-to-open cabinet above the wall bed up to the ceiling, so the bed reads as built-in joinery."""
    B = c.B
    B(it, x0 + 20, x1, y0, y1, 2170, 2650, 'greige')
    B(it, x0 - 2, x0 + 20, y0 + 3, y1 - 3, 2175, 2645, 'greige')
    B(it, x0 - 4, x0 - 2, (y0 + y1) / 2 - 1.5, (y0 + y1) / 2 + 1.5, 2175, 2645, 'charcoal')     # door split
    B(it, x0 - 4, x0 - 2, y0 + 3, y1 - 3, 2170, 2174, 'charcoal')                                # shadow line over the bed

def wallbed_down(c, it, x0, x1, y0, y1, foot):
    B, PRZ, RRECT = c.B, c.PRZ, c.RRECT
    B(it, x0, x1, y0, y1, 0, 60, 'charcoal'); B(it, x0 + 20, x1, y0, y0 + 20, 60, 2170, 'greige'); B(it, x0 + 20, x1, y1 - 20, y1, 60, 2170, 'greige')
    B(it, x0 + 20, x1, y0, y1, 2150, 2170, 'greige'); B(it, x1 - 20, x1, y0 + 20, y1 - 20, 60, 2150, 'greige')
    wallbed_top(c, it, x0, x1, y0, y1)
    B(it, foot, x0 + 40, y0 + 25, y1 - 25, 330, 352, 'greige')        # fold-down panel (underside of bed)
    B(it, foot, foot + 40, y0 + 60, y1 - 60, 0, 330, 'metal')         # fold-out legs
    soft_slab(c, it, RRECT(foot + 10, x0 + 30, y0 + 40, y1 - 40, 60, 5), 352, 560, 'linen', 40, 3)
    dx1 = foot + (x0 - foot) * 0.7
    import appliances as A; A.bedding(it, foot + 10, x0, y0 + 40, y1 - 40, 588, 330, .72, False)
    cushion3d(c, it, (x0 - 170, (y0 + y1) / 2.0, 760), (0.0, -1.0, 0.0), _vec_tilt((-1.0, 0.0, 0.0), 26), (y1 - y0) - 260, 460, 160, 'linen2', 0.5)


def station2(c, it, face, cx, cy, D):
    """Workstation: monitor screen faces the user (user sits at v<0 looking along the face direction)."""
    T = c.LF(face, cx, cy)
    f = {'+x': (1.0, 0.0, 0.0), '-x': (-1.0, 0.0, 0.0), '+y': (0.0, 1.0, 0.0), '-y': (0.0, -1.0, 0.0)}[face]
    Rv = (-f[1], f[0], 0.0)
    sv = D - 150                                  # screen plane (front face, towards the user)
    c.PRZ(it, c.LP(T, c.RRECT(-120, 120, sv - 60, sv + 110, 50, 5)), 750, 760, 'metal')          # foot
    c.PRZ(it, c.LP(T, c.RRECT(-22, 22, sv + 45, sv + 75, 10, 3)), 760, 1060, 'metal')            # neck BEHIND the screen
    o = T(0, sv)
    c.PR3(it, c.RRECT(-312, 312, 900, 1265, 14, 4), (o[0], o[1], 0), Rv, (0.0, 0.0, 1.0), f, 0, 16, 'screen')       # bezel/body
    c.PR3(it, c.RRECT(-300, 300, 912, 1253, 10, 4), (o[0], o[1], 0), Rv, (0.0, 0.0, 1.0), f, -2, 0, 'display')      # lit display face
    c.PR3(it, c.RRECT(-140, 140, 960, 1180, 40, 4), (o[0], o[1], 0), Rv, (0.0, 0.0, 1.0), f, 16, 45, 'charcoal')    # back housing
    c.puff(it, c.LP(T, c.RRECT(-215, 215, 150, 285, 14, 3)), 750, 772, 'kbd', 4, 6)
    c.PRZ(it, c.LP(T, c.RRECT(260, 430, 120, 330, 18, 3)), 750, 752, 'charcoal')
    m0 = c.ELL(345, 220, 32, 56, 20); m1 = c.ELL(345, 216, 28, 48, 20)
    c.PRZ(it, c.LP(T, m0), 752, 766, 'mouse'); c.PRZ(it, c.LP(T, m1), 766, 778, 'mouse')
    p = T(-420, 250); c.CYL(it, p[0], p[1], 40, 750, 850, 'ceramic', 16)

# ======================= realism upgrade =======================
def sweep(it, rings, m, cap0=True, cap1=True):
    """Smooth surface through a list of rings (3D point lists of equal length): shaded smoothly, capped at the ends."""
    it['prisms'].append((4, (rings, cap0, cap1), 0, 0, m))

def soft_slab(c, it, poly, z0, z1, m, r=40, n=3, bottom=True):
    """Upholstered / eased slab: one smooth surface with a rounded (quarter-circle) top edge and optionally bottom edge."""
    r = min(r, (z1 - z0) / 2.0 - 0.5 if bottom else (z1 - z0) - 0.5)
    if r < 3: c.PRZ(it, poly, z0, z1, m); return
    N = max(4, n + 2)                                   # ~15-22 deg steps: smooth after normal smoothing
    zb = z0 + (r if bottom else 0); zt = z1 - r
    rings = []
    def ring(ins, z):
        p = _offset(poly, -ins) if ins > 0.3 else poly
        rings.append([(x, y, z) for (x, y) in p])
    if bottom:
        for k in range(N + 1):
            a = (k / float(N)) * math.pi / 2
            ring(r * (1 - math.sin(a)), zb - r * math.cos(a))
    else:
        ring(0, z0)
    if zt - zb > 0.5: ring(0, zt)
    for k in range(1, N + 1):
        a = (k / float(N)) * math.pi / 2
        ring(r * (1 - math.cos(a)), zt + r * math.sin(a))
    sweep(it, rings, m)

def smooth_puff(poly, z0, z1, m, crown=12, d=14, it=None, c=None):
    soft_slab(c, it, poly, z0, z1, m, max(crown, d) * 1.2, 3, False)

def _pillow_outline(w, h, pinch, n_edge=8, corner=0.10):
    """Square-ish outline with gently concave sides and softly pinched corners (local u,v)."""
    pts = []
    hw, hh = w / 2.0, h / 2.0
    rc = min(w, h) * corner
    corners = [(hw, -hh), (hw, hh), (-hw, hh), (-hw, -hh)]
    for i in range(4):
        (ax, ay), (bx, by) = corners[i], corners[(i + 1) % 4]
        L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = -uy, ux                         # inward normal (outline is counter-clockwise)
        for k in range(n_edge):
            t = k / float(n_edge)
            d = rc + (L - 2 * rc) * t if k else rc * 0.55
            px, py = ax + ux * d, ay + uy * d
            sag = pinch * min(w, h) * math.sin(math.pi * max(0.0, min(1.0, (d - rc) / max(1.0, L - 2 * rc))))
            pts.append((px + nx * sag, py + ny * sag))
    return pts

def cushion3d(c, it, O, U, V, w, h, t, m, crown=0.5, pinch=None):
    """Stuffed cushion lofted as smooth curved surfaces: full in the middle, thin at the seam."""
    W = (U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0])
    if pinch is None: pinch = 0.06 if abs(w - h) < 0.25 * max(w, h) else 0.035
    base = _pillow_outline(w, h, pinch)
    def P3(u, v, tt):
        return (O[0] + u * U[0] + v * V[0] + tt * W[0], O[1] + u * U[1] + v * V[1] + tt * W[1], O[2] + u * U[2] + v * V[2] + tt * W[2])
    N = 6
    rings = []
    for k in range(N + 1):
        th = (k / float(N)) * math.radians(82)
        sc = math.cos(th) ** (0.55 + 0.6 * (1 - crown))       # outline scale
        tt = (t / 2.0) * math.sin(th)                          # height above the seam
        rings.append((sc, tt))
    R = []
    for k in range(N, -1, -1):
        s0, t0 = rings[k]; R.append([P3(u * s0, v * s0, -t0) for (u, v) in base])
    for k in range(1, N + 1):
        s0, t0 = rings[k]; R.append([P3(u * s0, v * s0, t0) for (u, v) in base])
    sweep(it, R, m)
    # seam piping
    lo = [P3(u * 1.004, v * 1.004, -4) for (u, v) in base]; hi = [P3(u * 1.004, v * 1.004, 4) for (u, v) in base]
    it['prisms'].append((3, (lo, hi), 0, 0, m))

def _vec_tilt(f, ang):
    """unit 'up' vector tilted backwards (away from facing direction f) by ang degrees"""
    s, co = math.sin(math.radians(ang)), math.cos(math.radians(ang))
    return (-f[0] * s, -f[1] * s, co)

def sofa3(c, it, face, cx, cy, W, D, nseat, armL=True, armR=True, chaise=None, body='sofa', cush='sofa2', pil=('art2', 'rug1')):
    T = c.LF(face, cx, cy)
    fv = {'+x': (1.0, 0.0), '-x': (-1.0, 0.0), '+y': (0.0, 1.0), '-y': (0.0, -1.0)}[face]
    Rv = (-fv[1], fv[0], 0.0); F = (fv[0], fv[1], 0.0)
    u0 = -W / 2.0; u1 = W / 2.0; arm = 160; back = 200
    for (u, v) in ((u0 + 70, -70), (u1 - 70, -70), (u0 + 70, -D + 70), (u1 - 70, -D + 70)):
        p = T(u, v); c.CYL(it, p[0], p[1], 20, 30, 120, 'walnut', 12); c.CYL(it, p[0], p[1], 14, 0, 30, 'walnut', 12)
    soft_slab(c, it, c.LP(T, c.RRECT(u0 + 10, u1 - 10, -D + 10, -10, 40, 5)), 120, 370, body, 25, 2)
    soft_slab(c, it, c.LP(T, c.RRECT(u0, u1, -D, -D + back, 60, 5)), 330, 780, body, 70, 3, False)
    s0, s1 = u0, u1
    if armL: soft_slab(c, it, c.LP(T, c.RRECT(u0, u0 + arm, -D, 0, 60, 5)), 330, 650, body, 70, 3, False); s0 = u0 + arm
    if armR: soft_slab(c, it, c.LP(T, c.RRECT(u1 - arm, u1, -D, 0, 60, 5)), 330, 650, body, 70, 3, False); s1 = u1 - arm
    L = (s1 - s0) / float(nseat)
    for i in range(nseat):
        a = s0 + i * L
        soft_slab(c, it, c.LP(T, c.RRECT(a + 5, a + L - 5, -D + back + 5, -5, 70, 5)), 370, 530, cush, 55, 3)
        # back cushion, leaning back ~12 deg
        o = T(a + L / 2.0, -D + back + 95)
        cushion3d(c, it, (o[0], o[1], 720), Rv, _vec_tilt(F, 12), L - 14, 400, 190, cush, 0.35, 0.015)
    if chaise is not None:
        c0, c1, Lc = chaise
        soft_slab(c, it, c.LP(T, c.RRECT(c0, c1, -40, Lc, 40, 5)), 120, 370, body, 25, 2)
        soft_slab(c, it, c.LP(T, c.RRECT(c0 + 5, c1 - 5, -30, Lc - 5, 70, 5)), 370, 530, cush, 55, 3)
        for (u, v) in ((c0 + 70, Lc - 70), (c1 - 70, Lc - 70)):
            p = T(u, v); c.CYL(it, p[0], p[1], 20, 30, 120, 'walnut', 12); c.CYL(it, p[0], p[1], 14, 0, 30, 'walnut', 12)
        PRZ = c.PRZ
        # a soft folded throw near the chaise end: two folds, rounded edges (not a flat board)
        soft_slab(c, it, c.LP(T, c.RRECT(c0 + 90, c1 - 160, Lc - 520, Lc - 220, 60, 5)), 525, 568, 'throw', 30, 3)
        soft_slab(c, it, c.LP(T, c.RRECT(c0 + 110, c1 - 190, Lc - 500, Lc - 250, 55, 5)), 566, 600, 'throw', 26, 3)
    # throw pillows leaning on the back cushions
    spots = ((s0 + 260, 470, pil[0], 8), (s1 - 260, 470, pil[0], -8), (s0 + 560, 400, pil[1], 4)) if (s1 - s0) > 1300 else (((s0 + s1) / 2.0, 450, pil[0], 0),)
    for (uc, sz, m, rot) in spots:
        if uc > s1 - 200 or uc < s0 + 200: continue
        o = T(uc, -D + back + 260)
        cushion3d(c, it, (o[0], o[1], 530 + sz / 2.0 - 30), Rv, _vec_tilt(F, 18), sz, sz, 150, m, 0.55)

def headboard_tufted(c, it, axis, x0, x1, y0, y1, z1, m='headb'):
    """Channel-tufted headboard: vertical rounded channels."""
    if axis == 'x':      # headboard thin in x, spans y
        n = max(4, int((y1 - y0) / 150)); w = (y1 - y0) / float(n)
        c.B(it, x0, x1, y0, y1, 0, z1 - 30, m)
        for i in range(n):
            ya = y0 + i * w
            soft_slab(c, it, c.RRECT(x0 - 5, x1 + 5, ya + 6, ya + w - 6, 40, 4), 250, z1, m, 40, 2, True) if False else None
            c.CYLY  # noqa
        for i in range(n):
            ya = y0 + i * w + w / 2.0
            xc = x1 if (x1 - x0) > 0 else x0
        return
    else:
        c.B(it, x0, x1, y0, y1, 0, z1 - 30, m)

def channel_headboard(c, it, plane_x, side, ya, yb, z0, z1, depth=70, m='headb'):
    """Channel tufting for a headboard on a wall at x=plane_x, protruding towards 'side' (+1/-1), spanning y ya..yb."""
    n = max(4, int(round((yb - ya) / 160.0))); w = (yb - ya) / float(n)
    xb0, xb1 = sorted([plane_x, plane_x + side * (depth - 30)])
    c.B(it, xb0, xb1, ya, yb, z0, z1, m)
    for i in range(n):
        y0 = ya + i * w + 4; y1 = ya + (i + 1) * w - 4
        prof = [(y0 + (y1 - y0) * (0.5 + 0.5 * math.cos(math.pi * k / 8.0)), 30 * math.sin(math.pi * k / 8.0)) for k in range(9)]
        pts = [(plane_x + side * (depth - 30 + d), y) for (y, d) in prof]
        pts = pts + [(plane_x + side * (depth - 31), y0)]
        c.PRZ(it, pts, z0 + 20, z1 - 20, m)
    c.PRZ(it, [(xb0, ya), (xb1 + (side > 0) * 30, ya), (xb1 + (side > 0) * 30, yb), (xb0, yb)] if side > 0 else [(xb0 - 30, ya), (xb1, ya), (xb1, yb), (xb0 - 30, yb)], z1 - 20, z1, m)

def bed3(c, it, x0, x1, y0, y1, head, npil, deco=True):
    """Realistic bed: tufted headboard, upholstered base, soft mattress, draped duvet, leaning pillows. head '+x' or '-x'."""
    B, PRZ, RRECT = c.B, c.PRZ, c.RRECT
    s = 1 if head == '+x' else -1                # direction towards the headboard
    hbx = x1 if s > 0 else x0                    # headboard (wall side) x
    bx0, bx1 = (x0, x1 - 70) if s > 0 else (x0 + 70, x1)
    channel_headboard(c, it, hbx, -s, y0 - 30, y1 + 30, 0, 1150, 70, 'headb')
    for (xx, yy) in ((bx0 + 80, y0 + 80), (bx0 + 80, y1 - 80), (bx1 - 80, y0 + 80), (bx1 - 80, y1 - 80)):
        c.CYL(it, xx, yy, 22, 0, 110, 'walnut', 12)
    soft_slab(c, it, RRECT(bx0, bx1, y0, y1, 50, 5), 110, 330, 'headb', 30, 2)
    soft_slab(c, it, RRECT(bx0 + 15, bx1 - 15, y0 + 15, y1 - 15, 70, 5), 330, 560, 'linen', 45, 3)
    L = bx1 - bx0
    # quilt over the foot 72%, folded back at the head end, and a throw across the foot
    import appliances as A
    foot, inn = (bx0, 1) if s > 0 else (bx1, -1)
    sd = (x0 + y0) % 7
    A.drape(it, foot, foot + inn * L * 0.72, y0, y1, 588, 318, 'duvet', sd)
    A.drape(it, foot + inn * (L * 0.72 - 210), foot + inn * (L * 0.72 + 6), y0, y1, 598, 420, 'linen2', sd, 32, 7, False, 24)
    A.drape(it, foot + inn * 130, foot + inn * 560, y0, y1, 596, 372, 'throw', sd, 33, 7, False, 14)
    # pillows leaning on the headboard
    F = (-s, 0.0, 0.0); U = (0.0, 1.0, 0.0)
    if s < 0: U = (0.0, -1.0, 0.0)
    W = y1 - y0; pw = (W - 60) / float(npil)
    for i in range(npil):
        yc = y0 + 30 + pw * (i + 0.5)
        cushion3d(c, it, (hbx - s * 230, yc, 760), U, _vec_tilt(F, 28), pw - 30, 500, 170, 'linen2', 0.5)
        cushion3d(c, it, (hbx - s * 330, yc, 730), U, _vec_tilt(F, 22), pw - 50, 480, 160, 'linen2', 0.5)
        if deco:
            cushion3d(c, it, (hbx - s * 440, yc, 740), U, _vec_tilt(F, 16), min(pw - 160, 440), 400, 140, 'pil1' if i % 2 == 0 else 'pil2', 0.55)

def keyboard(c, it, T):
    """Low-profile keyboard with key grid (T = local frame, user at v<0 side)."""
    c.puff(it, c.LP(T, c.RRECT(-218, 218, 150, 288, 10, 3)), 750, 762, 'kbd', 2, 3)
    rows = [(160, 14), (183, 14), (206, 13), (229, 12), (252, 11)]
    for (j, (v, n)) in enumerate(rows):
        kw = (420 - 4 * (n - 1)) / float(n) if j else 26
        u = -210
        for k in range(n):
            w = kw if j else 26
            c.PRZ(it, c.LP(T, c.RRECT(u, u + w - 2, v, v + 19, 3, 2)), 762, 769, 'charcoal'); u += w + 2
    # space-bar row (nearest the user)
    c.PRZ(it, c.LP(T, c.RRECT(-210, -140, 272, 284, 3, 2)), 762, 768, 'charcoal'); c.PRZ(it, c.LP(T, c.RRECT(-130, 90, 266, 284, 3, 2)), 762, 768, 'charcoal')
    c.PRZ(it, c.LP(T, c.RRECT(100, 210, 266, 284, 3, 2)), 762, 768, 'charcoal')

def mouse(c, it, T):
    c.PRZ(it, c.LP(T, c.RRECT(240, 395, 115, 335, 20, 4)), 750, 753, 'charcoal')      # mouse pad
    for (z0, z1, a, b) in ((753, 760, 31, 55), (760, 768, 30, 53), (768, 776, 27, 48), (776, 782, 22, 40), (782, 786, 14, 28)):
        c.PRZ(it, c.LP(T, c.ELL(318, 228 - (b - 55) * 0.3, a, b, 22)), z0, z1, 'mouse')
    c.PRZ(it, c.LP(T, c.RRECT(316, 320, 175, 205, 1, 1)), 781, 787, 'charcoal')     # button split / wheel

def station3(c, it, face, cx, cy, D):
    T = c.LF(face, cx, cy)
    f = {'+x': (1.0, 0.0, 0.0), '-x': (-1.0, 0.0, 0.0), '+y': (0.0, 1.0, 0.0), '-y': (0.0, -1.0, 0.0)}[face]
    Rv = (-f[1], f[0], 0.0)
    sv = D - 150
    monitor2(c, it, T, f, Rv, sv)
    keyboard2(c, it, T); mouse2(c, it, T)
    desk_lamp(c, it, T, -430, D - 110)      # task light: the second lighting layer at every desk
    # mug (left of the keyboard, on a coaster) and a notebook – all within the narrowest (850 mm) desk
    p = T(-300, 215)
    c.CYL(it, p[0], p[1], 48, 750, 754, 'walnut', 18); c.CYL(it, p[0], p[1], 38, 754, 850, 'ceramic', 18); c.CYL(it, p[0], p[1], 32, 846, 851, 'walnut', 14)
    hp = T(-300 - 50, 215); c.CYL(it, hp[0], hp[1], 12, 780, 825, 'ceramic', 8)
    c.PRZ(it, c.LP(T, c.RRECT(-395, -240, 315, 390, 4, 2)), 750, 760, 'artbg')

# ---------------- dining ----------------
def _loft(it, lo, hi, m):
    it['prisms'].append((3, (lo, hi), 0, 0, m))

def dining_table(c, it, x0, x1, y0, y1):
    """Marble top with eased edge on a recessed walnut frame and two sculpted trestle legs with brass shoes."""
    RRECT = c.RRECT
    soft_slab(c, it, RRECT(x0, x1, y0, y1, 30, 4), 725, 758, 'marble', 9, 2)
    c.PRZ(it, RRECT(x0 + 90, x1 - 90, y0 + 90, y1 - 90, 20, 3), 700, 725, 'walnut')
    W = y1 - y0; ym = (y0 + y1) / 2.0
    for xl in (x0 + 260, x1 - 260):
        # tapered trestle: wide foot, narrow neck, flaring top
        def ring(z, hx, hy): return [(xl - hx, ym - hy, z), (xl + hx, ym - hy, z), (xl + hx, ym + hy, z), (xl - hx, ym + hy, z)]
        hy_base = W / 2.0 - 110
        _loft(it, ring(0, 50, hy_base), ring(18, 50, hy_base), 'gold')
        _loft(it, ring(18, 45, hy_base - 10), ring(90, 40, hy_base - 40), 'walnut')
        _loft(it, ring(90, 40, hy_base - 40), ring(420, 32, 110), 'walnut')
        _loft(it, ring(420, 32, 110), ring(700, 40, hy_base - 20), 'walnut')
    c.PRZ(it, RRECT(x0 + 260, x1 - 260, ym - 30, ym + 30, 10, 2), 600, 640, 'walnut')      # stretcher

def place_setting(c, it, px, py):
    c.CYL(it, px, py, 170, 758, 761, 'rug2', 28)                 # woven placemat
    c.CYL(it, px, py, 130, 761, 768, 'ceramic', 28); c.CYL(it, px, py, 95, 768, 770, 'ceramic2', 24)
    c.CYL(it, px + 160, py - 140, 32, 761, 860, 'glass', 14)
    c.B(it, px - 180, px - 168, py - 80, py + 80, 761, 764, 'steel'); c.B(it, px + 168, px + 180, py - 80, py + 80, 761, 764, 'steel')

def dchair3(c, it, cx, cy, back):
    """Upholstered dining chair: tapered walnut legs with brass caps, soft seat, curved upholstered back with rounded top."""
    bd = {'-y': (0, -1), '+y': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[back]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * 180, cy + sy * 170
            _loft(it, [(x + 20 * math.cos(2 * math.pi * k / 10), y + 20 * math.sin(2 * math.pi * k / 10), 25) for k in range(10)],
                      [(x + 13 * math.cos(2 * math.pi * k / 10), y + 13 * math.sin(2 * math.pi * k / 10), 400) for k in range(10)], 'walnut')
            c.CYL(it, x, y, 15, 0, 25, 'gold', 10)
    c.PRZ(it, c.RRECT(cx - 215, cx + 215, cy - 205, cy + 205, 50, 4), 400, 425, 'walnut')
    soft_slab(c, it, c.RRECT(cx - 235, cx + 235, cy - 225, cy + 225, 90, 6), 425, 495, 'seat', 28, 3)
    th = math.degrees(math.atan2(bd[1], bd[0])); oc = (cx - bd[0] * 30, cy - bd[1] * 30)
    def band(r0, r1, sp, n=16): return c.ARC(oc[0], oc[1], r1, th - sp, th + sp, n) + c.ARC(oc[0], oc[1], r0, th + sp, th - sp, n)
    c.PRZ(it, band(205, 262, 78), 470, 800, 'seat')
    for (k, (z0, z1)) in enumerate(((800, 815), (815, 828), (828, 836))):
        e = (k + 1) * 6
        c.PRZ(it, band(205 + e, 262 - e, 78 - (k + 1) * 1.5), z0, z1, 'seat')
    c.PRZ(it, band(260, 266, 70), 600, 615, 'gold')          # brass trim line on the back

def dining_set(c, table, chairs, pendant=None, lay='Furniture', sfx=''):
    it = c.item('Dining_Table_Marble_Walnut_Trestle' + sfx, lay); (_sty('dining_table') or dining_table)(c, it, *table)
    it = c.item('Dining_Chairs_Upholstered_Walnut' + sfx, lay)
    for (cx, cy, back) in chairs: (_sty('dchair') or dchair4)(c, it, cx, cy, back)
    it = c.item('Dining_Place_Settings' + sfx, 'Decor' if lay == 'Furniture' else lay)
    for (cx, cy, back) in chairs:
        bd = {'-y': (0, -1), '+y': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[back]
        place_setting(c, it, cx - bd[0] * 400, cy - bd[1] * 400)

def dchair4(c, it, cx, cy, back):
    """Armless leather dining chair (like the reference photo): slim splayed black legs, piped seat,
    tall shell back that wraps round and leans back slightly."""
    M = c.MATS if hasattr(c, 'MATS') else None
    bd = {'-y': (0, -1), '+y': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[back]
    px, py = -bd[1], bd[0]                        # sideways
    # legs: thin black tapered tubes, splayed ~30 mm
    for (sx, sb) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        tx = cx + px * sx * 175 + bd[0] * sb * 170; ty = cy + py * sx * 175 + bd[1] * sb * 170
        bx = tx + px * sx * 28 + bd[0] * sb * 30; by = ty + py * sx * 28 + bd[1] * sb * 30
        _loft(it, [(bx + 9 * math.cos(2 * math.pi * k / 10), by + 9 * math.sin(2 * math.pi * k / 10), 0) for k in range(10)],
                  [(tx + 13 * math.cos(2 * math.pi * k / 10), ty + 13 * math.sin(2 * math.pi * k / 10), 425) for k in range(10)], 'metal')
    # seat: frame, cushion with piping
    seat = c.RRECT(cx - 225, cx + 225, cy - 228, cy + 228, 60, 5)
    c.PRZ(it, c.inset(seat, 12), 410, 432, 'metal')
    soft_slab(c, it, seat, 432, 505, 'leather2', 24, 3)
    c.PRZ(it, [(x + (x - cx) * 0.012, y + (y - cy) * 0.012) for (x, y) in seat], 466, 471, 'leather3')
    # back shell: lofted curved band, tilted back 9 deg, narrowing slightly towards a rounded top
    oc = (cx - bd[0] * 105, cy - bd[1] * 105)
    th = math.atan2(bd[1], bd[0])
    levels = [(485, 0), (560, 0), (640, 0), (720, 0), (800, 0), (850, 0), (872, 1), (884, 2), (890, 3)]
    rings = []
    for (z, rnd) in levels:
        sh = (z - 485) * math.tan(math.radians(9))
        span = math.radians(41 - (z - 485) / 405.0 * 7)
        ro = 335 - rnd * 6; ri = 295 + rnd * 6
        o = (oc[0] + bd[0] * sh, oc[1] + bd[1] * sh)
        n = 14
        outer = [(o[0] + ro * math.cos(th - span + 2 * span * k / n), o[1] + ro * math.sin(th - span + 2 * span * k / n), z) for k in range(n + 1)]
        inner = [(o[0] + ri * math.cos(th + span - 2 * span * k / n), o[1] + ri * math.sin(th + span - 2 * span * k / n), z) for k in range(n + 1)]
        rings.append(outer + inner)
    for k in range(len(rings) - 1): _loft(it, rings[k], rings[k + 1], 'leather2')
    # vertical stitch line down the back
    sh = 0
    _loft(it, [(oc[0] + bd[0] * 337 + px * a, oc[1] + bd[1] * 337 + py * a, 520) for a in (-3, 3, 3, -3)][:2] + [(oc[0] + bd[0] * 339 + px * 3, oc[1] + bd[1] * 339 + py * 3, 520), (oc[0] + bd[0] * 339 - px * 3, oc[1] + bd[1] * 339 - py * 3, 520)],
              [(oc[0] + bd[0] * (337 + 52) + px * a, oc[1] + bd[1] * (337 + 52) + py * a, 840) for a in (-3, 3)] + [(oc[0] + bd[0] * (339 + 52) + px * 3, oc[1] + bd[1] * (339 + 52) + py * 3, 840), (oc[0] + bd[0] * (339 + 52) - px * 3, oc[1] + bd[1] * (339 + 52) - py * 3, 840)], 'leather3')

# ======================= detailed small objects (smooth surfaces) =======================
def ellipsoid(it, cx, cy, cz, a, b, h, m, nu=18, nv=8, squash=1.0):
    """Ellipsoid (radii a, b in plan, h up) as one smooth surface."""
    R = []
    for j in range(nv + 1):
        t = -math.pi / 2 + math.pi * j / nv
        cr, sz = math.cos(t), math.sin(t)
        R.append([(cx + a * cr * math.cos(2 * math.pi * k / nu), cy + b * cr * math.sin(2 * math.pi * k / nu), cz + h * sz) for k in range(nu)])
    sweep(it, R, m, False, False)

def tube(it, pts, r, m, n=10, r1=None):
    """Round tube along a 3D polyline (radius r, tapering to r1)."""
    r1 = r if r1 is None else r1
    R = []; pu = None
    for i, p in enumerate(pts):
        q0 = pts[max(0, i - 1)]; q1 = pts[min(len(pts) - 1, i + 1)]
        d = (q1[0] - q0[0], q1[1] - q0[1], q1[2] - q0[2]); L = math.sqrt(sum(x * x for x in d)) or 1.0; d = (d[0] / L, d[1] / L, d[2] / L)
        up = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
        u = (d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0])
        if pu:                                                   # carry the last ring's direction along, so rings standing upright are not pinched
            k_ = sum(a_ * b_ for a_, b_ in zip(pu, d)); w_ = tuple(a_ - k_ * b_ for a_, b_ in zip(pu, d))
            if sum(x * x for x in w_) > 0.01: u = w_
        Lu = math.sqrt(sum(x * x for x in u)); u = (u[0] / Lu, u[1] / Lu, u[2] / Lu); pu = u
        v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        rr = r + (r1 - r) * i / max(1, len(pts) - 1)
        R.append([(p[0] + rr * (math.cos(2 * math.pi * k / n) * u[0] + math.sin(2 * math.pi * k / n) * v[0]),
                   p[1] + rr * (math.cos(2 * math.pi * k / n) * u[1] + math.sin(2 * math.pi * k / n) * v[1]),
                   p[2] + rr * (math.cos(2 * math.pi * k / n) * u[2] + math.sin(2 * math.pi * k / n) * v[2])) for k in range(n)])
    sweep(it, R, m)

def desk_lamp(c, it, T, u, v, z=750):
    """Slim LED task lamp: weighted round base, angled arm, long head that throws light over the keyboard."""
    b = T(u, v)
    ellipsoid(it, b[0], b[1], z + 6, 75, 75, 9, 'metal', 24, 6)
    top = T(u + 40, v - 60)
    tube(it, [(b[0], b[1], z + 10), (b[0], b[1], z + 300), (top[0], top[1], z + 430)], 7, 'metal', 8)
    h0, h1 = T(u + 40, v - 60), T(u + 300, v - 230)
    tube(it, [(h0[0], h0[1], z + 430), (h1[0], h1[1], z + 420)], 13, 'metal', 10)
    tube(it, [(h0[0], h0[1], z + 421), (h1[0], h1[1], z + 411)], 7, 'lightw', 8)

def keyboard2(c, it, T, cu=0.0, cv=219.0, z=750):
    """Tenkeyless keyboard: anodised aluminium case with eased edges, sculpted keycaps in six rows (U = 19.05 mm)."""
    U = 19.05
    rows = [[1, -0.5] + [1] * 4 + [-0.25] + [1] * 4 + [-0.25] + [1] * 4,
            [1] * 13 + [2], [1.5] + [1] * 12 + [1.5], [1.75] + [1] * 11 + [2.25], [2.25] + [1] * 10 + [2.75],
            [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25]]
    W = 15 * U; H = 6 * U
    # case: slightly wedge-shaped (thicker at the back), rounded edges
    case = c.LP(T, c.RRECT(cu - W / 2 - 9, cu + W / 2 + 9, cv - H / 2 - 9, cv + H / 2 + 9, 9, 4))
    soft_slab(c, it, case, z, z + 16, 'alu', 4, 3)
    # whole millimetres only (the model is stored in mm): key well 1 mm proud of the case, keycaps standing on it, so no
    # two faces share a height and nothing shimmers
    c.PRZ(it, c.LP(T, c.RRECT(cu - W / 2 - 1, cu + W / 2 + 1, cv - H / 2 - 1, cv + H / 2 + 1, 3, 2)), z + 15, z + 17, 'rubber')    # key well
    for (j, row) in enumerate(rows):
        v0 = cv + H / 2 - (j + 1) * U + (2 if j == 0 else 0)    # function row furthest from the user (user sits at v < 0)
        u = cu - W / 2
        for w in row:
            if w < 0: u += -w * U; continue
            a0, a1, b0, b1 = u + 1, u + w * U - 1, v0 + 1, v0 + U - 1
            base = c.LP(T, c.RRECT(a0, a1, b0, b1, 2, 2))
            top = c.LP(T, c.RRECT(a0 + 2, a1 - 2, b0 + 2, b1 - 3, 2, 2))
            zt = z + 24 + (1 if j < 2 else 0)
            sweep(it, [[(x, y, z + 18) for (x, y) in base], [(x, y, zt) for (x, y) in top]], 'keycap')
            u += w * U

def mouse2(c, it, T, cu=330.0, cv=225.0, z=750):
    """Ergonomic mouse: one smooth shell (hump towards the palm), button split, scroll wheel, on a felt desk mat."""
    soft_slab(c, it, c.LP(T, c.RRECT(cu - 95, cu + 95, cv - 125, cv + 125, 18, 4)), z, z + 3, 'mousepad', 1.2, 2)
    z += 3
    N, K = 10, 28
    rings = []
    for j in range(N + 1):
        t = j / float(N)
        h = 38 * math.sin(t * math.pi / 2) ** 0.9 if j < N else 38
        s = math.cos(t * math.pi / 2) ** 0.55 if j < N else 0.0
        R = []
        for k in range(K):
            ang = 2 * math.pi * k / K
            ca, sa = math.cos(ang), math.sin(ang)
            b = 62 if sa < 0 else 56                      # longer towards the palm (user side, v < 0)
            a = 31 - 3 * sa                                # a little wider under the palm
            hump = -10 * t                                 # highest point sits behind the middle
            R.append((cu + a * ca * s, cv + b * sa * s + hump, z + 2 + h))
        rings.append([(T(x, y)[0], T(x, y)[1], zz) for (x, y, zz) in R])
    rings.insert(0, [(x, y, z) for (x, y, zz) in rings[0]])
    sweep(it, rings, 'mouse', True, False)
    w = T(cu, cv + 26); ellipsoid(it, w[0], w[1], z + 34, 3.5, 7, 7, 'rubber', 10, 6)        # scroll wheel
    for sgn in (-1, 1):                                                                           # button split
        q = T(cu + sgn * 0.0, cv + 40); pass

def monitor2(c, it, T, f, Rv, sv, z=750):
    """27-inch monitor: 4 mm bezel, slim panel with a rounded rear housing, oval column and an eased oval foot."""
    o = T(0, sv)
    def P(u, h, t): return (o[0] + u * Rv[0] + t * f[0], o[1] + u * Rv[1] + t * f[1], h)
    Wd, z0, z1 = 615, z + 150, z + 150 + 360
    # panel: front face rounded rectangle, 10 mm deep, eased edge
    face = c.RRECT(-Wd / 2, Wd / 2, z0, z1, 6, 3)
    rings = []
    for (t, ins) in ((-1.5, 2.0), (0, 0.0), (9, 0.0), (11, 1.6), (12, 4.0)):
        rings.append([P(u, h, t) for (u, h) in _offset(face, -ins)])
    sweep(it, rings, 'screen')
    c.PR3(it, c.RRECT(-Wd / 2 + 5, Wd / 2 - 5, z0 + 5, z1 - 18, 2, 2), (o[0], o[1], 0), Rv, (0.0, 0.0, 1.0), f, -2.0, -1.6, 'display')
    # rear housing: dome over the middle of the back
    hb = c.RRECT(-200, 200, z0 + 60, z1 - 70, 70, 5)
    rings = [[P(u, h, 12 + d) for (u, h) in _offset(hb, -ins)] for (d, ins) in ((0, 0), (14, 4), (24, 16), (30, 40), (32, 70))]
    sweep(it, rings, 'screen', False, True)
    # column and foot
    col = [(x * 1.0, y) for (x, y) in c.ELL(0, 0, 26, 14, 16)]
    tube_pts = []
    for (h, t) in ((z + 6, 120), (z + 250, 96), (z0 + 170, 52)):
        tube_pts.append([P(u, h, t + v) for (u, v) in col])
    sweep(it, tube_pts, 'alu')
    foot = [(u, 120 + v) for (u, v) in c.ELL(0, 0, 130, 95, 28)]
    footw = [(o[0] + u * Rv[0] + v * f[0], o[1] + u * Rv[1] + v * f[1]) for (u, v) in foot]
    soft_slab(c, it, footw, z, z + 9, 'alu', 3, 3, False)

def office_chair(c, it, face, cx, cy):
    """Ergonomic mesh task chair: polished 5-star base with twin-wheel casters, gas lift, contoured seat, curved mesh back, padded arms."""
    T = c.LF(face, cx, cy)
    def P(u, v, z): q = T(u, v); return (q[0], q[1], z)
    # base
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        ca, sa = math.cos(a), math.sin(a)
        tube(it, [P(ca * 40, sa * 40, 118), P(ca * 170, sa * 170, 104), P(ca * 290, sa * 290, 82)], 17, 'alu', 10, 11)
        w = P(ca * 300, sa * 300, 0)
        tube(it, [P(ca * 300, sa * 300, 82), P(ca * 300, sa * 300, 62)], 7, 'chrome', 8)
        for s in (-1, 1):
            ellipsoid(it, w[0] - sa * 0 + s * 9 * (-sa), w[1] + s * 9 * ca, 27, 9, 9, 27, 'rubber', 12, 6)
        ellipsoid(it, w[0], w[1], 46, 22, 22, 14, 'metal', 12, 5)
    ellipsoid(it, *P(0, 0, 112), 52, 52, 22, 'alu', 18, 6)
    tube(it, [P(0, 0, 120), P(0, 0, 300)], 26, 'metal', 16)
    tube(it, [P(0, 0, 300), P(0, 0, 425)], 14, 'chrome', 14)
    # seat: tilt mechanism + contoured cushion with waterfall front
    soft_slab(c, it, c.LP(T, c.RRECT(-110, 110, -120, 110, 20, 3)), 410, 440, 'metal', 8, 3)
    seat = c.LP(T, c.RRECT(-250, 250, -230, 240, 95, 6))
    soft_slab(c, it, seat, 440, 465, 'metal', 6, 3)
    soft_slab(c, it, _offset(seat, -6), 462, 530, 'mesh', 26, 4)
    # back: curved band of mesh in a dark frame, lofted with a gentle S-curve and backward lean
    lev = [(560, 0.92), (640, 1.0), (740, 1.0), (860, 0.97), (980, 0.94), (1080, 0.88), (1140, 0.78)]
    band_o, band_i = [], []
    for (z, sc) in lev:
        lean = (z - 560) * math.tan(math.radians(14)) + 18 * math.sin((z - 560) / 580.0 * math.pi)
        R0 = 410; half = math.radians(31 * sc)
        vc = 150 - lean
        def arc(r):
            return [P(r * math.cos(math.radians(270) - half + 2 * half * k / 16), vc + r * math.sin(math.radians(270) - half + 2 * half * k / 16), z) for k in range(17)]
        band_o.append(arc(R0 + 8)); band_i.append(arc(R0 - 8))
    rings = [bo + list(reversed(bi)) for (bo, bi) in zip(band_o, band_i)]
    sweep(it, rings, 'mesh')
    mid = [[((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2]) for (a, b) in zip(bo, bi)] for (bo, bi) in zip(band_o, band_i)]
    edge = [r[0] for r in mid] + mid[-1][1:] + [r[-1] for r in reversed(mid)][1:] + list(reversed(mid[0]))[1:]
    tube(it, edge, 10, 'metal', 8)
    # spine connecting seat to back
    tube(it, [P(0, -120, 460), P(0, -230, 470), P(0, -300, 560), P(0, -330, 700)], 20, 'metal', 12, 16)
    # arms
    for s in (-1, 1):
        tube(it, [P(s * 225, -40, 450), P(s * 262, -30, 520), P(s * 268, -20, 650)], 15, 'metal', 10)
        soft_slab(c, it, c.LP(T, c.RRECT(s * 268 - 42, s * 268 + 42, -170, 110, 40, 5)), 650, 682, 'rubber', 12, 3, True)


# ---------------------------------------------------------------- small fittings: taps, laundry fronts, turned bowls and vases
def _rp(face, fr, a, d):
    """A point on a run against a wall (as cabinet runs use it): a along the run, d back from the front line towards the wall."""
    return {'+x': (fr - d, a), '-x': (fr + d, a), '+y': (a, fr - d), '-y': (a, fr + d)}[face]


def lathe(it, cx, cy, z, prof, m, n=28, cap0=True, cap1=True):
    """A turned shape (bowl, vase): prof is a list of (radius, height) points, swept round a vertical axis."""
    rings = [[(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z + h) for k in range(n)] for (r, h) in prof]
    sweep(it, rings, m, cap0, cap1)


def bowl(c, it, cx, cy, z, R, H, m='ceramic', fruit=0):
    """A shallow turned bowl (open, with a visible inside), optionally holding a few green apples."""
    lathe(it, cx, cy, z, [(0.48 * R, 0), (0.70 * R, 0.06 * H), (0.90 * R, 0.40 * H), (R, H), (0.94 * R, H), (0.84 * R, 0.45 * H), (0.62 * R, 0.24 * H), (0.42 * R, 0.20 * H)], m, 32)
    if fruit:
        c.MATS['fruit'] = ('Fruit_Green_Apple', 150, 170, 74, 255)
        r = min(40.0, R * 0.32)
        for k in range(fruit):
            a = 2 * math.pi * k / fruit + 0.4
            px, py = cx + 0.38 * R * math.cos(a), cy + 0.38 * R * math.sin(a)
            ellipsoid(it, px, py, z + 0.2 * H + r * 0.9, r, r, r * 0.92, 'fruit', 16, 8)
            tube(it, [(px, py, z + 0.2 * H + r * 1.75), (px + 3, py + 2, z + 0.2 * H + r * 1.75 + 12)], 2.2, 'walnut', 6)
        if fruit >= 3:
            ellipsoid(it, cx, cy, z + 0.2 * H + r * 1.9, r, r, r * 0.92, 'fruit', 16, 8)


def vase(it, cx, cy, z, R, H, m='ceramic'):
    """A turned vase: rounded belly, narrow neck, slight lip."""
    import appliances as A
    lathe(it, cx, cy, z, A.bez([(0.55 * R, 0), (0.88 * R, 0.08 * H), (R, 0.32 * H), (0.86 * R, 0.62 * H), (0.42 * R, 0.84 * H), (0.36 * R, 0.96 * H), (0.46 * R, H)], 4) + [(0.32 * R, H)], m, 44)


def basin_mixer(it, face, am, fr, depth, z=850, m='chrome'):
    """Single-lever basin mixer near the wall, spout reaching over the bowl."""
    P3 = lambda d, h, da=0: _rp(face, fr, am + da, d) + (z + h,)
    d0 = depth - 70
    tube(it, [P3(d0, 0), P3(d0, 8)], 30, m, 20)                                # base rose
    tube(it, [P3(d0, 8), P3(d0, 150)], 20, m, 20)                              # body
    tube(it, [P3(d0, 150), P3(d0, 160)], 20, m, 20, 15)                        # rounded top
    tube(it, [P3(d0 - 4, 132), P3(d0 - 60, 133), P3(d0 - 115, 128), P3(d0 - 148, 118)], 10, m, 14, 8)   # spout
    tube(it, [P3(d0, 160), P3(d0 + 30, 172), P3(d0 + 58, 180)], 6, m, 10, 5)   # lever


def kitchen_tap(it, x, y, z, dx, dy):
    """Swan-neck kitchen mixer at (x, y), spout reaching towards (dx, dy) over the sink, lever on the side."""
    pts = [(x, y, z + 15), (x, y, z + 300)]
    R = 110.0
    for k in range(1, 13):
        a = math.pi * k / 12.0
        pts.append((x + dx * R * (1 - math.cos(a)), y + dy * R * (1 - math.cos(a)), z + 300 + R * math.sin(a)))
    pts.append((x + dx * 2 * R, y + dy * 2 * R, z + 250))
    tube(it, [(x, y, z), (x, y, z + 15)], 30, 'chrome', 20)
    tube(it, pts, 14, 'chrome', 14)
    sx, sy = -dy, dx                                                                    # lever on the side
    tube(it, [(x + sx * 18, y + sy * 18, z + 90), (x + sx * 55, y + sy * 55, z + 120), (x + sx * 80, y + sy * 80, z + 130)], 6, 'chrome', 10, 5)


def front_loader(c, it, x0, x1, fy, s, z0, z1):
    """The face of a front-loading washer or dryer on the plane y = fy, front pointing s (±1 along y):
    chrome-ringed glass door over a dark drum, control strip with drawer, display and dial, recessed kick."""
    B, CYLY = c.B, c.CYLY
    yy = lambda a, b: (min(fy + s * a, fy + s * b), max(fy + s * a, fy + s * b))
    cx, zc = (x0 + x1) / 2.0, z0 + 400
    CYLY(it, cx, zc, 150, fy, fy + s * 2, 'screen', 32)                                # the drum seen through the glass
    tube(it, [(cx + 150 * math.cos(2 * math.pi * k / 32.0), fy + s * 3, zc + 150 * math.sin(2 * math.pi * k / 32.0)) for k in range(33)], 5, 'steel', 8)
    CYLY(it, cx, zc, 160, fy + s * 22, fy + s * 26, 'smoke', 32)                       # door glass
    tube(it, [(cx + 175 * math.cos(2 * math.pi * k / 40.0), fy + s * 22, zc + 175 * math.sin(2 * math.pi * k / 40.0)) for k in range(41)], 16, 'chrome', 12)
    tube(it, [(cx - 175 + 6, fy + s * 40, zc - 40), (cx - 175 + 6, fy + s * 40, zc + 40)], 9, 'chrome', 8)   # handle on the ring
    ya, yb = yy(0, 3); B(it, x0 + 15, x1 - 15, ya, yb, z1 - 125, z1 - 20, 'glassblk')  # control strip
    ya, yb = yy(0, 7); B(it, x0 + 25, x0 + 190, ya, yb, z1 - 115, z1 - 30, 'white')    # detergent drawer
    ya, yb = yy(6, 8); B(it, x0 + 40, x0 + 175, ya, yb, z1 - 60, z1 - 52, 'metal')      # drawer finger pull
    ya, yb = yy(3, 4); B(it, cx - 60, cx + 70, ya, yb, z1 - 95, z1 - 50, 'screen')     # display
    CYLY(it, x1 - 105, z1 - 72, 32, fy + s * 3, fy + s * 22, 'steel', 24)               # programme dial
    ya, yb = yy(-30, 2); B(it, x0 + 10, x1 - 10, ya, yb, z0, z0 + 45, 'metal')        # kick plate, just proud of the body so the two never share a plane


# ---------------------------------------------------------------- a living-room olive tree, placed where the floor is free
SKIP_LAYERS = ('Walls_and_Beams', 'Floor', 'Ceiling', 'False_Ceiling', 'Ceiling_Wood', 'Toilet_Pipe_Boxups', 'Lighting', 'Power', 'Labels', 'Aircon')


def leaf_tris(p, d, up, L, W, fold=0.22):
    """One small leaf as four triangles: from p along d, its blade turned to face up, slightly folded along the middle."""
    n = lambda v: tuple(q / (math.sqrt(sum(w * w for w in v)) or 1.0) for q in v)
    cr = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    d = n(d); sd = n(cr(d, up)); nn = n(cr(sd, d)); at = lambda t, s, h: tuple(p[i] + d[i] * L * t + sd[i] * W * s + nn[i] * W * h for i in range(3))
    b, m, e, l, r = at(0, 0, 0), at(.48, 0, -fold), at(1, 0, -.1), at(.45, .5, .1), at(.45, -.5, .1)
    return [((b, m, l), nn), ((l, m, e), nn), ((b, r, m), nn), ((r, e, m), nn)]


def olive_tree(c, it, x, y):
    """1.75 m olive tree in a 450 mm stone planter: a leaning trunk, five limbs that fork into thin twigs, and narrow leaves in pairs."""
    import random; R = random.Random(7); M = c.MATS
    M.setdefault('planter', ('Planter_Stone_Grey', 168, 162, 152, 255)); M.setdefault('soil', ('Soil_Dark', 70, 58, 48, 255)); M.setdefault('bark', ('Olive_Bark', 112, 96, 80, 255))
    M['olive1'] = ('Olive_Leaf_Sage', 98, 112, 74, 255); M['olive2'] = ('Olive_Leaf_Silver', 134, 146, 112, 255)
    lathe(it, x, y, 0, [(170, 0), (200, 20), (225, 300), (228, 470), (212, 480), (205, 440)], 'planter', 40)
    c.CYL(it, x, y, 206, 440, 450, 'soil', 28)
    trunk = [(x, y, 440), (x + 14, y - 8, 620), (x - 6, y + 10, 800), (x + 10, y + 4, 960)]; tube(it, trunk, 24, 'bark', 12, 17); T = {'olive1': [], 'olive2': []}
    def bend(a, b, s): return tuple((a[i] + b[i]) / 2 + s[i] for i in range(3))
    for k in range(6):
        a = 2.399 * k + .4; r = 170 + 60 * R.random() if k else 20; h = 1290 + 170 * R.random() if k else 1500
        e = (x + r * math.cos(a), y + r * math.sin(a), h); q = bend(trunk[-1], e, (40 * math.cos(a), 40 * math.sin(a), -20)); tube(it, [trunk[-1], q, e], 11, 'bark', 8, 6)
        for j in range(6):
            b = a + (j - 2.5) * .62 + R.uniform(-.25, .25); f = .45 + .55 * j / 5.0; o = tuple(q[i] + (e[i] - q[i]) * f for i in range(3)); L = 230 + 130 * R.random(); up = R.uniform(.25, .95)
            t = (o[0] + L * math.cos(b) * (1 - up * .45), o[1] + L * math.sin(b) * (1 - up * .45), o[2] + L * up); m = bend(o, t, (0, 0, 26)); tube(it, [o, m, t], 4.2, 'bark', 6, 1.6)
            nl = 15
            for i in range(2, nl + 1):
                w = i / float(nl); P0 = tuple((1 - w) ** 2 * o[n] + 2 * w * (1 - w) * m[n] + w * w * t[n] for n in range(3)); dr = tuple(2 * (1 - w) * (m[n] - o[n]) + 2 * w * (t[n] - m[n]) for n in range(3)); g = math.sqrt(sum(v * v for v in dr))
                dr = tuple(v / g for v in dr); s = (-dr[1], dr[0], 0.0); g = math.hypot(s[0], s[1]) or 1.0; s = (s[0] / g, s[1] / g, 0.0); tw = 1.57 * (i % 2); zz = (0.0, 0.0, 1.0)
                for sg in (-1, 1):
                    side = tuple(math.cos(tw) * s[n] + math.sin(tw) * zz[n] for n in range(3)); d = tuple(dr[n] * .75 + sg * side[n] * .8 + R.uniform(-.15, .15) for n in range(3))
                    T['olive1' if R.random() < .72 else 'olive2'] += leaf_tris(P0, d, (R.uniform(-.4, .4), R.uniform(-.4, .4), 1.0), 62 + 18 * R.random(), 15 + 4 * R.random())
    for (m, t) in T.items(): it['prisms'].append((5, t, 0, 0, m))


def place_living_plant(c, L, items_faces, wall_faces=(), views=()):
    """Find free floor in the living room (x 500-5400, y 1780-4300, nearest the window and a corner first), clear of furniture by 120 mm and of the TV by 600 mm,
    preferring corners and the window; add the olive tree there. items_faces(it) -> faces with 3D outer polygons."""
    G = 50; X0, X1, Y0, Y1 = 0, 6000, 1000, 5200
    nx, ny = (X1 - X0) // G, (Y1 - Y0) // G
    occ = [[False] * ny for _ in range(nx)]
    seat_occ = [[False] * ny for _ in range(nx)]   # 250 mm extra band round seats (500 mm in all with occ2)
    tvs = []
    wall = [[False] * ny for _ in range(nx)]
    for poly in wall_faces:
        zs = [p[2] for p in poly]
        if max(zs) - min(zs) < 800 or min(zs) > 1200: continue       # upright wall faces only, not slabs or beams
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        for i in range(max(0, int((min(xs) - X0) // G)), min(nx, int((max(xs) - X0) // G) + 1)):
            for j in range(max(0, int((min(ys) - Y0) // G)), min(ny, int((max(ys) - Y0) // G) + 1)):
                wall[i][j] = True
    for it in L['ITEMS']:
        if it['layer'].split('|')[0] in SKIP_LAYERS and 'Floor_Lamp' not in it['name']: continue
        pts_all = []
        for poly in items_faces(it):
            ps = [p for p in poly if p[2] < 1500]
            if not ps or max(p[2] for p in poly) < 30: continue     # rugs and floor inlays (rugs are stripped on export) don't block
            xs = [p[0] for p in ps]; ys = [p[1] for p in ps]
            if max(xs) < X0 or min(xs) > X1 or max(ys) < Y0 or min(ys) > Y1: continue
            pts_all.extend(ps)
            for i in range(max(0, int((min(xs) - X0) // G)), min(nx, int((max(xs) - X0) // G) + 1)):
                for j in range(max(0, int((min(ys) - Y0) // G)), min(ny, int((max(ys) - Y0) // G) + 1)):
                    occ[i][j] = True
        if pts_all and any(k in it['name'] for k in ('Sofa', 'Loveseat', 'Seat', 'Coffee_Table', 'Lounge_Chair', 'Armchair')):
            # keep the legroom and the way round seats free: 250 mm round them always, 500 mm on the first pass
            for b, grid in ((250, occ), (500, seat_occ)):
                x0_, x1_ = min(p[0] for p in pts_all) - b, max(p[0] for p in pts_all) + b
                y0_, y1_ = min(p[1] for p in pts_all) - b, max(p[1] for p in pts_all) + b
                for i in range(max(0, int((x0_ - X0) // G)), min(nx, int((x1_ - X0) // G) + 1)):
                    for j in range(max(0, int((y0_ - Y0) // G)), min(ny, int((y1_ - Y0) // G) + 1)):
                        grid[i][j] = True
        if pts_all and ('TV' in it['name']):
            tvs.append((min(p[0] for p in pts_all), max(p[0] for p in pts_all), min(p[1] for p in pts_all), max(p[1] for p in pts_all)))
    R = 260 + 120
    def blocks_tv(t, x, y):
        # keep out of the band in front of a wall-mounted screen, 2.6 m out from it (where the seats look at it)
        tx0, tx1, ty0, ty1 = t
        if tx1 - tx0 < 200:                      # on a wall x = const
            d = (x - tx1) if tx0 < 2800 else (tx0 - x)
            return 0 < d < 2600 and ty0 - 250 < y < ty1 + 250
        if ty1 - ty0 < 200:
            d = (y - ty1) if ty0 < 3000 else (ty0 - y)
            return 0 < d < 2600 and tx0 - 250 < x < tx1 + 250
        return False
    def in_view(v, x, y):
        # not where a saved view's camera stands, nor in the first 2.5 m of its sightline
        (ex, ey, _ez), (tx, ty, _tz) = v
        dx, dy = tx - ex, ty - ey; L2 = math.hypot(dx, dy) or 1
        t = max(0.0, min(2500.0, ((x - ex) * dx + (y - ey) * dy) / L2))
        return math.hypot(ex + dx / L2 * t - x, ey + dy / L2 * t - y) < (700 if t == 0 else 450)
    def search(strict, ymax):
        best = None
        for x in range(500, 5401, 50):
            for y in range(1780, ymax + 1, 50):
                if any(tx0 - 600 < x < tx1 + 600 and ty0 - 600 < y < ty1 + 600 for (tx0, tx1, ty0, ty1) in tvs): continue
                if any(blocks_tv(t, x, y) for t in tvs): continue
                if any(in_view(v, x, y) for v in views): continue
                ok = True
                for i in range(int((x - R - X0) // G), int((x + R - X0) // G) + 1):
                    for j in range(int((y - R - Y0) // G), int((y + R - Y0) // G) + 1):
                        if 0 <= i < nx and 0 <= j < ny and (occ[i][j] or wall[i][j] or (strict and seat_occ[i][j])) and (X0 + i * G + G / 2 - x) ** 2 + (Y0 + j * G + G / 2 - y) ** 2 < R * R:
                            ok = False; break
                    if not ok: break
                if not ok: continue
                # a plant belongs against something: a wall, the window or a cabinet on at least a third of its outline
                hug = 0
                for a in range(24):
                    px = x + (R + 150) * math.cos(a * math.pi / 12); py = y + (R + 150) * math.sin(a * math.pi / 12)
                    i, j = int((px - X0) // G), int((py - Y0) // G)
                    if not (0 <= i < nx and 0 <= j < ny) or wall[i][j] or (occ[i][j] and not seat_occ[i][j]) or (occ[i][j] and strict): hug += 1
                if hug < 8: continue
                score = (y - 1780) + 0.6 * min(x - 500, 5400 - x) - 40 * hug
                if best is None or score < best[0]: best = (score, x, y)
        return best
    best = search(True, 4300) or search(False, 4700)
    if best is None: return None
    it = c.item('Living_Olive_Tree_in_Planter', 'Decor'); olive_tree(c, it, best[1], best[2])
    return best[1:]
