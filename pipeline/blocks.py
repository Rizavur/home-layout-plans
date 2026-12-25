# Room blocks shared across plans (rebuild of the 11 Nov v2 blocks).
import math
import planlib as P
import joinery as J
WM = 'greige'; WHM = 'gold'

def fixtures(c):
    c.build_fixtures()

def kitchen_front_wall(c, lay='Kitchen_Closed'):
    it = c.item('Kitchen_Front_Wall_x4940_7840_new', lay); c.B(it, 4940, 7840, 6700, 6800, 0, 2250, 'wallk')

SHOE_MATS = {'shoe_cognac': ('Shoe_Leather_Cognac', 122, 74, 44, 255), 'shoe_canvas': ('Shoe_Canvas_Off_White', 192, 190, 184, 255),
             'shoe_sole': ('Shoe_Sole_White_Rubber', 238, 236, 230, 255), 'shoe_inner': ('Shoe_Lining_Dark', 46, 42, 40, 255),
             'slip_felt': ('Slipper_Felt_Grey', 152, 150, 146, 255), 'slip_sole': ('Slipper_Sole_Cork', 178, 142, 104, 255)}


def _foot(cx, cy, L, W, toe, ang, n=28):
    """Plan outline of one shoe: rounded heel, widest at the ball, toe slightly pointed. toe: +1 / -1 along x."""
    pts = []
    ca, sa = math.cos(ang), math.sin(ang)
    for k in range(n):
        t = 2 * math.pi * k / n
        u = math.cos(t)                                    # +1 at the toe, -1 at the heel
        hw = W / 2.0 * (0.78 + 0.22 * math.sin(math.pi * (u + 1) / 2.0) - 0.15 * max(u, 0) ** 3)
        x, y = toe * u * L / 2.0, math.sin(t) * hw
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def _lerp(xs, ys, x):
    if x <= xs[0]: return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]: t = (x - xs[i - 1]) / (xs[i] - xs[i - 1]); return ys[i - 1] + t * (ys[i] - ys[i - 1])
    return ys[-1]


def _half_width(u, W):
    """Half the width of a foot at u (0 heel .. 1 toe): narrow round heel, widest at the ball, tapering toe."""
    v = 2 * u - 1
    return W / 2.0 * (0.80 + 0.22 * math.sin(math.pi * u) - 0.18 * max(v, 0) ** 3) * max(0.0, 1 - v * v) ** 0.32


def shoe_pair(c, it, cx, cy, z, toe, kind, ang=0.0):
    """A pair of shoes side by side, toes towards toe (±1 along x). kind: 'sneaker' | 'loafer' | 'slipper'.
    The uppers are one moulded surface (cross-sections swept heel to toe), on a soft rubber or cork sole."""
    c.MATS.update(SHOE_MATS)
    L, W = (255, 94) if kind == 'slipper' else (272, 100)
    for side in (-1, 1):
        a = ang + side * math.radians(4)
        ax, ay = toe * math.cos(a), toe * math.sin(a)                     # along the shoe, towards the toe
        lx, ly = -ay, ax                                                  # across the shoe
        scx, scy = cx, cy + side * 60
        def at(u, s, zz):
            d = (u - 0.5) * L
            return (scx + ax * d + lx * s, scy + ay * d + ly * s, zz)
        out = _foot(scx, scy, L, W, toe, a, 32)
        if kind == 'slipper':
            P.soft_slab(c, it, out, z, z + 9, 'slip_sole', 4, 2)                                          # rubber tread
            P.soft_slab(c, it, P._offset(out, -2), z + 9, z + 24, 'slip_felt', 6, 2)                      # felt footbed, eased edge
            us = [0.52 + 0.30 * k / 6.0 for k in range(7)]                                                # felt band arching over the toes
            rings = []
            for j in range(15):
                th = math.pi * j / 14.0
                def pt(u, inset):
                    hw = _half_width(u, W) + 2 - inset; H = 44 - 10 * ((u - 0.52) / 0.30) ** 2 - inset
                    return at(u, hw * math.cos(th), z + 22 + H * max(0.0, math.sin(th)) ** 0.7)
                rings.append([pt(u, 0) for u in us] + [pt(u, 5) for u in reversed(us)])
            P.sweep(it, rings, 'slip_felt')
            continue
        upm, solem = ('shoe_canvas', 'shoe_sole') if kind == 'sneaker' else ('shoe_cognac', 'shoe_inner')
        hs = 24 if kind == 'sneaker' else 12
        P.soft_slab(c, it, P._offset(out, 2), z, z + hs, solem, 7 if kind == 'sneaker' else 4, 2)        # sole, a touch wider than the upper
        if kind == 'sneaker':
            us, hh = [0.0, 0.05, 0.36, 0.48, 0.62, 0.80, 0.93, 1.0], [34, 46, 46, 52, 46, 34, 24, 10]
        else:
            us, hh = [0.0, 0.05, 0.36, 0.48, 0.62, 0.80, 0.93, 1.0], [26, 36, 36, 40, 36, 28, 20, 8]
        zs = z + hs - 2
        rings = []
        N = 22
        for k in range(N + 1):
            u = 0.015 + 0.975 * k / float(N)
            hw = max(4.0, _half_width(u, W) - 4); h = _lerp(us, hh, u)
            rings.append([at(u, hw * math.cos(t), zs + h * math.sin(t) ** 0.35) for t in (math.pi * j / 14.0 for j in range(15))])
        P.sweep(it, rings, upm)
        # the opening, with a padded collar round it
        ring = []
        for j in range(20):
            t = 2 * math.pi * j / 20.0
            u = 0.22 + 0.15 * math.cos(t); hw = (_half_width(u, W) - 4) * 0.66 * abs(math.sin(t)) ** 0.9 * (1 if math.sin(t) >= 0 else -1)
            ring.append(at(u, hw, zs + hh[1] + 1.5))
        c.PRZ(it, [(p[0], p[1]) for p in ring], zs + 10, zs + hh[1] + 1.0, 'shoe_inner')               # dark lining seen through the opening
        P.tube(it, ring + [ring[0]], 5, upm, 8)                                                        # padded collar
        if kind == 'sneaker':
            for k in range(5):                                                                             # laces across the tongue
                u = 0.44 + 0.065 * k; hw = (_half_width(u, W) - 4) * 0.42; h = _lerp(us, hh, u)
                P.tube(it, [at(u, -hw, zs + h * 0.93), at(u, 0, zs + h + 2.5), at(u, hw, zs + h * 0.93)], 2.2, solem, 6)
        else:
            u = 0.62; hw = (_half_width(u, W) - 4) * 0.55; h = _lerp(us, hh, u)                           # loafer strap
            P.tube(it, [at(u, -hw, zs + h * 0.85), at(u, 0, zs + h + 2), at(u, hw, zs + h * 0.85)], 4, 'shoe_inner', 6)


REED = ['oakl', 'oakl']      # timber of the reeded corner at the entrance: core, reeds (a plan sets its own)


