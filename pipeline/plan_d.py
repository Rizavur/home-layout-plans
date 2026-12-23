import math
import planlib as P, blocks as K, views_common as VC, refine as RF, plan_j as J, plan_k as PK
# Plan D - walnut and travertine. The study stays in bedroom 3 and the kitchen stays open. The tall cabinets that filled the west wall of
# the hall are gone: a travertine wall runs the length of the room, with a long low console, open shelves and a reading corner.
# One storage wall is kept, in front of the shelter (not fixed to it), and the pantry mirror and cabinet become a slim coffee bar.


def palette(c):
    M = c.MATS
    M['greige'] = ('Joinery_Stone_Beige_Matt', 214, 203, 187, 255)
    M['walnut'] = ('Walnut_Natural_Warm', 142, 116, 90, 255); M['walnut2'] = ('Walnut_Natural_Reeded', 132, 106, 81, 255); M['walnutd'] = ('Walnut_Natural_Shadow', 88, 70, 54, 255)
    M['oakl'] = ('Walnut_Natural_Warm', 142, 116, 90, 255); M['oaktab'] = ('Walnut_Natural_Table', 138, 112, 86, 255); M['oakdeep'] = M['walnutd']
    M['trav'] = ('Travertine_Roman_Honed', 224, 211, 190, 255); M['traver'] = ('Travertine_Roman_Top', 219, 204, 181, 255); M['travd'] = ('Shadow_Gap_Travertine', 150, 134, 112, 255)
    M['lime'] = ('Plaster_Limewash_Stone', 224, 213, 197, 255); M['lime2'] = ('Plaster_Limewash_Sand', 208, 192, 170, 255)
    M['sintered'] = ('Cream_Stone_Travertine_Worktop', 218, 205, 185, 255)
    M['sofa'] = ('Sofa_Cloud_Oatmeal_Fabric', 226, 217, 202, 255); M['sofa2'] = ('Sofa_Cloud_Cushion_Oatmeal', 233, 225, 211, 255); M['cloudb'] = ('Sofa_Base_Umber_Fabric', 142, 124, 106, 255)
    M['loungeb'] = ('Lounge_Boucle_Olive', 140, 137, 116, 255); M['seatb'] = ('Bench_Cushion_Leather_Cognac', 162, 124, 94, 255); M['chairb'] = ('Dining_Chair_Leather_Cognac', 164, 126, 96, 255)
    M['clay'] = ('Plaster_Umber', 142, 110, 88, 255); M['clay2'] = ('Plaster_Terracotta_Soft', 186, 152, 126, 255); M['sand'] = ('Linen_Sand', 208, 190, 162, 255); M['olive'] = ('Plaster_Olive', 136, 134, 112, 255)
    M['bronze'] = ('Bronze_Brushed_Metal_Gold', 150, 118, 80, 255); M['gold'] = M['bronze']; M['archw'] = ('Metal_Ivory_Satin', 238, 232, 221, 255); M['plant'] = ('Plant_Leaf_Green', 104, 122, 82, 255)
    M['reveal'] = ('Shadow_Gap_Umber', 104, 90, 76, 255); M['dockg'] = ('Appliance_Graphite', 82, 78, 73, 255); M['frameb'] = ('Bronze_Dark_Metal_Black', 74, 62, 52, 255)
    M['machine'] = ('Espresso_Machine_Brushed_Steel', 142, 141, 138, 255)
    M['pil1'] = ('Cushion_Linen_Sand', 206, 188, 160, 255); M['pil2'] = ('Cushion_Velvet_Olive', 132, 129, 108, 255); M['cane'] = ('Rattan_Cane_Natural', 190, 156, 112, 255)
    K.REED[:] = ['walnut', 'walnut2']


XF, YC0, YC1 = 290, 1500, 4240                 # face of the travertine; its run along the wall (the open shelves take over from there)


