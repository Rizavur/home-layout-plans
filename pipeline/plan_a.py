import math
import planlib as P, blocks as K, views_common as VC, refine as RF, plan_k as PK
# Plan A - oak and limewash. The layout is the original one (dining by the shelter, study beside the kitchen, closed kitchen); the
# joinery is pared back: limewashed plaster, pale reeded oak and a few soft curves in place of tall cabinets and mirrors.


def palette(c):
    M = c.MATS
    M['greige'] = ('Joinery_Oat_Matt', 226, 219, 206, 255)
    M['oakl'] = ('Oak_Natural_Pale', 214, 188, 152, 255); M['oaktab'] = ('Oak_Natural_Table', 206, 178, 141, 255); M['oakdeep'] = ('Oak_Natural_Shadow', 176, 148, 114, 255)
    M['lime'] = ('Plaster_Limewash_Ivory', 233, 224, 209, 255); M['lime2'] = ('Plaster_Limewash_Sand', 219, 205, 184, 255)
    M['sintered'] = ('Cream_Stone_Ivory_Worktop', 226, 217, 201, 255)
    M['sofa'] = ('Sofa_Boucle_Ivory', 232, 225, 212, 255); M['sofa2'] = ('Sofa_Cushion_Boucle_Ivory', 238, 232, 220, 255); M['cloudb'] = ('Sofa_Base_Oat_Fabric', 190, 180, 162, 255)
    M['loungeb'] = ('Lounge_Boucle_Clay', 196, 164, 140, 255); M['seatb'] = ('Bench_Cushion_Linen_Sand', 212, 198, 176, 255); M['benchb'] = ('Banquette_Boucle_Oat', 222, 208, 186, 255)
    M['chairf'] = ('Dining_Chair_Fabric_Oat', 236, 226, 210, 255)
    M['clay'] = ('Plaster_Clay', 190, 150, 124, 255); M['clay2'] = ('Plaster_Clay_Light', 210, 170, 140, 255); M['sand'] = ('Linen_Sand', 214, 196, 166, 255)
    M['petal'] = ('Paper_Shade_Washi', 252, 246, 236, 255); M['archw'] = ('Metal_Ivory_Satin', 240, 235, 225, 255); M['plant'] = ('Plant_Leaf_Green', 112, 128, 88, 255)
    M['dockg'] = ('Appliance_Graphite', 88, 85, 80, 255); M['frameb'] = ('Frame_Alum_Champagne', 198, 182, 156, 255)
    M['reveal'] = ('Shadow_Gap_Oat', 132, 122, 106, 255); M['gl_study'] = ('Fluted_Glass_Frosted', 222, 224, 216, 165)
    M['walnut'] = ('Oak_Smoked_Accent', 150, 116, 82, 255); M['walnut2'] = ('Oak_Smoked_Fluted', 136, 104, 72, 255)      # the shared pieces' timber accents follow
    M['pil1'] = ('Cushion_Linen_Sand', 208, 190, 160, 255); M['pil2'] = ('Cushion_Velvet_Clay', 184, 138, 108, 255)
    K.REED[:] = ['oakl', 'oakl']


