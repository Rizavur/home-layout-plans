import appliances as A
import math
import joinery as JN, planlib as P, blocks as K, views_common as VC
def greige_mats(c):
    """Plan J's palette: one pale greige linen-look laminate on every cabinet, white walls, 60 x 60 greige tiles,
    ivory fabrics, a pale travertine coffee table and walnut accents. Own material names, so the app's themes leave it as designed."""
    M = c.MATS
    M['greige'] = ('Joinery_Greige_Linen_Laminate', 222, 215, 203, 255)
    M['sintered'] = ('Solid_Surface_Pale_Greige', 232, 227, 218, 255)
    M['sofa'] = ('Sofa_Cloud_Ivory_Fabric', 232, 226, 214, 255)
    M['sofa2'] = ('Sofa_Cloud_Cushion_Ivory', 238, 233, 222, 255)
    M['cloudb'] = ('Sofa_Base_Greige_Fabric', 200, 192, 178, 255)
    M['wwpanel'] = ('Wall_Paint_White_TV_Panel', 242, 240, 236, 255)
    M['wwniche'] = ('Wall_Paint_Greige_Niche', 226, 218, 205, 255)
    M['stonec'] = ('Travertine_Pale_Honed_Top', 226, 214, 194, 255)
    M['chairc'] = ('Dining_Chair_White_Shell', 238, 235, 228, 255)
    M['framegr'] = ('Door_Frame_Greige_Aluminium', 216, 208, 196, 255); M['railslot'] = ('Rail_Slot_Greige', 188, 179, 165, 255)      # door frames and rails in the joinery's own colour
    M['tabletop'] = ('Dining_Table_Greige_Satin', 212, 204, 191, 255)
    M['pampas'] = ('Pampas_Plume_Straw', 206, 186, 152, 255)
    M['machine'] = ('Espresso_Machine_Brushed_Steel', 142, 141, 138, 255)
    M['diffw'] = ('Linear_Diffuser_White', 246, 245, 242, 255)
    M['diffs'] = ('Linear_Diffuser_Slot_Shadow', 70, 70, 70, 255)
    M['bronze'] = ('Pendant_Bronze_Satin', 150, 118, 92, 255)
    M['plant'] = ('Plant_Leaf_Green', 92, 120, 74, 255)
    M['pampas'] = ('Dried_Pampas_Beige', 214, 190, 150, 255)


def cloud_sofa(c, it, face, cx, cy, W, D, chaise=None):
    """Low, deep cloud sofa: recessed base, plump seat and back cushions, one thick rounded arm; optional chaise
    (u0, u1, depth) on the front side, as sofa2 takes it."""
    T = c.LF(face, cx, cy); LP, RRECT = c.LP, c.RRECT
    u0, u1 = -W / 2.0, W / 2.0
    c.PRZ(it, LP(T, RRECT(u0 + 60, u1 - 60, -D + 60, -60, 40, 4)), 0, 110, 'cloudb')                       # dark recessed plinth: it floats
    P.soft_slab(c, it, LP(T, RRECT(u0, u1, -D, 0, 110, 6)), 110, 330, 'sofa', 60, 3)                       # base
    P.soft_slab(c, it, LP(T, RRECT(u0, u1 - 270, -D, -D + 250, 100, 6)), 330, 640, 'sofa', 90, 3)          # back rest
    P.soft_slab(c, it, LP(T, RRECT(u1 - 280, u1, -D, 0, 130, 6)), 110, 620, 'sofa', 120, 4)                # thick rounded arm
    n = 3; L = (u1 - 290 - u0) / n
    for i in range(n):
        a = u0 + 15 + i * L
        P.soft_slab(c, it, LP(T, RRECT(a, a + L - 20, -D + 240, -20, 90, 6)), 330, 480, 'sofa2', 70, 4)      # seat cushion
        P.soft_slab(c, it, LP(T, RRECT(a + 10, a + L - 30, -D + 40, -D + 330, 120, 6)), 470, 820, 'sofa2', 120, 4)   # pillowy back cushion
    if chaise:
        a0, a1, dep = chaise
        P.soft_slab(c, it, LP(T, RRECT(a0, a1, -40, dep, 110, 6)), 110, 330, 'sofa', 60, 3)
        c.PRZ(it, LP(T, RRECT(a0 + 60, a1 - 60, 0, dep - 60, 40, 4)), 0, 110, 'cloudb')
        P.soft_slab(c, it, LP(T, RRECT(a0 + 15, a1 - 15, -30, dep - 15, 90, 6)), 330, 480, 'sofa2', 70, 4)


SOFA_FRONT = 3450          # sofa seat front (x): about 3.1 m from the TV; its back is 1000 mm further east, leaving about 1 m behind it


