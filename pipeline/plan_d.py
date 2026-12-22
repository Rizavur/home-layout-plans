import math
import planlib as P, blocks as K, views_common as VC
def build(c):
    B, CYL, PRZ, RRECT, SLABH, RR, ARC = c.B, c.CYL, c.PRZ, c.RRECT, c.SLABH, c.RR, c.ARC
    K.fixtures(c)
    # ---- v13 hall joinery (rebuilt from its dimensions) ----
    it = c.item('TV_Feature_Wall_Seamless_Marble', 'Furniture'); B(it, 250, 296, 1665, 3535, 0, 2650, 'marble')
    it = c.item('Joinery_TV_Wall_Tall_Cabinet_and_Display_Bay', 'Furniture')
    # rounded end beside the TV wall: a full-height bullnose post instead of a sharp exposed corner
    RE = 60                                                                         # tight bullnose, not a half-round
    end = [(250, 3538), (650 - RE, 3538)] + ARC(650 - RE, 3538 + RE, RE, -90, 0, 14)[1:] + [(650, 3700), (250, 3700)]
    PRZ(it, P._offset(end, -60), 0, 100, K.WM); P.soft_slab(c, it, end, 100, 2650, K.WM, 8, 3, False)   # plinth set back 60 like the cabinets'
    B(it, 646, 652, 3700, 3704, 100, 2650, 'reveal')
    c.cabinet(it, '+x', 3704, 4500, 650, 400, 0, 2650, 2, K.WM, 100, [2250], 'bar', hm='gold')
    c.cabinet(it, '+x', 5000, 5842, 650, 400, 0, 2650, 2, K.WM, 100, [2250], 'bar', hm='gold')   # runs on into the corner box
    B(it, 250, 590, 4500, 5000, 0, 100, K.WM); B(it, 250, 650, 4500, 5000, 100, 900, K.WM);   # display bay sits on the same plinth
    B(it, 250, 650, 4500, 5000, 2250, 2650, K.WM); B(it, 250, 270, 4500, 5000, 900, 2250, 'walnut')
    for z in (900, 1350, 1800): B(it, 270, 650, 4500, 5000, z, z + 25, 'marble'); B(it, 280, 640, 4510, 4520, z + 445 - 6 if z < 1800 else 2244, z + 445 if z < 1800 else 2250, 'led')
    CYL(it, 450, 4750, 70, 925, 1150, 'ceramic', 18); CYL(it, 450, 4750, 60, 1375, 1450, 'sculpt', 16)
    # ---- the run along the shelter side: inside corner closed with a slim filler, one rounded outside corner at the foyer
    it = c.item('Joinery_Living_Tall_Cabinets_with_Rounded_Corner', 'Furniture')
    B(it, 250, 590, 5842, 6300, 0, 100, K.WM); B(it, 250, 650, 5842, 6300, 100, 2650, K.WM)   # blind corner box (reached from neither side), on the plinth
    B(it, 650, 700, 5842, 5862, 100, 2650, K.WM); B(it, 590, 700, 5842, 5902, 0, 100, K.WM)   # filler panel so doors and handles clear
    B(it, 698, 702, 5838, 5842, 100, 2650, 'reveal')
    c.cabinet(it, '-y', 700, 1850, 5842, 458, 0, 2650, 3, K.WM, 100, [2250], 'bar', hm='gold')
    RC = 80                                                                         # tight bullnose radius of the outside corner
    corner = [(1850, 5842), (2080 - RC, 5842)] + ARC(2080 - RC, 5842 + RC, RC, -90, 0, 12)[1:] + [(2080, 6300), (1850, 6300)]
    PRZ(it, P._offset(corner, -60), 0, 100, K.WM)                                 # plinth follows the curve, set back like the cabinets'
    P.soft_slab(c, it, corner, 100, 2650, K.WM, 8, 3, False)
    for z in (2246, ):                                                              # door line carried round the curve
        PRZ(it, ARC(2080 - RC, 5842 + RC, RC + 1.5, -90, 0, 12) + list(reversed(ARC(2080 - RC, 5842 + RC, RC - 2, -90, 0, 12))), z, z + 4, 'reveal')
        B(it, 1850, 2080 - RC, 5840, 5843, z, z + 4, 'reveal'); B(it, 2079, 2082, 5842 + RC, 6300, z, z + 4, 'reveal')
    B(it, 1848, 1852, 5838, 5842, 100, 2650, 'reveal')
    # ---- Living (A layout, TV on the seamless marble wall) ----
    it = c.item('TV_75_inch', 'Furniture'); B(it, 296, 326, 1750, 3410, 860, 1795, 'screen')
    it = c.item('TV_Console_Walnut_Fluted_Marble_Top', 'Furniture')
    PRZ(it, RR(296, 720, 1630, 3510, 110, (1, 0, 0, 0)), 240, 480, 'walnut'); y = 1740
    while y < 3500: CYL(it, 720, y, 13, 262, 456, 'walnut2', 8); y += 30
    PRZ(it, RR(296, 735, 1622, 3530, 115, (1, 0, 0, 0)), 480, 500, 'marble'); B(it, 640, 670, 1690, 3490, 234, 240, 'led')
    CYL(it, 520, 1860, 85, 500, 780, 'ceramic', 20); CYL(it, 530, 3275, 55, 500, 640, 'sculpt', 16)
    it = c.item('Living_L_Sofa_Boucle_with_Chaise', 'Furniture'); c.sofa2(it, '-x', 4420, 2745, 2390, 1000, 3, False, True, (-1195, -395, 800), 'sofa', 'sofa2', ('pil1', 'pil2'))
    it = c.item('Living_Loveseat_by_Window', 'Furniture'); c.sofa2(it, '+y', 3100, 2250, 1600, 820, 2, True, True, None, 'sofa', 'sofa2', ('pil2', 'pil1'))
    it = c.item('Living_Coffee_Table_Travertine_Pebble', 'Furniture'); P.ppebble(c, it, 2830, 3050, 420, 360, 0.7, 400, 'traver', 'walnut', True)   # ~420 mm from the loveseat and ~330 mm clear of the chaise
    it = c.item('Living_Wall_Art_Marble_Diptych', 'Decor'); P.painting(c, it, 'x', 5550, -1, 1990, 2730, 1050, 1950, 'artm'); P.painting(c, it, 'x', 5550, -1, 2790, 3530, 1050, 1950, 'artm')
    K.curtain_set(c, 'Curtains_Living', 'Curtains_Living', 290, 5550, ((1395, 1430), (1445, 1490)), 2540, 20)
    it = c.item('Living_Floor_Lamp', 'Lighting'); P.floor_lamp(c, it, 5150, 1700)
    WA = c.wave(3100, 2960, 1780, 960, 0.4, 0.14); WB = c.wave(3100, 2960, 1380, 640, 2.3, 0.16)
    it = c.item('False_Ceiling_Living_Organic_Wave_Cove', 'False_Ceiling')
    SLABH(it, [(296, 1510), (5550, 1510), (5550, 3950), (5300, 3950), (5300, 4400), (650, 4400), (650, 3538), (296, 3538)], WA, 2550, 2650, 'fceil', 'cove')
    c.downlights(it, [(470, 2200), (470, 2850), (1800, 1680), (2700, 1680), (3600, 1680), (4500, 1680), (1800, 4250), (2700, 4250), (3600, 4250), (4500, 4250), (5320, 1750), (5320, 3600)], 2550)
    it = c.item('False_Ceiling_Hall_around_Tall_Cabinets', 'False_Ceiling')
    SLABH(it, [(650, 4400), (5300, 4400), (5300, 4950), (5550, 4950), (5550, 5000), (5100, 5000), (5100, 6700), (3740, 6700), (3740, 6300), (2080, 6300)] + ARC(2000, 5922, 80, 0, -90, 8) + [(650, 5842)],
          [(2950 + 600 * math.cos(2 * math.pi * k / 48), 5150 + 600 * math.sin(2 * math.pi * k / 48)) for k in range(48)], 2550, 2650, 'fceil', 'cove')
    c.downlights(it, [(900, 4600), (900, 5600), (1700, 5650), (4000, 4600), (4500, 5600), (3700, 6150), (4400, 6500), (2500, 6100)], 2550)
    K.dining9(c); K.foyer(c, 'flush'); K.curtains_bed(c); K.bedrooms(c, br3='study')
    # ---- Bedroom 3 as the study: 2 x 1000 standing desks facing the window ----
    it = c.item('Bedroom3_Study_Two_Standing_Desks_Facing_Window', 'Furniture')
    for cx in (6450, 7550): P.sdesk(c, it, '-y', 1000, cx, 1000, 585); c.station(it, '-y', cx, 1000, 585)
    it = c.item('Bedroom3_Study_Chairs_x2', 'Furniture'); c.chair2(it, '-y', 6450, 1400); c.chair2(it, '-y', 7550, 1400)
    it = c.item('Bedroom3_Study_Rug', 'Decor'); PRZ(it, RRECT(6100, 7900, 1150, 2250, 100, 6), 0, 8, 'rug1'); PRZ(it, RRECT(6200, 7800, 1250, 2150, 80, 6), 8, 10, 'rug2')
    K.fans_ac(c, (3700, 2800))
    K.lights(c, ((5600, 8050), (7000, 8050), (8400, 8050), (2700, 7400), (9300, 4450), (10800, 4450), (9300, 5800), (12000, 5800), (925, 7600)))
    K.ceil_rooms(c); K.led(c, [(7945, 7965, 5560, 6670)])
    K.kitchen_closed(c, 'Kitchen_Closed'); K.kitchen_common(c, stack=True, stack_lay='Yard_Laundry_Stack'); K.yard_laundry_split(c); K.kitchen_open(c, 'Kitchen_Open'); K.kitchen_glass(c); K.yard_baths(c)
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
GROUPS = [VC.KITCHEN, VC.KITCHEN_GLASS,
          ('Service yard', [('', 'Day – helper mattress folded under the counter', ['Yard_Mattress_Night', 'Yard_Mattress_Night_Split']), ('.mat', 'Night – helper mattress laid out', ['Yard_Mattress_Day'])]),
          ('Washer & dryer', [('', 'Dryer under the counter, washer by the pipes', ['Yard_Laundry_Stack', 'Yard_Mattress_Night']),
                              ('.stack', 'Stacked in the corner', ['Yard_Laundry_Split', 'Yard_Mattress_Night_Split', 'Yard_Bay_Door_A', 'Yard_Bay_Door_B'])]),
          VC.BR2]
