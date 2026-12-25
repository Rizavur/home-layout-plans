"""Fine joinery and styling shared by Plans A and D: reeded fronts, plaster with rounded niches, relief art, ledges, open shelves,
an open bench at the entrance and a headboard wall. Everything is built from the shell's own dimensions; nothing touches the
household shelter's walls or door."""
import math
import planlib as P, blocks as K, joinery as J


# ---------------------------------------------------------------- shapes
def round_poly(pts, radii, n=8):
    """Polygon with its corners rounded; radii: one number, or one per corner."""
    if not isinstance(radii, (list, tuple)): radii = [radii] * len(pts)
    out = []
    for i, p in enumerate(pts):
        a, b, r = pts[i - 1], pts[(i + 1) % len(pts)], radii[i]
        if r <= 0: out.append(p); continue
        u = (a[0] - p[0], a[1] - p[1]); v = (b[0] - p[0], b[1] - p[1]); lu, lv = math.hypot(*u), math.hypot(*v)
        u = (u[0] / lu, u[1] / lu); v = (v[0] / lv, v[1] / lv); half = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))) / 2
        d = min(r / math.tan(half), lu * 0.49, lv * 0.49); r = d * math.tan(half)
        w = (u[0] + v[0], u[1] + v[1]); lw = math.hypot(*w); q = (p[0] + w[0] / lw * r / math.sin(half), p[1] + w[1] / lw * r / math.sin(half))
        s, e = (p[0] + u[0] * d, p[1] + u[1] * d), (p[0] + v[0] * d, p[1] + v[1] * d)
        a0, a1 = math.atan2(s[1] - q[1], s[0] - q[0]), math.atan2(e[1] - q[1], e[0] - q[0]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(q[0] + r * math.cos(a0 + da * k / n), q[1] + r * math.sin(a0 + da * k / n)) for k in range(n + 1)]
    return out


def on_x(c, it, x, poly, t0, t1, m):
    """A shape drawn on the wall plane x (u = plan y, v = height), standing from x + t0 to x + t1."""
    c.PR3(it, poly, (x, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), min(t0, t1), max(t0, t1), m)


