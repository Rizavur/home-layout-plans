import math
import appliances as A
import ceilings as CL, joinery as JN, planlib as P, blocks as K, views_common as VC
def build(c):
    B, CYL, PRZ, RRECT, SLABH = c.B, c.CYL, c.PRZ, c.RRECT, c.SLABH
    K.fixtures(c)
    it = c.item('Living_West_Wall_Cladding', 'Furniture'); B(it, 250, 290, 1170, 6300, 0, 2650, 'wallp')
    # ---- Living from the screenshot ----
    it = c.item('Living_Window_Seats_x3_Modular', 'Furniture')
    for cx in (1150, 2450, 3750): c.sofa2(it, '+y', cx, 2400, 1050, 800, 1, False, False, None, 'sofa', 'sofa2', ('pil1', 'pil2'))
    it = c.item('Living_West_Sofa_Facing_East', 'Furniture'); c.sofa2(it, '+x', 1580, 3520, 1700, 950, 2, True, True, None, 'sofa', 'sofa2', ('pil2', 'pil1'))
    it = c.item('Living_East_Long_Sofa_Facing_West', 'Furniture'); c.sofa2(it, '-x', 4480, 2770, 2400, 950, 3, True, True, None, 'sofa', 'sofa2', ('pil1', 'pil2'))
    it = c.item('Living_Round_Coffee_Table_Travertine', 'Furniture')
    cx, cy = 3030, 3350          # oval 1600 x 800: about 650 mm from both facing sofas, walkway to the dining kept
    P.ppebble(c, it, cx, cy, 800, 400, 0.7, 400, 'traver', 'walnut', True)
    P.bowl(c, it, cx + 120, cy - 60, 400, 100, 48); B(it, cx - 200, cx + 20, cy - 40, cy + 120, 400, 440, 'artbg')
    # angled corner TV wall with full-height storage behind the TV (fixed to west wall; free-standing 50 mm off the shelter wall)
    X2, Y1, YS = 2222, 4511, 6250
    ang = math.degrees(math.atan2(YS - Y1, X2 - 290)); L = math.hypot(X2 - 290, YS - Y1)
    tx, ty = (290 + X2) / 2.0, (Y1 + YS) / 2.0
    tri = [(290, Y1), (X2, YS), (290, YS)]
    it = c.item('Living_Corner_TV_Wall_with_Storage_Behind', 'Furniture')
    PRZ(it, c.inset(tri, 60), 0, 100, K.WM)
    a_ = math.radians(ang); UX, NX = (math.cos(a_), math.sin(a_)), (math.sin(a_), -math.cos(a_)); fr = JN.Fr(c, None, origin=(tx, ty), U=UX, N=NX); q = JN.inner(it)
    dep = lambda a: min((a + L / 2.0) * (YS - Y1) / (X2 - 290.0), (L / 2.0 - a) * (X2 - 290.0) / (YS - Y1))             # how deep the corner is behind the front at a
    am = max(range(int(-L / 2), int(L / 2), 5), key=dep); E = L / 2.0 - 455
    fr.poly(it, [(-E, 0), (E, 0), (E, dep(E))] + ([(am, dep(am))] if -E < am < E else []) + [(-E, dep(-E))], 100, 2003, K.WM)     # closed behind the television
    top = [(-E, 2), (E, 2), (E, dep(E) - 4), (am, dep(am) - 4), (-E, dep(-E) - 4)]
    fr.poly(it, top, 2003, 2018, K.WM); fr.poly(it, [(-L / 2 + 12, 0), (L / 2 - 12, 0), (am, dep(am) - 4)], 2536, 2550, K.WM); fr.box(q, -8, 8, 4, dep(0) - 8, 2018, 2536, 'cabin')
    for s in (-1, 1): JN.fill(c, q, fr, 'boxes', *sorted((s * 30, s * (E - 30))), 30, 420, 2018, 420)
    for s in (-1, 1):                                                                        # the two end bays: full-height doors, shelves cut to the corner
        lo, hi = sorted((s * E, s * (L / 2.0 - 7))); near, far = s * (E + 4), s * (L / 2.0 - 40)
        for z in (100, 460, 820, 1180, 1540, 1900, 2240): (fr.poly(it if z == 100 else q, [(near, 4), (far, 4), (far, max(6.0, dep(far) - 6)), (near, dep(near) - 6)], z, z + 16, K.WM if z == 100 else 'cabin'), JN.fill(c, q, fr, ('games', 'files', 'boxes')[int(z / 360) % 3], *sorted((near + s * 14, near + s * 210)), 24, dep(near + s * 210) - 10, z + 16, 300))
        far = s * (L / 2.0 - 20); fr.poly(it, [(near, dep(near) - 6), (far, max(3.0, dep(far) - 6)), (far, dep(far)), (near, dep(near))], 100, 2540, K.WM)      # back panel along the wall
        JN.door(c, it, fr, lo + 1.5, hi - 1.5, 100, 2548, K.WM, None, 'cupboard', d0=-20.0, th=18.0, gaps=(1.5, 1.5, 0, 0))
    P.rbox(c, it, tx, ty, L - 920, 22, ang, 100, 2000, 'marble', 0, -11)                     # marble backdrop to the TV
    P.rbox(c, it, tx, ty, L - 920, 6, ang, 1994, 2000, 'led', 0, -25)
    for (p, q_, h) in ((-E - 3.5, -1.5, 'a0'), (1.5, E + 3.5, 'a1')): JN.door(c, it, fr, p, q_, 2003, 2548, K.WM, h, d0=-20.0, th=18.0, gaps=(1.5, 1.5, 3, 0))      # doors over the television
    fc = JN.Fr(c, None, origin=(tx + NX[0] * 400, ty + NX[1] * 400), U=UX, N=NX); JN.console(c, it, fc, -800, 800, 3, 378, 300, 520, 'walnut', lambda p, a, b: None); P.rbox(c, it, tx, ty, 1620, 390, ang, 520, 540, 'marble', 0, -212)   # floating console drawers
    P.rbox(c, it, tx, ty, 1560, 6, ang, 294, 300, 'led', 0, -210)
    P.rbox(c, it, tx, ty, 80, 80, ang, 540, 760, 'ceramic', 600, -230)
    it = c.item('TV_75_inch', 'Furniture'); a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); n = (uy, -ux)          # faces the living room
    A.tv(c, it, (tx + n[0] * 55, ty + n[1] * 55), (ux, uy), n, 1660, 900, 1835, 30)
    it = c.item('Living_Floor_Lamp', 'Lighting'); P.floor_lamp(c, it, 560, 2700)
    K.curtain_set(c, 'Curtains_Living', 'Curtains_Living', 290, 5550, ((1395, 1430), (1445, 1490)), 2640, 20)
    it = c.item('Living_Wall_Art_Marble_Diptych', 'Decor'); P.painting(c, it, 'x', 5550, -1, 1990, 2730, 1300, 2150, 'artm'); P.painting(c, it, 'x', 5550, -1, 2790, 3530, 1300, 2150, 'artm')
    # entrance half-glass partition (same as Plan B)
    it = c.item('Entry_Glass_Partition_Flush_with_Shelter_Wall', 'Partitions')
    x0, x1, y0, y1 = 2080, 2600, 6300, 6420
    B(it, x0, x1, y0, y1, 0, 60, 'charcoal'); B(it, x0, x1, y0, y1, 60, 950, 'wallp'); B(it, x0 - 2, x1 + 6, y0 - 6, y1 + 6, 950, 975, 'marble')
    B(it, x0, x1 - 10, y0 - 4, y0, 930, 936, 'led'); B(it, x0, x1 - 10, y1, y1 + 4, 930, 936, 'led')
    B(it, x1 - 40, x1, y0, y1, 975, 2550, 'frame'); B(it, x0, x0 + 30, y0, y1, 975, 2550, 'frame'); B(it, x0, x1, y0 + 40, y0 + 80, 2510, 2550, 'frame')
    B(it, x0 + 30, x1 - 40, y0 + 52, y0 + 68, 975, 2510, 'fglass'); B(it, 1850, 2600, 6300, 6420, 2550, 2650, 'wallp')
    CL.plan(c, 'e')
    K.dining9(c); K.foyer(c, 'square'); K.curtains_bed(c)
    # bedroom 3 options from Plan A
    PRZ_ = PRZ
    it = c.item('OptA_Bedroom3_Queen_Bed', 'Option_A_Bedroom3_Bed'); P.bed2(c, it, 5850, 7850, 700, 2230, '-x', 2)
    P.painting(c, it, 'x', 5850, 1, 850, 2100, 1300, 2000, 'artw'); PRZ_(it, RRECT(6450, 8250, 500, 2500, 60, 4), 0, 10, 'rug2')
    it = c.item('OptB_Bedroom3_Two_Standing_Desks', 'Option_B_Bedroom3_Desks')
    for cy in (1200, 2300): P.sdesk(c, it, '+x', 7950, cy, 1050, 585); c.station(it, '+x', 7950, cy, 585); c.chair2(it, '+x', 7550, cy)
    PRZ_(it, RRECT(6400, 7700, 900, 2600, 60, 4), 0, 10, 'rug2')
    K.bedrooms(c, br3='none'); K.fans_ac(c, (2880, 3350), 2650)
    K.lights(c, ((5600, 8050), (7000, 8050), (8400, 8050), (2700, 7400), (9300, 4450), (10800, 4450), (9300, 5800), (12000, 5800), (925, 7600)))
    K.ceil_rooms(c); K.led(c, [(7945, 7965, 5560, 6670)])
    K.kitchen_closed(c, 'Kitchen_Closed'); K.kitchen_common(c); K.yard_laundry_north(c, bed=False); K.kitchen_open(c, 'Kitchen_Open'); K.kitchen_glass(c); K.yard_baths(c)
    import network; network.draw(c, 'e')
    K.power_common(c, [('f', 1900, 0, 4700, 0), ('f', 2880, 0, 3350, 0), ('x', 290, 1, 2700, 300), ('x', 5550, -1, 2000, 300), ('x', 8535, -1, 1750, 1050, True)])
    K.trunking_common(c, [])