def tv_wall(c):
    B = c.B; X = 250
    it = c.item('TV_Feature_Wall_Limewash_with_Rounded_Niche', 'Furniture')
    B(it, X, X + 18, 1500, 6300, 0, 2556, 'lime')                                          # one plaster field from the curtains to the shelter
    # built-out pier with a fully rounded niche: three oak shelves, light behind each
    XF, ya, yb, cy = X + 196, 3640, 4460, 4050; R = 70
    RF.niche_panel(c, it, XF - 30, XF, ya + R, yb - R, 0, 2556, cy, 620, 2190, 205, 'lime')
    c.PRZ(it, [(X + 18, ya), (XF - R, ya)] + c.ARC(XF - R, ya + R, R, -90, 0, 10)[1:] + [(XF - 30, ya + R), (X + 18, ya + R)], 0, 2556, 'lime')
    c.PRZ(it, [(X + 18, yb - R), (XF - 30, yb - R), (XF, yb - R)] + c.ARC(XF - R, yb - R, R, 0, 90, 10)[1:] + [(X + 18, yb)], 0, 2556, 'lime')
    B(it, X + 18, X + 26, ya + R, yb - R, 600, 2210, 'lime2')
    RF.on_x(c, it, X + 26, RF.stadium(cy, 606, 2204, 219), 0, 5, 'glow2')
    for z in (1005, 1395, 1785): P.soft_slab(c, it, [(X + 26, cy - 206), (XF - 14, cy - 206), (XF - 14, cy + 206), (X + 26, cy + 206)], z, z + 22, 'oakl', 6, 2); B(it, X + 40, X + 52, cy - 190, cy + 190, z - 6, z, 'led')
    # the screen floats on a soft-cornered plaster panel with a halo
    pn = lambda o: RF.round_poly([(1690 - o, 700 - o), (3490 + o, 700 - o), (3490 + o, 2060 + o), (1690 - o, 2060 + o)], 110 + o, 10)
    RF.on_x(c, it, X + 18, pn(26), 0, 3, 'glow1'); RF.on_x(c, it, X + 18, pn(9), 3, 14, 'led'); RF.on_x(c, it, X + 32, pn(0), 0, 26, 'lime2')
    it = c.item('TV_75_inch', 'Furniture'); B(it, X + 66, X + 92, 1760, 3420, 905, 1838, 'screen'); B(it, X + 58, X + 66, 2300, 2880, 1100, 1500, 'metal')
    it = c.item('TV_Console_Floating_Reeded_Oak', 'Furniture')
    D = 420; body = lambda o: RF.round_poly([(X + 18, 1545 + o), (X + D - o, 1545 + o), (X + D - o, 3600 - o), (X + 18, 3600 - o)], [0, 170 - o, 170 - o, 0], 14)
    c.PRZ(it, body(12), 210, 440, 'oakl'); RF.reeded(c, it, body(12)[1:-1], 214, 436, 'oakl', 11, 22.0)
    P.soft_slab(c, it, body(0), 440, 464, 'traver', 8, 3); P.soft_slab(c, it, body(4), 194, 212, 'oakl', 6, 2); B(it, X + 60, X + 74, 1660, 3480, 188, 194, 'led')
    it = c.item('TV_Console_Styling', 'Decor')
    P.lathe(it, 480, 1700, 464, [(52, 0), (84, 26), (92, 80), (70, 140), (34, 168), (30, 196), (40, 210), (30, 206)], 'ceramic', 36); z = RF.book_stack(c, it, 500, 3480, 464, 3, 210, 150, ('sand', 'white', 'clay')); P.ellipsoid(it, 500, 3480, z + 26, 34, 40, 26, 'clay', 24, 12)
    it = c.item('Living_Niche_Styling', 'Decor')
    P.vase(it, 360, 3985, 1027, 46, 190, 'ceramic'); P.ellipsoid(it, 360, 4130, 1027 + 44, 44, 52, 44, 'clay', 24, 12)
    z = RF.book_stack(c, it, 360, 4080, 1417, 3, 200, 130); P.lathe(it, 360, 3930, 1417, [(28, 0), (40, 20), (40, 90), (30, 104), (22, 104)], 'clay2', 24)
    P.bowl(c, it, 360, 4050, 1807, 78, 60, 'ceramic'); P.lathe(it, 366, 4050, 640, [(60, 0), (92, 40), (96, 130), (64, 210), (46, 240), (54, 262), (44, 258)], 'clay2', 36)