GROUPS = GROUPS + [VC.dining('Table 2.0 m for 8'), VC.BED_WINDOWS]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – sofas, pebble table, rug', (5300, 4400, 1650), (300, 1300, 700), 88, ''),
 ('Living – seamless marble TV wall', (3900, 2580, 1350), (296, 2580, 950), 75, ''),
 ('Hall – tall cabinets with display bay', (3400, 4000, 1600), (500, 5600, 1200), 80, ''),
 ('Hall – corner niche towards shelter', (3000, 4700, 1600), (900, 6200, 1200), 75, ''),
 ('Dining – table for 8 outside kitchen', (4300, 4100, 1600), (7000, 6000, 700), 80, ''),
 ('Dining – from pantry end', (7950, 4300, 1600), (4500, 6200, 800), 80, ''),
 ('Bedroom 3 study – desks facing window', (7950, 3150, 1650), (6700, 500, 1000), 85, '', 'open'),
 ('Bedroom 3 study – from window side', (8300, 650, 1700), (6500, 2700, 800), 85, '', 'open'),   # window corner, across the desks to the door
 ('Yard – washer by the pipes', (8250, 7750, 1550), (8960, 9100, 500), 80, ''),
 ('Yard – dryer under the counter', (8700, 8600, 1500), (8250, 7100, 450), 80, ''),
 ('Yard – folded mattress under the counter', (8700, 8500, 1350), (8870, 7250, 300), 80, ''),
 ('Yard – mattress laid out at night', (8150, 8450, 2250), (8900, 7650, 0), 88, '', '.mat', {'d:Mattress cupboard': True}),
 ('Yard – mattress, legs under the counter', (8870, 8560, 1700), (8870, 7100, 150), 88, '', '.mat', {'d:Mattress cupboard': True}),
 ('Yard – stacked washer and dryer', (8250, 7750, 1550), (8960, 9100, 1000), 80, '', '.stack'),
 ('Yard – stacked: mattress, head under the counter', (8870, 8560, 1700), (8870, 7100, 150), 88, '', '.mat.stack'),
] + VC.KITCHEN_OPEN_VIEWS + VC.tail(False)
LABELS = VC.COMMON_LABELS + [('Living', 2900, 2600), ('Dining', 6150, 5600), ('Dry pantry', 8150, 5850), ('Bedroom 3 = study', 7000, 2000)]
DIMS = [((9285, 6965), (9285, 8640), 'Helper mattress 700 × 1800'), ((5850, 1400), (8550, 1400), 'Bedroom 3 width 2700'), ((5150, 5050), (7150, 5050), 'Table 2000 × 1000'), ((4600, 4700), (4600, 3900), 'Walkway to bedrooms ≈ 800')]
INFO = ("Plan D. No study room – bedroom 3 is the study with two 1000 mm standing desks facing the window, and no bed. Hall tall cabinets and the seamless marble TV wall as in the earlier design "
        "(rebuilt from their dimensions, so details are simplified). Kitchen: closed or open with bi-fold glass; open keeps the stove-side top cabinets and a ducted hood. "
        "Removing the kitchen front wall must be confirmed with HDB / your ID. Power points and trunking are indicative."
        " Service yard: the dryer stands on the floor under the yard counter and drains along the skirting to the floor trap; the washer stands on the floor by the pipes."
        " The helper's foldable mattress (700 × 1800 × 50) folds away under the counter by day; at night it lies along the window, head at the washer and legs under the counter, the last few centimetres turned up against the wall."
        " The old way, washer and dryer stacked in the corner, is under Design.")