def straight_cloud_sofa(c, it, x_front, cy, W, D):
    """Straight, deep cloud 3-seater facing the TV (-x): recessed plinth, plump base, thick rounded arms at both ends,
    three seat cushions and pillowy back cushions, two scatter cushions."""
    T = c.LF('-x', x_front, cy); LP, RRECT = c.LP, c.RRECT              # seat front at x_front, back D further east
    u0, u1 = -W / 2.0, W / 2.0
    c.PRZ(it, LP(T, RRECT(u0 + 60, u1 - 60, -D + 60, -60, 40, 4)), 0, 110, 'cloudb')
    P.soft_slab(c, it, LP(T, RRECT(u0, u1, -D, 0, 110, 6)), 110, 330, 'sofa', 60, 3)
    P.soft_slab(c, it, LP(T, RRECT(u0 + 250, u1 - 250, -D, -D + 250, 100, 6)), 330, 640, 'sofa', 90, 3)
    for (a0, a1) in ((u0, u0 + 260), (u1 - 260, u1)):
        P.soft_slab(c, it, LP(T, RRECT(a0, a1, -D, 0, 130, 6)), 110, 600, 'sofa', 120, 4)
    n = 3; L = (u1 - 260 - (u0 + 260)) / n
    for i in range(n):
        a = u0 + 260 + 8 + i * L
        P.soft_slab(c, it, LP(T, RRECT(a, a + L - 16, -D + 240, -20, 90, 6)), 330, 480, 'sofa2', 70, 4)
        P.soft_slab(c, it, LP(T, RRECT(a + 10, a + L - 26, -D + 40, -D + 330, 120, 6)), 470, 820, 'sofa2', 120, 4)
    for (u, m) in ((u0 + 420, 'sofa2'), (u1 - 420, 'linen2')):
        P.soft_slab(c, it, LP(T, RRECT(u - 210, u + 210, -D + 300, -D + 440, 70, 6)), 480, 880, m, 90, 4)