def foyer(c, corner='round'):
    B, PRZ, ARC, CYL, RRECT, cabinet = c.B, c.PRZ, c.ARC, c.CYL, c.RRECT, c.cabinet
    it = c.item('Foyer_Cabinet_Run_with_Display', 'Furniture')
    if corner == 'round':
        cen = (1850, 6530); r = 230
        poly = [cen] + ARC(cen[0], cen[1], r, -90, 0, 10)
        PRZ(it, poly, 0, 100, 'charcoal')
        for zz in (100, 700, 1250, 1800, 2250): PRZ(it, poly, zz, zz + 25, 'marble' if zz == 700 else WM)
        PRZ(it, poly, 2625, 2650, WM); B(it, 1850, 1870, 6300, 6530, 100, 2625, 'greige')
        CYL(it, 1960, 6440, 50, 125, 330, 'ceramic', 16); CYL(it, 1950, 6430, 45, 1275, 1420, 'gold', 16)
        PRZ(it, ARC(cen[0], cen[1], r + 6, -90, 0, 16) + ARC(cen[0], cen[1], r + 1, 0, -90, 16), 100, 2625, 'glass')
    elif corner == 'flush':
        # Plan D: the hall run's rounded corner unit ends at y 6300; carry on with a plain tall door, flush and square
        cabinet(it, '+x', 6300, 6530, 2080, 230, 0, 2650, 1, WM, 100, [2100], None)
        B(it, 2078, 2082, 6296, 6300, 100, 2650, 'reveal')
    elif corner == 'soft':
        # Plans A and D: the run ends in one solid rounded corner, reeded in the plan's own timber
        R = 150; pts = [(1850, 6530), (1850, 6300), (2068 - R, 6300)] + ARC(2068 - R, 6300 + R, R, -90, 0, 14)[1:] + [(2068, 6530)]
        PRZ(it, P._offset(pts, -45), 0, 100, WM); PRZ(it, pts, 100, 2650, REED[0])
        import refine as RF; RF.reeded(c, it, pts[1:], 100, 2650, REED[1], 11, 23.0)
    elif corner == 'niche':
        # straight end panel flush with the study wall, open niche for keys and daily items (Plan C)
        B(it, 1850, 2020, 6300, 6530, 0, 100, WM); B(it, 1850, 2080, 6300, 6530, 2560, 2650, WM)   # plinth set back 60 like the cabinets'
        cabinet(it, '+x', 6300, 6530, 2080, 230, 100, 950, 1, WM, 0, None, None)
        cabinet(it, '+x', 6300, 6530, 2080, 230, 1350, 2560, 1, WM, 0, None, None)
        B(it, 1850, 1880, 6300, 6530, 950, 1350, 'walnut')
        B(it, 1880, 2080, 6300, 6318, 950, 1350, WM); B(it, 1880, 2080, 6512, 6530, 950, 1350, WM)
        B(it, 1880, 2080, 6318, 6512, 950, 975, 'marble'); B(it, 1880, 2080, 6318, 6512, 1332, 1350, WM)
        B(it, 2040, 2062, 6322, 6508, 1326, 1332, 'led')
        c.PRZ(it, c.RRECT(1915, 2045, 6335, 6445, 12, 3), 975, 985, 'gold')
        CYL(it, 1965, 6480, 22, 975, 1060, 'ceramic', 14)
    else:
        # square end column, flush with the new entrance partition (Plan B / E)
        B(it, 1850, 2020, 6300, 6530, 0, 100, WM); B(it, 1850, 2080, 6300, 6530, 2560, 2650, WM)   # plinth set back 60 like the cabinets'
        B(it, 1860, 2080, 6300, 6320, 100, 2560, WM); B(it, 1860, 1880, 6320, 6530, 100, 2560, WM)
        for zz in (700, 1450):
            B(it, 1880, 2080, 6320, 6530, zz, zz + 25, 'marble'); B(it, 1885, 2075, 6325, 6345, zz + 25 + 330 - 6, zz + 25 + 330, 'led')
        B(it, 2083, 2088, 6322, 6528, 104, 2556, 'glass')
        CYL(it, 1980, 6430, 55, 725, 900, 'ceramic', 16); CYL(it, 1975, 6425, 45, 1475, 1560, 'sculpt', 14)
    B(it, 1850, 2080, 6530, 6647, 0, 2650, WM); B(it, 1850, 2080, 6647, 7453, 2100, 2650, WM)
    for (a0, a1) in ((7453, 7850), (7853, 8250)): cabinet(it, '+x', a0, a1, 2080, 230, 0, 2650, 1, WM, 100, [2100], 'bar', hm=WHM)
    it = c.item('Shelter_Door_Panel_Jambs', 'Furniture'); B(it, 1850, 1870, 6647, 6660, 0, 2100, WM); B(it, 1850, 1870, 7440, 7453, 0, 2100, WM)
    it = c.item('Shelter_Door_Concealed_Jib_Panel_Push_to_Open', 'Shelter_Jib_Door'); B(it, 2058, 2080, 6652, 7448, 12, 2096, WM)
    it = c.item('Shelter_Jib_Panel_Full_Length_Mirror', 'Shelter_Jib_Door')
    B(it, 2080, 2085, 6745, 7355, 215, 1985, 'mirror'); B(it, 2080, 2088, 6730, 6745, 200, 2000, 'gold'); B(it, 2080, 2088, 7355, 7370, 200, 2000, 'gold')
    B(it, 2080, 2088, 6745, 7355, 200, 215, 'gold'); B(it, 2080, 2088, 6745, 7355, 1985, 2000, 'gold')
    it = c.item('Shelter_Door_Handles', 'Doors'); c.lever(it, 'x', 1745, 1, 6780, 1000, 1, 'steel')
    # Shoe bench (y 6700-7150) + shoe cabinet with grab-and-go niche (y 7150-7550), clear of the DB box (y 7550-8250).
    # Open, floating shoe bench with a curved end (no side boards), y 6718-7140, wall-hung from x 3740.
    it = c.item('Foyer_Shoe_Bench_Curved', 'Furniture')
    R = 120                                                                                                 # radius of the rounded open end (tight, like the cabinets')
    seat = P._dedupe([(3740, 7140), (3330, 7140)] + c.ARC(3330 + R, 6718 + R, R, 180, 270, 18) + [(3740, 6718)])
    P.soft_slab(c, it, seat, 400, 440, 'walnut', 12, 2)                                                       # seat board
    P.soft_slab(c, it, P._offset(seat, -12), 440, 495, 'fabric', 22, 3)                                      # seat cushion
    B(it, 3345, 3360, 6718 + R, 7130, 394, 400, 'led')                                                       # glow under the floating seat
    shelf = P._offset(seat, -40)
    P.soft_slab(c, it, shelf, 120, 138, 'walnut', 6, 2)                                                       # floating shoe tray
    B(it, 3720, 3740, 6718, 7140, 500, 1950, 'walnut'); B(it, 3700, 3720, 6760, 7110, 650, 1050, 'fabric') # timber back + padded back rest
    # short upper cabinet (1950-2650) whose open end is curved like the seat – no flat side panel facing the hall
    top = P._dedupe([(3740, 7150), (3300, 7150)] + c.ARC(3300 + R, 6700 + R, R, 180, 270, 18) + [(3740, 6700)])
    c.PRZ(it, P._dedupe([(3740, 6845), (3300, 6845)] + c.ARC(3300 + R, 6700 + R, R, 180, 270, 18) + [(3740, 6700)]), 1950, 2650, WM)      # rounded end, fixed
    cabinet(it, '-x', 6845, 7150, 3300, 440, 1950, 2650, 1, WM, 0, [2290], None)                               # behind the two doors: a compartment each
    c.PRZ(it, P._offset(top, -25), 1944, 1950, 'led')                                                        # soft light onto the bench
    shoe_pair(c, it, 3585, 6985, 138, 1, 'sneaker', 0.03)          # trainers on the tray, heels out
    shoe_pair(c, it, 3150, 6935, 0, -1, 'slipper', -0.06)          # house slippers in front of the bench, ready to step into
    it = c.item('Foyer_Shoe_Cabinet_with_Grab_and_Go_Niche', 'Furniture')
    cabinet(it, '-x', 7150, 7550, 3290, 450, 150, 1000, 1, WM, 0, None, None)          # floating shoe cabinet, slipper gap below
    B(it, 3320, 3350, 7160, 7540, 144, 150, 'led')
    shoe_pair(c, it, 3580, 7350, 0, 1, 'loafer', 0.0)             # loafers in the gap under the floating cabinet
    B(it, 3290, 3740, 7150, 7168, 1000, 1350, WM); B(it, 3290, 3740, 7532, 7550, 1000, 1350, WM)
    B(it, 3720, 3740, 7168, 7532, 1018, 1350, 'walnut'); B(it, 3285, 3720, 7168, 7532, 1000, 1018, 'marble'); B(it, 3320, 3350, 7180, 7520, 1344, 1350, 'led')
    cabinet(it, '-x', 7150, 7550, 3290, 450, 1350, 2650, 1, WM, 0, [2100], None)
    PRZ(it, RRECT(3420, 3620, 7200, 7380, 20, 3), 1018, 1030, 'gold'); CYL(it, 3560, 7460, 36, 1018, 1180, 'sculpt', 12)
    it = c.item('Foyer_DB_Box_Access_Door', 'Furniture')
    B(it, 3310, 3490, 7550, 7568, 0, 2650, WM); B(it, 3310, 3490, 8232, 8250, 0, 2650, WM)       # side panels clear of the DB box
    fr = J.Fr(c, '-x', 3290)                                                                          # a pair of flush push-to-open doors in front of the DB box
    for (a, b, h) in ((7553, 7898.5, 'a0'), (7901.5, 8247, 'a1')): J.door(c, it, fr, a, b, 6, 2644, WM, h, 'cupboard', d0=0.0, gaps=(3, 1.5, 0, 0) if h == 'a0' else (1.5, 3, 0, 0))
    it = c.item('Foyer_Entry_Runner_Rug', 'Decor'); PRZ(it, RRECT(2250, 3150, 6450, 8150, 40, 4), 0, 10, 'rug2')
    it = c.item('Shelter_Freestanding_Cabinets_not_fixed_to_walls', 'Furniture'); cabinet(it, '+x', 6570, 8630, 610, 350, 250, 2300, 4, WM, 0, [1900], None)
    fs = J.Fr(c, '+x', 610); fs.box(it, 6570, 8630, 60, 350, 0, 60, WM); fs.box(it, 6570, 8630, 4, 350, 60, 78, WM); fs.box(it, 6570, 8630, 340, 350, 78, 250, WM)          # doors clear the mattress and pillow; an open shelf for shoes under them
    for y in (6570, 7085, 7591, 8097, 8612): fs.box(it, y, y + 18, 4, 340, 78, 250, WM)
    J.fill(c, it, fs, 'shoes', 6600, 7070, 20, 320, 78, 160); J.fill(c, it, fs, 'boxes', 7620, 8080, 20, 320, 78, 160)
    # Helper's tri-fold mattress, 800 x 1850 x 100 mm (a little smaller than a standard single), laid out for the night.
    # Room left: ~110 mm to the (now 350 deep) cabinet fronts and ~80 mm to the east wall; it folds to 800 x 617 x 300 mm and stands by the cabinets by day.
    it = c.item('Shelter_Helper_Trifold_Mattress_800x1850_laid_out', 'Furniture')
    MX0, MX1, MY0, MY1 = 720, 1520, 6700, 8550
    seg = (MY1 - MY0) / 3.0
    for k in range(3):
        y0, y1 = MY0 + k * seg + (3 if k else 0), MY0 + (k + 1) * seg - (3 if k < 2 else 0)
        P.soft_slab(c, it, c.RRECT(MX0, MX1, y0, y1, 30, 4), 0, 100, 'matf', 30, 3)
    for k in (1, 2): B(it, MX0 + 20, MX1 - 20, MY0 + k * seg - 3, MY0 + k * seg + 3, 8, 92, 'charcoal')    # fold seams
    it = c.item('Shelter_Helper_Pillow_and_Folded_Blanket', 'Decor')
    P.soft_slab(c, it, c.RRECT(MX0 + 90, MX1 - 90, MY0 + 50, MY0 + 400, 70, 5), 100, 230, 'linen2', 55, 3)
    P.soft_slab(c, it, c.RRECT(MX0 + 30, MX1 - 30, MY1 - 560, MY1 - 60, 40, 4), 100, 160, 'duvet', 25, 2)

def top_round(x0, x1, y0, y1, r1, r0=0):
    """A slab with its two corners at x0 rounded: r1 at y1, r0 at y0."""
    a = [(x0 + r0 - r0 * math.sin(q), y0 + r0 - r0 * math.cos(q)) for q in [math.pi / 2 * k / 12 for k in range(13)]] if r0 else [(x0, y0)]
    b = [(x0 + r1 - r1 * math.cos(q), y1 - r1 + r1 * math.sin(q)) for q in [math.pi / 2 * k / 12 for k in range(13)]] if r1 else [(x0, y1)]
    return a + b + [(x1, y1), (x1, y0)]


CR = 120      # radius of the free cabinet corners in the rooms

def pantry_drawers(c, it, front, depth, bay, run, m):
    """Dry pantry facing -x: two columns of two deep drawers, and one drawer over the robot vacuum's bay in line with the upper row."""
    c.cabinet(it, '-x', run[0], run[1], front, depth, 0, 850, 2, m, 100, [480], None, kinds=['drawer', 'drawer'], use='dry')
    c.cabinet(it, '-x', bay[0], bay[1], front, depth, 480, 850, 1, m, 0, None, None, kinds=['drawer'], use='cutlery', round0=90)
    J.curved_end(c, it, J.Fr(c, '-x', front), bay[0], 90, 1, depth, [(0, 480)], m)      # the corner at the corridor is round, down to the floor