def west_wall(c):
    B = c.B; X = 250
    it = c.item('TV_Feature_Wall_Travertine_Panels', 'Furniture')
    B(it, X, X + 14, YC0, YC1, 0, 2556, 'travd'); n = 4; w = (YC1 - YC0) / float(n)
    for k in range(n):                                                                   # large slabs with 4 mm joints, the courses broken at different heights
        zs = (0, 1290, 2556) if k % 2 else (0, 640, 1930, 2556)
        for (a, b) in zip(zs, zs[1:]): B(it, X + 14, XF, YC0 + k * w + (2 if k else 0), YC0 + (k + 1) * w - (2 if k < n - 1 else 0), a + (2 if a else 0), b - (2 if b < 2556 else 0), 'trav')
    B(it, X, X + 30, YC1 + 4, YC1 + 34, 0, 2556, 'walnut'); B(it, X + 6, X + 34, YC1 + 12, YC1 + 24, 462, 2540, 'led')      # light line where stone meets timber
    it = c.item('TV_75_inch', 'Furniture'); B(it, XF + 40, XF + 66, 1960, 3620, 900, 1833, 'screen'); B(it, XF, XF + 40, 2480, 3100, 1100, 1500, 'metal')
    # one long console, stone top, reeded walnut drawers; it carries on under the shelves as a low bench
    it = c.item('TV_Console_Long_Reeded_Walnut_Travertine_Top', 'Furniture'); D = 440; ya, yb = 1548, 5790
    body = lambda o: RF.round_poly([(XF, ya + o), (X + D - o, ya + o), (X + D - o, yb), (XF, yb)], [0, 190 - o, 0, 0], 14)
    c.PRZ(it, body(12), 190, 402, 'walnut'); RF.reeded(c, it, body(12)[1:-1], 194, 398, 'walnut2', 11, 22.0)
    P.soft_slab(c, it, body(0), 402, 432, 'traver', 8, 3); P.soft_slab(c, it, body(4), 174, 192, 'walnut', 6, 2); B(it, XF + 40, XF + 54, ya + 120, yb - 60, 168, 174, 'led')
    B(it, X, XF, YC1 + 40, 5842, 0, 402, 'walnutd')
    # open shelves on bronze uprights over a reeded walnut back
    ys, ye = 4330, 5776; zs = [432, 860, 1230, 1600, 1970, 2300]; xb = RF.wall_shelves(c, X, ys, ye, zs, 250, 'walnut', 'bronze', ('walnut', 'walnut2')); x1 = xb + 236
    it = c.item('Living_Bookshelf_Books_and_Objects', 'Decor'); bay = lambda k: ys + (ye - ys) * k / 3.0; T = [z + 26 for z in zs[1:]]
    RF.books_y(c, it, xb + 30, x1, bay(0) + 30, bay(1) - 90, T[0], seed=3); RF.books_y(c, it, xb + 30, x1, bay(2) + 30, bay(3) - 170, T[0], seed=11); P.lathe(it, xb + 130, bay(1) + 230, T[0], [(56, 0), (86, 40), (88, 120), (54, 190), (40, 214), (48, 232), (40, 228)], 'clay2', 36)
    RF.books_y(c, it, xb + 30, x1, bay(1) + 30, bay(2) - 140, T[1], seed=23); P.vase(it, xb + 130, bay(0) + 170, T[1], 48, 190, 'ceramic'); RF.book_stack(c, it, xb + 130, bay(0) + 350, T[1], 3, 190, 150); P.ellipsoid(it, xb + 130, bay(2) + 250, T[1] + 62, 62, 74, 62, 'olive', 28, 14)
    RF.books_y(c, it, xb + 30, x1, bay(0) + 90, bay(1) - 30, T[2], seed=31); P.bowl(c, it, xb + 130, bay(1) + 220, T[2], 92, 62, 'ceramic'); RF.books_y(c, it, xb + 30, x1, bay(2) + 60, bay(3) - 40, T[2], seed=47)
    RF.book_stack(c, it, xb + 130, bay(0) + 200, T[3], 4, 220, 160, ('sand', 'artbg', 'clay2', 'white')); P.vase(it, xb + 130, bay(1) + 240, T[3], 58, 210, 'clay'); P.lathe(it, xb + 130, bay(2) + 230, T[3], [(70, 0), (86, 12), (86, 26), (20, 36), (20, 90), (64, 130), (66, 150), (56, 150)], 'bronze', 32)
    it = c.item('TV_Console_Styling', 'Decor')
    P.vase(it, 520, 3860, 432, 72, 230, 'ceramic'); PK.sprigs(c, it, 520, 3860, 650, 380, 9); z = RF.book_stack(c, it, 520, 1780, 432, 3, 230, 170, ('sand', 'white', 'clay2')); P.ellipsoid(it, 520, 1780, z + 30, 40, 48, 30, 'bronze', 28, 14)
    P.soft_slab(c, it, c.RRECT(350, 660, 4520, 4900, 30, 5), 432, 474, 'seatb', 18, 3); P.soft_slab(c, it, c.RRECT(350, 660, 5150, 5530, 60, 6), 432, 640, 'cane', 20, 3)      # a seat pad and a basket on the bench end