def warm_chair(c, it, cx, cy, back):
    """Cream upholstered dining chair with a wrap-round back and a walnut frame."""
    bd = {'-y': (0, -1), '+y': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[back]
    face = {'-y': '+y', '+y': '-y', '-x': '+x', '+x': '-x'}[back]
    T = c.LF(face, cx, cy); LP, RRECT = c.LP, c.RRECT
    def P3(u, v, z): q = T(u, v); return (q[0], q[1], z)
    for s_ in (-1, 1):                                                                  # walnut plank legs; the back pair runs up outside the shell
        c.PRZ(it, LP(T, RRECT(s_ * 205 - 14, s_ * 205 + 14, 130, 200, 8, 3)), 0, 440, 'walnut')
        c.PRZ(it, LP(T, RRECT(s_ * 246 - 13, s_ * 246 + 13, -150, -80, 8, 3)), 0, 640, 'walnut')
    P.soft_slab(c, it, LP(T, RRECT(-235, 235, -225, 225, 70, 5)), 440, 505, 'chairc', 28, 3)
    ring_o = [(260 * math.cos(math.radians(a)), -40 + 230 * math.sin(math.radians(a))) for a in range(200, 341, 10)]
    ring_i = [(205 * math.cos(math.radians(a)), -40 + 180 * math.sin(math.radians(a))) for a in range(340, 199, -10)]
    P.soft_slab(c, it, LP(T, ring_o + ring_i), 545, 800, 'chairc', 22, 3)              # wrap-round shell, eased edges



POCKET_RAILS = [6725 + 40 * k for k in range(6)]
POCKET_X = 7263                    # where the leaves' edges rest with the kitchen open: 3 mm behind the larder's fronts


def pocket_leaves(x0=4002, x1=7258, n=6, lap=22):
    """(x0, x1, rail y) of the six leaves drawn across; neighbours overlap by lap. The last one ends at the pocket cover."""
    w = (x1 - x0 + lap * (n - 1)) / float(n)
    return [(x0 + k * (w - lap), x0 + k * (w - lap) + w, POCKET_RAILS[k]) for k in range(n)]


def kitchen_island(c):
    """Option: a freestanding island behind the pocket door. 900 mm stays free at both ends (the way in from the hall, the larder's doors) and
    1100 mm in front of the hob wall; the door's leaves run past its back with 35 mm to spare. Drawers face the hob; all four corners are round."""
    B, PRZ, ARC, WM = c.B, c.PRZ, c.ARC, K.WM
    x0, x1, y0, y1, R = 4900, 6360, 6990, 7590, 120
    it = c.item('Kitchen_Island_Freestanding_Drawers', 'Kitchen_Island'); xm = (x0 + x1) / 2.0
    c.krun(it, '+y', y1, 560, 0, 870, 150, [(x0 + R, xm, 'drawers', ('plates', 'bowls', 'cutlery')), (xm, x1 - R, 'drawers', ('pans', 'plates', 'cutlery'))], 'top')
    B(it, x0 + R, x1 - R, y0, y1 - 560, 150, 870, WM)                                   # flat back panel towards the dining table
    for (o, za, zb, m) in ((0, 150, 870, WM), (40, 0, 150, 'mortar_k')):               # round ends on a set-back plinth
        r = R - o
        PRZ(it, ARC(x0 + R, y1 - R, r, 90, 180, 12) + ARC(x0 + R, y0 + R, r, 180, 270, 12), za, zb, m)
        PRZ(it, ARC(x1 - R, y0 + R, r, 270, 360, 12) + ARC(x1 - R, y1 - R, r, 0, 90, 12), za, zb, m)
    PRZ(it, c.RRECT(x0 - 10, x1 + 10, y0 - 10, y1 + 15, R + 10, 12), 870, 890, 'sintered')
    it = c.item('Kitchen_Island_Bowl_and_Board', 'Kitchen_Island')
    P.bowl(c, it, 5950, 7280, 890, 150, 80, 'ceramic', 3); PRZ(it, c.RRECT(5180, 5500, 7180, 7390, 30, 3), 890, 906, 'walnut')


def kitchen_open_j(c):
    """The pantry wall and the open kitchen as in the reference, set out from the shell's own lines:
      corridor wall y 5000 | pantry back wall x 8400 | pier and beam y 6700-6950 (soffit 2250) | kitchen east wall x 7840 | yard door from y 7679
    From the corridor towards the yard: a full-height cabinet with a deep rounded end, the coffee counter (three columns of
    drawers, stone top, open niche with one shelf, three doors above), a full-height side panel, and a tall larder
    that stands proud of the counter and runs up to the yard door. Fronts face -x; every carcass is closed back to its wall."""
    B, CYL, PRZ, ARC, WM = c.B, c.CYL, c.PRZ, c.ARC, K.WM
    XW, ZC = 8400, 2550                                                                # pantry back wall, dining false ceiling
    XT, XB, XU, XN = 7470, 7500, 7820, 8180                                            # faces: tall cabinet, counter (680 deep), upper doors, niche back (boxed out over the services)
    Y0, Y1, YP, Y2 = 5000, 5420, 5438, 6682                                            # tall cabinet, its side panel, the counter up to the larder's side panel
    XL, YL0, YL1 = 7260, 6953, 7640                                                    # larder and pocket-cover face, 580 mm off the kitchen wall; larder extent
    # ---- 1 tall cabinet with the rounded corridor end
    it = c.item('Coffee_Station_Tall_Cabinets_Lit_Niche', 'Furniture')
    R = 280
    def outline(o):                                                                    # plan outline, offset inwards by o on the two open sides
        return [(XW, Y0 + o), (XW, Y1), (XT + o, Y1)] + ARC(XT + R, Y0 + R, R - o, 180, 270, 16)
    PRZ(it, outline(50), 0, 100, WM)
    # the rounded front is the door: one curved leaf, hinged at the counter's side panel, shelves cut to the same curve behind it
    PRZ(it, outline(6), 2240, 2252, 'reveal'); B(it, XT + R, XW, Y0, Y0 + 18, 100, ZC, WM); B(it, XT + 24, XW, Y1 - 14, Y1, 100, ZC, WM); q = JN.inner(it); fr = JN.Fr(c, '-x', XT)
    for (z0, z1) in ((100, 2240), (2252, ZC)):
        PRZ(it, outline(22), z0, z0 + 14, WM); PRZ(it, outline(22), z1 - 14, z1, WM); lf = JN.leaf(it, 'door', 'cupboard')
        shell = lambda a, b: [(XT + a, Y1 - 1)] + ARC(XT + R, Y0 + R, R - a, 180, 270, 16) + list(reversed([(XT + b, Y1 - 1)] + ARC(XT + R, Y0 + R, R - b, 180, 270, 16)))
        PRZ(lf, shell(0, 16), z0 + (1.5 if z0 > 200 else 0), z1 - 1.5, WM); PRZ(lf['inner'], shell(16, 18), z0 + 3, z1 - 3, 'cabin')
        lf['pose'].update(ang=95, hinges=[((XT, Y1), -1)]); lf['front'] = ((XT, Y0 + 60), (XT, Y1), z0, z1, (-1, 0)); n = max(1, int((z1 - z0) / 350))
        for k in range(n):
            z = z0 + 14 + (z1 - z0 - 28) * k / float(n)
            if k: PRZ(q, outline(30), z - 9, z + 9, 'cabin')
            JN.fill(c, q, fr, ('dry', 'linen', 'tubs', 'boxes')[k % 4], Y0 + 130, Y1 - 24, 60, 330, z + (9 if k else 0), 300)
    B(it, XT - 12, XW, Y1, YP, 0, ZC, WM)                                              # side panel, a touch proud, as the thin edge in the reference
    # ---- 2 coffee counter
    ys = [YP + (Y2 - YP) * k / 3.0 for k in range(4)]
    B(it, XB + 60, XW, YP, Y2, 0, 100, WM)                                             # recessed plinth
    fr = JN.Fr(c, '-x', XB); JN.carcass(c, it, fr, YP, Y2, XW - XB, 100, 860, WM, df=20.0)                 # carcass, back to the wall
    JN.fronts(c, it, fr, ys, [104, 350, 605, 852], WM, 560, ('dry', 'tubs', 'cutlery'))
    for y in ys[1:3]: fr.box(JN.inner(it), y - 8, y + 8, 22, 880, 116, 846, 'cabin')
    B(it, XB - 8, XN, YP, Y2, 860, 880, 'sintered')                                    # thin stone top
    B(it, XN, XW, YP, Y2, 860, 1700, 'wwniche')                                        # niche back, boxed out over the services
    B(it, XU + 50, XN, YP, Y2, 1480, 1505, WM)                                            # one shelf, side to side
    fr = JN.Fr(c, '-x', XU); JN.carcass(c, it, fr, YP, Y2, XW - XU, 1700, ZC, WM, df=20.0)                  # upper cabinets
    for k, h in enumerate(('a0', 'a1', 'a1')):
        lf = JN.door(c, it, fr, ys[k] + (1.5 if k else 0), ys[k + 1] - (1.5 if k < 2 else 0), 1696, ZC - 4, WM, h, d0=0.0, gaps=(1.5 if k else 0, 1.5 if k < 2 else 0, 0, 0)); JN.inside(c, it, fr, ys[k] + (8 if k else 16), ys[k + 1] - (8 if k < 2 else 16), 400, 1716, ZC - 16, 'coffee', [lf], WM)
        if k: fr.box(JN.inner(it), ys[k] - 8, ys[k] + 8, 22, 560, 1716, ZC - 16, 'cabin')
    B(it, XN - 30, XN - 18, YP + 10, Y2 - 10, 1694, 1700, 'led'); B(it, XN - 30, XN - 18, YP + 10, Y2 - 10, 1478, 1480, 'led')   # light washes down the niche back
    # ---- 3 side panel, corridor face to pier: closes the niche and the larder's flank in one sheet
    B(it, XL - 6, XW, Y2, 6700, 0, ZC, WM)
    # ---- on the counter: espresso machine, water dispenser; on the shelf: jars on a tray, a ring vase
    it = c.item('Coffee_Station_Espresso_Machine_and_Water_Dispenser', 'Decor')
    A.espresso(c, it, 7780, 5850, 880); A.water_dispenser(c, it, 7740, 6290, 880)
    B(it, 7940, 8090, 5640, 5930, 1505, 1520, 'artbg')                                 # tray
    for d in (5720, 5840): CYL(it, 8010, d, 42, 1520, 1610, 'walnut', 24); CYL(it, 8010, d, 44, 1610, 1622, 'brass' if 'brass' in c.MATS else 'gold', 24)
    ring = [[(8020 + 24 * math.sin(2 * math.pi * j / 14.0), 6400 + (54 + 24 * math.cos(2 * math.pi * j / 14.0)) * math.cos(2 * math.pi * k / 32.0),
              1583 + (54 + 24 * math.cos(2 * math.pi * j / 14.0)) * math.sin(2 * math.pi * k / 32.0)) for j in range(14)] for k in range(33)]
    P.sweep(it, ring, 'artbg')                                                         # ring vase
    # ---- 4 tall larder on the kitchen's east wall, from the pocket to the yard door: a wide column in three with finger grooves.
    # Its two lower doors open (hinged at the pocket): the microwave at chest height, the air fryer, rice cooker and kettle on pull-out
    # trays below. The oven stays under the hob. Dry food sits behind the top door.
    c.MATS['apblack'] = ('Appliance_Black_Matt', 46, 46, 48, 255)
    it = c.item('Kitchen_Tall_Larder_with_Microwave_by_Yard_Door', 'Kitchen_Open'); D0, DB = XL + 18, 7822
    B(it, XL + 60, 7840, YL0, YL1, 0, 100, WM)
    for y in (YL0, YL1 - 18): B(it, D0, 7840, y, y + 18, 100, 2650, WM)                 # sides, back and shelves
    B(it, DB, 7840, YL0, YL1, 100, 2650, WM)
    for z in (1506, 2236, 2632): B(it, D0, DB, YL0 + 18, YL1 - 18, z, z + 18, WM)
    for z in (100, 996): B(it, D0, DB, YL0 + 18, YL1 - 18, z, z + 18, WM)
    fl = JN.Fr(c, '-x', XL)
    for (z0, z1, zb, zt, u) in ((1512, 2247, 1524, 2236, 'dry'), (2253, 2646, 2254, 2632, 'loft')): JN.inside(c, it, fl, YL0 + 18, YL1 - 18, DB - XL, zb, zt, u, [JN.door(c, it, fl, YL0, YL1, z0, z1, WM, 'a0', d0=0.0, th=17.0)], WM)
    for z in (1002, 1503): B(it, XL + 14, D0, YL0, YL1, z - 3, z + 9, 'reveal')
    ym = (YL0 + YL1) / 2.0; z0m = 1014
    for (ya, yb) in ((YL0 + 18, ym - 300), (ym + 300, YL1 - 18)): B(it, D0 + 22, D0 + 38, ya, yb, z0m, 1506, WM)       # trim to either side of the microwave, and above it
    B(it, D0 + 22, D0 + 38, ym - 300, ym + 300, z0m + 392, 1506, WM)
    A.turned(c, it, D0 + 40, ym, lambda t: A.microwave(c, t, -298, 298, z0m + 4, z0m + 388, 0, 420))
    A.mats(c)
    for (z, d) in ((118, 40), (560, 0)):                                               # pull-out trays, the lower one drawn a little forward
        B(it, D0 + 30, DB - 40, YL0 + 34, YL1 - 34, z + 8, z + 26, 'oak' if 'oak' in c.MATS else WM); B(it, D0 + 24, D0 + 34, YL0 + 34, YL1 - 34, z + 4, z + 66, WM)
        for y in (YL0 + 19, YL1 - 32): B(it, D0 + 40, DB - 60, y, y + 13, z + 6, z + 24, 'steel')
    A.air_fryer(c, it, 7530, ym - 160, 586); A.rice_cooker(it, 7520, ym + 160, 586)
    A.kettle(it, 7440, ym + 190, 144); B(it, 7400, 7620, ym - 250, ym - 60, 144, 330, 'white'); B(it, 7400, 7620, ym - 252, ym - 58, 330, 338, 'steel')      # kettle, toaster box
    for k in (0, 1): B(it, 7430, 7590, ym - 196 + 60 * k, ym - 170 + 60 * k, 338, 339, 'apblack')
    dr = c.item('Kitchen_Larder_Doors', 'Larder_Doors'); B(dr, XL, XL + 18, YL0, YL1, 104, 1000, WM); B(dr, XL, XL + 18, YL0, YL1, 1012, 1500, WM)
    # ---- 5 telescopic sliding door of the kitchen: six rails side by side, flush in the soffit of the kitchen beam (y 6700-6950), in the
    # colour of the joinery. Six leaves slide east into the pocket in front of the pier. Its mouth is in line with the larder's fronts:
    # slim greige fillets between six slots, with the leaves' edges sitting almost flush in them when the kitchen is open.
    it = c.item('Kitchen_Pocket_Door_Lining', 'Kitchen_Open'); R6 = POCKET_RAILS
    B(it, XL, XL + 18, 6701, R6[0] - 16, 6, 2236, WM); B(it, XL, XL + 18, R6[-1] + 16, 6950, 6, 2236, WM)
    for (ya, yb) in zip(R6, R6[1:]): B(it, XL, XL + 18, ya + 16, yb - 16, 6, 2236, WM)
    B(it, XL + 18, 7840, 6700, 6706, 0, 2236, WM); B(it, XL + 18, 7840, 6944, 6952, 0, 2236, WM); B(it, 7834, 7840, 6706, 6944, 0, 2236, 'reveal')
    it = c.item('Kitchen_Glass_Track_and_Head', 'Kitchen_Open')
    # rail bed under the beam in the cabinets' laminate, with six slots a tone deeper laid flush (steps of a few mm only flicker from across the room)
    B(it, XL, 7840, 6700, 6950, 2238, 2250, WM)
    for (ya, yb) in zip([6700] + [y + 7 for y in R6], [y - 7 for y in R6] + [6950]): B(it, 3990, XL, ya, yb, 2238, 2250, WM)
    for yr in R6: B(it, 3990, XL, yr - 7, yr + 7, 2238, 2250, 'railslot')
    B(it, 3990, 4002, 6700, 6950, 0, 2236, WM)                                         # closing jamb on the corridor pier
    c.MATS['gl_white'] = ('Kitchen_Glass_White_Opaque', 240, 240, 237, 255)
    it = c.item('Kitchen_Sliding_Glass_CLOSED_White', 'Kitchen_Glass_Closed_White')
    for (x0, x1, yr) in pocket_leaves():
        for (a0, a1) in ((x0, x0 + 32), (x1 - 32, x1)): B(it, a0, a1, yr - 14, yr + 14, 8, 2234, 'framegr')
        for (z0, z1) in ((8, 60), (2196, 2234)): B(it, x0 + 32, x1 - 32, yr - 14, yr + 14, z0, z1, 'framegr')
        B(it, x0 + 32, x1 - 32, yr - 5, yr + 5, 60, 2196, 'gl_white')


def build(c):
    B, CYL, PRZ, RRECT, SLABH, RR, ARC = c.B, c.CYL, c.PRZ, c.RRECT, c.SLABH, c.RR, c.ARC
    greige_mats(c)
    K.fixtures(c)
    # ---- v13 hall joinery (rebuilt from its dimensions) ----
    # ---- TV wall as in the reference: the whole west wall is the TV wall, no cabinets on it; the TV is centred on it
    TC = (1500 + 5842) / 2.0                                                          # centre of the wall, window corner to the storage wall
    it = c.item('TV_Feature_Wall_Plain_Panel_with_LED_Slots', 'Furniture')
    B(it, 250, 300, TC - 1000, TC + 1000, 0, 2650, 'wwpanel')                         # panel 50 mm proud of the wall, centred on the wall
    for (y0, y1) in ((TC - 1028, TC - 1012), (TC + 1012, TC + 1028)): B(it, 250, 258, y0, y1, 470, 2640, 'led')   # vertical light slots
    it = c.item('TV_65_inch', 'Furniture'); A.tv(c, it, (330, TC), (0, -1), (1, 0), 1440, 1000, 1810, 30)
    it = c.item('TV_Console_Floating_Greige_Drawers', 'Furniture')
    c.cabinet(it, '+x', 1510, 5830, 760, 460, 0, 440, 8, K.WM, 140, None, None)      # one long floating console, window corner to the storage wall
    B(it, 300, 770, 1502, 5834, 440, 460, K.WM)
    B(it, 560, 580, 1550, 5790, 134, 140, 'led')                                      # glow under the console
    B(it, 420, 560, 2000, 2030, 460, 660, 'artbg'); B(it, 420, 560, 2034, 2060, 460, 640, 'walnut'); P.vase(it, 520, 2200, 460, 45, 120)   # a couple of books, a small vase
    B(it, 380, 470, 5300, 5380, 460, 520, 'white')                                    # little clock
    # ---- the storage wall facing the living room (the reference's block): open niche with a plant at the TV-wall end,
    # tall handleless doors, and the deep rounded end where the entrance corridor comes in
    it = c.item('Joinery_Living_Tall_Cabinets_with_Rounded_Corner', 'Furniture')
    NX0, NX1 = 250, 800
    B(it, NX0, NX1, 5842, 6300, 0, 464, K.WM); c.cabinet(it, '-y', NX0, NX1, 5842, 458, 467, 900, 1, K.WM, 0, None, None, use='games')          # closed at the foot (the console runs up to it), a cupboard above that
    c.cabinet(it, '-y', NX0, NX1, 5842, 458, 2250, 2650, 1, K.WM, 0, None, None)
    B(it, NX0, NX0 + 20, 5842, 6300, 900, 2250, K.WM); B(it, NX1 - 20, NX1, 5842, 6300, 900, 2250, K.WM)
    B(it, NX0 + 20, NX1 - 20, 6280, 6300, 900, 2250, 'wwniche')
    B(it, NX0 + 20, NX1 - 20, 5862, 6280, 1375, 1400, K.WM)                            # floating shelf
    for z in (1369, 2244): B(it, NX0 + 30, NX1 - 30, 5872, 5882, z, z + 6, 'led')
    P.vase(it, 525, 6070, 900, 70, 220)
    for k in range(9):                                                                  # a small leafy branch in the vase
        a_ = 2 * math.pi * k / 9.0; P.tube(it, [(525, 6070, 1095), (525 + 90 * math.cos(a_), 6070 + 90 * math.sin(a_), 1225 + 40 * (k % 3))], 4, 'plant', 5)
    P.bowl(c, it, 525, 6070, 1400, 80, 40)
    B(it, NX1 - 2, NX1 + 2, 5838, 5842, 100, 2650, 'reveal')
    c.cabinet(it, '-y', NX1, 1850, 5842, 458, 0, 2650, 2, K.WM, 100, [2250], None)
    RC = 220                                                                        # the deep rounded end of the storage wall
    corner = [(1850, 5842), (2080 - RC, 5842)] + ARC(2080 - RC, 5842 + RC, RC, -90, 0, 12)[1:] + [(2080, 6300), (1850, 6300)]
    PRZ(it, P._offset(corner, -60), 0, 100, K.WM)                                 # plinth follows the curve, set back like the cabinets'
    P.soft_slab(c, it, corner, 100, 2650, K.WM, 8, 3, False)
    for z in (2246, ):                                                              # door line carried round the curve
        PRZ(it, ARC(2080 - RC, 5842 + RC, RC + 1.5, -90, 0, 12) + list(reversed(ARC(2080 - RC, 5842 + RC, RC - 2, -90, 0, 12))), z, z + 4, 'reveal')
        B(it, 1850, 2080 - RC, 5840, 5843, z, z + 4, 'reveal'); B(it, 2079, 2082, 5842 + RC, 6300, z, z + 4, 'reveal')
    B(it, 1848, 1852, 5838, 5842, 100, 2650, 'reveal')
    B(it, 2082, 2090, 6230, 6290, 120, 2600, 'led')                                   # light line down the rounded end, as at the entrance
    # ---- sofa facing the TV, on the TV's centre line; kidney table between
    it = c.item('Living_Cloud_Sofa_3_Seater', 'Furniture'); straight_cloud_sofa(c, it, SOFA_FRONT, TC, 2250, 1000)
    it = c.item('Living_Coffee_Table_Organic_Stone_Walnut', 'Furniture')
    TX, TY = SOFA_FRONT - 470 - 350, TC                                                # long side along the sofa, 470 mm from it
    top = P.blob(TX, TY, 330, 470, 0.9, 0.12, 56)
    P.soft_slab(c, it, top, 360, 400, 'stonec', 12, 2)
    for (dx, dy) in ((-40, -170), (60, 190)): c.PRZ(it, RRECT(TX + dx - 120, TX + dx + 120, TY + dy - 60, TY + dy + 60, 40, 4), 0, 360, 'walnut')
    B(it, TX - 60, TX + 70, TY - 140, TY + 40, 400, 430, 'artbg'); B(it, TX - 50, TX + 60, TY - 130, TY + 30, 430, 448, 'white')   # two books on the table
    K.curtain_set(c, 'Curtains_Living', 'Curtains_Living', 290, 5550, ((1395, 1430), (1445, 1490)), 2540, 20)
    it = c.item('False_Ceiling_Living_Flat_with_Curtain_Cove', 'False_Ceiling')
    SLABH(it, [(296, 1510), (5550, 1510), (5550, 3950), (5300, 3950), (5300, 4400), (296, 4400)],
          [(320, 1530), (5530, 1530), (5530, 1700), (320, 1700)], 2550, 2650, 'fceil', 'cove')      # curtain pocket, lit from inside
    c.downlights(it, [(1200, 2300), (2400, 2300), (3600, 2300), (4800, 2300), (1200, 3700), (2400, 3700), (3600, 3700), (4800, 3700)], 2550)
    it = c.item('False_Ceiling_Hall_around_Tall_Cabinets', 'False_Ceiling')
    SLABH(it, [(296, 4400), (5300, 4400), (5300, 4950), (5550, 4950), (5550, 5000), (5100, 5000), (5100, 6700), (3740, 6700), (3740, 6300), (2080, 6300)] + ARC(1860, 6062, 220, 0, -90, 12) + [(296, 5842)],
          [], 2550, 2650, 'fceil', 'fceil')
    c.downlights(it, [(900, 4600), (900, 5600), (1700, 5650), (4000, 4600), (4500, 5600), (3700, 6150), (4400, 6500), (2500, 6100)], 2550)
    # ---- Dining: greige satin table on folded walnut bases, six white shell chairs, slim bronze linear pendant ----
    it = c.item('Dining_Table_Greige_Sintered_Walnut_Folded_Base', 'Furniture')
    PRZ(it, RRECT(4920, 6680, 5220, 6080, 120, 6), 716, 734, 'walnut')                 # thin walnut sub-top, bevelled back
    P.soft_slab(c, it, RRECT(4900, 6700, 5200, 6100, 140, 8), 734, 752, 'tabletop', 6, 2)
    for (cx, s_) in ((5300, 1), (6300, -1)):                                          # two folded walnut bases, each a pair of slabs meeting at an angle
        for (dx, dy) in ((-s_ * 170, 260), (-s_ * 170, -260)):
            L_ = math.hypot(dx, dy); nx, ny = -dy / L_ * 22, dx / L_ * 22
            PRZ(it, [(cx + nx, 5650 + ny), (cx - nx, 5650 - ny), (cx + dx - nx, 5650 + dy - ny), (cx + dx + nx, 5650 + dy + ny)], 0, 716, 'walnut')
    it = c.item('Dining_Chairs_White_Shell_Walnut', 'Furniture')
    for x in (5220, 5800, 6380): warm_chair(c, it, x, 4980, '-y'); warm_chair(c, it, x, 6320, '+y')
    it = c.item('Dining_Centrepiece_Pampas', 'Decor'); P.vase(it, 5800, 5650, 755, 60, 200)
    for k in range(26):                                                                 # a loose bunch of feathery plumes
        a = 2.399963 * k; rr = 30 + 118 * math.sqrt((k + 0.5) / 26.0); zt = 1245 - 0.55 * rr + 22 * (k % 4)
        f = lambda t: (5800 + rr * math.cos(a) * t ** 1.5, 5650 + rr * math.sin(a) * t ** 1.5, 930 + (zt - 930) * t)
        P.tube(it, [f(j / 5.0) for j in range(4)], 1.8, 'pampas', 5)
        P.tube(it, [f(0.42 + 0.07 * j) for j in range(5)], 4, 'pampas', 9, 13); P.tube(it, [f(0.70 + 0.075 * j) for j in range(5)], 13, 'pampas', 9, 2)
    it = c.item('Dining_Linear_Pendant_Bronze', 'Lighting')
    P.tube(it, [(5200, 5650, 1720), (6400, 5650, 1720)], 22, 'bronze', 14)
    B(it, 5210, 6390, 5640, 5660, 1690, 1699, 'led')
    for x in (5300, 6300): P.tube(it, [(x, 5650, 1740), (x, 5650, 2550)], 2, 'metal', 4)
    it = c.item('Dining_Aircon_on_Walkway_Beam', 'Aircon'); P.wall_aircon(c, it, '-x', 8400, 4000, 4900, 2250)
    it = c.item('False_Ceiling_Dining_Coffer', 'False_Ceiling')
    SLABH(it, [(5850, 3900), (7920, 3900), (7920, 5000), (8400, 5000), (8400, 6700), (5850, 6700)], [], 2550, 2650, 'fceil', 'fceil')
    c.downlights(it, [(6950, 4080), (7850, 5300), (7850, 6000), (6000, 6600), (7000, 6600)], 2550)
    K.foyer(c, 'flush'); K.curtains_bed(c, True); K.bedrooms(c, br3='study')
    # ---- Bedroom 3 as the study: 2 x 1000 standing desks facing the window ----
    it = c.item('Bedroom3_Study_Two_Standing_Desks_Facing_Window', 'Furniture')
    for cx in (6450, 7550): P.sdesk(c, it, '-y', 1000, cx, 1000, 585); c.station(it, '-y', cx, 1000, 585)
    it = c.item('Bedroom3_Study_Chairs_x2', 'Furniture'); c.chair2(it, '-y', 6450, 1400); c.chair2(it, '-y', 7550, 1400)
    it = c.item('Bedroom3_Study_Rug', 'Decor'); PRZ(it, RRECT(6100, 7900, 1150, 2250, 100, 6), 0, 8, 'rug1'); PRZ(it, RRECT(6200, 7800, 1250, 2150, 80, 6), 8, 10, 'rug2')
    n0 = len(c.ITEMS); K.fans_ac(c, (3700, 2800))
    c.MATS['fanw'] = ('Fan_Blade_Matt_White', 238, 236, 231, 255)
    for it in c.ITEMS[n0:]:                                                            # white blades, as in the reference
        if 'Fan' in it['name']: it['prisms'] = [(a, p_, z0, z1, 'fanw' if m == 'walnut' else m) for (a, p_, z0, z1, m) in it['prisms']]
    K.lights(c, ((5600, 8050), (7000, 8050), (8400, 8050), (2700, 7400), (9300, 4450), (10800, 4450), (9300, 5800), (12000, 5800), (925, 7600)))
    K.ceil_rooms(c); K.led(c, [(7945, 7965, 5560, 6670)])
    K.kitchen_closed(c, 'Kitchen_Closed'); K.kitchen_common(c, stack=True, stack_lay='Yard_Laundry_Stack'); K.yard_laundry_split(c); K.yard_laundry_north(c); kitchen_open_j(c); kitchen_island(c); K.yard_baths(c)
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
    import network; network.draw(c, 'j')
    K.power_common(c, [('x', 8180, -1, 5560, 1060), ('x', 296, 1, 3300, 300, True), ('x', 296, 1, 4100, 300), ('y', 150, 1, 6450, 650, True), ('y', 150, 1, 7550, 650), ('x', 8550, -1, 3100, 650)])
    K.trunking_common(c, [[(360, 2750), (360, 4400), (5340, 4400)]])
    _post(c)
NO_CEIL_VARIANTS = True      # the ceiling is already flat
KITCHEN_OPEN_FIRST = ('Kitchen', [('open', VC.KMODES['open']['label'], VC.KMODES['open']['hide'] + ['Kitchen_Island']), ('open_island', 'Open kitchen with an island', VC.KMODES['open']['hide']),
                                  ('closed', VC.KMODES['closed']['label'], VC.KMODES['closed']['hide'] + ['Kitchen_Glass_Closed_White', 'Kitchen_Island'])])
GROUPS = [KITCHEN_OPEN_FIRST,
          *VC.YARD,
          VC.BR2]
GROUPS = GROUPS + [VC.BED_WINDOWS]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – from the entrance corridor', (2900, 7900, 1550), (3700, 1500, 1000), 66, ''),
 ('Living – behind the sofa to the TV wall', (5150, 3670, 1550), (300, 3670, 1100), 72, ''),
 ('Living – sofa to the TV wall', (5450, 4200, 1600), (300, 2500, 1100), 80, ''),
 ('Living – niche beside the TV console', (3900, 2300, 1500), (600, 5900, 1100), 72, ''),
 ('Living – TV wall and console', (3300, 3670, 1350), (300, 3670, 1000), 80, ''),
 ('Living – rounded tall cabinets', (4300, 2300, 1550), (1300, 5500, 1100), 80, ''),
 ('Dining and kitchen from the living room', (3300, 3300, 1500), (7300, 6600, 1000), 75, ''),
 ('Dining and kitchen – coffee station and larder', (4300, 4500, 1550), (7900, 6700, 1000), 70, ''),
 ('Dining – coffee station', (5200, 5650, 1500), (7900, 5900, 1100), 75, ''),
 ('Dining – pantry wall from the corridor end', (5600, 4150, 1550), (8000, 5900, 1200), 68, ''),
 ('Kitchen – where the pocket door slides in', (5650, 6050, 1500), (7300, 6860, 1350), 62, '', 'open', {'d:Kitchen glass': True}),
 ('Kitchen – oven, microwave and small appliances', (5250, 7750, 1500), (7300, 7500, 850), 78, '', 'open', {'d:Appliance cupboard': True, 'd:Kitchen glass': True}),
 ('Kitchen – pocket door drawn across', (5300, 4300, 1600), (6100, 6800, 1200), 78, '', 'open', {'d:Kitchen glass': False}),
 ('Kitchen – island, from the dining table', (4250, 5700, 1600), (6200, 7900, 800), 78, '', 'open_island', {'d:Kitchen glass': True}),
 ('Kitchen – island, from the yard end', (7600, 8350, 1650), (4700, 6900, 800), 82, '', 'open_island', {'d:Kitchen glass': True}),
 ('Bedroom 3 study – desks facing window', (7950, 3150, 1650), (6700, 500, 1000), 85, ''),
 ('Bedroom 3 study – from window side', (8300, 650, 1700), (6500, 2700, 800), 85, ''),   # window corner, across the desks to the door
] + VC.YARD_VIEWS + [v for v in VC.KITCHEN_OPEN_VIEWS if 'glass' not in v[0]] + VC.tail(False)
LABELS = VC.COMMON_LABELS + [('Living', 2900, 2600), ('Dining', 5950, 5600), ('Coffee station', 7500, 5900), ('Bedroom 3 = study', 7000, 2000)]
DIMS = [((9285, 6980), (9285, 8780), 'Helper mattress 700 × 1800'), ((5850, 1400), (8550, 1400), 'Bedroom 3 width 2700'), ((4900, 5050), (6700, 5050), 'Table 1800 × 900'), ((4600, 4700), (4600, 3900), 'Walkway to bedrooms ≈ 800')]
INFO = ("Plan J – soft greige curves, on Plan D's layout. One pale greige laminate on every cabinet and 60 x 60 cm greige floor tiles throughout; "
        "handleless full-height storage with a deep rounded end, "
        "a plain TV wall lit by LED slots on both sides above a long floating console, a flat ceiling with a lit curtain pocket and sheer curtains, "
        "a straight cloud 3-seater and an organic stone-and-walnut coffee table. The dining set is a pale greige sintered table on folded walnut bases with six "
        "white shell chairs under a slim bronze linear pendant; the dry pantry is a coffee station between a tall cabinet with a rounded corridor end and a tall larder by the yard door. "
        "The kitchen's telescopic sliding door stacks in a pocket in line with the pantry joinery; its six rails sit flush under the kitchen beam. The oven is under the hob; the microwave, air fryer, rice cooker and kettle are behind the larder's doors. Bedroom 3 is the study, the kitchen is open (or closed as built), "
        "and the helper's foldable mattress is in the yard, as in Plan D. "
        "HDB hands the flat over with an open kitchen, so nothing is hacked. Power points and trunking are indicative.")

