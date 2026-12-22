import math
import planlib as P, blocks as K, views_common as VC
def greige_mats(c):
    """Plan J's palette: one pale greige linen-look laminate on every cabinet, white walls, a seamless greige floor,
    ivory fabrics, pale travertine tops and walnut accents. Own material names, so the app's themes leave it as designed."""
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


SOFA_FRONT = 3650          # sofa seat front (x); its back is 1000 mm further east, leaving about 0.9 m behind it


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
    for (u, v) in ((-195, -195), (195, -195), (-190, 185), (190, 185)):
        P.tube(it, [P3(u * 0.94, v * 0.94, 440), P3(u, v, 0)], 16, 'walnut', 10, 13)
    P.soft_slab(c, it, LP(T, RRECT(-235, 235, -225, 225, 70, 5)), 440, 505, 'chairc', 28, 3)
    ring_o = [(260 * math.cos(math.radians(a)), -40 + 230 * math.sin(math.radians(a))) for a in range(200, 341, 10)]
    ring_i = [(205 * math.cos(math.radians(a)), -40 + 180 * math.sin(math.radians(a))) for a in range(340, 199, -10)]
    c.PRZ(it, LP(T, ring_o + ring_i), 560, 790, 'chairc')
    for u in (-150, 150): P.tube(it, [P3(u, -200, 500), P3(u * 1.1, -215, 580)], 14, 'walnut', 8)