def storage_wall(c):
    """Kept: one tall unit facing the living room, in front of the shelter. Flush doors, an open walnut bay in line with the console, a reeded round end."""
    B, WM = c.B, K.WM; it = c.item('Joinery_Living_Tall_Cabinets_with_Rounded_Corner', 'Furniture'); Y = 5842
    B(it, 250, 720, Y + 40, 6296, 0, 100, WM); B(it, 250, 720, Y, 6296, 100, 860, WM); B(it, 250, 720, Y, 6296, 2250, 2650, WM); B(it, 250, 720, 6272, 6296, 860, 2250, 'walnut'); B(it, 250, 268, Y, 6272, 860, 2250, 'walnut'); B(it, 702, 720, Y, 6272, 860, 2250, WM)
    P.soft_slab(c, it, [(268, Y), (702, Y), (702, 6272), (268, 6272)], 860, 886, 'traver', 6, 2)
    for z in (1330, 1790): P.soft_slab(c, it, [(268, Y + 16), (702, Y + 16), (702, 6272), (268, 6272)], z, z + 26, 'walnut', 6, 2); B(it, 290, 690, 6246, 6258, z - 6, z, 'led')
    B(it, 290, 690, 6246, 6258, 2244, 2250, 'led')
    c.cabinet(it, '-y', 723, 1850, Y, 454, 0, 2650, 3, WM, 100, [2250], None); B(it, 719, 723, Y - 1, Y + 3, 100, 2650, 'reveal')
    R = 200; end = [(1850, 6296), (1850, Y)] + [(2080 - R, Y)] + c.ARC(2080 - R, Y + R, R, -90, 0, 14)[1:] + [(2080, 6296)]
    c.PRZ(it, P._offset(end, -50), 0, 100, WM); c.PRZ(it, P._offset(end, -10), 100, 2650, 'walnut'); RF.reeded(c, it, P._offset(end, -10)[1:], 100, 2650, 'walnut2', 11, 23.0)
    it = c.item('Living_Tall_Bay_Styling', 'Decor')
    P.lathe(it, 480, 6070, 886, [(80, 0), (118, 50), (120, 170), (80, 270), (56, 306), (66, 330), (56, 326)], 'clay2', 40); RF.book_stack(c, it, 480, 6060, 1356, 4, 230, 170); P.vase(it, 600, 6090, 1356, 40, 150, 'ceramic'); P.bowl(c, it, 480, 6070, 1816, 110, 80, 'olive')