def fluted_console(c, it, face, back, front, y0, y1, n=3, z0=240, z1=480, m='walnut', reed='walnut2'):
    """Television console with fluted walnut drawers, one rounded end (at y0), under a stone top. front: the plane the flutes sit on."""
    s = 1 if face == '+x' else -1; x0, x1 = min(back, front), max(back, front); E = 132.0
    c.PRZ(it, c.RR(x0, x1, y0, y0 + E, 110, (1, 0, 0, 0) if s > 0 else (0, 0, 0, 1)), z0, z1, m)
    def flutes(p, a, b):
        k = max(1, int((b - a) / 30.0)); w = (b - a) / float(k)
        for i in range(k): c.CYL(p, front, a + w * (i + .5), 13, z0 + 22, z1 - 24, reed, 8)
    flutes(it, y0 + 104, y0 + E)
    J.console(c, it, J.Fr(c, face, front), y0, y1, n, abs(front - back), z0, z1, m, flutes, round0=True, corner=E)


def appliance_bay(c, it, face, a0, a1, front, D, z0, z1, m, hole):
    """An open bay for a built-in appliance: hollow, with trims to the appliance's frame. hole = (a0, a1, z0, z1) of the appliance."""
    fr = J.Fr(c, face, front); J.carcass(c, it, fr, a0, a1, D, z0, z1, m, df=20.0, lining=False)
    for (p, q, e, f) in ((a0, hole[0], z0, z1), (hole[1], a1, z0, z1), (hole[0], hole[1], z0, hole[2]), (hole[0], hole[1], hole[3], z1)): fr.box(it, p, q, 2, 20, e, f, m)


def sliding_cabinet(c, it, grip):
    """Plans A and H, study: a full-height cabinet facing -x with two sliding doors, shelves for files and boxes behind them."""
    B = c.B; fr = J.Fr(c, '-x', 7778); B(it, 7880, 8400, 5110, 6700, 0, 100, WM); J.carcass(c, it, fr, 5110, 6700, 622, 100, 2650, WM, df=44.0)
    fr.box(it, 5123, 6687, 0, 60, 2622, 2637, WM); q = J.inner(it); fr.box(q, 5897, 5913, 44, 612, 116, 2634, 'cabin')
    for (a0, a1, d, by, g) in ((5112, 5935, 22, 752, (5880, 5900)), (5885, 6698, 0, -764, (5905, 5925))):
        lf = J.slider(c, it, fr, a0, a1, 100, 2620, by); fr.box(lf, a0, a1, d, d + 20, 100, 2620, WM); fr.box(lf, g[0], g[1], d - 2, d + 1, 850, 1650, grip)
        b0, b1 = (5126, 5897) if d else (5913, 6684); J.inside(c, it, fr, b0, b1, 622, 116, 2634, 'files', [lf], WM, df=46.0)


DIN_L, DIN_S = 'Dining_Large', 'Dining_Small'      # option layers: the plan's own table, or the 1.6 m table for 6


def dining6(c, xc, yc, y0, y1):
    """Option: a 1600 x 900 table for 6 (3 + 3) centred on (xc, yc), with a shorter pendant over it."""
    t = (xc - 800, xc + 800, yc - 450, yc + 450)
    dy0, dy1 = yc - 450 - 220, yc + 450 + 220                               # chairs tucked as at the big table
    chairs = [(x, dy0, '-y') for x in (xc - 530, xc, xc + 530)] + [(x, dy1, '+y') for x in (xc - 530, xc, xc + 530)]
    P.dining_set(c, t, chairs, lay=DIN_S, sfx='_1600')
    it = c.item('Dining_Centrepiece_1600', DIN_S)
    c.CYL(it, xc - 120, yc, 110, 758, 800, 'ceramic', 24); c.CYL(it, xc + 170, yc, 65, 758, 1050, 'ceramic', 20); c.CYL(it, xc + 170, yc, 32, 1050, 1110, 'ceramic', 14)
    it = c.item('Dining_Linear_Pendant_1600', DIN_S)
    P.dining_pendant(c, it, xc - 500, xc + 500, yc)


def dining9(c):
    B, PRZ, RRECT, CYL = c.B, c.PRZ, c.RRECT, c.CYL
    # 2000 x 1000 table for 8 (3 + 3 + ends); ~810 mm walkway kept on the north side to the bedrooms
    # 900 deep (was 1000) and 100 mm further south: about 900 mm behind the north chairs for the main way to the bedrooms
    chairs = [(x, 4980, '-y') for x in (5500, 6150, 6800)] + [(x, 6320, '+y') for x in (5500, 6150, 6800)] + [(4940, 5650, '-x'), (7360, 5650, '+x')]
    P.dining_set(c, (5150, 7150, 5200, 6100), chairs, lay=DIN_L)
    it = c.item('Dining_Centrepiece_Vase_and_Bowl', DIN_L)
    P.bowl(c, it, 6000, 5650, 758, 120, 55); P.vase(it, 6320, 5650, 758, 75, 340)
    it = c.item('Dining_Linear_Pendant', DIN_L)
    P.dining_pendant(c, it, 5505, 6805, 5650)
    dining6(c, 6150, 5650, 5200, 6100)
    # Cooling: an aircon on the walkway beam just north of the pantry mirror, blowing across the table,
    # and a bladeless tower fan in the corner by the kitchen (no ceiling fan: beam + pendant over the table).
    it = c.item('Dining_Aircon_on_Walkway_Beam', 'Aircon'); P.wall_aircon(c, it, '-x', 8400, 4000, 4900, 2250)
    it = c.item('Dining_Bladeless_Tower_Fan', 'Furniture'); P.bladeless_fan(c, it, 7340, 6550, 6150, 5600)          # clear of the pantry drawers
    it = c.item('Dry_Pantry_on_Toilet_Wall_Cabinet_Mirror_Robot_Bay', 'Furniture')
    pantry_drawers(c, it, 7920, 480, (5010, 5537), (5540, 6690), WM)
    B(it, 7920, 8400, 5517, 5537, 0, 480, WM)
    B(it, 7930, 8390, 5100, 5517, 470, 480, 'charcoal'); B(it, 7970, 8370, 5110, 5507, 466, 470, 'led')
    B(it, 8250, 8390, 5178, 5438, 0, 420, 'metal'); CYL(it, 8115, 5308, 160, 0, 92, 'metal', 32); CYL(it, 8115, 5308, 153, 86, 98, 'charcoal2', 32)   # top disc sunk into the body, 6 mm proud
    PRZ(it, top_round(7910, 8400, 5006, 6690, 0, 100), 850, 880, 'sintered'); B(it, 8378, 8400, 5040, 6660, 900, 2615, 'mirror')
    B(it, 8370, 8400, 5020, 5040, 880, 2635, 'gold'); B(it, 8370, 8400, 6660, 6680, 880, 2635, 'gold'); B(it, 8370, 8400, 5040, 6660, 2615, 2635, 'gold')
    import ceilings; ceilings.dining(c)

