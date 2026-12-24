import appliances as A
import math
import ceilings as CL, planlib as P, blocks as K, views_common as VC
def build(c):
    B, CYL, PRZ, RRECT, SLABH, RR = c.B, c.CYL, c.PRZ, c.RRECT, c.SLABH, c.RR
    K.fixtures(c)
    # ---- TV wall and one tall storage cabinet south of it ----
    it = c.item('TV_Feature_Wall_Seamless_Marble', 'Furniture'); B(it, 250, 296, 1665, 3535, 0, 2650, 'marble')
    it = c.item('Living_Tall_Storage_Cabinet', 'Furniture')
    c.cabinet(it, '+x', 3538, 4400, 650, 400, 0, 2650, 2, K.WM, 100, [2250], 'bar', hm='gold')
    # ---- Open study nook by the west wall (no walls: shares light with the living room) ----
    it = c.item('Study_Nook_Two_Standing_Desks_on_West_Wall', 'Furniture')
    for cy in (4875, 5825): P.sdesk(c, it, '-x', 890, cy, 850, 585); c.station(it, '-x', 890, cy, 585)
    it = c.item('Study_Nook_Wall_Cabinets_and_Shelf', 'Furniture')
    c.cabinet(it, '+x', 4440, 6240, 640, 350, 1650, 2550, 4, K.WM, 0, None, 'bar', hm='gold'); B(it, 610, 630, 4460, 6220, 1644, 1650, 'led')
    B(it, 296, 520, 4440, 6240, 1380, 1405, 'walnut')
    import refine as RF                                                                                       # books, two boxes and a plant instead of plain blocks
    RF.books_y(c, it, 330, 510, 4480, 4860, 1405, hmax=215, seed=3); RF.books_y(c, it, 330, 510, 5700, 5990, 1405, hmax=205, seed=9)
    for (y0, m) in ((4960, 'linen2'), (5170, 'greige')): P.soft_slab(c, it, RRECT(318, 512, y0, y0 + 190, 10, 3), 1405, 1530, m, 5, 2); P.soft_slab(c, it, RRECT(315, 515, y0 - 3, y0 + 193, 11, 3), 1530, 1556, m, 5, 2); B(it, 515, 517, y0 + 75, y0 + 115, 1470, 1492, 'gold')
    P.vase(it, 415, 6110, 1405, 52, 150)
    it = c.item('Study_Nook_Chairs_x2', 'Furniture'); c.chair2(it, '-x', 1290, 4875); c.chair2(it, '-x', 1290, 5825)
    it = c.item('Study_Nook_Rug', 'Decor'); PRZ(it, RRECT(950, 1850, 4500, 6200, 80, 5), 0, 8, 'rug1')
    # ---- Living (A layout, TV on the seamless marble wall) ----
    it = c.item('TV_75_inch', 'Furniture'); A.tv(c, it, (326, 2580), (0, -1), (1, 0), 1660, 860, 1795, 30)
    it = c.item('TV_Console_Walnut_Fluted_Marble_Top', 'Furniture')
    PRZ(it, RR(296, 720, 1630, 3510, 110, (1, 0, 0, 0)), 240, 480, 'walnut'); y = 1740
    while y < 3500: CYL(it, 720, y, 13, 262, 456, 'walnut2', 8); y += 30
    PRZ(it, RR(296, 735, 1622, 3530, 115, (1, 0, 0, 0)), 480, 500, 'marble'); B(it, 640, 670, 1690, 3490, 234, 240, 'led')
    CYL(it, 520, 1860, 85, 500, 780, 'ceramic', 20); CYL(it, 530, 3275, 55, 500, 640, 'sculpt', 16)
    it = c.item('Living_L_Sofa_Boucle_with_Chaise', 'Furniture'); c.sofa2(it, '-x', 4420, 2745, 2390, 1000, 3, False, True, (-1195, -395, 800), 'sofa', 'sofa2', ('pil1', 'pil2'))
    it = c.item('Living_Loveseat_by_Window', 'Furniture'); c.sofa2(it, '+y', 3100, 2250, 1600, 820, 2, True, True, None, 'sofa', 'sofa2', ('pil2', 'pil1'))
    it = c.item('Living_Coffee_Table_Travertine_Pebble', 'Furniture'); P.ppebble(c, it, 2750, 3050, 420, 360, 0.7, 400, 'traver', 'walnut', True)   # ~420 mm from the loveseat and ~450 mm clear of the chaise
    it = c.item('Living_Wall_Art_Marble_Diptych', 'Decor'); P.painting(c, it, 'x', 5550, -1, 1990, 2730, 1050, 1950, 'artm'); P.painting(c, it, 'x', 5550, -1, 2790, 3530, 1050, 1950, 'artm')
    K.curtain_set(c, 'Curtains_Living', 'Curtains_Living', 290, 5550, ((1395, 1430), (1445, 1490)), 2640, 20)
    it = c.item('Living_Floor_Lamp', 'Lighting'); P.floor_lamp(c, it, 5150, 1700)
    CL.plan(c, 'f')
    K.dining9(c); K.foyer(c, 'square'); K.curtains_bed(c); K.bedrooms(c, 'bed')
    K.fans_ac(c, (3700, 2800))
    K.lights(c, ((5600, 8050), (7000, 8050), (8400, 8050), (2700, 7400), (9300, 4450), (10800, 4450), (9300, 5800), (12000, 5800), (925, 7600)))
    K.ceil_rooms(c); K.led(c, [(7945, 7965, 5560, 6670)])
    K.kitchen_closed(c, 'Kitchen_Closed'); K.kitchen_common(c); K.yard_laundry_north(c, bed=False); K.kitchen_open(c, 'Kitchen_Open'); K.kitchen_glass(c); K.yard_baths(c)
    K.power_common(c, [('x', 296, 1, 2300, 300, True), ('x', 296, 1, 3000, 300), ('x', 250, 1, 4600, 1050, True), ('x', 250, 1, 5500, 1050), ('x', 8550, -1, 3100, 650)])
    K.trunking_common(c, [[(360, 2750), (360, 3500), (700, 3500), (700, 4400), (5340, 4400)]])