def living(c):
    B = c.B; west_wall(c); storage_wall(c)
    it = c.item('Living_Cloud_Sofa_with_Chaise', 'Furniture'); J.cloud_sofa(c, it, '-x', 4460, 2720, 2420, 980, (-1200, -330, 640))
    for (y, r, s, m, lean) in ((1960, 5150, 460, 'pil1', 18), (2190, 5070, 380, 'pil2', 24), (3420, 5150, 450, 'pil1', 18)): P.cushion3d(c, it, (r, y, 480 + s / 2.0 - 14), (0.0, 1.0, 0.0), P._vec_tilt((-1.0, 0.0), lean), s, s, 150, m, 0.55)
    it = c.item('Living_Lounge_Chair_by_Window', 'Furniture'); RF.lounge(c, it, 2010, 1960, 58, 'loungeb', 'walnut')
    it = c.item('Living_Coffee_Tables_Travertine_Drum_and_Walnut', 'Furniture')
    P.soft_slab(c, it, RF.ellipse(3120, 2280, 400, 400, 72), 0, 316, 'traver', 34, 5)
    P.lathe(it, 2560, 2960, 0, [(190, 0), (196, 14), (40, 40), (34, 90), (34, 380), (60, 404)], 'walnut', 44); P.soft_slab(c, it, RF.ellipse(2560, 2960, 262, 262, 60), 404, 432, 'walnut', 11, 3)
    it = c.item('Living_Coffee_Table_Styling', 'Decor')
    z = RF.book_stack(c, it, 3160, 2400, 316, 2, 270, 200, ('sand', 'white')); P.ellipsoid(it, 3160, 2400, z + 32, 34, 60, 32, 'bronze', 28, 14); P.bowl(c, it, 3030, 2150, 316, 120, 66, 'clay'); P.lathe(it, 2560, 2960, 432, [(26, 0), (38, 16), (41, 66), (37, 66), (30, 12)], 'ceramic', 26)
    # sofa wall: low reeded walnut panel with a stone ledge, a relief above it and a pair of alabaster wall lights
    it = c.item('Living_Sofa_Wall_Reeded_Walnut_Dado_and_Ledge', 'Furniture'); X = 5550
    B(it, X - 16, X, 1500, 3896, 0, 930, 'walnut'); RF.reeded(c, it, [(X - 16, 1506), (X - 16, 3892)], 60, 926, 'walnut2', 11, 23.0); P.soft_slab(c, it, [(X - 96, 1500), (X, 1500), (X, 3896), (X - 96, 3896)], 930, 956, 'traver', 7, 2); B(it, X - 22, X - 10, 1540, 3860, 956, 962, 'led')
    B(it, X - 8, X, 1500, 3896, 962, 2556, 'lime')
    it = c.item('Living_Dune_Relief_over_Sofa', 'Decor'); RF.relief(c, it, X - 8, -1, 2060, 3380, 1240, 2030, ['lime', 'lime2', 'olive', 'clay2', 'clay'], 'walnut', 1.1)
    it = c.item('Living_Alabaster_Wall_Lights', 'Lighting')
    for y in (1790, 3650):
        RF.on_x(c, it, X - 8, RF.stadium(y, 1420, 1790, 46), -18, 0, 'bronze'); P.soft_slab(c, it, RF.ellipse(X - 78, y, 48, 48, 32), 1440, 1770, 'petal' if 'petal' in c.MATS else 'lightw', 30, 4); B(it, X - 40, X - 22, y - 12, y + 12, 1590, 1620, 'bronze')
    it = c.item('Living_Ledge_Styling', 'Decor'); P.vase(it, X - 58, 3560, 956, 34, 160, 'clay2'); RF.book_stack(c, it, X - 56, 1980, 956, 2, 200, 72)
    K.curtain_set(c, 'Curtains_Living', 'Curtains_Living', 290, 5550, ((1395, 1430), (1445, 1490)), 2540, 20)
    # reading corner by the shelves
    it = c.item('Reading_Corner_Lounge_Chair', 'Furniture'); RF.lounge(c, it, 1330, 5180, -48, 'seatb', 'walnut')
    it = c.item('Reading_Corner_Side_Table', 'Furniture'); P.soft_slab(c, it, RF.ellipse(1820, 5480, 150, 150, 44), 0, 440, 'traver', 26, 4)
    it = c.item('Reading_Corner_Books_and_Cup', 'Decor'); RF.book_stack(c, it, 1830, 5500, 440, 2, 170, 120, ('sand', 'clay2')); P.lathe(it, 1780, 5410, 440, [(24, 0), (36, 14), (39, 62), (35, 62), (28, 12)], 'ceramic', 24)
    it = c.item('Reading_Corner_Arc_Lamp', 'Lighting'); lx, ly = 900, 5560
    c.CYL(it, lx, ly, 140, 0, 34, 'traver', 40); P.tube(it, [(lx, ly, 30), (lx + 4, ly - 6, 900), (lx + 30, ly - 32, 1400), (lx + 110, ly - 110, 1720), (lx + 240, ly - 240, 1840), (lx + 350, ly - 350, 1790), (lx + 390, ly - 390, 1700)], 11, 'bronze', 12)
    P.lathe(it, lx + 390, ly - 390, 1540, [(150, 0), (150, 8), (118, 100), (60, 150), (16, 164), (0, 164)], 'bronze', 44); c.CYL(it, lx + 390, ly - 390, 120, 1546, 1552, 'lightw', 36)


def dining(c, half, lay, seats8):
    """Travertine table with softly squared ends on two reeded walnut drums, cognac chairs, alabaster globes above."""
    cx, cy = 6150, 5600; sfx = '' if seats8 else '_1600'
    it = c.item('Dining_Table_Travertine_Two_Walnut_Drums' + sfx, lay)
    top = RF.ellipse(cx, cy, half, 450, 88, 0.42); P.soft_slab(c, it, top, 712, 752, 'traver', 16, 4)
    for s in (-1, 1):
        dr = RF.ellipse(cx + s * half * 0.48, cy, 205, 205, 56); c.PRZ(it, dr, 0, 712, 'walnut'); RF.reeded(c, it, dr, 0, 712, 'walnut2', 13, 27.0, True)
    it = c.item('Dining_Chairs_Cognac_Leather' + sfx, lay); st = 610 if seats8 else 500
    for k in (-1, 0, 1): RF.barrel_chair(c, it, cx + k * st, cy - 600, '-y'); RF.barrel_chair(c, it, cx + k * st, cy + 640, '+y')
    if seats8: RF.barrel_chair(c, it, cx - half - 130, cy, '-x'); RF.barrel_chair(c, it, cx + half + 130, cy, '+x')
    it = c.item('Dining_Centrepiece' + sfx, lay); P.bowl(c, it, cx + 230, cy, 752, 160, 80, 'clay', 3); P.vase(it, cx - 250, cy + 10, 752, 66, 230, 'ceramic'); PK.sprigs(c, it, cx - 250, cy + 10, 970, 360, 9)
    it = c.item('Dining_Pendant_Alabaster_Globes' + sfx, lay); w = half * 0.62
    c.B(it, cx - w - 60, cx + w + 60, cy - 26, cy + 26, 2528, 2550, 'bronze')
    RF.globe_pendant(c, it, [(cx - w, cy, 1840, 78), (cx - w * 0.5, cy + 8, 1660, 104), (cx, cy - 6, 1930, 66), (cx + w * 0.48, cy, 1710, 92), (cx + w, cy, 1880, 74)], 2530)