def bedrooms(c, br3='bed'):
    # br3: 'bed' adds queen bed, painting and rug; anything else leaves bedroom 3 joinery only
    B, PRZ, RRECT, CYL, cabinet = c.B, c.PRZ, c.RRECT, c.CYL, c.cabinet
    # Bedroom 3 joinery
    it = c.item('Bedroom3_L_Wardrobe', 'Furniture')
    cabinet(it, '+x', 2300, 2747, 6240, 590, 0, 450, 1, WM, 100, None, None, kinds=['drawer'], use='linen')
    cabinet(it, '+x', 2300, 2747, 6240, 590, 1100, 2650, 1, WM, 0, [2250], 'bar', hm=WHM)
    cabinet(it, '+x', 2750, 3197, 6240, 590, 0, 2650, 1, WM, 100, [2250], 'bar', hm=WHM)
    B(it, 5650, 6240, 3200, 3800, 0, 2650, WM); cabinet(it, '-y', 6243, 7440, 3200, 600, 0, 2650, 2, WM, 100, [2250], 'bar', hm=WHM, round1=CR)
    it = c.item('Bedroom3_Bedside_Nook_Open_to_Room', 'Furniture')
    B(it, 5650, 5670, 2300, 2727, 450, 1100, 'charcoal2'); B(it, 5650, 6240, 2727, 2747, 450, 1100, WM)
    B(it, 5670, 6240, 2300, 2727, 450, 475, 'marble'); B(it, 5670, 6240, 2300, 2727, 1080, 1100, WM); B(it, 5690, 6220, 2315, 2712, 1076, 1080, 'led')
    CYL(it, 5950, 2500, 70, 475, 520, 'gold', 16); CYL(it, 5950, 2500, 10, 520, 820, 'gold', 8); CYL(it, 5950, 2500, 110, 820, 980, 'artbg', 20)
    if br3 == 'bed':
        it = c.item('Bedroom3_Queen_Bed', 'Furniture'); P.bed2(c, it, 5850, 7850, 700, 2230, '-x', 2)
        it = c.item('Bedroom3_Painting_above_Bed', 'Decor'); P.painting(c, it, 'x', 5850, 1, 850, 2100, 1300, 2000, 'artw')
        it = c.item('Bedroom3_Rug', 'Decor'); PRZ(it, RRECT(6450, 8250, 500, 2500, 60, 4), 0, 10, 'rug2')
    # Bedroom 2: kids floor bed, or (Design > Bedroom 2) a sofa bed – shown as a sofa or pulled out as a bed
    n0 = len(c.ITEMS)
    kids_floor_bed(c)
    it = c.item('Bedroom2_Painting_above_Bed', 'Decor'); P.painting(c, it, 'x', 11350, -1, 940, 1840, 950, 1550, 'artw')
    # homework desk under the window beside the floor bed: daylight from the front, ~1.1 m kept to walk to the bed
    it = c.item('Bedroom2_Kids_Study_Desk_and_Chair', 'Furniture')
    P.sdesk(c, it, '-y', 950, 9640, 900, 550)            # x 9190-10090: ~200 mm clear of the bed head
    n_ch = len(it['prisms']); nb = {k: len(v) for k, v in it['boxes'].items()}
    c.chair2(it, '-y', 9640, 1330)
    c.MATS['kidchair'] = ('Kids_Chair_White_Shell', 236, 234, 230, 255); c.MATS['kidframe'] = ('Kids_Chair_Pale_Grey_Frame', 196, 196, 192, 255)
    kid = lambda m: 'kidframe' if m in ('metal', 'rubber') else 'kidchair' if m == 'mesh' else m      # white shell, pale grey frame
    it['prisms'] = it['prisms'][:n_ch] + [(a, p_, z0, z1, kid(m)) for (a, p_, z0, z1, m) in it['prisms'][n_ch:]]
    for k in list(it['boxes']):
        new = it['boxes'][k][nb.get(k, 0):]
        if new and kid(k) != k: it['boxes'][k] = it['boxes'][k][:nb.get(k, 0)]; it['boxes'].setdefault(kid(k), []).extend(new)
    T = c.LF('-y', 9640, 950)
    P.desk_lamp(c, it, T, -330, 440)
    for k, (m, hgt) in enumerate((('artbg', 210), ('walnut', 190), ('artbg', 230))):          # a few books upright at the right end
        q = T(350 - k * 26, 380); B(it, q[0] - 11, q[0] + 11, q[1] - 80, q[1] + 80, 750, 750 + hgt, m)
    q = T(120, 230); B(it, q[0] - 150, q[0] + 150, q[1] - 105, q[1] + 105, 750, 762, 'artbg')    # exercise book open on the desk
    for it in c.ITEMS[n0:]: it['layer'] = 'BR2_Kids_Bed'
    haven_sofa_bed(c)
    it = c.item('Bedroom2_Wardrobe', 'Furniture'); cabinet(it, '-y', 9700, 11350, 3200, 600, 0, 2650, 3, WM, 100, [2250], 'bar', hm=WHM, round0=CR)
    # Master
    it = c.item('Master_King_Bed', 'Furniture'); P.bed2(c, it, 12300, 14350, 1840, 3690, '+x', 2)   # 600 mm free on both long sides (skill: bed side clearance)
    it = c.item('Master_Painting_above_Bed', 'Decor'); P.painting(c, it, 'x', 14350, -1, 2150, 3380, 1350, 2050, 'artm')
    it = c.item('Master_Rug', 'Decor'); PRZ(it, RRECT(11850, 13600, 1350, 4150, 60, 4), 0, 10, 'rug1'); PRZ(it, RRECT(11950, 13500, 1450, 4050, 50, 4), 10, 12, 'rug2')
    it = c.item('Master_Bedside_Tables', 'Furniture'); c.nightstand(it, 13950, 14350, 1450, 1820); c.nightstand(it, 13950, 14350, 3710, 4080)
    it = c.item('Master_Tall_Cabinet', 'Furniture'); cabinet(it, '-x', 350, 1247, 13750, 600, 0, 2650, 2, WM, 100, [2250], 'bar', hm=WHM, round1=CR)
    it = c.item('Master_Wardrobe', 'Furniture'); cabinet(it, '-y', 12400, 13861.5, 4400, 600, 0, 2650, 3, WM, 100, [2250], None, round0=CR)
    cabinet(it, '-y', 13861.5, 14350, 4400, 600, 0, 2650, 2, WM, 100, [2250], None, use='fold')          # two narrow doors beside the bed: a full one would hit the bedside table
    it = c.item('Master_Bedside_Wall_Sconces', 'Lighting')
    for cy in (1635, 3895): P.bedside_sconce(c, it, 14350, cy, -1)
    it = c.item('Master_Organic_Wave_Mirror_Backlit', 'Decor')
    mp = []
    N = 120
    for k in range(N):
        t = 2 * math.pi * k / N; co = math.cos(t); s = math.sin(t)
        ru = 470 * (1 + 0.07 * math.sin(3 * t + 0.6) + 0.045 * math.sin(5 * t + 1.3)); rv = 990 * (1 + 0.035 * math.sin(2 * t + 0.2) + 0.03 * math.sin(4 * t + 2.1))
        mp.append((840 + ru * (abs(co) ** 0.8) * (1 if co >= 0 else -1), 1070 + rv * (abs(s) ** 0.9) * (1 if s >= 0 else -1)))
    gl = [(840 + (u - 840) * 1.07, 1070 + (v - 1070) * 1.035) for (u, v) in mp]
    O2 = (11450, 0, 0)
    c.PR3(it, gl, O2, (0, 1, 0), (0, 0, 1), (1, 0, 0), 0, 2, 'cove'); c.PR3(it, mp, O2, (0, 1, 0), (0, 0, 1), (1, 0, 0), 22, 28, 'mirror')
    c.PR3(it, [(840 + (u - 840) * 0.55, 1070 + (v - 1070) * 0.6) for (u, v) in mp], O2, (0, 1, 0), (0, 0, 1), (1, 0, 0), 2, 22, 'charcoal')

CURTAIN_MATS = {'sheer': ('Curtain_Sheer_Light', 242, 238, 230, 150), 'blackout': ('Curtain_Blackout_Dark', 118, 110, 101, 255),
                'blind_l': ('Blind_Light_Screen', 238, 234, 226, 205), 'blind_d': ('Blind_Dark_Blackout', 92, 88, 84, 255)}


def curtain_set(c, lay, name, x0, x1, bands, ztop, zbot):
    """A day (sheer) and a night (blackout) curtain on their own rails, each in two halves meeting in the middle. Drawn
    closed here; the viewer gathers each half to its side (the 'Curtains' switches in the Show tab).
    bands: ((ya, yb) sheer, (ya, yb) blackout) – the depth each curtain's pleats take."""
    c.MATS.update(CURTAIN_MATS)
    it = c.item(name, lay)
    xm = (x0 + x1) / 2.0
    for (ya, yb), mat in zip(bands, ('sheer', 'blackout')):
        yc = (ya + yb) / 2.0
        c.B(it, x0, x1, yc - 6, yc + 6, ztop - 12, ztop, 'steel')                                         # rail
        A = max(4.0, (yb - ya) / 2.0 - 3)                                                                  # fold depth either side of the rail line
        t = 1.6 if mat == 'sheer' else 3.0                                                                 # fabric thickness
        for (xa, xb) in ((x0 + 5, xm - 1), (xm + 1, x1 - 5)):                                              # the halves are split at the middle by doors.py: see the overlap below
            n = max(4, int(round((xb - xa) / 120.0)))                                                      # folds about 120 mm apart, like a wave heading
            M = n * 8
            pts = []
            for k in range(M + 1):
                x = xa + (xb - xa) * k / float(M); y = yc + A * math.sin(2 * math.pi * k / 8.0)
                pts.append((x, y))
            zs = (zbot, zbot + 28, ztop - 14)
            for k in range(M):                                                    # one thin strip per step: faces orient from the strip's own middle
                (xa_, ya_), (xb_, yb_) = pts[k], pts[k + 1]
                rings = [[(xa_, ya_ - t / 2, zz), (xb_, yb_ - t / 2, zz), (xb_, yb_ + t / 2, zz), (xa_, ya_ + t / 2, zz)] for zz in zs]
                P.sweep(it, rings, mat, False, False)


def blind_set(c, lay, name, x0, x1, bands, ztop, zbot):
    """A day (screen) and a night (blackout) roller blind under the beam; the viewer rolls each up into the cassette."""
    c.MATS.update(CURTAIN_MATS)
    it = c.item(name, lay)
    c.B(it, x0, x1, bands[0][0] - 12, bands[1][1] + 12, ztop, ztop + 55, 'white')                       # cassette
    for (ya, yb), mat in zip(bands, ('blind_l', 'blind_d')):
        c.B(it, x0 + 15, x1 - 15, ya, yb, zbot + 25, ztop, mat)
        c.B(it, x0 + 15, x1 - 15, ya - 3, yb + 3, zbot, zbot + 25, mat)                                   # bottom bar


BED_WINDOWS = (('BR3', 5850, 8150, 8150), ('BR2', 9150, 11350, 11350), ('MBR', 11450, 14350, 13750))   # room, wall to wall, ceiling curtain end


def curtains_bed(c, desks3=False):
    """Bedroom windows, four ways (Design > Bedroom windows). The window wall is y 0-150 below the sill (1000), the beam
    y 0-350 with its underside at 2250, so there is a 200 mm recess under the beam.
      Win_*_V1  curtains to the floor on a track under the beam (as before)
      Ledge_*   ledge cabinet in the recess: 1 m high, small doors, a timber ledge level with the sill
      Win_*_V2  with the ledge: curtains from the ceiling just past the beam, to the floor, covering the cabinet
      Win_*_V3  with the ledge: curtains under the beam, down to the ledge
      Win_*_V4  with the ledge: day + night roller blinds under the beam, down to the ledge
    Where furniture stands right against the ledge (bedroom 3's desks: desks3, the master's tall cabinet) it is a plain panel, not a cabinet nobody could open."""
    for (R, x0, x1, xc) in BED_WINDOWS:
        nm = {'BR3': 'Bedroom3', 'BR2': 'Bedroom2', 'MBR': 'Master'}[R]
        curtain_set(c, 'Win_%s_V1' % R, 'Curtains_%s' % nm, x0, x1, ((195, 230), (245, 295)), 2245, 20)
        it = c.item('Ledge_Cabinet_under_Window_%s' % nm, 'Ledge_%s' % R)
        xd = {'BR3': x0 if desks3 else x1, 'BR2': x1, 'MBR': 13742}[R]                                    # doors up to here
        if xd > x0: c.cabinet(it, '+y', x0, xd, 350, 200, 0, 1000, max(2, int(round((xd - x0) / (328.0 if R == 'BR3' else 450.0)))), WM, 80, None, None, swing=None)
        if xd < x1: c.B(it, xd, x1, 150, 270, 0, 80, WM); c.B(it, xd + (3 if xd > x0 else 0), x1, 150, 348, 80, 1000, WM)
        c.B(it, x0, x1, 140, 362, 1000, 1025, 'walnut')                                                   # ledge, level with the sill (walnut, like the other joinery accents)
        curtain_set(c, 'Win_%s_V2' % R, 'Curtains_%s_from_Ceiling' % nm, x0, xc, ((353, 365), (367, 379)), 2555, 20)
        curtain_set(c, 'Win_%s_V3' % R, 'Curtains_%s_under_Beam_to_Ledge' % nm, x0, x1, ((195, 230), (245, 295)), 2245, 1035)
        blind_set(c, 'Win_%s_V4' % R, 'Roller_Blinds_%s' % nm, x0, x1, ((292, 298), (310, 316)), 2190, 1035)

def fans_ac(c, living_fan, zt=2550):
    """zt: what the living-room fan hangs from (the slab in a raised area, the dropped ceiling elsewhere)."""
    for (nm, cx, cy) in (('Living_near_Sofas',) + tuple(living_fan), ('Bedroom3', 6800, 1500), ('Bedroom2', 9900, 1800), ('Master', 13100, 2560)):
        it = c.item('Ceiling_Fan_with_Light_' + nm, 'Lighting'); c.fan(it, cx, cy, 2280, zt if nm.startswith('Living') else 2560)
    it = c.item('Aircon_Bedroom3', 'Aircon'); P.aircon2(c, it, 'y', 3800, -1, 7450, 8350, 2240)
    it = c.item('Aircon_Bedroom2', 'Aircon'); P.aircon2(c, it, 'y', 3800, -1, 8750, 9650, 2240)
    it = c.item('Aircon_Master', 'Aircon'); P.aircon2(c, it, 'x', 10250, 1, 4000, 4900, 2240)
    it = c.item('Aircon_Hall_on_Beam_serves_Living_and_Dining', 'Aircon'); P.aircon2(c, it, 'x', 5550, -1, 4000, 4900, 2240)