def build(c):
    B, CYL, PRZ, RRECT, SLABH, RR, ARC = c.B, c.CYL, c.PRZ, c.RRECT, c.SLABH, c.RR, c.ARC
    greige_mats(c)
    K.fixtures(c)
    # ---- v13 hall joinery (rebuilt from its dimensions) ----
    it = c.item('TV_Feature_Wall_Plain_Panel_with_LED_Slots', 'Furniture')
    B(it, 250, 300, 1800, 3500, 0, 2650, 'wwpanel')                                   # panel 50 mm proud of the wall, centred on the TV
    for (y0, y1) in ((1772, 1788), (3512, 3528)): B(it, 250, 258, y0, y1, 470, 2640, 'led')   # vertical slots wash light onto the panel edges
    it = c.item('Joinery_TV_Wall_Tall_Cabinet_and_Display_Bay', 'Furniture')
    # rounded end beside the TV wall: a full-height bullnose post instead of a sharp exposed corner
    RE = 150                                                                        # soft, generous radius as in the reference
    end = [(250, 3538), (650 - RE, 3538)] + ARC(650 - RE, 3538 + RE, RE, -90, 0, 14)[1:] + [(650, 3700), (250, 3700)]
    PRZ(it, P._offset(end, -60), 0, 100, K.WM); P.soft_slab(c, it, end, 100, 2650, K.WM, 8, 3, False)   # plinth set back 60 like the cabinets'
    B(it, 646, 652, 3700, 3704, 100, 2650, 'reveal')
    # as in the reference: the open niche with its plant sits right beside the TV console, tall doors follow
    N0, N1 = 3704, 4204
    c.cabinet(it, '+x', N1, 5000, 650, 400, 0, 2650, 2, K.WM, 100, [2250], None)
    c.cabinet(it, '+x', 5000, 5842, 650, 400, 0, 2650, 2, K.WM, 100, [2250], None)   # runs on into the corner box
    B(it, 250, 590, N0, N1, 0, 100, K.WM); c.cabinet(it, '+x', N0, N1, 650, 400, 100, 900, 2, K.WM, 0, None, None)   # drawers under the niche
    B(it, 250, 650, N0, N1, 2250, 2650, K.WM); B(it, 250, 270, N0, N1, 900, 2250, 'wwniche')
    for z in (900, 1350): B(it, 270, 650, N0, N1, z, z + 25, K.WM); B(it, 280, 640, N0 + 10, N0 + 20, z + 445 - 6, z + 445, 'led')
    NY = (N0 + N1) / 2
    P.vase(it, 450, NY, 925, 70, 220)
    for k in range(9):                                                                  # a small leafy branch in the vase
        a = 2 * math.pi * k / 9.0; P.tube(it, [(450, NY, 1120), (450 + 90 * math.cos(a), NY + 90 * math.sin(a), 1250 + 40 * (k % 3))], 4, 'plant', 5)
    P.bowl(c, it, 450, NY, 1375, 80, 40)
    # ---- the run along the shelter side: inside corner closed with a slim filler, one rounded outside corner at the foyer
    it = c.item('Joinery_Living_Tall_Cabinets_with_Rounded_Corner', 'Furniture')
    B(it, 250, 590, 5842, 6300, 0, 100, K.WM); B(it, 250, 650, 5842, 6300, 100, 2650, K.WM)   # blind corner box (reached from neither side), on the plinth
    B(it, 650, 700, 5842, 5862, 100, 2650, K.WM); B(it, 590, 700, 5842, 5902, 0, 100, K.WM)   # filler panel so doors and handles clear
    B(it, 698, 702, 5838, 5842, 100, 2650, 'reveal')
    c.cabinet(it, '-y', 700, 1850, 5842, 458, 0, 2650, 3, K.WM, 100, [2250], None)
    RC = 220                                                                        # the deep rounded end of the storage wall
    corner = [(1850, 5842), (2080 - RC, 5842)] + ARC(2080 - RC, 5842 + RC, RC, -90, 0, 12)[1:] + [(2080, 6300), (1850, 6300)]
    PRZ(it, P._offset(corner, -60), 0, 100, K.WM)                                 # plinth follows the curve, set back like the cabinets'
    P.soft_slab(c, it, corner, 100, 2650, K.WM, 8, 3, False)
    for z in (2246, ):                                                              # door line carried round the curve
        PRZ(it, ARC(2080 - RC, 5842 + RC, RC + 1.5, -90, 0, 12) + list(reversed(ARC(2080 - RC, 5842 + RC, RC - 2, -90, 0, 12))), z, z + 4, 'reveal')
        B(it, 1850, 2080 - RC, 5840, 5843, z, z + 4, 'reveal'); B(it, 2079, 2082, 5842 + RC, 6300, z, z + 4, 'reveal')
    B(it, 1848, 1852, 5838, 5842, 100, 2650, 'reveal')
    B(it, 2082, 2090, 6230, 6290, 120, 2600, 'led')                                   # light line down the rounded end, as at the entrance
    # ---- Living (A layout, TV on the seamless marble wall) ----
    it = c.item('TV_65_inch', 'Furniture'); B(it, 300, 330, 1930, 3370, 1000, 1810, 'screen')   # centred on the panel and the sofa
    it = c.item('TV_Console_Floating_Greige_Drawers', 'Furniture')
    c.cabinet(it, '+x', 1510, 3530, 760, 460, 0, 440, 5, K.WM, 140, None, None)      # from the window corner to the tall cabinets, as in the reference
    B(it, 300, 770, 1502, 3534, 440, 460, K.WM)
    B(it, 560, 580, 1550, 3480, 134, 140, 'led')                                      # glow under the console
    B(it, 420, 560, 2000, 2030, 460, 660, 'artbg'); B(it, 420, 560, 2034, 2060, 460, 640, 'walnut'); P.vase(it, 520, 2200, 460, 45, 120)   # a couple of books, a small vase
    B(it, 380, 470, 3300, 3380, 460, 520, 'white')                                    # little clock
    it = c.item('Living_Cloud_Sofa_3_Seater', 'Furniture'); straight_cloud_sofa(c, it, SOFA_FRONT, 2675, 2250, 1000)
    it = c.item('Living_Coffee_Table_Organic_Stone_Walnut', 'Furniture')
    TX, TY = 2820, 2650                                                                # kidney table, long side along the sofa, on the TV's centre line
    top = P.blob(TX, TY, 330, 470, 0.9, 0.12, 56)
    P.soft_slab(c, it, top, 360, 400, 'stonec', 12, 2)
    for (dx, dy) in ((-40, -170), (60, 190)): c.PRZ(it, RRECT(TX + dx - 120, TX + dx + 120, TY + dy - 60, TY + dy + 60, 40, 4), 0, 360, 'walnut')
    B(it, TX - 60, TX + 70, TY - 140, TY + 40, 400, 430, 'artbg'); B(it, TX - 50, TX + 60, TY - 130, TY + 30, 430, 448, 'white')   # two books on the table
    K.curtain_set(c, 'Curtains_Living', 'Curtains_Living', 290, 5550, ((1395, 1430), (1445, 1490)), 2540, 20)
    it = c.item('False_Ceiling_Living_Flat_with_Curtain_Cove', 'False_Ceiling')
    SLABH(it, [(296, 1510), (5550, 1510), (5550, 3950), (5300, 3950), (5300, 4400), (650, 4400), (650, 3538), (296, 3538)],
          [(320, 1530), (5530, 1530), (5530, 1700), (320, 1700)], 2550, 2650, 'fceil', 'cove')      # curtain pocket, lit from inside
    c.downlights(it, [(1200, 2300), (2400, 2300), (3600, 2300), (4800, 2300), (1200, 3700), (2400, 3700), (3600, 3700), (4800, 3700)], 2550)
    it = c.item('False_Ceiling_Hall_around_Tall_Cabinets', 'False_Ceiling')
    SLABH(it, [(650, 4400), (5300, 4400), (5300, 4950), (5550, 4950), (5550, 5000), (5100, 5000), (5100, 6700), (3740, 6700), (3740, 6300), (2080, 6300)] + ARC(1860, 6062, 220, 0, -90, 12) + [(650, 5842)],
          [], 2550, 2650, 'fceil', 'fceil')
    c.downlights(it, [(900, 4600), (900, 5600), (1700, 5650), (4000, 4600), (4500, 5600), (3700, 6150), (4400, 6500), (2500, 6100)], 2550)
    # ---- Dining: cream stone table on a walnut pedestal, six cream chairs, slim bronze linear pendant ----
    it = c.item('Dining_Table_Travertine_Walnut_Panel', 'Furniture')
    P.soft_slab(c, it, RRECT(5250, 7050, 5200, 6100, 140, 6), 720, 755, 'stonec', 10, 2)
    PRZ(it, RRECT(5600, 6700, 5600, 5700, 20, 3), 0, 720, 'walnut')                 # one wide walnut panel base
    PRZ(it, RRECT(5560, 6740, 5560, 5740, 30, 3), 0, 12, 'walnut')
    it = c.item('Dining_Chairs_White_Shell_Walnut', 'Furniture')
    for x in (5650, 6150, 6650): warm_chair(c, it, x, 4980, '-y'); warm_chair(c, it, x, 6320, '+y')
    it = c.item('Dining_Centrepiece_Pampas', 'Decor'); P.vase(it, 6150, 5650, 755, 60, 200)
    for k in range(11):
        a = 2 * math.pi * k / 11.0; P.tube(it, [(6150, 5650, 930), (6150 + 120 * math.cos(a), 5650 + 120 * math.sin(a), 1180 + 60 * (k % 3))], 5, 'pampas', 5, 2)
    it = c.item('Dining_Linear_Pendant_Bronze', 'Lighting')
    P.tube(it, [(5550, 5650, 1720), (6750, 5650, 1720)], 22, 'bronze', 14)
    B(it, 5560, 6740, 5640, 5660, 1690, 1699, 'led')
    for x in (5650, 6650): P.tube(it, [(x, 5650, 1740), (x, 5650, 2550)], 2, 'metal', 4)
    it = c.item('Dining_Aircon_on_Walkway_Beam', 'Aircon'); P.wall_aircon(c, it, '-x', 8400, 4000, 4900, 2250)
    it = c.item('False_Ceiling_Dining_Coffer', 'False_Ceiling')
    SLABH(it, [(5850, 3900), (7920, 3900), (7920, 6700), (5850, 6700)], [], 2550, 2650, 'fceil', 'fceil')
    B(it, 5950, 7850, 6520, 6640, 2542, 2550, 'diffw')                                 # linear slot diffuser, as over the kitchen in the reference
    for k in range(4): B(it, 5960, 7840, 6532 + k * 26, 6544 + k * 26, 2540, 2542, 'diffs')
    c.downlights(it, [(6950, 4080), (7850, 5300), (7850, 6000), (6000, 6600), (7000, 6600)], 2550)
    # ---- Coffee station on the toilet wall: base drawers, lit open niche with a shelf, tall doors above ----
    it = c.item('Coffee_Station_Tall_Cabinets_Lit_Niche', 'Furniture')
    c.cabinet(it, '-x', 5010, 6690, 7920, 480, 0, 850, 3, K.WM, 100, None, None)
    B(it, 7910, 8400, 5010, 6690, 850, 880, 'sintered')
    B(it, 8380, 8400, 5010, 6690, 880, 1520, 'wwniche')                                # warm back panel in the niche
    B(it, 8060, 8400, 5010, 5030, 880, 1520, K.WM); B(it, 8060, 8400, 6670, 6690, 880, 1520, K.WM)
    B(it, 8150, 8380, 5030, 6670, 1300, 1325, K.WM)                                   # floating shelf
    B(it, 8160, 8370, 5040, 6660, 1294, 1300, 'led'); B(it, 8070, 8380, 5040, 6660, 1514, 1520, 'led')
    c.cabinet(it, '-x', 5010, 6690, 8050, 350, 1520, 2650, 3, K.WM, 0, None, None)
    B(it, 8100, 8340, 5250, 5580, 880, 1250, 'steel'); B(it, 8060, 8120, 5300, 5530, 1000, 1060, 'metal'); CYL(it, 8160, 5420, 40, 880, 900, 'steel', 16)   # espresso machine
    B(it, 8130, 8360, 5700, 5930, 880, 1220, 'white')                                 # hot-water dispenser
    P.vase(it, 8260, 6300, 1325, 50, 150); B(it, 8200, 8320, 5900, 6100, 1325, 1420, 'artbg')   # objects on the shelf
    K.foyer(c, 'flush'); K.curtains_bed(c); K.bedrooms(c, br3='study')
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
    K.kitchen_closed(c, 'Kitchen_Closed'); K.kitchen_common(c, stack=True, stack_lay='Yard_Laundry_Stack'); K.yard_laundry_split(c); K.kitchen_open(c, 'Kitchen_Open'); K.yard_baths(c)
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
    P.soft_slab(c, it, c.RRECT(8630, 9230, 7010, 7900, 40, 4), 50, 100, 'duvet', 20, 2)
    # Washer and dryer stacked in the corner: the stack leaves 1675 mm from the north wall, 125 mm short of the 1800 mm
    # mattress, so its last section folds up against the stack. Head under the counter.
    it = c.item('Yard_Mattress_700x1800_Head_under_Counter_Last_Section_Folded', 'Yard_Mattress_Night')
    for k in range(3):
        a, b = 6965 + k * 450 + (2 if k else 0), 6965 + (k + 1) * 450 - 2
        P.soft_slab(c, it, c.RRECT(8580, 9280, a, b, 25, 3), 0, 50, 'matf', 15, 2)
    P.soft_slab(c, it, c.RRECT(8580, 9280, 8318, 8635, 25, 3), 0, 50, 'matf', 15, 2)        # last section, two layers
    P.soft_slab(c, it, c.RRECT(8580, 9280, 8318, 8635, 25, 3), 50, 100, 'matf', 15, 2)
    P.soft_slab(c, it, c.RRECT(8640, 9220, 6995, 7345, 60, 4), 50, 160, 'linen2', 45, 3)
    K.power_common(c, [('x', 296, 1, 2300, 300, True), ('x', 296, 1, 3000, 300), ('y', 350, 1, 6450, 1050, True), ('y', 350, 1, 7550, 1050), ('x', 8550, -1, 3100, 650), ('x', 4940, 1, 7200, 1150)])
    K.trunking_common(c, [[(360, 2750), (360, 3500), (700, 3500), (700, 4400), (5340, 4400)]])
    _post(c)