# 60 x 60 greige tiles throughout: one tone for the rooms and the kitchen, so the floor runs through when the pocket door is open
FLOOR_MATS = {'Floor_Homogeneous_Cream_600x600': ('Floor_Homogeneous_Greige_600x600', 214, 207, 196, 255),
              'Floor_Kitchen_Tile_600x600': ('Floor_Kitchen_Tile_Greige_600x600', 214, 207, 196, 255),
              'Mortar_Base_Kitchen_Tile': ('Mortar_Base_Kitchen_Tile_Greige', 214, 207, 196, 255)}


def _post(c):
    """After the build: the entrance mirror loses its gold frame for two slim light lines down its sides."""
    for it in c.ITEMS:
        if it['name'] == 'Shelter_Jib_Panel_Full_Length_Mirror':
            it['boxes'] = {'mirror': [(2080, 2085, 6745, 7355, 215, 1985)], 'led': [(2080, 2086, 6735, 6745, 215, 1985), (2080, 2086, 7355, 7365, 215, 1985)]}
            it['prisms'] = []
        if it['name'].startswith('LED_Strips_Under_Carpentry'):                          # no glow under the pantry wall in the reference
            for m in it['boxes']: it['boxes'][m] = [b for b in it['boxes'][m] if not (7900 < b[0] < 8000 and b[2] > 5000 and b[3] < 6800)]
        # the kitchen's folding door in a greige frame rather than black
        if it['name'] in ('Kitchen_Bifold_Glass_CLOSED_White', 'Kitchen_Glass_Track_and_Head') and 'metal' in it['boxes']:
            c.MATS['framegr'] = ('Door_Frame_Greige_Aluminium', 216, 208, 196, 255)
            it['boxes'].setdefault('framegr', []).extend(it['boxes'].pop('metal'))
        # handleless joinery throughout: bar handles off (push-to-open), kitchen plinths in the cabinet colour
        if it['name'].startswith(('Foyer_Cabinet', 'Shelter_Freestanding', 'Kitchen_Wall_Cabinets', 'Joinery_')):
            for m in ('gold', 'steel'): it['boxes'].pop(m, None)
        if it['layer'] in ('Kitchen', 'Kitchen_Open', 'Kitchen_Closed'):
            if 'charcoal' in it['boxes']: it['boxes'].setdefault('greige', []).extend(it['boxes'].pop('charcoal'))
            it['prisms'] = [(a, p_, z0, z1, 'greige' if m == 'charcoal' else m) for (a, p_, z0, z1, m) in it['prisms']]

NO_PLANT = True             # the reference has no plant in the living room besides the one in the niche