def lights(c, pts):
    it = c.item('Ceiling_Lights', 'Lighting')
    for (cx, cy) in pts: c.CYL(it, cx, cy, 200, 2615, 2650, 'lightw', 32)

def ceil_rooms(c, proud=12):
    import ceilings, star_screen; ceilings.bedrooms(c, proud); star_screen.corridor(c)

def led(c, extra):
    it = c.item('LED_Strips_Under_Carpentry_Warm_3000K', 'LED_Strips')
    for b in [(6195, 6215, 2330, 2717), (6195, 6215, 2780, 3167), (6273, 7290, 3225, 3245), (9850, 11320, 3225, 3245), (13775, 13795, 380, 1100), (12550, 14320, 4425, 4445), (2035, 2055, 7483, 8220)] + list(extra):
        c.B(it, b[0], b[1], b[2], b[3], 94, 100, 'led')

# ---------------- Kitchen ----------------
def kitchen_closed(c, lay='Kitchen_Closed'):
    B, cabinet, krun, CYL, PRZ, RRECT = c.B, c.cabinet, c.krun, c.CYL, c.PRZ, c.RRECT
    kitchen_front_wall(c, lay)
    # The entrance side stays low: base drawers and worktop start right at the door, and the sliding door parks in a
    # slim pocket behind them. The tall larder (with the microwave) stands at the far end, by the yard.
    it = c.item('Kitchen_Door_Pocket_Lining', lay)
    B(it, 4940, 5890, 6900, 6915, 0, 2250, WM); B(it, 4940, 4955, 6800, 6900, 0, 2105, WM); B(it, 4940, 5890, 6800, 6900, 2130, 2250, WM); B(it, 4940, 5890, 6800, 6915, 2250, 2650, WM)
    it = c.item('Kitchen_Tall_Larder_Dry_Goods_with_Microwave_and_Door_Pocket', lay)
    cabinet(it, '+y', 6890, 7363, 7500, 700, 0, 2650, 1, WM, 100, [1350, 2250], 'bar', hm='gold')
    cabinet(it, '+y', 7367, 7840, 7500, 700, 0, 1350, 1, WM, 100, None, 'bar', hm='gold')
    appliance_bay(c, it, '+y', 7367, 7840, 7500, 680, 1350, 1753, WM, (7387, 7820, 1368, 1735)); A.microwave(c, it, 7387, 7820, 1368, 1735, 7500)
    cabinet(it, '+y', 7367, 7840, 7500, 700, 1753, 2650, 1, WM, 0, [2250], 'bar', hm='gold')
    it = c.item('Kitchen_Base_Drawers_Dining_Wall', lay)
    krun(it, '+y', 7500, 585, 0, 870, 150, [(4955, 5890, 'drawers', ('pots', 'plates', 'cutlery'))], 'top', round0=100)
    krun(it, '+y', 7500, 700, 0, 870, 150, [(5890, 6390, 'drawers', ('tubs', 'bowls', 'cutlery')), (6390, 6890, 'drawers', ('dry', 'jars', 'linen'))], 'top')
    it = c.item('Kitchen_Wall_Cabinets_Dining_Wall', lay)
    krun(it, '+y', 7250, 335, 1500, 2650, 0, [(4955, 5472, 'door'), (5472, 5890, 'door')], 'bottom', round0=100)
    krun(it, '+y', 7250, 450, 1500, 2650, 0, [(5890, 6390, 'door'), (6390, 6890, 'door')], 'bottom')
    it = c.item('Sintered_Stone_Top_and_Backsplash_Dining_Wall', lay)
    PRZ(it, top_round(4955, 5890, 6915, 7520, 120, 0), 870, 900, 'sintered'); B(it, 5890, 6890, 6800, 7520, 870, 900, 'sintered')
    B(it, 4957, 5890, 6915, 6930, 900, 1500, 'sintered'); B(it, 5890, 6890, 6800, 6815, 900, 1500, 'sintered')
    it = c.item('Kitchen_Appliance_Garage', lay)
    B(it, 6272, 6290, 6815, 7150, 900, 1494, WM); B(it, 6872, 6890, 6815, 7150, 900, 1494, WM); B(it, 6290, 6872, 6815, 6830, 900, 1494, 'walnut')
    B(it, 6290, 6872, 6830, 7150, 1474, 1494, WM); A.turned(c, it, 6410, 6990, lambda t: A.kettle(t, 0, 0, 900)); A.rice_cooker(it, 6680, 6990, 900)
    it = c.item('Kitchen_LED_Dining_Wall', 'LED_Strips' if lay == 'Kitchen' else lay); B(it, 5080, 6250, 7200, 7220, 1494, 1500, 'led')
    it = c.item('Kitchen_Door_Frame_and_Track', lay)
    B(it, 3990, 4010, 6700, 6850, 0, 2130, 'metal'); B(it, 3990, 4940, 6700, 6850, 2130, 2250, WM); B(it, 3990, 5890, 6852, 6898, 2105, 2130, 'metal')
    for (nm, dl, x0) in (('Kitchen_Sliding_Door_CLOSED', 'Kitchen_Door_Closed', 3995), ('Kitchen_Sliding_Door_OPEN_in_pocket', 'Kitchen_Door_Open', 4925)):
        it = c.item(nm, dl); x1 = x0 + 960
        B(it, x0, x0 + 45, 6860, 6890, 10, 2100, 'charcoal'); B(it, x1 - 45, x1, 6860, 6890, 10, 2100, 'charcoal')
        B(it, x0 + 45, x1 - 45, 6860, 6890, 10, 100, 'charcoal'); B(it, x0 + 45, x1 - 45, 6860, 6890, 2010, 2100, 'charcoal')
        B(it, x0 + 45, x1 - 45, 6869, 6881, 100, 2010, 'fglass'); B(it, x0 + 12, x0 + 30, 6855, 6860, 850, 1250, 'gold'); B(it, x0 + 12, x0 + 30, 6890, 6895, 850, 1250, 'gold')

def drying_rack(c, lay, r0, r1, cleat):
    """Pulley ceiling drying rack along the yard window (as in the show flat): two pulley brackets on the ceiling, cords
    down to a frame carrying five rods, and a cord channel to a cleat on the wall. cleat: 'north' | 'south' wall."""
    B, CYLY = c.B, c.CYLY
    it = c.item('Pulley_Ceiling_Drying_Rack', lay)
    zr = 2250                                                        # rods, raised
    for yc in (r0 + 60, r1 - 60):
        B(it, 8760, 9240, yc - 35, yc + 35, 2635, 2650, 'white')     # ceiling plate
        for xc in (8800, 9200):
            B(it, xc - 22, xc + 22, yc - 18, yc + 18, 2585, 2635, 'white')   # pulley housing
            B(it, xc - 2, xc + 2, yc - 2, yc + 2, zr + 30, 2585, 'charcoal')  # cord
        B(it, 8790, 9210, yc - 15, yc + 15, zr + 20, zr + 34, 'steel')   # carrier bar the rods sit on
    for xc in (8830, 8915, 9000, 9085, 9170): CYLY(it, xc, zr, 14, r0, r1, 'steel', 12)
    if cleat == 'north':
        B(it, 9205, 9235, 6950, r0 + 25, 2625, 2650, 'white'); B(it, 9205, 9235, 6950, 6975, 1380, 2625, 'white')
        B(it, 9200, 9240, 6950, 6985, 1300, 1380, 'steel')
    else:
        B(it, 9205, 9235, r1 - 25, 9300, 2625, 2650, 'white'); B(it, 9205, 9235, 9275, 9300, 1480, 2625, 'white')
        B(it, 9200, 9240, 9265, 9300, 1400, 1480, 'steel')


def water_heaters(c, cx, sfx):
    """On the yard's north wall, centred on x = cx: the gas heater, or in its place a 40-litre electric tank (640 x 380 x 400).
    Behind this wall is the common bathroom, whose pipe box-up runs on into the master bathroom."""
    B, CYL = c.B, c.CYL
    it = c.item('Gas_Water_Heater' + sfx, 'Yard_Heater' + sfx); P.soft_slab(c, it, c.RRECT(cx - 180, cx + 180, 6962, 7160, 14, 3), 1560, 2120, 'appl', 10, 3)
    B(it, cx - 150, cx + 150, 6950, 6964, 1600, 2080, 'steel'); B(it, cx - 45, cx + 45, 7160, 7162, 1640, 1690, 'screen'); CYL(it, cx, 7060, 45, 2120, 2210, 'steel', 24)
    P.tube(it, [(cx, 7060, 2205), (cx, 7060, 2275)], 32, 'steel', 18)                                                               # flue stub
    for dx in (-90, 0, 90): P.tube(it, [(cx + dx, 7010, 1562), (cx + dx, 7010, 1470), (cx + dx, 6955, 1450)], 9, 'steel', 10)       # gas, cold, hot
    it = c.item('Electric_Water_Tank_40L' + sfx, 'Yard_Tank' + sfx); z = 2030
    A.tank(c, it, lambda u, d, h: (cx + u, 6950 + d, z + h))
    for (dx, m) in ((-120, 'steel'), (120, 'steel')): P.tube(it, [(cx + dx, 7060, z - 150), (cx + dx, 7030, z - 235), (cx + dx, 6955, z - 235)], 9, m, 12)     # hot and cold
    P.tube(it, [(cx + 40, 7100, z - 175), (cx + 40, 7100, z - 250)], 8, 'chrome', 10)                                                                    # relief valve
    B(it, cx - 250, cx - 164, 6950, 6960, 1560, 1646, 'white'); B(it, cx - 222, cx - 192, 6960, 6966, 1588, 1618, 'pwrred')          # 20 A switch


def bath_tank(c):
    """The 40-litre tank where HDB left the heater connection: over the common toilet, beside the two pipe ends in the corner."""
    it = c.item('Electric_Water_Tank_40L_above_Common_Toilet', 'Bath_Tank'); cy, z = 5450, 2022
    A.tank(c, it, lambda u, d, h: (10820 - d, cy + u, z + h))
    for (x, zz) in ((10752, 2130), (10650, 2150)): P.tube(it, [(x, 5100, zz), (x, 5128, zz), (x, 5150, zz - 25)], 11, 'steel', 14)
    P.tube(it, [(10640, 5420, z - 184), (10640, 5420, z - 250)], 8, 'chrome', 10)