KITCHEN_DOORS = VC.KITCHEN_DOORS
GROUPS = [VC.KITCHEN, 
          ('Bedroom 3', [('', 'Queen bed', ['Option_B_Bedroom3_Desks'], '.br3bed'), ('.br3desk', 'Study with 2 standing desks', ['Option_A_Bedroom3_Bed'])]),
          VC.BR2]
GROUPS = GROUPS + [VC.LAUNDRY, VC.dining('Table 2.0 m for 8'), VC.BED_WINDOWS]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – lounge seating from the TV corner', (1750, 4950, 1600), (3300, 2500, 700), 80, ''),
 ('Living – angled TV wall with storage behind', (3600, 2700, 1500), (1256, 5380, 1200), 75, ''),
 ('TV corner – cabinets around and behind the TV', (3100, 3800, 1550), (1256, 5380, 1300), 72, ''),
 ('Living – window seats', (2900, 4600, 1600), (2700, 1600, 700), 80, ''),
 ('Living – ceiling, one oval over the seating', (4900, 5200, 1400), (2300, 2000, 2150), 88, ''),
 ('Entrance partition – from foyer', (3150, 7900, 1550), (2250, 6300, 1250), 62, ''),
 ('Dining – table for 8 outside kitchen', (4300, 4100, 1600), (7000, 6000, 700), 80, ''),
 ('Dining – from pantry end', (7950, 4300, 1600), (4500, 6200, 800), 80, ''),
 ('Bedroom 3 – queen bed', (8350, 3450, 1650), (5850, 1450, 1200), 88, '', '.br3bed'),
 ('Bedroom 3 – as study (2 standing desks)', (6450, 2950, 1650), (8550, 1300, 700), 85, '', '.br3desk'),
 ('Bedroom 3 – towards the door', (6150, 700, 1600), (8100, 3300, 1000), 85, ''),
] + VC.KITCHEN_OPEN_VIEWS + VC.LAUNDRY_VIEWS + VC.tail(False)
LABELS = VC.COMMON_LABELS + [('Living', 2880, 3000), ('Dining', 6150, 5600), ('Dry pantry', 8150, 5850), ('Bedroom 3', 7000, 1500)]
DIMS = [((1280, 5355), (2880, 3350), 'TV → coffee table ≈ 2560'), ((2600, 6360), (3740, 6360), 'Clear way in from foyer ≈ 1140'), ((5150, 5050), (7150, 5050), 'Table 2000 × 1000'), ((4600, 4700), (4600, 3900), 'Walkway to bedrooms ≈ 800')]
INFO = ("Plan E. Living room: three modular seats along the window, a sofa on each side, a round travertine coffee table "
        "and an angled corner TV wall: the TV sits on a marble panel above a floating walnut console, with full-height cabinets behind it, reached through the doors at both ends and the flap doors above (deep corner storage). It is fixed to the west wall and stands 50 mm off the shelter wall – nothing fixed to the shelter. Entrance half-glass partition as in Plan B. "
        "Dining moves outside the kitchen, so Plan A's study room is dropped; bedroom 3 keeps Plan A's two options (queen bed or 2 standing desks – see the option menu). "
        "Everything else follows Plan A. Kitchen: closed or open with bi-fold glass. HDB hands the flat over with an open kitchen, so a closed kitchen means building a new wall. "
        "Power points and trunking are indicative.")