def coffee_bar(c):
    """In the pantry alcove (wall x 8400): a slim floating walnut bar with a stone top, a reeded panel behind and a round eclipse light."""
    B = c.B; X = 8400; it = c.item('Coffee_Bar_Floating_Walnut_Travertine', 'Furniture')
    B(it, X - 18, X, 5004, 6696, 0, 2556, 'walnut'); RF.reeded(c, it, [(X - 18, 5012), (X - 18, 6692)], 60, 2550, 'walnut2', 11, 23.0)
    body = lambda o: RF.round_poly([(X, 6696), (X - 430 + o, 6696), (X - 430 + o, 5010 + o), (X, 5010 + o)], [0, 0, 170 - o, 0], 14)
    c.PRZ(it, body(12), 280, 836, 'walnut')
    for k in range(3): a = 5190 + k * 502; B(it, X - 432, X - 418, a + 2, a + 499, 284, 832, K.WM)
    for z in (560,): B(it, X - 433, X - 430, 5192, 6694, z - 2, z + 2, 'reveal')
    P.soft_slab(c, it, body(0), 836, 868, 'traver', 9, 3); B(it, X - 380, X - 366, 5160, 6660, 274, 280, 'led')
    for z in (1420, 1800): P.soft_slab(c, it, RF.round_poly([(X - 18, 6690), (X - 250, 6690), (X - 250, 6010), (X - 18, 6010)], [0, 0, 60, 0], 8), z, z + 26, 'walnut', 7, 2); B(it, X - 60, X - 48, 6040, 6670, z - 6, z, 'led')
    it = c.item('Coffee_Bar_Eclipse_Wall_Light', 'Lighting')
    RF.on_x(c, it, X - 30, RF.ellipse(5480, 1560, 372, 372, 72), -6, 0, 'glow1'); RF.on_x(c, it, X - 36, RF.ellipse(5480, 1560, 345, 345, 72), -10, 0, 'led'); RF.on_x(c, it, X - 46, RF.ellipse(5480, 1560, 330, 330, 72), -26, 0, 'trav')
    it = c.item('Coffee_Bar_Espresso_Machine_Cups_Jars', 'Decor'); ex, ey, z0 = 8040, 6330, 868
    B(it, ex, ex + 300, ey - 150, ey + 150, z0 + 8, z0 + 46, 'machine'); B(it, ex + 140, ex + 300, ey - 150, ey + 150, z0 + 46, z0 + 280, 'machine'); B(it, ex + 26, ex + 300, ey - 150, ey + 150, z0 + 280, z0 + 380, 'machine'); B(it, ex + 22, ex + 26, ey - 136, ey + 136, z0 + 296, z0 + 366, 'metal')
    c.CYL(it, ex + 84, ey - 20, 32, z0 + 214, z0 + 280, 'machine', 20); P.tube(it, [(ex + 60, ey - 20, z0 + 210), (ex - 45, ey - 20, z0 + 200)], 11, 'walnut', 12); P.tube(it, [(ex + 76, ey + 104, z0 + 280), (ex + 56, ey + 110, z0 + 170), (ex + 44, ey + 114, z0 + 90)], 5, 'machine', 8)
    for (y, z, m) in ((6120, 1446, 'ceramic'), (6210, 1446, 'ceramic'), (6300, 1446, 'clay2'), (6390, 1446, 'ceramic')): P.lathe(it, 8270, y, z, [(26, 0), (37, 14), (40, 68), (36, 68), (30, 12)], m, 24)
    for (y, r, h) in ((6110, 44, 150), (6220, 44, 120), (6330, 44, 170)): P.lathe(it, 8270, y, 1826, [(r, 0), (r + 3, 8), (r + 3, h), (r, h + 8), (0, h + 8)], 'smoke', 28); c.CYL(it, 8270, y, r + 2, 1826 + h + 8, 1826 + h + 26, 'walnut', 28)
    RF.book_stack(c, it, 8270, 6560, 1826, 3, 190, 150); P.vase(it, 8260, 5230, 868, 74, 250, 'clay'); PK.sprigs(c, it, 8260, 5230, 1100, 420, 10); P.bowl(c, it, 8220, 5840, 868, 120, 62, 'ceramic')
    it = c.item('Robot_Vacuum_Dock_under_Coffee_Bar', 'Furniture'); P.soft_slab(c, it, c.RRECT(8200, 8370, 5200, 5420, 24, 5), 0, 250, 'dockg', 14, 3); P.soft_slab(c, it, RF.ellipse(8090, 5310, 158, 158, 40), 12, 88, 'dockg', 10, 3)