def bath_tank_hidden(c):
    """The same tank, out of sight. (1) In a cabinet that carries HDB's pipe box down over the toilet: two push-open doors, open at
    the top so that the pipe grille above can still be reached, and a shelf under it. (2) A slim tank over a flush ceiling that joins the
    undersides of the two pipe boxes (2230) and the beam: the 420 mm above it is empty today. One large lift-out panel."""
    B = c.B; W = WM; x0, x1, y0, y1 = 10386, 10820, 5100, 5862; z0, z1 = 1700, 2229
    it = c.item('Cabinet_for_Water_Tank_above_Common_Toilet', 'Bath_Tank_Cabinet'); ym = (y0 + y1) / 2.0
    B(it, x0 + 20, x1, y0, y0 + 18, z0, z1, W); B(it, x0 + 20, x1, y1 - 18, y1, z0, z1, W); B(it, x0 + 20, x1, y0 + 18, y1 - 18, z0, z0 + 18, W)
    for (a, b, h) in ((y0, ym - 1.5, 'a0'), (ym + 1.5, y1, 'a1')): J.door(c, it, J.Fr(c, '-x', x0), a, b, z0 - 14, z1 - 4, W, h, d0=0.0, gaps=(0, 1.5, 0, 0) if h == 'a0' else (1.5, 0, 0, 0))                            # doors run 14 mm below the box: the finger pull
    A.mats(c); A.tank(c, J.inner(it), lambda u, d, z: (x1 - d, ym + u, 1965 + z), 640.0)
    B(it, x1 - 210, x1, y0, y1, 1420, 1442, 'btop'); B(it, x1 - 210, x1, y1 - 18, y1, 1442, z0, W); B(it, x1 - 10, x1, y0, y1 - 18, 1442, z0, W)   # shelf
    B(it, x1 - 190, x1 - 176, y0 + 20, y1 - 38, z0 - 5, z0, 'led')
    P.soft_slab(c, it, c.RRECT(x1 - 190, x1 - 40, y0 + 60, y0 + 290, 14, 3), 1442, 1502, 'towel', 14, 3); P.soft_slab(c, it, c.RRECT(x1 - 186, x1 - 44, y0 + 64, y0 + 286, 14, 3), 1502, 1558, 'towel2', 14, 3)
    P.vase(it, x1 - 110, y1 - 190, 1442, 52, 150)
    it = c.item('Flush_Ceiling_with_Tank_above_in_Common_Bath', 'Bath_Tank_Ceiling'); z = 2230
    X0, X1, Y0, Y1 = 8801, 10370, 5281, 6402; px0, px1, py0, py1 = 9420, 10290, 5560, 6120                                      # the lift-out panel sits right under the tank
    for (a, b, e, f) in ((X0, X1, Y0, py0), (X0, X1, py1, Y1), (X0, px0, py0, py1), (px1, X1, py0, py1)): B(it, a, b, e, f, z, z + 12, 'fceil')
    B(it, px0 + 3, px1 - 3, py0 + 3, py1 - 3, z, z + 12, 'fceil'); B(it, px0 - 2, px1 + 2, py0 - 2, py1 + 2, z + 8, z + 11, 'bgap')
    for (x, y) in ((9120, 5440), (9120, 6240), (10200, 5420), (9780, 6260)): c.CYL(it, x, y, 42, z - 2, z + 2, 'white', 32); c.CYL(it, x, y, 34, z - 3, z - 1, 'lightw', 32)


def instant_heaters(c):
    """One slim electric instant heater in each shower, beside the shower set."""
    it = c.item('Instant_Water_Heaters_in_Both_Showers', 'Heater_Instant')
    for (face, a, w0) in (('-x', 6215, 10820), ('-y', 12560, 6850)):
        box = (lambda d0, d1, u0, u1, z0, z1, m: c.B(it, w0 - d1, w0 - d0, a + u0, a + u1, z0, z1, m)) if face == '-x' else (lambda d0, d1, u0, u1, z0, z1, m: c.B(it, a + u0, a + u1, w0 - d1, w0 - d0, z0, z1, m))
        box(0, 82, -105, 105, 1330, 1690, 'appl'); box(82, 84, -80, 80, 1560, 1660, 'screen'); box(84, 100, -22, 22, 1440, 1484, 'steel')
        for u in (-60, 60): box(20, 36, u - 8, u + 8, 1150, 1330, 'steel')
        box(0, 8, -43, 43, 1880, 1966, 'white')


import appliances as A


def kitchen_common(c, stack=False, stack_lay='Kitchen'):
    """stack=True: washer and dryer stacked in the south-east yard corner, freeing the space under the north yard counter.
    The stack, its wall cabinet and the drying rack go on stack_lay (Plan D offers yard_laundry_split as the other way).
    stack=False: dryer under the counter, washer by the pipes, on the layer Yard_Laundry_Split. In every plan the default is
    yard_laundry_north: stacked by the yard door."""
    B, V, cabinet, krun, CYL, CYLY, PRZ, RRECT = c.B, c.V, c.cabinet, c.krun, c.CYL, c.CYLY, c.PRZ, c.RRECT
    it = c.item('Kitchen_Base_Hob_Oven_Sink_Dishwasher', 'Kitchen')
    # work order fridge - hob - prep - sink: the hob sits one module in from the fridge landing, ~880 mm of worktop to the sink
    # drawers for pans beside the hob, a narrow pull-out for oil and spices on its other side, the dishwasher next to the sink, the bins on the sink's far side
    krun(it, '-y', 8700, 600, 0, 870, 150, [(4810, 5410, 'drawers', ('pots', 'pans', 'cutlery')), (5410, 6010, 'skip'), (6010, 6250, 'pull', 'spice'), (6250, 6850, 'dish'), (6850, 7450, 'sink'), (7450, 7840, 'pull', 'bins')], 'top')
    B(it, 5413, 6007, 8700, 8720, 150, 230, 'greige'); A.oven(c, it, 5413, 6007, 8700)
    it = c.item('Sintered_Stone_Top_and_Backsplash_Hob_Wall', 'Kitchen')
    B(it, 4810, 7840, 8680, 9300, 870, 900, 'sintered'); V(it, 6900, 7400, 8780, 9200, 870, 900, 'sintered'); B(it, 4810, 7840, 9285, 9300, 900, 1500, 'sintered')
    it = c.item('Kitchen_Wall_Cabinets_Stove_Side_KEPT', 'Kitchen')
    # wall cabinets on the hob / oven wall: tall doors all the way to the ceiling
    krun(it, '-y', 8950, 350, 1500, 2650, 0, [(4810, 5410, 'door2', 'dry')], 'bottom')
    krun(it, '-y', 8950, 350, 1500, 2650, 0, [(6010, 6250, 'door', 'dry'), (6250, 6850, 'door2', 'plates')], 'bottom')      # in line with the units below
    krun(it, '-y', 8950, 350, 1500, 2650, 0, [(7450, 7840, 'door', 'coffee')], 'bottom')
    krun(it, '-y', 8950, 350, 1586, 2650, 0, [(5410, 6010, 'door2', 'store')], 'bottom')                     # above the cooker hood
    # over the sink: doors above, an open bay below for the dish rack (its own item), so everything drips straight into the sink
    krun(it, '-y', 8950, 350, 1960, 2650, 0, [(6850, 7450, 'door2', 'plates')], 'bottom')
    B(it, 6850, 6868, 8950, 9300, 1500, 1960, WM); B(it, 7432, 7450, 8950, 9300, 1500, 1960, WM); B(it, 6868, 7432, 9285, 9300, 1500, 1960, WM)
    krun(it, '-y', 8600, 700, 1900, 2650, 0, [(3990, 4400, 'door', 'store'), (4400, 4810, 'door', 'store')], 'bottom')
    it = c.item('Kitchen_Sink_and_Tap', 'Kitchen')
    A.sink(c, it, 6894, 7406, 8774, 9206, 871)
    P.kitchen_tap(it, 7150, 9240, 900, 0, -1)
    A.dish_rack(c, c.item('Kitchen_Dish_Rack_Two_Tier_Stainless', 'Kitchen'), 6868, 7432, 8962, 9282, 1506, 1960)
    it = c.item('Kitchen_Induction_Hob', 'Kitchen'); A.hob(c, it, 5420, 6000, 8760, 9240, 900)
    it = c.item('Kitchen_Ducted_Hood_in_Upper_Cabinets', 'Kitchen')
    B(it, 5410, 6010, 8900, 9300, 1500, 1560, 'steel'); B(it, 5410, 6010, 8890, 8900, 1503, 1556, 'steel')
    for (x0, x1) in ((5440, 5705), (5715, 5980)): B(it, x0, x1, 8960, 9240, 1497, 1500, 'metal')            # grease filters
    for x in (5500, 5920): B(it, x - 28, x + 28, 8912, 8936, 1496, 1500, 'lightw')
    for k in range(3): B(it, 5900 + k * 24, 5910 + k * 24, 8889.2, 8890, 1526, 1536, 'charcoal')
    it = c.item('Kitchen_Hood_Duct_to_Yard_indicative', 'Aircon_Trunking'); B(it, 5650, 5770, 9150, 9270, 1560, 2640, 'trunk'); B(it, 5650, 8700, 9150, 9270, 2540, 2640, 'trunk')
    it = c.item('Kitchen_LED_Under_Wall_Cabinets', 'LED_Strips'); B(it, 4830, 5400, 8980, 9000, 1494, 1500, 'led'); B(it, 6020, 6840, 8980, 9000, 1494, 1500, 'led'); B(it, 7460, 7820, 8980, 9000, 1494, 1500, 'led')
    it = c.item('Fridge', 'Kitchen')
    A.fridge(c, it, 4004, 4796, 8570, 9280)
    water_heaters(c, 8285, '')
    if stack:
        it = c.item('Washer_and_Dryer_Stacked', stack_lay)
        for (z0, z1) in ((0, 850), (880, 1730)):
            B(it, 8660, 9260, 8690, 9290, z0, z1, 'appl'); P.front_loader(c, it, 8660, 9260, 8690, -1, z0, z1)
        B(it, 8650, 9270, 8680, 9290, 850, 880, 'steel')                                   # stacking kit with pull-out shelf
    else:
        stack_lay = 'Yard_Laundry_Split'
        for (nm, y0, y1, fy, s) in (('Dryer', 6960, 7560, 7560, 1), ('Washing_Machine', 8690, 9290, 8690, -1)):
            it = c.item(nm, stack_lay); B(it, 8660, 9260, y0, y1, 0, 850, 'appl'); P.front_loader(c, it, 8660, 9260, fy, s, 0, 850)
    it = c.item('Yard_Pipe_Boxup', 'Kitchen'); B(it, 7940, 8630, 8650, 9300, 0, 2650, 'white')
    it = c.item('Yard_Cabinets_and_Tabletops', 'Yard_North_Counter' if stack else stack_lay)      # own layer: yard_laundry_north replaces it
    # stack=True: the base cabinet is narrowed so the open space under the counter is 820 wide – the helper's mattress feet go in there at night
    cabinet(c.item('Yard_Base_Cabinet', stack_lay) if stack else it, '+y', 7940, 8450 if stack else 8640, 7560, 610, 0, 870, 1, 'white', 150, None, 'bar', base='mortar_y')
    B(it, 7940, 9290, 6950, 7580, 870, 900, 'quartz')
    if not stack: B(it, 8640, 9290, 8670, 9300, 870, 900, 'quartz')
    # no wall cabinet over the yard counter: the drying rack runs the length of the window and needs the room to come down
    it = c.item('Yard_Wall_Cabinet_over_Washer', stack_lay)
    cabinet(it, '-y', 8640, 9290, 8950, 350, 1800 if stack else 1500, 2650, 2, 'white', 0, [2230], None)
    # the rack keeps 150 mm off the north wall and short of the wall cabinet / stacked washer-dryer
    drying_rack(c, stack_lay, 7100, 8540 if stack else 8600, 'north')