def stadium(cu, z0, z1, r, n=14):
    return [(cu + r * math.cos(math.pi + math.pi * k / n), z0 + r + r * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)] + \
           [(cu + r * math.cos(math.pi * k / n), z1 - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def ellipse(cx, cy, a, b, n=64, e=1.0):
    q = lambda v: math.copysign(abs(v) ** e, v)
    return [(cx + a * q(math.cos(2 * math.pi * k / n)), cy + b * q(math.sin(2 * math.pi * k / n))) for k in range(n)]


# ---------------------------------------------------------------- joinery
def reeded(c, it, path, z0, z1, m, r=11, pitch=23.0, closed=False):
    """Half-round reeds standing along a line (their backs sunk into the panel behind)."""
    pts = list(path) + ([path[0]] if closed else []); carry = pitch / 2
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); s = carry
        while s < L:
            c.CYL(it, a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L, r, z0, z1, m, 8); s += pitch
        carry = s - L


def reeded_console(c, it, xback, xf, ya, yb, r0, r1, n, z0, z1, body, reed):
    """Low console facing +x under a stone top: reeded drawers between (rounded) ends of radius r0 and r1 (0: square)."""
    for (y0, y1, r, lo) in ((ya, ya + r0, r0, True), (yb - r1, yb, r1, False)):
        if not r: continue
        arc = [(xf - r + r * math.cos(t), (y1 if lo else y0) + r * math.sin(t)) for t in [(-math.pi / 2 if lo else 0) + math.pi / 2 * k / 14 for k in range(15)]]
        c.PRZ(it, ([(xback, y1), (xback, y0)] + arc) if lo else ([(xback, y0)] + arc + [(xback, y1)]), z0, z1, body); reeded(c, it, arc, z0 + 4, z1 - 4, reed, 11, 22.0)
    J.console(c, it, J.Fr(c, '+x', xf), ya + r0, yb - r1, n, xf - xback, z0, z1, body, lambda p, a, b: reeded(c, p, [(xf, a + 1), (xf, b - 1)], z0 + 6, z1 - 6, reed, 11, 22.0))


def niche_panel(c, it, x0, x1, ya, yb, za, zb, cy, n0, n1, r, m):
    """Built-out plaster panel (x0..x1) with a fully rounded niche through it, in two halves."""
    n = 16
    def half(ye):
        return [(ye, za), (cy, za), (cy, n0)] + [(cy - r * math.sin(math.pi / 2 * k / n), n0 + r - r * math.cos(math.pi / 2 * k / n)) for k in range(1, n + 1)] + \
               [(cy - r * math.cos(math.pi / 2 * k / n), n1 - r + r * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)] + [(cy, zb), (ye, zb)]
    on_x(c, it, x0, half(ya), 0, x1 - x0, m); on_x(c, it, x0, [(2 * cy - u, v) for (u, v) in reversed(half(2 * cy - yb))], 0, x1 - x0, m)


def books_y(c, it, x0, x1, y0, y1, z, mats=('artbg', 'white', 'clay', 'oaktab', 'sand'), hmax=250, seed=1):
    """A row of upright books along y; x1 is the spine side."""
    y = y0; k = seed
    while y < y1 - 14:
        k = (k * 73 + 41) % 997; w = 14 + k % 24; h = hmax * (0.70 + 0.30 * ((k // 7) % 10) / 9.0); d = (x1 - x0) * (0.74 + 0.2 * ((k // 3) % 7) / 6.0)
        if y + w > y1: break
        c.B(it, x1 - d, x1, y, y + w - 1.5, z, z + h, mats[k % len(mats)] if mats[k % len(mats)] in c.MATS else 'artbg'); y += w


def book_stack(c, it, x, y, z, n=3, w=230, d=160, mats=('artbg', 'white', 'sand')):
    for k in range(n):
        t = 22 + 6 * (k % 2); dx = 8 * ((k * 5) % 3 - 1); s = 1 - 0.07 * k
        c.B(it, x - d * s / 2 + dx, x + d * s / 2 + dx, y - w * s / 2 - dx, y + w * s / 2 - dx, z, z + t, mats[k % len(mats)] if mats[k % len(mats)] in c.MATS else 'artbg'); z += t
    return z


def relief(c, it, x, side, y0, y1, z0, z1, art, frame='oakl'):
    """A picture in this plan's own timber."""
    P.painting(c, it, 'x', x, side, y0 - 22, y1 + 22, z0 - 22, z1 + 22, art=art, frame=frame)


def barrel_chair(c, it, cx, cy, back, seat='chairb', leg='walnut'):
    """Dining chair with a low wrap-round back, channel-stitched, on a slim timber frame."""
    bd = {'-y': (0, -1), '+y': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[back]; px, py = -bd[1], bd[0]
    W = lambda s, f, z: (cx + px * s + bd[0] * f, cy + py * s + bd[1] * f, z); w2 = lambda s, f: W(s, f, 0)[:2]
    for s in (-1, 1):
        P.tube(it, [W(s * 205, -190, 0), W(s * 188, -170, 430)], 11, leg, 10, 16); P.tube(it, [W(s * 205, 200, 0), W(s * 188, 170, 430)], 11, leg, 10, 16)
    pad = [w2(245 * math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)), 235 * math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t))) for t in [2 * math.pi * k / 36 for k in range(36)]]
    P.soft_slab(c, it, pad, 415, 498, seat, 32, 4)
    rings = []; m = 44                                                                  # one shell that wraps round and falls to the front legs
    for k in range(m + 1):
        t = -1 + 2.0 * k / m; a = math.radians(90 + t * 102); h = 792 - 120 * abs(t) ** 2.6; e = max(0.12, 1 - abs(t) ** 12) ** 0.5
        sec = [(26 * e * math.copysign(abs(math.cos(q)) ** 0.7, math.cos(q)), math.copysign(abs(math.sin(q)) ** 0.7, math.sin(q))) for q in [2 * math.pi * j / 20 for j in range(20)]]
        rings.append([W((250 + u + 16 * max(0, v)) * math.cos(a), (238 + u + 16 * max(0, v)) * math.sin(a), 470 + (h - 470) * (0.5 + 0.5 * v * e)) for (u, v) in sec])
    P.sweep(it, rings, seat)


def lounge(c, it, cx, cy, deg, body='loungeb', leg='walnut'):
    """Swivel tub chair: turned base, upholstered drum, loose seat and one back that wraps round and falls to low arms."""
    f = (math.cos(math.radians(deg)), math.sin(math.radians(deg))); th = math.radians(deg + 180)
    P.lathe(it, cx, cy, 0, [(228, 0), (236, 8), (236, 24), (228, 32), (0, 32)], leg, 40); c.CYL(it, cx, cy, 60, 32, 110, leg, 24)
    P.soft_slab(c, it, ellipse(cx, cy, 352, 352, 48), 110, 372, body, 34, 4)
    P.soft_slab(c, it, ellipse(cx + f[0] * 48, cy + f[1] * 48, 268, 268, 44), 366, 458, body, 40, 5)
    rings = []; m = 40
    for k in range(m + 1):
        t = -1 + 2.0 * k / m; a = th + t * math.radians(118); h = 740 - 150 * abs(t) ** 2.4; e = max(0.12, 1 - abs(t) ** 10) ** 0.5; R, wd = 318, 48 * e
        sec = [(wd * math.copysign(abs(math.cos(q)) ** 0.6, math.cos(q)), math.copysign(abs(math.sin(q)) ** 0.6, math.sin(q))) for q in [2 * math.pi * j / 24 for j in range(24)]]
        rings.append([(cx + (R + u + 14 * max(0, v)) * math.cos(a), cy + (R + u + 14 * max(0, v)) * math.sin(a), 330 + (h - 330) * (0.5 + 0.5 * v * e)) for (u, v) in sec])
    P.sweep(it, rings, body)
    P.cushion3d(c, it, (cx - f[0] * 158, cy - f[1] * 158, 575), (-f[1], f[0], 0.0), P._vec_tilt(f, 16), 380, 250, 110, 'sand' if 'sand' in c.MATS else body, 0.5)


def recolour(c, start, swap):
    """Give some shared pieces this plan's finishes: swap materials in every item whose name starts with one of `start`."""
    for it in c.ITEMS:
        if not it['name'].startswith(tuple(start)): continue
        for q_ in J.parts(it):
            for a, b in swap.items():
                if a in q_['boxes']: q_['boxes'].setdefault(b, []).extend(q_['boxes'].pop(a))
            q_['prisms'] = [(k, q, z0, z1, swap.get(m, m)) for (k, q, z0, z1, m) in q_['prisms']]


def finish(c, blackout):
    """Last touches: the entrance mirror gets two slim light lines instead of a gold frame; the night curtains take the plan's tone."""
    for it in c.ITEMS:
        if it['name'] == 'Shelter_Jib_Panel_Full_Length_Mirror':
            it['boxes'] = {'mirror': [(2080, 2085, 6745, 7355, 215, 1985)], 'led': [(2080, 2086, 6735, 6745, 215, 1985), (2080, 2086, 7355, 7365, 215, 1985)]}; it['prisms'] = []
    c.MATS['blackout'] = (c.MATS['blackout'][0],) + tuple(blackout) + (255,); fix_leds(c)


def globe_pendant(c, it, pts, ztop, metal='bronze'):
    """Alabaster globes on slim rods at staggered heights."""
    for (x, y, z, r) in pts:
        P.ellipsoid(it, x, y, z, r, r, r, 'lightw', 28, 14); c.CYL(it, x, y, 26, z + r - 8, z + r + 26, metal, 18); P.tube(it, [(x, y, z + r + 20), (x, y, ztop)], 4, metal, 8)


def paper_lantern(c, it, cx, cy, z, a, b, h, ztop, m='petal'):
    """Wide washi lantern: a soft oval shade over fine ribs."""
    n = 11; prof = [(math.sin(math.pi * (0.07 + 0.86 * k / n)), -math.cos(math.pi * (0.07 + 0.86 * k / n))) for k in range(n + 1)]
    ring = lambda s, v, g=0: [(cx + (a * s + g) * math.cos(2 * math.pi * k / 48), cy + (b * s + g) * math.sin(2 * math.pi * k / 48), z + h * v) for k in range(48)]
    P.sweep(it, [ring(s, v) for (s, v) in prof], m, False, False)
    for (s, v) in prof: P.sweep(it, [ring(s, v + 0.006, 1.6), ring(s, v - 0.006, 1.6)], 'sand' if 'sand' in c.MATS else m, False, False)
    P.tube(it, [(cx, cy, z + h * 0.97), (cx, cy, ztop)], 2.2, 'metal', 6); c.CYL(it, cx, cy, 46, ztop - 16, ztop, 'archw' if 'archw' in c.MATS else 'white', 24)


# ---------------------------------------------------------------- rooms
def drop(c, *names):
    c.ITEMS[:] = [i for i in c.ITEMS if i['name'] not in names]


def entrance(c, wood='oakl', panel='oakl', top='traver', metal='gold'):
    """The entrance after K.foyer(c, 'soft'): the tall shoe units beside the kitchen pier go, and an open bench nook takes their
    place - seat, two shoe shelves, a reeded back, pegs, a lit shelf and a round mirror. The DB box keeps its flush door."""
    B = c.B; drop(c, 'Foyer_Shoe_Bench_Curved', 'Foyer_Shoe_Cabinet_with_Grab_and_Go_Niche', 'Foyer_Entry_Runner_Rug')
    XW, YA, YB = 3740, 6712, 7540
    it = c.item('Foyer_Open_Bench_Nook_Reeded_Back', 'Furniture')
    B(it, XW - 16, XW, YA, YB, 520, 2060, panel); reeded(c, it, [(XW - 16, YA + 6), (XW - 16, YB - 4)], 520, 2060, wood, 10, 22.0)
    seat = lambda d, o: round_poly([(XW, YB - o), (XW - d + o, YB - o), (XW - d + o, YA + o), (XW, YA + o)], [0, 40, 150, 0], 10)
    P.soft_slab(c, it, seat(420, 0), 408, 446, wood, 10, 2); P.soft_slab(c, it, seat(420, 14), 446, 500, 'seatb', 24, 4)
    for z in (110, 262): P.soft_slab(c, it, seat(380, 20), z, z + 18, wood, 5, 2)
    B(it, XW - 380, XW, YB - 24, YB, 0, 408, wood)
    P.soft_slab(c, it, seat(250, 0), 2060, 2092, wood, 8, 2); B(it, XW - 60, XW - 46, YA + 60, YB - 30, 2052, 2060, 'led'); B(it, XW - 330, XW - 316, YA + 170, YB - 50, 400, 408, 'led')
    for y in (6830, 6960, 7090): P.tube(it, [(XW - 24, y, 1660), (XW - 78, y, 1672)], 9, metal, 12); P.ellipsoid(it, XW - 82, y, 1673, 9, 15, 15, metal, 16, 8)
    it = c.item('Foyer_Round_Mirror_over_Bench', 'Decor')
    on_x(c, it, XW - 26, ellipse(7330, 1480, 196, 196, 56), -12, 0, metal); on_x(c, it, XW - 38, ellipse(7330, 1480, 187, 187, 56), -3, 0, 'mirror')
    it = c.item('Foyer_Nook_Styling', 'Decor')
    K.shoe_pair(c, it, 3560, 6930, 128, 1, 'sneaker', 0.03); K.shoe_pair(c, it, 3560, 7240, 128, 1, 'loafer', 0.0); K.shoe_pair(c, it, 3560, 7080, 280, 1, 'slipper', 0.0); K.shoe_pair(c, it, 3560, 7380, 280, 1, 'loafer', 0.02)
    for (y, h) in ((6900, 190), (7230, 230)):                                             # two lidded baskets on the shelf
        P.soft_slab(c, it, c.RRECT(3520, 3726, y - 130, y + 130, 36, 6), 2092, 2092 + h, 'cane', 16, 3); P.soft_slab(c, it, c.RRECT(3516, 3730, y - 134, y + 134, 38, 6), 2092 + h, 2092 + h + 16, wood, 5, 2)
    P.cushion3d(c, it, (3690, 6850, 662), (0.0, 1.0, 0.0), P._vec_tilt((-1.0, 0.0), 14), 330, 320, 110, 'sand', 0.5)
    it = c.item('Foyer_Kitchen_Pier_Panel', 'Furniture'); B(it, 3740, 3990, 6692, 6700, 0, 2650, K.WM)


def lighter_wardrobes(c, keep_br3_arm=False):
    """Fewer tall units: the master's cabinet beside the window goes, and so does the short arm of bedroom 3's L-shaped wardrobe with
    its nook. Patches the false ceilings that stopped at them and drops their plinth lights."""
    B = c.B; drop(c, 'Master_Tall_Cabinet', 'Bedroom3_Bedside_Nook_Open_to_Room', 'Bedroom3_L_Wardrobe')
    it = c.item('Bedroom3_Wardrobe', 'Furniture'); c.cabinet(it, '-y', 5860, 7440, 3200, 600, 0, 2650, 3, K.WM, 100, [2250], None, round1=K.CR)
    it = c.item('False_Ceiling_Patches', 'False_Ceiling'); B(it, 5850, 6240, 2300, 3200, 2560, 2650, 'fceil'); B(it, 13750, 14350, 350, 1247, 2560, 2650, 'fceil')


def fix_leds(c):
    for it in c.ITEMS:
        if it['name'] == 'LED_Strips_Under_Carpentry_Warm_3000K':
            gone = ((6195, 2330), (6195, 2780), (13775, 380)); it['boxes']['led'] = [b for b in it['boxes']['led'] if (b[0], b[2]) not in gone]
            c.B(it, 5880, 6273, 3225, 3245, 94, 100, 'led')


def headboard_wall(c, wall, panel='oakl', reed='oakl', art=None, metal='gold'):
    """Master bed wall (x 14350): reeded timber to 1.12 m with a lit ledge along the top, a soft plaster field above it, a relief in place of
    the painting, and the wall lights set on the plaster."""
    B = c.B; drop(c, 'Master_Painting_above_Bed', 'Master_Bedside_Wall_Sconces', 'Master_Bedside_Tables'); X, YA, YB = 14350, 1252, 4150          # stops short of the wardrobe (y 4400), whose last doors and drawers need the room
    it = c.item('Master_Headboard_Wall_Reeded_with_Ledge', 'Furniture')
    B(it, X - 10, X, YA, YB, 1150, 2560, wall); B(it, X - 18, X, YA, YB, 0, 1120, panel); reeded(c, it, [(X - 18, YA + 4), (X - 18, YB - 4)], 60, 1112, reed, 10, 22.0); B(it, X - 30, X, YA, YB, 0, 60, panel)
    P.soft_slab(c, it, [(X - 92, YA), (X, YA), (X, YB), (X - 92, YB)], 1120, 1148, panel, 8, 2); B(it, X - 24, X - 12, YA + 30, YB - 30, 1148, 1154, 'led')
    it = c.item('Master_Relief_above_Bed', 'Decor'); relief(c, it, X - 10, -1, 2330, 3200, 1430, 2030, art or 'stems', panel)
    it = c.item('Master_Ledge_Styling', 'Decor'); P.vase(it, X - 56, 3560, 1148, 32, 150); book_stack(c, it, X - 52, 2060, 1148, 2, 190, 70)
    it = c.item('Master_Bedside_Wall_Sconces', 'Lighting')
    for cy in (1635, 3895): P.bedside_sconce(c, it, X - 10, cy, -1, 1420)
    it = c.item('Master_Floating_Bedside_Drawers', 'Furniture')
    for (a, b) in ((1400, 1800), (3730, 4130)):
        fr = J.Fr(c, '-x', X - 420); J.carcass(c, it, fr, a, b, 400, 330, 520, panel, df=66.0)                    # one deep drawer; its front carries the two rounded corners
        J.drawer(c, it, fr, a, b, 332, 512, panel, 380, 'night', d0=0.0, th=63.0, hb=120, top=500, inset=22, front=lambda p, a=a, b=b: P.soft_slab(c, p, round_poly([(X - 357, a), (X - 357, b), (X - 420, b), (X - 420, a)], [0, 60, 60, 0], 8), 332, 512, panel, 6, 2))
        B(it, X - 340, X - 336, a + 14, b - 14, 505, 520, 'reveal')
        P.soft_slab(c, it, round_poly([(X - 20, a - 6), (X - 20, b + 6), (X - 428, b + 6), (X - 428, a - 6)], [0, 64, 64, 0], 8), 520, 536, 'traver', 5, 2)
        B(it, X - 300, X - 286, a + 60, b - 60, 324, 330, 'led')
    it = c.item('Master_Bedside_Styling', 'Decor'); book_stack(c, it, X - 200, 3900, 536, 2, 170, 120); P.vase(it, X - 160, 1520, 536, 38, 110)


def master_corner(c, wood='oakl', metal='gold'):
    """Between the master window and the bed: a tall cabinet or a dressing table (views_common.master_corner says which is the plan's own)."""
    it = c.item('Master_Tall_Cabinet_by_Window', 'Master_Corner_Cabinet')
    c.cabinet(it, '-x', 350, 1247, 13750, 600, 0, 2560, 2, K.WM, 100, [2250], None, round1=K.CR); c.B(it, 13775, 13795, 380, 1120, 94, 100, 'led')      # up to the false ceiling
    vanity(c, wood, metal)


def vanity(c, wood='oakl', metal='gold', lay='Master_Corner_Dresser'):
    """Dressing table by the master window, in place of the tall cabinet: light from the side, one drawer line, round mirror, stool."""
    X = 14350; it = c.item('Master_Dressing_Table_by_Window', lay)
    P.soft_slab(c, it, round_poly([(X, 1096), (X, 1230), (X - 430, 1230), (X - 430, 1096)], [0, 120, 40, 0], 10), 610, 744, wood, 10, 2)                        # rounded end by the bed, fixed
    fr = J.Fr(c, '-x', X - 430); J.carcass(c, it, fr, 380, 1096, 430, 610, 744, wood, df=21.0); J.drawer(c, it, fr, 380, 1094, 612, 736, wood, 400, 'vanity', d0=0.0, hb=78, top=728, inset=20)
    P.soft_slab(c, it, round_poly([(X, 374), (X, 1236), (X - 438, 1236), (X - 438, 374)], [0, 124, 44, 0], 10), 744, 760, 'traver', 5, 2)
    it = c.item('Master_Dressing_Mirror_Round_Halo', lay)
    on_x(c, it, X, ellipse(805, 1330, 300, 300, 60), -16, 0, 'cove'); on_x(c, it, X - 16, ellipse(805, 1330, 285, 285, 60), -10, 0, metal); on_x(c, it, X - 26, ellipse(805, 1330, 277, 277, 60), -3, 0, 'mirror')
    P.lathe(it, X - 130, 500, 760, [(34, 0), (38, 8), (38, 60), (20, 70), (0, 70)], 'ceramic', 24); P.lathe(it, X - 190, 580, 760, [(18, 0), (20, 6), (20, 96), (9, 104), (9, 126), (0, 126)], metal, 20); book_stack(c, it, X - 180, 1060, 760, 2, 170, 120)
    it = c.item('Master_Dressing_Stool_Boucle', lay)
    P.soft_slab(c, it, ellipse(13640, 800, 205, 205, 40), 60, 430, 'loungeb', 60, 5); P.lathe(it, 13640, 800, 0, [(170, 0), (176, 60), (0, 60)], wood, 32)


def wall_shelves(c, x0, ya, yb, zs, depth, wood='walnut', metal='bronze', back=None):
    """Open shelves on slim uprights, books and objects on them; light under every second shelf."""
    B = c.B; it = c.item('Living_Open_Bookshelf_on_Uprights', 'Furniture')
    if back: B(it, x0, x0 + 12, ya - 20, yb + 20, zs[0], 2550, back[0]); reeded(c, it, [(x0 + 12, ya - 12), (x0 + 12, yb + 12)], zs[0], 2550, back[1], 10, 23.0)
    xb = x0 + (26 if back else 4); n = 3
    for k in range(n + 1): y = ya + (yb - ya) * k / float(n); B(it, xb, xb + 14, y - 7, y + 7, zs[0], 2550, metal); B(it, xb + depth - 30, xb + depth - 16, y - 7, y + 7, zs[0], 2550, metal)
    for j, z in enumerate(zs[1:]):
        P.soft_slab(c, it, [(xb, ya - 14), (xb + depth, ya - 14), (xb + depth, yb + 14), (xb, yb + 14)], z, z + 26, wood, 7, 2)
        if j % 2 == 0: B(it, xb + 20, xb + 32, ya, yb, z - 6, z, 'led')
    return xb