def kitchen_counter(c):
    """The open kitchen's counter seen from the dining table: reeded walnut with a rounded corridor end and an oversailing stone top."""
    B = c.B; it = c.item('Kitchen_Counter_Reeded_Walnut_Face', 'Kitchen_Open')
    B(it, 4944, 7240, 6690, 6700, 100, 870, 'walnut'); RF.reeded(c, it, [(4950, 6690), (7236, 6690)], 100, 868, 'walnut2', 11, 23.0)
    P.soft_slab(c, it, c.RRECT(4926, 7244, 6660, 6712, 20, 5), 866, 902, 'sintered', 12, 3); B(it, 4980, 7220, 6694, 6704, 860, 866, 'led')
    it = c.item('Kitchen_Counter_Stone_Bowl_and_Boards', 'Decor')
    for (k, h, w) in ((0, 420, 250), (1, 340, 210)): P.soft_slab(c, it, c.RRECT(7100 - k * 26, 7118 - k * 26, 7010 - w / 2.0, 7010 + w / 2.0, 6, 3), 900, 900 + h, 'walnut' if k == 0 else 'cane', 4, 2)


def build(c):
    B, CYL, PRZ, RRECT, SLABH, RR, ARC = c.B, c.CYL, c.PRZ, c.RRECT, c.SLABH, c.RR, c.ARC
    palette(c); K.fixtures(c); living(c)
    WA = c.wave(3100, 2960, 1780, 960, 0.4, 0.14); WB = c.wave(3100, 2960, 1380, 640, 2.3, 0.16)
    it = c.item('False_Ceiling_Living_Organic_Wave_Cove', 'False_Ceiling')
    SLABH(it, [(290, 1510), (5550, 1510), (5550, 3950), (5300, 3950), (5300, 4400), (290, 4400)], WA, 2550, 2650, 'fceil', 'cove')
    c.downlights(it, [(470, 2200), (470, 2850), (1800, 1680), (2700, 1680), (3600, 1680), (4500, 1680), (1800, 4250), (2700, 4250), (3600, 4250), (4500, 4250), (5320, 1750), (5320, 3600)], 2550)
    it = c.item('False_Ceiling_Hall', 'False_Ceiling')
    SLABH(it, [(290, 4400), (5300, 4400), (5300, 4950), (5550, 4950), (5550, 5000), (5100, 5000), (5100, 6700), (3740, 6700), (3740, 6300), (2080, 6300)] + ARC(1880, 6042, 200, 0, -90, 8) + [(290, 5842)],
          [(2950 + 600 * math.cos(2 * math.pi * k / 48), 5150 + 600 * math.sin(2 * math.pi * k / 48)) for k in range(48)], 2550, 2650, 'fceil', 'cove')
    c.downlights(it, [(620, 4700), (620, 5400), (1700, 4600), (1700, 5650), (4000, 4600), (4500, 5600), (3700, 6150), (4400, 6500), (2500, 6100)], 2550)
    dining(c, 1000, K.DIN_L, True); dining(c, 800, K.DIN_S, False); coffee_bar(c)
    it = c.item('Dining_Aircon_on_Walkway_Beam', 'Aircon'); P.wall_aircon(c, it, '-x', 8400, 4000, 4900, 2250)
    it = c.item('False_Ceiling_Dining_Coffer', 'False_Ceiling')
    SLABH(it, [(5850, 3900), (7920, 3900), (7920, 5000), (8400, 5000), (8400, 6700), (5850, 6700)], RRECT(6000, 7700, 4500, 6480, 260, 10), 2550, 2650, 'fceil', 'cove')
    c.downlights(it, [(6950, 4080), (7850, 5300), (7850, 6000), (8160, 5480), (8160, 6330)], 2550)
    K.foyer(c, 'flush'); RF.entrance(c, 'walnut2', 'walnut', 'traver', 'bronze'); K.curtains_bed(c); K.bedrooms(c, br3='study')
    RF.lighter_wardrobes(c); RF.headboard_wall(c, 'lime', 'walnut', 'walnut2', ['lime', 'lime2', 'olive', 'clay2', 'clay'], 'bronze'); RF.vanity(c, 'walnut', 'bronze')
    # ---- Bedroom 3 as the study: 2 x 1000 standing desks facing the window ----
    it = c.item('Bedroom3_Study_Two_Standing_Desks_Facing_Window', 'Furniture')
    for cx in (6450, 7550): P.sdesk(c, it, '-y', 1000, cx, 1000, 585); c.station(it, '-y', cx, 1000, 585)
    it = c.item('Bedroom3_Study_Chairs_x2', 'Furniture'); c.chair2(it, '-y', 6450, 1400); c.chair2(it, '-y', 7550, 1400)
    it = c.item('Bedroom3_Study_Rug', 'Decor'); PRZ(it, RRECT(6100, 7900, 1150, 2250, 100, 6), 0, 8, 'rug1'); PRZ(it, RRECT(6200, 7800, 1250, 2150, 80, 6), 8, 10, 'rug2')
    # open shelves on the wall where the wardrobe's short arm stood
    it = c.item('Bedroom3_Study_Open_Shelves', 'Furniture')
    for (z, a, b) in ((980, 1500, 3080), (1370, 1500, 2560), (1760, 2000, 3080)): P.soft_slab(c, it, RF.round_poly([(5850, b), (5850, a), (6090, a), (6090, b)], [0, 0, 70, 70], 8), z, z + 28, 'walnut', 8, 2); B(it, 5870, 5882, a + 40, b - 40, z - 6, z, 'led')
    it = c.item('Bedroom3_Study_Shelf_Books', 'Decor')
    RF.books_y(c, it, 5870, 6060, 1560, 2160, 1008, seed=5); RF.books_y(c, it, 5870, 6060, 2560, 3000, 1008, seed=17); P.vase(it, 5960, 2350, 1008, 56, 200, 'clay2'); RF.books_y(c, it, 5870, 6060, 1860, 2480, 1398, seed=29); P.bowl(c, it, 5960, 1680, 1398, 80, 54, 'ceramic')
    RF.books_y(c, it, 5870, 6060, 2360, 2760, 1788, seed=37); P.ellipsoid(it, 5960, 2160, 1788 + 58, 58, 66, 58, 'olive', 28, 14); RF.book_stack(c, it, 5960, 2920, 1788, 3, 180, 150)
    K.fans_ac(c, (3500, 2800))
    K.lights(c, ((5600, 8050), (7000, 8050), (8400, 8050), (2700, 7400), (9300, 4450), (10800, 4450), (9300, 5800), (12000, 5800), (925, 7600)))
    K.ceil_rooms(c); K.led(c, [])
    K.kitchen_closed(c, 'Kitchen_Closed'); K.kitchen_common(c, stack=True, stack_lay='Yard_Laundry_Stack'); K.yard_laundry_split(c); K.yard_laundry_north(c); K.kitchen_open(c, 'Kitchen_Open'); K.kitchen_glass(c); K.yard_baths(c); kitchen_counter(c)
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
    K.power_common(c, [('x', 296, 1, 2300, 560, True), ('x', 296, 1, 3000, 560), ('y', 350, 1, 6450, 1050, True), ('y', 350, 1, 7550, 1050), ('x', 8550, -1, 3100, 650), ('x', 4940, 1, 7200, 1150), ('x', 8368, -1, 6100, 1000)])
    K.trunking_common(c, [[(360, 2750), (360, 4400), (5340, 4400)]])
    RF.recolour(c, ('Kitchen_Sliding_Door', 'Kitchen_Door_Frame', 'Kitchen_Glass_Track'), {'charcoal': 'frameb', 'metal': 'frameb'}); RF.finish(c, (164, 146, 124))