def yard_laundry_split(c, lay='Yard_Laundry_Split'):
    """Plan D's yard laundry: the dryer stands on the floor under the counter by the yard door, beside the helper's
    mattress, and drains along the skirting to the floor trap; a standard washer (600 deep) stands on the floor by the
    pipes. The mattress lies head at the washer, legs under the counter."""
    B, CYLY = c.B, c.CYLY
    it = c.item('Dryer_under_Yard_Counter', lay)
    B(it, 7950, 8550, 6960, 7560, 0, 850, 'appl'); P.front_loader(c, it, 7950, 8550, 7560, 1, 0, 850)
    it = c.item('Dryer_Socket_and_Condensate_Hose_to_Floor_Trap', lay)
    B(it, 8570, 8650, 6950, 6962, 300, 380, 'white')                                    # new 13 A socket under the counter
    B(it, 8550, 9282, 6955, 6975, 100, 120, 'white')                                    # hose along the north skirting ...
    B(it, 9262, 9282, 6975, 8690, 100, 120, 'white')                                    # ... and the east skirting to the washer
    it = c.item('Washing_Machine', lay)
    B(it, 8660, 9260, 8690, 9290, 0, 850, 'appl'); P.front_loader(c, it, 8660, 9260, 8690, -1, 0, 850)
    it = c.item('Yard_Table_Top_over_Washer', lay); B(it, 8630, 9290, 8670, 9300, 870, 900, 'quartz')   # worktop for folding, on the box-up and the walls
    # top cabinet over the washer, 300 deep; the rack stops 150 short of it, so it still comes all the way down
    it = c.item('Yard_Top_Cabinet_over_Washer', lay)
    c.cabinet(it, '-y', 8640, 9290, 9000, 300, 1600, 2650, 2, 'white', 0, [2230], None)
    drying_rack(c, lay, 7100, 8640, 'north')
    # the mattress bay under the counter closes with two sliding panels (telescopic: one pulls the other along) that
    # stack in front of the dryer when open; a 60 mm nosing on the counter carries their track
    it = c.item('Yard_Counter_Nosing_and_Track', lay)
    B(it, 7940, 9290, 7580, 7645, 870, 900, 'quartz'); B(it, 7945, 9290, 7592, 7640, 846, 870, 'steel')
    for (lay2, y0, x0, x1) in (('Yard_Bay_Door_A', 7596, 8548, 8922), ('Yard_Bay_Door_B', 7618, 8916, 9290)):
        it = c.item('Mattress_Bay_Sliding_Panel', lay2)
        B(it, x0, x1, y0, y0 + 18, 15, 842, 'white')
        if lay2 == 'Yard_Bay_Door_B': B(it, x1 - 60, x1 - 40, y0 + 18, y0 + 20, 300, 560, 'charcoal')   # finger pull

def yard_laundry_north(c, lay='Yard_Laundry_North', bed=True):
    """Washer and dryer stacked on the side of the yard away from the pipes: north wall, right beside the yard door. The
    window end keeps its light and air: a short counter there with the helper's mattress under it, and the gas water heater
    above it by the window. The pipes are 1.7 m away, so the washer's supply and drain run in a slim cover along the foot of
    the parapet and of the north wall. A table top by the pipes, open underneath: the bed needs that floor.
    bed=False (no helper's mattress in the yard): a base cabinet under the short counter, a laundry basket under the table top."""
    B = c.B
    it = c.item('Washer_and_Dryer_Stacked_by_Yard_Door', lay)
    for (z0, z1) in ((0, 850), (880, 1730)):
        B(it, 7955, 8555, 6960, 7560, z0, z1, 'appl'); P.front_loader(c, it, 7955, 8555, 7560, 1, z0, z1)
    B(it, 7950, 8560, 6960, 7570, 850, 880, 'steel')
    it = c.item('Yard_Top_Cabinet_over_Stack', lay); c.cabinet(it, '+y', 7940, 8578, 7300, 350, 1800, 2650, 2, 'white', 0, [2230], None)
    it = c.item('Yard_Short_Counter_over_Mattress_Bay' if bed else 'Yard_Short_Counter', lay)
    B(it, 8560, 9290, 6950, 7580, 870, 900, 'quartz'); B(it, 8560, 8578, 6950, 7560, 0, 870, 'white')
    water_heaters(c, 8934, '_North')
    it = c.item('Washer_Supply_and_Drain_Cover_along_Parapet', lay)
    B(it, 9262, 9290, 6962, 9300, 40, 130, 'white'); B(it, 8578, 9290, 6950, 6972, 40, 130, 'white'); B(it, 8600, 8670, 6950, 6962, 1000, 1080, 'white')   # cover; new socket over the counter
    # open under this top: the helper's bed lies flat, its feet reach in here. The top sits on battens on the box-up and the two walls.
    it = c.item('Yard_Tabletop_by_Pipes', lay)
    B(it, 8630, 9290, 8700, 9300, 870, 900, 'quartz')
    for bx in ((8630, 8650, 8720, 9300), (9270, 9290, 8720, 9300), (8650, 9270, 9280, 9300)): B(it, *bx, 830, 870, 'white')
    drying_rack(c, lay, 7450, 9120, 'south')
    if not bed:
        it = c.item('Yard_Base_Cabinet_under_Short_Counter', lay); c.cabinet(it, '+y', 8578, 9262, 7560, 585, 0, 870, 2, 'white', 150, None, 'bar', base='mortar_y')
        B(it, 9262, 9290, 6975, 7542, 130, 870, 'white')                                                    # filler above the pipe cover
        A.laundry_basket(c, c.item('Yard_Laundry_Basket', lay), 8950, 9000)
        return
    x0, x1 = 8584, 9258
    it = c.item('Yard_Foldable_Mattress_Folded_under_Short_Counter', 'Yard_Mattress_Day_North')
    for k in range(4): P.soft_slab(c, it, c.RRECT(x0, x1, 7010, 7460, 25, 3), k * 50, k * 50 + 49, 'matf', 15, 2)
    P.soft_slab(c, it, c.RRECT(x0 + 50, x1 - 50, 7050, 7410, 60, 4), 200, 300, 'linen2', 40, 3)
    it = c.item('Yard_Mattress_700x1800_Flat_Head_under_Short_Counter', 'Yard_Mattress_Night_North')
    for k in range(4):                                                                  # 2350 mm from wall to wall: all four sections lie flat
        P.soft_slab(c, it, c.RRECT(x0, x1, 6980 + k * 450 + (2 if k else 0), 6980 + (k + 1) * 450 - (2 if k < 3 else 0), 25, 3), 0, 50, 'matf', 15, 2)
    P.soft_slab(c, it, c.RRECT(x0 + 60, x1 - 60, 7010, 7360, 60, 4), 50, 160, 'linen2', 45, 3)
    A.drape(it, 8764, 7770, x0 + 34, x1 - 34, 92, 52, 'duvet', 1.0, 0, 5, swap=True)


def kitchen_open(c, lay='Kitchen_Open'):
    B, cabinet, krun, CYL, PRZ, RRECT = c.B, c.cabinet, c.krun, c.CYL, c.PRZ, c.RRECT
    it = c.item('KitchenOpen_Counter_facing_Dining_Fluted_Walnut_Back', lay)
    krun(it, '+y', 7400, 600, 0, 870, 150, [(4940, 5515, 'drawers', ('plates', 'bowls', 'cutlery')), (5515, 6090, 'drawers', ('tubs', 'tubs', 'linen')), (6090, 6665, 'drawers', ('pans', 'plates', 'cutlery')), (6665, 7240, 'drawers', ('dry', 'jars', 'mugs'))], 'top', round0=100)      # four equal units
    B(it, 5040, 7240, 6705, 6800, 150, 870, WM); B(it, 5040, 7240, 6720, 6800, 0, 150, 'mortar_k')
    PRZ(it, top_round(4940, 5040, 6700, 6800, 0, 99), 150, 870, WM); PRZ(it, top_round(4980, 5040, 6720, 6800, 0, 59), 0, 150, 'mortar_k')      # both corners of the free end are round
    B(it, 5040, 7240, 6700, 6712, 100, 870, WM)          # plain greige back to the dining side (no walnut)
    PRZ(it, top_round(4930, 7250, 6690, 7420, 120, 110), 870, 900, 'sintered')
    PRZ(it, RRECT(5300, 5600, 6950, 7150, 30, 3), 900, 915, 'walnut'); P.bowl(c, it, 6600, 7000, 900, 150, 80, 'ceramic', 3)
    it = c.item('KitchenOpen_Tall_Units_at_Yard_End_Larder_Microwave', lay)
    # full depth to the old wall line (flush with the counter's back) and full height to the ceiling
    cabinet(it, '+y', 7244, 7840, 7400, 700, 0, 1300, 1, WM, 100, None, 'bar', hm='gold')
    appliance_bay(c, it, '+y', 7244, 7840, 7400, 680, 1300, 1720, WM, (7264, 7820, 1320, 1700)); A.microwave(c, it, 7264, 7820, 1320, 1700, 7400)
    cabinet(it, '+y', 7244, 7840, 7400, 700, 1720, 2250, 1, WM, 0, None, 'bar', hm='gold')
    cabinet(it, '+y', 7244, 7840, 7400, 550, 2253, 2650, 1, WM, 0, None, None)
    # finished back facing the dining / dry pantry side: plain white, like the wall
    B(it, 7244, 7840, 6700, 6712, 100, 2250, WM)
    B(it, 7244, 7840, 6712, 6730, 0, 100, 'mortar_k')
    it = c.item('KitchenOpen_LED_Plinth', lay); B(it, 5060, 7220, 6712, 6730, 94, 100, 'led')