def curved_sofa(c):
    """Bean-shaped sofa facing the screen: one bowed back, three seats, rounded ends."""
    O = (2640, 2700); band = lambda r0, r1, a, rc, n=26: RF.round_poly([(O[0] + r1 * math.cos(math.radians(t)), O[1] + r1 * math.sin(math.radians(t))) for t in [-a + 2 * a * k / n for k in range(n + 1)]] +
                             [(O[0] + r0 * math.cos(math.radians(t)), O[1] + r0 * math.sin(math.radians(t))) for t in [a - 2 * a * k / n for k in range(n + 1)]], [rc if k in (0, n, n + 1, 2 * n + 1) else 0 for k in range(2 * n + 2)], 8)
    # short facets: the corner radius is limited by them, so the ends are finished with half-round caps
    def cap(r, a, rad, z0, z1, m, e): x, y = O[0] + r * math.cos(math.radians(a)), O[1] + r * math.sin(math.radians(a)); P.soft_slab(c, it, RF.ellipse(x, y, rad, rad, 40), z0, z1, m, e, 4)
    it = c.item('Living_Curved_Boucle_Sofa', 'Furniture'); A = 25.0
    P.soft_slab(c, it, band(1960, 2700, A - 1, 0), 0, 90, 'cloudb', 6, 2); P.soft_slab(c, it, band(1850, 2790, A, 0), 90, 330, 'sofa', 70, 4)
    for s in (-1, 1): cap(2320, s * A, 470, 90, 330, 'sofa', 70); cap(2320, s * (A - 1), 370, 0, 90, 'cloudb', 6)
    for k in range(3):
        a0, a1 = -A - 9 + k * (2 * A + 18) / 3.0, -A - 9 + (k + 1) * (2 * A + 18) / 3.0; r0, r1, n = 1870, 2560, 10
        q = [(O[0] + r1 * math.cos(math.radians(t)), O[1] + r1 * math.sin(math.radians(t))) for t in [a0 + 0.12 + (a1 - a0 - 0.24) * j / n for j in range(n + 1)]] + [(O[0] + r0 * math.cos(math.radians(t)), O[1] + r0 * math.sin(math.radians(t))) for t in [a1 - 0.12 - (a1 - a0 - 0.24) * j / n for j in range(n + 1)]]
        rr = [0] * len(q); P.soft_slab(c, it, q, 325, 470, 'sofa2', 60, 5)
    rings = []; m = 40                                                                     # the back: one fat roll that thins out towards the ends
    for k in range(m + 1):
        t = -1 + 2.0 * k / m; a = math.radians(t * (A + 11)); h = 800 - 150 * abs(t) ** 3; e = max(0.1, 1 - abs(t) ** 9) ** 0.5; R = 2670 - 40 * abs(t) ** 4; w = 150 * e
        rings.append([(O[0] + (R + w * math.cos(q)) * math.cos(a), O[1] + (R + w * math.cos(q)) * math.sin(a), 300 + (h - 300) * (0.5 + 0.5 * e * math.sin(q))) for q in [2 * math.pi * j / 22 for j in range(22)]])
    P.sweep(it, rings, 'sofa')
    for (t, sz, m_, lean, dr) in ((-24, 470, 'pil1', 16, 0), (-15, 420, 'pil2', 20, -60), (21, 480, 'sofa2', 16, 0), (13, 400, 'pil1', 22, -70)):
        a = math.radians(t); f = (-math.cos(a), -math.sin(a)); r = 2470 + dr; P.cushion3d(c, it, (O[0] + r * math.cos(a), O[1] + r * math.sin(a), 468 + sz / 2.0 - 14), (-f[1], f[0], 0.0), P._vec_tilt(f, lean), sz, sz, 150, m_, 0.55)


def living(c):
    B = c.B; tv_wall(c); curved_sofa(c)
    it = c.item('Living_Lounge_Chair_by_Window', 'Furniture'); RF.lounge(c, it, 2380, 1990, 62, 'loungeb', 'oakl')
    it = c.item('Living_Coffee_Tables_Travertine_and_Oak', 'Furniture')
    P.soft_slab(c, it, P.blob(3320, 2960, 400, 520, 0.4, 0.10, 64), 318, 372, 'traver', 20, 3); RF.reeded(c, it, RF.ellipse(3320, 2960, 230, 330, 72), 0, 318, 'oakl', 12, 25.0, True); c.PRZ(it, RF.ellipse(3320, 2960, 230, 330, 60), 0, 318, 'oakl')
    P.lathe(it, 2910, 3560, 0, [(120, 0), (130, 10), (60, 60), (48, 200), (60, 380), (150, 424)], 'oakl', 48); P.soft_slab(c, it, RF.ellipse(2910, 3560, 215, 215, 56), 424, 452, 'traver', 10, 3)
    it = c.item('Living_Coffee_Table_Styling', 'Decor')
    z = RF.book_stack(c, it, 3320, 3150, 372, 2, 260, 190, ('sand', 'white')); P.bowl(c, it, 3320, 3150, z, 66, 44, 'ceramic')
    P.vase(it, 3300, 2720, 372, 62, 180, 'ceramic'); PK.sprigs(c, it, 3300, 2720, 545, 360, 9)
    it = c.item('Living_Dune_Relief_over_Sofa', 'Decor'); RF.relief(c, it, 5550, -1, 2050, 3350, 1130, 1960, ['lime', 'lime2', 'sand', 'clay2', 'clay'], 'oakl')
    K.curtain_set(c, 'Curtains_Living', 'Curtains_Living', 290, 5550, ((1395, 1430), (1445, 1490)), 2540, 20); c.MATS['blackout'] = (c.MATS['blackout'][0], 196, 182, 160, 255)
    it = c.item('Living_Floor_Lamp_Paper_Column', 'Lighting'); lx, ly = 5200, 1700
    c.CYL(it, lx, ly, 130, 0, 22, 'oakl', 32); P.sweep(it, [[(lx + r * math.cos(2 * math.pi * k / 32), ly + r * math.sin(2 * math.pi * k / 32), z) for k in range(32)] for (r, z) in ((60, 260), (112, 330), (124, 620), (124, 1080), (112, 1370), (60, 1440))], 'petal'); c.CYL(it, lx, ly, 9, 22, 262, 'gold', 12)