NO_CEIL_VARIANTS = True      # flat ceilings with a lit curtain pocket: the wave/crescent/arc designs don't apply
KITCHEN_OPEN_FIRST = ('Kitchen', [('open', VC.KMODES['open']['label'], VC.KMODES['open']['hide']), ('closed', VC.KMODES['closed']['label'], VC.KMODES['closed']['hide'])])
GROUPS = [KITCHEN_OPEN_FIRST,
          ('Service yard', [('', 'Day – helper mattress folded under the counter', ['Yard_Mattress_Night', 'Yard_Mattress_Night_Split']), ('.mat', 'Night – helper mattress laid out', ['Yard_Mattress_Day'])]),
          ('Washer & dryer', [('', 'Dryer under the counter, washer by the pipes', ['Yard_Laundry_Stack', 'Yard_Mattress_Night']),
                              ('.stack', 'Stacked in the corner', ['Yard_Laundry_Split', 'Yard_Mattress_Night_Split', 'Yard_Bay_Door_A', 'Yard_Bay_Door_B'])]),
          VC.BR2]
GROUPS = GROUPS + [VC.BED_WINDOWS]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – from the entrance corridor', (2900, 7900, 1550), (3700, 1500, 1000), 66, ''),
 ('Living – behind the sofa to the TV wall', (5100, 3500, 1550), (300, 2600, 1100), 72, ''),
 ('Living – sofa to the TV wall', (5450, 4200, 1600), (300, 2500, 1100), 80, ''),
 ('Living – niche beside the TV console', (4300, 1900, 1500), (300, 4100, 1100), 72, ''),
 ('Living – TV wall and console', (3700, 2600, 1350), (300, 2600, 1000), 75, ''),
 ('Living – rounded tall cabinets', (4300, 2300, 1550), (1300, 5500, 1100), 80, ''),
 ('Dining and kitchen from the living room', (3300, 3300, 1500), (7300, 6600, 1000), 75, ''),
 ('Dining – coffee station', (5600, 4300, 1500), (8300, 5800, 1100), 75, ''),
 ('Bedroom 3 study – desks facing window', (7950, 3150, 1650), (6700, 500, 1000), 85, '', 'open'),
 ('Bedroom 3 study – from window side', (8300, 650, 1700), (6500, 2700, 800), 85, '', 'open'),   # window corner, across the desks to the door
 ('Yard – washer by the pipes', (8250, 7750, 1550), (8960, 9100, 500), 80, ''),
 ('Yard – dryer under the counter', (8700, 8600, 1500), (8250, 7100, 450), 80, ''),
 ('Yard – folded mattress under the counter', (8700, 8500, 1350), (8870, 7250, 300), 80, ''),
 ('Yard – mattress laid out at night', (8150, 8450, 2250), (8900, 7650, 0), 88, '', '.mat', {'d:Mattress cupboard': True}),
 ('Yard – mattress, legs under the counter', (8870, 8560, 1700), (8870, 7100, 150), 88, '', '.mat', {'d:Mattress cupboard': True}),
 ('Yard – stacked washer and dryer', (8250, 7750, 1550), (8960, 9100, 1000), 80, '', '.stack'),
 ('Yard – stacked: mattress, head under the counter', (8870, 8560, 1700), (8870, 7100, 150), 88, '', '.mat.stack'),
] + [v for v in VC.KITCHEN_OPEN_VIEWS if 'glass' not in v[0]] + VC.tail(False)
LABELS = VC.COMMON_LABELS + [('Living', 2900, 2600), ('Dining', 6150, 5600), ('Coffee station', 8150, 5850), ('Bedroom 3 = study', 7000, 2000)]
DIMS = [((9285, 6965), (9285, 8640), 'Helper mattress 700 × 1800'), ((5850, 1400), (8550, 1400), 'Bedroom 3 width 2700'), ((5250, 5050), (7050, 5050), 'Table 1800 × 900'), ((4600, 4700), (4600, 3900), 'Walkway to bedrooms ≈ 800')]
INFO = ("Plan J – soft greige curves, on Plan D's layout. One pale greige laminate on every cabinet and a seamless greige floor throughout; "
        "handleless full-height storage with a deep rounded end, "
        "a plain TV wall lit by LED slots on both sides above a long floating console, a flat ceiling with a lit curtain pocket and sheer curtains, "
        "a low cloud sofa with chaise and an organic stone-and-walnut coffee table. The dining set is a pale travertine table on a walnut panel base with six "
        "white shell chairs under a slim bronze linear pendant; on the toilet wall a coffee station with a lit open niche replaces the dry pantry. "
        "A linear slot diffuser runs along the kitchen side of the dining ceiling. Bedroom 3 is the study, the kitchen is open (or closed as built), "
        "and the helper's foldable mattress is in the yard, as in Plan D. "
        "Removing the kitchen front wall must be confirmed with HDB / your ID. Power points and trunking are indicative.")