GROUPS = [VC.KITCHEN, VC.KITCHEN_GLASS,
          *VC.YARD,
          VC.BR2]
GROUPS = GROUPS + [VC.dining('Table 2.0 m for 8'), VC.BED_WINDOWS]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – travertine wall, shelves and reading corner', (5000, 3300, 1550), (260, 4000, 1050), 82, ''),
 ('Living – TV wall straight on', (4300, 2800, 1350), (290, 2800, 1100), 74, ''),
 ('Living – sofa wall', (900, 3500, 1500), (5500, 2650, 900), 80, ''),
 ('Living – reading corner', (3100, 3900, 1500), (650, 5450, 1000), 72, ''),
 ('Living – open shelves close-up', (2250, 4500, 1450), (260, 5080, 1250), 66, ''),
 ('Hall – rounded storage wall', (3900, 4300, 1550), (1500, 5900, 1150), 74, ''),
 ('Dining – travertine table and coffee bar', (4350, 4300, 1550), (7600, 5900, 950), 74, ''),
 ('Dining – coffee bar and eclipse light', (6500, 4350, 1500), (8380, 5850, 1200), 70, ''),
 ('Dining – from the coffee bar end', (7750, 4250, 1600), (4500, 6100, 850), 80, ''),
 ('Master – dressing table by the window', (12100, 2300, 1550), (14200, 800, 1000), 70, ''),
 ('Bedroom 3 study – desks facing window', (7950, 3150, 1650), (6700, 500, 1000), 85, '', 'open'),
 ('Bedroom 3 study – from window side', (8300, 650, 1700), (6300, 2500, 1000), 85, '', 'open'),   # window corner, across the desks to the door
 ('Yard – washer by the pipes', (8250, 7750, 1550), (8960, 9100, 500), 80, ''),
 ('Yard – dryer under the counter', (8700, 8600, 1500), (8250, 7100, 450), 80, ''),
 ('Yard – folded mattress under the counter', (8700, 8500, 1350), (8870, 7250, 300), 80, ''),
 ('Yard – mattress laid out at night', (8150, 8450, 2250), (8900, 7650, 0), 88, '', '.mat', {'d:Mattress cupboard': True}),
 ('Yard – mattress, legs under the counter', (8870, 8560, 1700), (8870, 7100, 150), 88, '', '.mat', {'d:Mattress cupboard': True}),
 ('Yard – stacked washer and dryer', (8250, 7750, 1550), (8960, 9100, 1000), 80, '', '.stack'),
] + VC.YARD_NORTH_VIEWS + [
 ('Yard – stacked: mattress, head under the counter', (8870, 8560, 1700), (8870, 7100, 150), 88, '', '.mat.stack'),
] + VC.KITCHEN_OPEN_VIEWS + VC.tail(False)
LABELS = VC.COMMON_LABELS + [('Living', 3000, 2600), ('Dining', 6150, 5600), ('Coffee bar', 8180, 5850), ('Reading corner', 1400, 5000), ('Bedroom 3 = study', 7000, 2000)]
DIMS = [((9285, 6965), (9285, 8640), 'Helper mattress 700 × 1800'), ((5850, 1400), (8550, 1400), 'Bedroom 3 width 2700'), ((5150, 5050), (7150, 5050), 'Table 2000 × 900'), ((4600, 4700), (4600, 3900), 'Walkway to bedrooms ≈ 800'), ((690, 3400), (4460, 3400), 'Console → sofa ≈ 3770')]
INFO = ("Plan D – walnut and travertine. Bedroom 3 is the study, with two 1000 mm standing desks facing the window and open shelves. The tall cabinets that filled the west wall of the hall are gone: "
        "a travertine wall carries the TV over one long low console, which runs on under open walnut shelves to a reading corner. One storage wall is kept, in front of the household shelter without being fixed to it. "
        "The pantry mirror and cabinet are replaced by a slim floating coffee bar with a round light. The dining table seats eight under alabaster globes, and the open kitchen's counter has a reeded walnut face. "
        "Kitchen: open or closed, with bi-fold glass. HDB hands the flat over with an open kitchen, so a closed one means building a new wall. "
        "Service yard: the dryer stands under the counter and the washer by the pipes; both can also be stacked by the yard door or by the pipes (see Design). "
        "The helper's foldable mattress (700 × 1800 × 50) folds away under the counter by day. Power points and trunking are indicative.")
FLOOR_MATS = {'Floor_Homogeneous_Cream_600x600': ('Floor_Homogeneous_Latte_Travertine_600x1200', 212, 197, 178, 255),
              'Wall_Paint_White': ('Wall_Paint_Warm_White', 240, 234, 225, 255), 'Ceiling_Paint_White': ('Ceiling_Paint_Warm_White', 246, 242, 236, 255),
              'Main_Door_Woodgrain_Greige_Laminate': ('Main_Door_Walnut_Natural', 140, 114, 88, 255), 'Door_Matt_Greige_Lacquer': ('Door_Walnut_Natural', 138, 112, 87, 255), 'Door_Frame_White': ('Door_Frame_Stone', 214, 203, 187, 255)}