def dining(c, half, lay, seats7):
    """Oval oak table on a reeded drum, a channelled banquette in front of the shelter (freestanding, not fixed to it) and loose chairs."""
    cx, cy = 330 + half, 5300; sfx = '' if seats7 else '_1600'
    it = c.item('Dining_Table_Oval_Oak_Reeded_Drum' + sfx, lay)
    top = RF.ellipse(cx, cy, half, 430, 80, 0.72); P.soft_slab(c, it, top, 716, 750, 'oaktab', 14, 3); c.PRZ(it, P._offset(top, -40), 702, 716, 'oakdeep')
    drum = RF.ellipse(cx, cy, half * 0.42, 215, 60); c.PRZ(it, drum, 40, 702, 'oaktab'); RF.reeded(c, it, drum, 40, 702, 'oaktab', 13, 27.0, True); c.PRZ(it, P._offset(drum, 34), 0, 40, 'oakdeep')
    it = c.item('Dining_Chairs_Oak_and_Oat' + sfx, lay); step = 560 if seats7 else 500
    for k in (-1, 0, 1): PK.oak_chair(c, it, cx + k * step, cy - 640, '-y')
    if seats7: PK.oak_chair(c, it, cx + half + 190, cy, '+x')
    it = c.item('Dining_Centrepiece' + sfx, lay)
    P.bowl(c, it, cx + 190, cy + 20, 750, 150, 74, 'ceramic', 3); P.vase(it, cx - 210, cy - 10, 750, 56, 210, 'clay2'); PK.sprigs(c, it, cx - 210, cy - 10, 950, 300, 7)
    it = c.item('Dining_Pendant_Washi_Lantern' + sfx, lay); RF.paper_lantern(c, it, cx, cy, 1760, half * 0.52, 270, 135, 2550)


def dining_room(c):
    B = c.B; YB = 6288
    it = c.item('Dining_Banquette_Channelled_Freestanding', 'Furniture'); xa, xb = 276, 1842
    base = RF.round_poly([(xa, 5846), (xb - 26, 5846), (xb - 26, YB), (xa, YB)], [0, 150, 0, 0], 12)
    c.PRZ(it, base, 60, 392, 'oakl'); RF.reeded(c, it, base[:-2], 60, 392, 'oakl', 11, 23.0); c.PRZ(it, P._offset(base, -40), 0, 60, 'oakdeep')
    P.soft_slab(c, it, RF.round_poly([(xa, 5806), (xb, 5806), (xb, YB - 60), (xa, YB - 60)], [0, 170, 0, 0], 12), 392, 478, 'benchb', 36, 5)
    n = 12; w = (xb - 30 - xa) / float(n)
    for k in range(n): P.soft_slab(c, it, c.RRECT(xa + k * w + 1, xa + (k + 1) * w - 1, YB - 118, YB - 18, 46, 6), 470, 930, 'benchb', 40, 4)
    P.soft_slab(c, it, RF.round_poly([(xa, YB - 74), (xb, YB - 74), (xb, YB), (xa, YB)], [0, 40, 0, 0], 8), 930, 952, 'oakl', 6, 2); B(it, xa, xb - 20, YB - 18, YB, 60, 930, 'oakl')
    for (x, m, s) in ((470, 'pil1', 400), (760, 'pil2', 340), (1640, 'pil1', 380)): P.cushion3d(c, it, (x, YB - 190, 474 + s / 2.0 - 10), (1.0, 0.0, 0.0), P._vec_tilt((0.0, -1.0), 16), s, s, 130, m, 0.55)
    dining(c, 900, K.DIN_L, True); dining(c, 800, K.DIN_S, False)
    it = c.item('Dining_Wall_Lights_Plaster_Discs', 'Lighting')
    for (y, r) in ((5020, 150), (5420, 105)):
        RF.on_x(c, it, 268, RF.ellipse(y, 1640 + (60 if r < 120 else 0), r * 1.10, r * 1.10, 48), 0, 6, 'glow1'); RF.on_x(c, it, 274, RF.ellipse(y, 1640 + (60 if r < 120 else 0), r, r, 48), 0, 26, 'lime2')
    it = c.item('Ceiling_Fan_Dining_42in', 'Lighting'); c.fan(it, 2950, 5300, 2300, 2550, 530)
    it = c.item('Dining_Wall_Aircon_West_Wall', 'Fixtures'); P.wall_aircon(c, it, '+x', 268, 4565, 5565, 2180)