def kitchen_glass(c):
    import kitchen_doors; kitchen_doors.all_(c)

def yard_baths(c):
    B, CYL = c.B, c.CYL
    import baths; baths.fittings(c); instant_heaters(c); bath_tank(c); bath_tank_hidden(c)

def power_common(c, extra=()):
    it = c.item('Power_Points_Indicative', 'Power_Points')
    pts = [('x', 5850, 1, 560, 600), ('x', 5650, 1, 2380, 600),            # bedroom 3 bedsides (the wall steps back towards the door)
           ('x', 14350, -1, 1300, 650), ('x', 14350, -1, 3820, 650),       # master bedsides
           ('y', 150, 1, 10900, 350), ('x', 11350, -1, 700, 350),          # bedroom 2
           ('y', 9285, -1, 5100, 1150), ('y', 9285, -1, 5700, 1150), ('y', 9285, -1, 7600, 1150),  # kitchen backsplash
           ('x', 8378, -1, 5300, 1100)]                                    # pantry
    for p in list(pts) + list(extra): P.power_point(c, it, p[0], p[1], p[2], p[3], p[4], *(p[5:] if len(p) > 5 else ()))

def trunking_common(c, extra=()):
    it = c.item('Aircon_Trunking_Indicative_to_Yard', 'Aircon_Trunking')
    P.trunking(c, it, [(5340, 4450), (5340, 6600), (7890, 6600), (7890, 7000)])
    P.trunking(c, it, [(7900, 3700), (7900, 3950), (10360, 3950), (10360, 4450)])
    P.trunking(c, it, [(9200, 3700), (9200, 3950)])
    P.trunking(c, it, [(7900, 3950), (7900, 4400), (5340, 4400)])
    for pts in extra: P.trunking(c, it, pts)


def haven_sofa_bed(c):
    """Castlery Haven 3 Seater Sofa Bed (queen) against bedroom 2's east wall, facing the room.
    As a sofa W188 x D112 x H92.5 cm, seat 48 cm high; pulled out D201 cm, H63.5 cm, on a 150 x 190 cm memory-foam mattress."""
    B, RRECT, CYL = c.B, c.RRECT, c.CYL
    xw, cy, W, D, DO = 11350, 1420, 1880, 1120, 2010
    y0, y1 = cy - W / 2, cy + W / 2
    it = c.item('Bedroom2_Haven_3_Seater_Sofa_Bed', 'BR2_Sofa_Bed')
    c.sofa2(it, '-x', xw - D, cy, W, D, 3, True, True, None, 'sofa', 'sofa2', ('pil1', 'pil2'))
    it = c.item('Bedroom2_Art_above_Sofa_Bed', 'BR2_Sofa_Bed_Art'); P.painting(c, it, 'x', xw, -1, cy - 450, cy + 450, 1150, 1750, 'artw')
    # pulled out: arms and back stay at the wall, the slatted deck slides out, the mattress lies 63.5 cm high
    it = c.item('Bedroom2_Haven_Sofa_Bed_Pulled_Out', 'BR2_Sofa_Bed_Open')
    arm = 170
    for (a0, a1) in ((y0, y0 + arm), (y1 - arm, y1)):
        P.soft_slab(c, it, RRECT(xw - D, xw - 10, a0, a1, 75, 5), 30, 660, 'sofa', 18, 3)
    P.soft_slab(c, it, RRECT(xw - 230, xw - 10, y0 + arm, y1 - arm, 60, 4), 30, 635, 'sofa', 14, 3)
    B(it, xw - DO + 40, xw - 230, y0 + arm + 20, y1 - arm - 20, 110, 460, 'sofa2')
    for yy in (y0 + arm + 80, y1 - arm - 80): CYL(it, xw - DO + 110, yy, 22, 0, 110, 'walnut', 12)
    mx0, mx1 = xw - DO + 50, xw - DO + 50 + 1900; my0, my1 = cy - 750, cy + 750
    P.soft_slab(c, it, RRECT(mx0, mx1, my0, my1, 60, 5), 460, 620, 'linen', 30, 3)
    A.bedding(it, mx0, mx1, my0, my1, 636, 500, .68, False, puff=6, over=18)
    for (a0, a1) in ((my0 + 60, cy - 30), (cy + 30, my1 - 60)):
        P.soft_slab(c, it, RRECT(mx1 - 520, mx1 - 80, a0, a1, 70, 5), 620, 740, 'linen2', 45, 3)


def kids_floor_bed(c):
    """Kids' floor bed after the reference photo: one-piece upholstered boucle shell (sage green) with a tall rounded
    headboard, arms that step down along the sides, a soft low rim, an inset mattress, mustard-stripe bedding."""
    B, PRZ, RRECT, CYL = c.B, c.PRZ, c.RRECT, c.CYL
    x0, x1, y0, y1 = 10290, 11310, 380, 2400          # head at y0 – headboard ~75 mm clear of the curtains
    T = 150                                            # wall thickness
    it = c.item('Bedroom2_Kids_Upholstered_Floor_Bed', 'Furniture')
    # base tray
    P.soft_slab(c, it, RRECT(x0 + 20, x1 - 20, y0 + 20, y1 - 20, 120, 6), 0, 140, 'boucle_g', 40, 3)
    # headboard: rounded-top panel in the x-z plane, extruded along y
    hb = []
    H = 760; rr = 230
    hb += [(x0, 0), (x1, 0)]
    for k in range(0, 9): a_ = math.radians(90 * k / 8.0); hb.append((x1 - rr + rr * math.cos(a_), H - rr + rr * math.sin(a_)))
    for k in range(0, 9): a_ = math.radians(90 + 90 * k / 8.0); hb.append((x0 + rr + rr * math.cos(a_), H - rr + rr * math.sin(a_)))
    c.PR3(it, hb, (0, y0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0, T, 'boucle_g')
    c.PR3(it, [(x + (0 if x in (x0, x1) else 0), max(0, z - 12)) for (x, z) in hb], (0, y0 + T, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0, 18, 'boucle_g')
    # side walls with a stepped 'arm' near the head: profile in the y-z plane, extruded along x
    def h(y):
        d = y - y0
        if d < 620: return 470
        if d > 980: return 300
        t = (d - 620) / 360.0
        return 300 + 170 * (0.5 + 0.5 * math.cos(math.pi * t))
    for (xs, ) in ((x0,), (x1 - T,)):
        prof = [(y0 + T, 0), (y1, 0), (y1, 230)]
        for k in range(6): a_ = math.radians(90 * k / 5.0); prof.append((y1 - 70 + 70 * math.sin(a_), 230 + 70 * math.sin(a_) * 0 + 70 * (1 - math.cos(a_)) * 0 + (70 * math.sin(a_))))
        prof = [(y0 + T, 0), (y1, 0)]
        ys = [y1 - 2 + 0] + [y1 - 70 + 70 * math.cos(math.radians(90 * k / 5.0)) for k in range(6)]
        prof.append((y1, 230))
        for k in range(6):
            a_ = math.radians(90 * k / 5.0); prof.append((y1 - 70 + 70 * math.cos(a_), 230 + 70 * math.sin(a_)))
        yy = y1 - 80
        while yy > y0 + T:
            prof.append((yy, h(yy))); yy -= 40
        prof.append((y0 + T, h(y0 + T)))
        c.PR3(it, prof, (xs, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0, T, 'boucle_g')
        # rounded top edge (soft roll) along the arm and rim
        # continuous soft roll along the top edge, following the stepped profile (lofted rings)
        def ring(yv):
            zc = h(yv) - 2; return [(xs + T / 2.0 + (T / 2.0) * math.cos(2 * math.pi * k / 16), yv, zc + (T / 2.0) * math.sin(2 * math.pi * k / 16)) for k in range(16)]
        yy = y0 + T
        while yy < y1 - 70:
            yn = min(y1 - 70, yy + 30); P._loft(it, ring(yy), ring(yn), 'boucle_g'); yy = yn
    # foot rim
    prof = [(x0 + T, 0), (x1 - T, 0), (x1 - T, 230), (x0 + T, 230)]
    c.PR3(it, prof, (0, y1 - T, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0, T, 'boucle_g')
    c.CYL  # noqa
    rim = [(x0 + T + 0.0, y1 - T / 2.0)]
    c.PR3(it, [(y1 - T / 2.0 + (T / 2.0) * math.cos(2 * math.pi * k / 14), 230 + (T / 2.0) * math.sin(2 * math.pi * k / 14)) for k in range(14)], (x0 + T, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0, x1 - x0 - 2 * T, 'boucle_g')
    # mattress + bedding
    P.soft_slab(c, it, RRECT(x0 + T + 5, x1 - T - 5, y0 + T + 5, y1 - T - 5, 50, 5), 140, 320, 'linen', 35, 3)
    yd0 = y0 + T + (y1 - y0 - 2 * T) * 0.42
    P.soft_slab(c, it, RRECT(x0 + T, x1 - T, yd0, y1 - T, 30, 4), 300, 360, 'mustard', 22, 2)
    P.soft_slab(c, it, RRECT(x0 + T + 2, x1 - T - 2, yd0, yd0 + 130, 25, 4), 350, 385, 'linen2', 14, 2)
    for k in range(6):
        yy = yd0 + 180 + k * 150
        if yy < y1 - T - 40: B(it, x0 + T + 10, x1 - T - 10, yy, yy + 22, 359, 361, 'linen2')
    P.cushion3d(c, it, ((x0 + x1) / 2.0, y0 + T + 120, 470), (1.0, 0.0, 0.0), P._vec_tilt((0.0, 1.0, 0.0), 26), 640, 430, 150, 'mustard', 0.5)
    P.cushion3d(c, it, ((x0 + x1) / 2.0, y0 + T + 230, 430), (1.0, 0.0, 0.0), P._vec_tilt((0.0, 1.0, 0.0), 18), 600, 380, 140, 'linen2', 0.5)