KITCHEN_DOORS = VC.KITCHEN_DOORS
GROUPS = [VC.KITCHEN, VC.BR2]
GROUPS = GROUPS + [VC.LAUNDRY, VC.dining('Table 2.0 m for 8'), VC.BED_WINDOWS]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – sofas', (5300, 4400, 1650), (300, 1300, 700), 88, ''),
 ('Living – marble TV wall', (3900, 2580, 1350), (296, 2580, 950), 75, ''),
 ('Living – ceiling, two light lines', (3300, 5000, 1400), (3300, 2000, 2200), 90, ''),
 ('Study nook – desks for two', (2300, 5350, 1650), (300, 5350, 1150), 85, ''),
 ('Study nook – from the sofa', (3600, 2600, 1300), (900, 5400, 1000), 70, ''),
 ('Dining – table for 8', (4300, 4100, 1600), (7000, 6000, 700), 80, ''),
 ('Dining – from pantry', (7950, 4300, 1600), (4500, 6200, 800), 80, ''),
] + VC.KITCHEN_OPEN_VIEWS + VC.LAUNDRY_VIEWS + VC.tail(True)
LABELS = VC.COMMON_LABELS + [('Living', 2900, 2600), ('Study nook', 1200, 5350), ('Dining', 6150, 5600), ('Dry pantry', 8150, 5850), ('Bedroom 3', 7000, 1500)]
DIMS = [((296, 5350), (2060, 5350), 'Study nook 1760 deep'), ((5150, 5050), (7150, 5050), 'Table 2000 × 1000'), ((4600, 4700), (4600, 3900), 'Walkway to bedrooms ≈ 800')]
INFO = ("Plan F – open study nook. Instead of a closed study room, two standing desks sit against the west wall in an open nook beside the living room, "
        "with wall cabinets and a lit shelf above and a reading chair. Bedroom 3 stays a proper guest bedroom, the dining table for 8 sits outside an open kitchen "
        "(bi-fold glass to close it when cooking), and the living room keeps the marble TV wall with a tall storage cabinet. "
        "Nothing is fixed to the household shelter walls. HDB hands the flat over with an open kitchen, so a closed kitchen means building a new wall. Power points and trunking are indicative.")