def study(c):
    """The study beside the kitchen. Its long side to the dining room is a reeded oak dado with fluted-glass lights above, so the room borrows
    daylight, and a rounded ledge for coffee things in place of the old pantry cabinet and mirror."""
    B = c.B
    it = c.item('Study_Partition_Walls', 'Partitions')
    B(it, 5550, 5650, 5000, 6700, 0, 900, 'lime'); B(it, 5550, 5650, 5000, 6700, 2240, 2650, 'lime'); B(it, 5550, 5650, 5000, 5100, 900, 2240, 'lime'); B(it, 5550, 5650, 6600, 6700, 900, 2240, 'lime')
    B(it, 5650, 5850, 5000, 5100, 0, 2250, 'lime'); B(it, 5850, 6280, 5000, 5100, 0, 2650, 'lime'); B(it, 7600, 8400, 5000, 5100, 0, 2650, 'wallp')
    B(it, 6280, 7600, 5000, 5100, 2100, 2112, 'oakl'); B(it, 6280, 7600, 5044, 5056, 2112, 2638, 'fglass'); B(it, 6280, 7600, 5000, 5100, 2638, 2650, 'oakl'); B(it, 6930, 6950, 5010, 5090, 2112, 2638, 'oakl')
    it = c.item('Study_Fluted_Glass_Lights_Oak_Frames', 'Partitions')
    for (z0, z1) in ((900, 940), (2200, 2240)): B(it, 5544, 5656, 5100, 6600, z0, z1, 'oakl')
    for y in (5100, 5586, 6074, 6560): B(it, 5544, 5656, y, y + 40, 940, 2200, 'oakl')
    for (a, b) in ((5140, 5586), (5626, 6074), (6114, 6560)):
        B(it, 5596, 5604, a, b, 940, 2200, 'fglass')
        for (y, s) in ((a, 1), (b, -1)): RF.on_x(c, it, 5556, [(y, 2200), (y, 2060)] + [(y + s * (140 - 140 * math.cos(math.pi / 2 * k / 8)), 2060 + 140 * math.sin(math.pi / 2 * k / 8)) for k in range(1, 9)], 0, 88, 'oakl')     # eased upper corners
    it = c.item('Dining_Coffee_Ledge_Oak_with_Reeded_Dado', 'Furniture')
    B(it, 5536, 5550, 5004, 6696, 0, 890, 'oakl'); RF.reeded(c, it, [(5536, 5012), (5536, 6692)], 60, 886, 'oakl', 11, 23.0)
    P.soft_slab(c, it, RF.round_poly([(5550, 6640), (5215, 6640), (5215, 5060), (5550, 5060)], [0, 150, 150, 0], 12), 846, 892, 'oakl', 14, 3)
    for y in (5400, 6300): RF.on_x(c, it, 0, [(y - 9, 0), (y + 9, 0), (y + 9, 0.1), (y - 9, 0.1)], 0, 0.1, 'oakl') if False else c.B(it, 5300, 5536, y - 9, y + 9, 800, 846, 'gold')
    B(it, 5500, 5512, 5120, 6580, 840, 846, 'led')
    it = c.item('Robot_Vacuum_Dock_under_Ledge', 'Furniture'); P.soft_slab(c, it, c.RRECT(5370, 5520, 6410, 6630, 24, 5), 0, 330, 'dockg', 14, 3); P.soft_slab(c, it, RF.ellipse(5262, 6520, 158, 158, 40), 12, 88, 'dockg', 10, 3); c.CYL(it, 5262, 6520, 34, 88, 96, 'reveal', 28)
    it = c.item('Dining_Coffee_Ledge_Styling', 'Decor')
    P.soft_slab(c, it, c.RRECT(5290, 5490, 6170, 6330, 24, 5), 892, 1180, 'archw', 14, 3); B(it, 5230, 5292, 6190, 6310, 892, 914, 'steel'); P.tube(it, [(5300, 6250, 1100), (5262, 6250, 1098), (5262, 6250, 1062)], 14, 'steel', 12); c.CYL(it, 5440, 6250, 52, 1180, 1262, 'smoke', 24)      # small coffee machine
    P.soft_slab(c, it, c.RRECT(5270, 5450, 5800, 6060, 60, 6), 892, 908, 'oaktab', 5, 2)
    for (x, y) in ((5320, 5870), (5400, 5920), (5330, 5980)): P.lathe(it, x, y, 908, [(24, 0), (34, 14), (37, 62), (34, 62), (28, 12)], 'ceramic' if x > 5325 else 'clay2', 24)
    P.vase(it, 5390, 5270, 892, 58, 220, 'ceramic'); PK.sprigs(c, it, 5390, 5270, 1100, 330, 7)
    for (y, r, m) in ((5480, 40, 'cane'), (5580, 34, 'clay')): P.lathe(it, 5420, y, 892, [(r, 0), (r + 5, 10), (r + 5, 116), (r, 126), (0, 126)], m, 28)
    it = c.item('Study_Sliding_Doors_Fluted_Glass', 'Partitions'); B(it, 6280, 7600, 5025, 5075, 2085, 2100, 'gold')
    for (a0, a1, y0) in ((6285, 6960, 5030), (6920, 7595, 5050)):
        B(it, a0 + 34, a1 - 34, y0 + 4, y0 + 14, 44, 2046, 'gl_study')
        for (p, q) in ((a0, a0 + 34), (a1 - 34, a1)): B(it, p, q, y0, y0 + 18, 10, 2080, 'oakl')
        for (p, q) in ((10, 44), (1000, 1026), (2046, 2080)): B(it, a0 + 34, a1 - 34, y0, y0 + 18, p, q, 'oakl')
    CYL, PRZ = c.CYL, c.PRZ
    it = c.item('Study_Full_Height_Cabinet_Sliding_Doors', 'Furniture')
    B(it, 7820, 8400, 5110, 6700, 100, 2650, K.WM); B(it, 7880, 8400, 5110, 6700, 0, 100, K.WM); B(it, 7800, 7820, 5112, 5935, 100, 2620, K.WM); B(it, 7778, 7798, 5885, 6698, 100, 2620, K.WM)
    B(it, 7796, 7800, 5880, 5900, 850, 1650, 'reveal'); B(it, 7774, 7778, 5905, 5925, 850, 1650, 'reveal')   # flush recessed grips on the sliding doors
    it = c.item('Study_Ceiling_Light', 'Lighting'); CYL(it, 6975, 5900, 250, 2615, 2650, 'lightw', 32)
    it = c.item('Aircon_Study', 'Aircon'); P.aircon2(c, it, 'y', 5100, 1, 6400, 7300, 2340)
    it = c.item('OptA_Study_Two_Standing_Desks', 'Option_A_Study_Desks')
    for cx in (6170, 7250): P.sdesk(c, it, '+y', 6100, cx, 1000, 585); c.station(it, '+y', cx, 6100, 585)
    it = c.item('OptA_Study_Chairs_x2', 'Option_A_Study_Desks'); c.chair2(it, '+y', 6170, 5700); c.chair2(it, '+y', 7250, 5700)
    it = c.item('OptB_Study_as_Single_Bedroom', 'Option_B_Study_Single_Bed'); P.bed2(c, it, 5650, 7650, 5650, 6680, '-x', 1); c.nightstand(it, 5660, 6060, 5170, 5560)
    it = c.item('OptB_Study_Painting', 'Option_B_Study_Single_Bed'); P.painting(c, it, 'x', 5650, 1, 5800, 6550, 1250, 1800, 'artw')