# seamless greige floor throughout (the shell's tiled floors, recoloured and renamed so they read as one vinyl plank floor)
FLOOR_MATS = {'Floor_Homogeneous_Cream_600x600': ('Floor_Vinyl_Greige_Seamless', 214, 207, 196, 255),
              'Floor_Kitchen_Tile_600x600': ('Floor_Vinyl_Greige_Seamless_Kitchen', 214, 207, 196, 255),
              'Mortar_Base_Kitchen_Tile': ('Mortar_Base_Vinyl_Kitchen', 214, 207, 196, 255)}


def _post(c):
    """After the build: the entrance mirror loses its gold frame for two slim light lines down its sides."""
    for it in c.ITEMS:
        if it['name'] == 'Shelter_Jib_Panel_Full_Length_Mirror':
            it['boxes'] = {'mirror': [(2080, 2085, 6745, 7355, 215, 1985)], 'led': [(2080, 2086, 6735, 6745, 215, 1985), (2080, 2086, 7355, 7365, 215, 1985)]}
            it['prisms'] = []
        # handleless joinery throughout: bar handles off (push-to-open), kitchen plinths in the cabinet colour
        if it['name'].startswith(('Foyer_Cabinet', 'Shelter_Freestanding', 'Kitchen_Wall_Cabinets', 'Joinery_')):
            for m in ('gold', 'steel'): it['boxes'].pop(m, None)
        if it['layer'] in ('Kitchen', 'Kitchen_Open', 'Kitchen_Closed'):
            if 'charcoal' in it['boxes']: it['boxes'].setdefault('greige', []).extend(it['boxes'].pop('charcoal'))
            it['prisms'] = [(a, p_, z0, z1, 'greige' if m == 'charcoal' else m) for (a, p_, z0, z1, m) in it['prisms']]