def build(c):
    B, CYL, PRZ, RRECT, SLABH, RR = c.B, c.CYL, c.PRZ, c.RRECT, c.SLABH, c.RR
    palette(c); K.fixtures(c)
    living(c); dining_room(c); study(c)
    # ---- Bedroom 3 options ----
    it = c.item('OptA_Bedroom3_Queen_Bed', 'Option_A_Bedroom3_Bed'); P.bed2(c, it, 5850, 7850, 700, 2230, '-x', 2)
    P.painting(c, it, 'x', 5850, 1, 850, 2100, 1300, 2000, 'artw'); PRZ(it, RRECT(6450, 8250, 500, 2500, 60, 4), 0, 10, 'rug2')
    it = c.item('OptB_Bedroom3_Two_Standing_Desks', 'Option_B_Bedroom3_Desks')
    for cy in (1200, 2300): P.sdesk(c, it, '+x', 7950, cy, 1050, 585); c.station(it, '+x', 7950, cy, 585); c.chair2(it, '+x', 7550, cy)
    PRZ(it, RRECT(6400, 7700, 900, 2600, 60, 4), 0, 10, 'rug2')
    K.bedrooms(c, br3='none'); K.foyer(c, 'soft'); RF.entrance(c); K.curtains_bed(c); K.fans_ac(c, (3500, 2800))
    RF.lighter_wardrobes(c); RF.headboard_wall(c, 'lime'); RF.vanity(c)
    K.lights(c, ((5600, 8050), (7000, 8050), (8400, 8050), (2700, 7400), (7500, 4450), (9300, 4450), (10800, 4450), (9300, 5800), (12000, 5800), (925, 7600)))
    WA = c.wave(3100, 2960, 1780, 960, 0.4, 0.14); WB = c.wave(3100, 2960, 1380, 640, 2.3, 0.16)
    it = c.item('False_Ceiling_Living_Organic_Wave_Cove', 'False_Ceiling')
    SLABH(it, [(290, 1510), (5550, 1510), (5550, 3950), (5300, 3950), (5300, 4400), (290, 4400)], WA, 2550, 2650, 'fceil', 'cove')
    c.downlights(it, [(470, 2200), (470, 2850), (470, 3500), (1800, 1680), (2700, 1680), (3600, 1680), (4500, 1680), (1800, 4250), (2700, 4250), (3600, 4250), (4500, 4250), (5320, 1750), (5320, 3600)], 2550)
    it = c.item('False_Ceiling_Dining_and_Hall', 'False_Ceiling')
    SLABH(it, [(290, 4400), (2200, 4400), (2200, 6300), (290, 6300)], RRECT(430, 2030, 4680, 5920, 300, 10), 2550, 2650, 'fceil', 'cove')
    SLABH(it, [(2200, 4400), (5300, 4400), (5300, 4950), (5550, 4950), (5550, 5000), (5100, 5000), (5100, 6700), (3740, 6700), (3740, 6300), (2200, 6300)],
          [(2950 + 650 * math.cos(2 * math.pi * k / 48), 5300 + 650 * math.sin(2 * math.pi * k / 48)) for k in range(48)], 2550, 2650, 'fceil', 'cove')
    c.downlights(it, [(900, 4490), (1500, 4490), (900, 5700), (1500, 5700), (2400, 4550), (3600, 4550), (4500, 4600), (4500, 5600), (3700, 6150), (4400, 6500)], 2550)
    K.ceil_rooms(c); K.led(c, [(7825, 7845, 5140, 6670)])
    K.kitchen_closed(c, 'Kitchen'); K.kitchen_common(c); K.yard_baths(c)
    K.power_common(c, [('x', 293, 1, 2350, 300, True), ('x', 293, 1, 3050, 300), ('y', 6685, -1, 5900, 1050, True), ('y', 6685, -1, 7500, 1050), ('x', 8535, -1, 1750, 1050, True), ('x', 5532, -1, 6400, 960)])
    K.trunking_common(c, [[(6850, 5320), (6850, 4400)], [(360, 2750), (360, 4400), (5340, 4400)]])
    RF.recolour(c, ('Kitchen_Sliding_Door', 'Kitchen_Door_Frame'), {'charcoal': 'frameb', 'metal': 'frameb'}); RF.finish(c, (198, 184, 162))
GROUPS = [
    ('Study room and bedroom 3', [('optA', 'Study room with 2 desks · bedroom 3 queen bed', ['Option_B_Study_Single_Bed', 'Option_B_Bedroom3_Desks']),
                                  ('optB', 'Study as a single bedroom · bedroom 3 as study', ['Option_A_Study_Desks', 'Option_A_Bedroom3_Bed'])]),
    VC.BR2,
]
GROUPS = GROUPS + [VC.dining('Table 1.8 m for 7'), VC.BED_WINDOWS]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – limewash TV wall and niche', (4700, 3500, 1500), (260, 3000, 1100), 78, ''),
 ('Living – curved sofa and relief', (900, 3300, 1500), (5500, 2700, 850), 78, ''),
 ('Living – from the window corner', (5150, 1720, 1600), (1100, 4700, 900), 84, ''),
 ('Living – rounded niche', (2100, 3650, 1450), (300, 4060, 1250), 58, ''),
 ('Living – organic wave ceiling', (4900, 4250, 1250), (2700, 2700, 2650), 88, ''),
 ('Dining – banquette and oval table', (3300, 3900, 1550), (800, 5700, 800), 74, ''),
 ('Dining – from the kitchen door', (4300, 6350, 1600), (900, 4700, 900), 80, ''),
 ('Dining – coffee ledge and study lights', (2600, 4500, 1500), (5550, 5850, 1200), 72, ''),
 ('Dining – coffee ledge close-up', (4250, 5150, 1450), (5500, 5900, 980), 62, ''),
 ('Study room – Option A two standing desks', (6950, 5300, 1650), (6950, 6700, 700), 90, '', 'optA'),
 ('Study room – Option B single bedroom', (7600, 5300, 1650), (5700, 6600, 600), 85, '', 'optB'),
 ('Bedroom 3 – Option A queen bed', (8350, 3000, 1650), (5850, 1450, 1200), 88, '', 'optA'),
 ('Bedroom 3 – Option B two standing desks', (6450, 2950, 1650), (8550, 1300, 700), 85, '', 'optB'),
 ('Kitchen (closed) – inside', (4300, 7150, 1650), (7800, 9250, 800), 88, '', 'optA'),
 ('Kitchen – towards the door', (7300, 8600, 1600), (4300, 6800, 1000), 85, '', 'optA'),
 ('Kitchen – from the service yard end', (7550, 8050, 1600), (3900, 7600, 1000), 85, '', 'optA'),
 ('Kitchen – from the dining side', (3000, 5200, 1600), (4600, 6900, 1100), 70, '', 'optA'),
 ('Master – dressing table by the window', (12100, 2300, 1550), (14200, 800, 1000), 70, ''),
] + VC.tail(False)
LABELS = VC.COMMON_LABELS + [('Living', 3000, 2600), ('Dining', 1230, 5300), ('Study room', 6950, 5900), ('Coffee ledge', 5380, 5850), ('Bedroom 3', 7000, 1500)]
DIMS = [((2650, 5300), (5215, 5300), 'Dining chair → ledge ≈ 2500'), ((330, 4700), (2130, 4700), 'Table 1800 × 860'), ((5650, 5900), (7800, 5900), 'Study room width 2150'), ((5850, 2700), (8400, 2700), 'Bedroom 3 width 2550')]
INFO = ("Plan A – oak and limewash. The original layout, pared back: dining by the household shelter, study beside the kitchen, closed kitchen. The TV wall is one field of limewashed plaster with a "
        "rounded, lit niche and a floating console in reeded oak; a curved sofa faces it. The dining table is oval, with a banquette on one side that stands in front of the shelter without being fixed to it. "
        "The old pantry cabinet and mirror are gone: the study's side wall has a reeded oak dado, a coffee ledge and fluted-glass lights that bring daylight into the study. "
        "The entrance has an open bench nook, and the tall cabinets by the master and bedroom 3 windows are removed; the master gets a dressing table there instead. "
        "Use the option menu for the study as an office or a single bedroom. Power points and trunking are indicative only.")
FLOOR_MATS = {'Floor_Homogeneous_Cream_600x600': ('Floor_Homogeneous_Limestone_Ivory_600x600', 224, 215, 200, 255),
              'Wall_Paint_White': ('Wall_Paint_Warm_White', 242, 237, 228, 255), 'Ceiling_Paint_White': ('Ceiling_Paint_Warm_White', 246, 243, 237, 255),
              'Main_Door_Woodgrain_Greige_Laminate': ('Main_Door_Oak_Pale', 200, 172, 136, 255), 'Door_Matt_Greige_Lacquer': ('Door_Oak_Pale', 206, 180, 144, 255), 'Door_Frame_White': ('Door_Frame_Oat', 226, 219, 206, 255)}
