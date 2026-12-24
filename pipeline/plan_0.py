"""Plan 0: the bare unit as in HDB's virtual tour of this flat type: open kitchen (HDB builds no wall between kitchen and
dining), open service yard with a rail on the parapet, exposed pipes, cement floors and open doorways (this flat did not
take HDB's optional components); the tour flat's tiles, vinyl, doors, skirting and fittings are a layout option. No furniture, carpentry, false ceilings or new partitions."""
import math
import planlib as P, blocks as K, views_common as VC


def basin(c, it, face, wall, u):
    """Plain wall-hung ceramic basin with a pillar tap. face: direction it projects from the wall ('+x' or '-y')."""
    B, CYL = c.B, c.CYL
    if face == '+x':
        B(it, wall, wall + 430, u - 260, u + 260, 700, 850, 'ceramic'); B(it, wall + 60, wall + 380, u - 200, u + 200, 845, 852, 'ceramic2')
        CYL(it, wall + 45, u, 18, 850, 1000, 'chrome', 16); B(it, wall + 40, wall + 150, u - 12, u + 12, 985, 1000, 'chrome')
    else:
        B(it, u - 260, u + 260, wall - 430, wall, 700, 850, 'ceramic'); B(it, u - 200, u + 200, wall - 380, wall - 60, 845, 852, 'ceramic2')
        CYL(it, u, wall - 45, 18, 850, 1000, 'chrome', 16); B(it, u - 12, u + 12, wall - 150, wall - 40, 985, 1000, 'chrome')


# skirting runs: (wall axis, wall plane, side the room is on, [(from, to)])
SKIRTING = [('y', 1170, 1, [(250, 5550)]), ('x', 5550, -1, [(1170, 3900)]), ('y', 3900, 1, [(5550, 7449), (8550, 8650), (9750, 10150)]),
            ('y', 5000, -1, [(8400, 8800), (9900, 10150)]), ('x', 8400, -1, [(5000, 6700)]), ('y', 6700, -1, [(7840, 8400), (3740, 3990)]),
            ('x', 3740, -1, [(6700, 7550)]), ('y', 8250, -1, [(1850, 1990), (3300, 3490)]), ('x', 1850, 1, [(6300, 6600), (7500, 8250)]),
            ('y', 6300, -1, [(250, 1850)]), ('x', 250, 1, [(1170, 6300)]),
            ('y', 150, 1, [(5850, 8150), (9150, 11350), (11450, 14350)]), ('x', 8150, -1, [(150, 350)]), ('y', 350, 1, [(8150, 8550), (8650, 9150)]),
            ('x', 8550, -1, [(350, 3800)]), ('y', 3800, -1, [(5650, 7449), (9750, 11350)]), ('x', 5650, 1, [(2300, 3800)]), ('y', 2300, 1, [(5650, 5850)]),
            ('x', 5850, 1, [(150, 2300)]), ('x', 9150, 1, [(150, 350)]), ('x', 8650, 1, [(350, 3800)]), ('x', 11350, -1, [(150, 3800)]),
            ('x', 11450, 1, [(150, 3900)]), ('x', 14350, -1, [(150, 5000)]), ('y', 5000, -1, [(10250, 11315), (12415, 14350)]), ('y', 3900, 1, [(10250, 11450)])]
LIVING = [(250, 1170), (5550, 1170), (5550, 3900), (10200, 3900), (10200, 5000), (8400, 5000), (8400, 6700), (3740, 6700), (3740, 8250), (3250, 8250), (3250, 8600), (2040, 8600), (2040, 8250), (1850, 8250), (1850, 6300), (250, 6300)]
VINYL = [[(5850, 150), (8150, 150), (8150, 350), (8550, 350), (8550, 3800), (8500, 3800), (8500, 3850), (7499, 3850), (7499, 3800), (5650, 3800), (5650, 2300), (5850, 2300)],
         [(9150, 150), (11350, 150), (11350, 3800), (9700, 3800), (9700, 3850), (8700, 3850), (8700, 3800), (8650, 3800), (8650, 350), (9150, 350)],
         [(11450, 150), (14350, 150), (14350, 5000), (10250, 5000), (10250, 4900), (10200, 4900), (10200, 4000), (10250, 4000), (10250, 3900), (11450, 3900)]]


def build(c):
    B, CYL = c.B, c.CYL
    c.MATS['skirt0'] = ('Skirting_Oak_Grey_Brown', 166, 155, 142, 255); c.MATS['vinyl0'] = ('Floor_Vinyl_Plank_Grey_Oak', 162, 153, 142, 255)
    c.MATS['pipe0'] = ('Pipe_PVC_White', 236, 236, 232, 255); c.MATS['vent0'] = ('Vent_Plate_Grey_Steel', 118, 117, 113, 255)
    K.fixtures(c)
    # HDB's optional components (floor finishes, room doors, basins and shower sets) are on their own layers: this flat comes without them
    c.MATS['tile0'] = ('Floor_Homogeneous_White_600x600', 236, 236, 232, 255)
    it = c.item('Living_Dining_White_Floor_Tiles', 'Tour_Flat_Finishes'); c.PRZ(it, LIVING, 0, 4, 'tile0')
    it = c.item('Bedroom_Vinyl_Plank_Floor', 'Tour_Flat_Finishes')
    for poly in VINYL: c.PRZ(it, poly, 0, 4, 'vinyl0')
    it = c.item('Skirting_Timber_Look', 'Tour_Flat_Finishes')
    for (ax, w, s, runs) in SKIRTING:
        for (a, b) in runs:
            lo, hi = sorted((w, w + 12 * s))
            if ax == 'x': B(it, lo, hi, a, b, 0, 95, 'skirt0')
            else: B(it, a, b, lo, hi, 0, 95, 'skirt0')
    # household shelter: the two round ventilation plates, on the living side and over the shelter door
    it = c.item('Shelter_Ventilation_Plates', 'Fixtures')
    P.tube(it, [(1000, 6300, 2230), (1000, 6262, 2230)], 150, 'vent0', 40); P.tube(it, [(1850, 7230, 2330), (1888, 7230, 2330)], 150, 'vent0', 40)
    # exposed pipes: the drain from the flat above crosses the kitchen corner into the yard and down the yard stack
    it = c.item('Kitchen_Exposed_Drain_Pipe', 'Fixtures')
    P.tube(it, [(6980, 9190, 2650), (6980, 9190, 2430), (7010, 9190, 2350), (7090, 9190, 2320), (7170, 9190, 2350), (7220, 9190, 2430), (7290, 9190, 2470), (7840, 9190, 2440)], 55, 'pipe0', 20)
    it = c.item('Yard_Pipe_Stack_Tap_and_Sockets', 'Fixtures')
    P.tube(it, [(8330, 9185, 0), (8330, 9185, 2650)], 57, 'pipe0', 24); P.tube(it, [(7940, 9190, 2430), (8180, 9190, 2410), (8330, 9185, 2290)], 55, 'pipe0', 20)
    P.tube(it, [(8060, 9215, 0), (8060, 9215, 2650)], 40, 'pipe0', 20); P.tube(it, [(8330, 9185, 2200), (8330, 9110, 2200)], 62, 'pipe0', 24)
    for z in (900, 1800): P.tube(it, [(8330, 9185, z), (8330, 9185, z + 60)], 63, 'pipe0', 24)
    P.tube(it, [(8180, 9300, 1000), (8180, 9235, 1000), (8180, 9225, 950)], 10, 'steel', 12); B(it, 8170, 8190, 9240, 9262, 1008, 1040, 'steel')
    for x in (8640, 8740): B(it, x, x + 88, 9290, 9300, 1200, 1288, 'white')
    it = c.item('Yard_Parapet_Rail', 'Fixtures')
    for (x, z) in ((9330, 1110), (9365, 1165), (9395, 1220)): c.CYLY(it, x, z, 12, 6955, 9295, 'steel', 12)
    for y in (7000, 8125, 9250): P.tube(it, [(9320, y, 1050), (9330, y, 1110), (9395, y, 1220)], 9, 'steel', 8)
    K.drying_rack(c, 'Fixtures', 7150, 9000, 'north')
    import baths; baths.fittings(c, bare=True)
    # where a storage or gas water heater connects: two pipe ends over the common toilet, looped together for now, and the
    # tape HDB leaves on the tiles over the hidden pipes (blue cold, red hot, black)
    it = c.item('Water_Heater_Connection_Common_Bath', 'Fixtures')
    P.tube(it, [(10650, 5100, 2150), (10650, 5215, 2150), (10654, 5238, 2149), (10668, 5250, 2147), (10735, 5250, 2135), (10748, 5238, 2132), (10752, 5215, 2130), (10752, 5100, 2130)], 13, 'pipe0', 16)
    P.tube(it, [(10700, 5100, 2055), (10700, 5170, 2055)], 13, 'pipe0', 16); P.tube(it, [(10700, 5168, 2055), (10700, 5182, 2055)], 16, 'pipe0', 16)
    c.MATS['tape_b'] = ('Tape_Blue', 38, 52, 120, 255); c.MATS['tape_r'] = ('Tape_Red', 196, 62, 50, 255); c.MATS['tape_k'] = ('Tape_Black', 36, 37, 40, 255)
    for (x, m, zt) in ((10776, 'tape_b', 2130), (10752, 'tape_r', 2116), (10728, 'tape_k', 2041)):
        B(it, x - 3, x + 3, 5100, 5100.6, 150, zt, m); B(it, 10819.4, 10820, 5100, 6700, {'tape_b': 190, 'tape_r': 170, 'tape_k': 150}[m] - 3, {'tape_b': 190, 'tape_r': 170, 'tape_k': 150}[m] + 3, m)
    it = c.item('Common_Bath_Basin', 'Tour_Flat_Finishes'); basin(c, it, '-y', 6850, 9340)
    it = c.item('Common_Bath_Shower_Set', 'Tour_Flat_Finishes'); baths.shower(it, '-x', 10820, 6500)
    it = c.item('Ensuite_Basin', 'Tour_Flat_Finishes'); basin(c, it, '+x', 10920, 5595)
    it = c.item('Ensuite_Shower_Set', 'Tour_Flat_Finishes'); baths.shower(it, '-y', 6850, 12800)
    it = c.item('Bath_Capped_Water_Points', 'Bare_Flat_Points')                          # where the basins and showers will go
    for (x, z) in ((9340, 560), (12720, 1000), (12870, 1000)): P.tube(it, [(x, 6850, z), (x, 6815, z)], 13, 'steel', 14)
    for (x, y, s, z) in ((10820, 6450, -1, 1000), (10820, 6600, -1, 1000), (10920, 5595, 1, 560)): P.tube(it, [(x, y, z), (x + 35 * s, y, z)], 13, 'steel', 14)
    # ceiling: covered light points (no lamps yet) and the smoke detector
    it = c.item('Ceiling_Light_Point_Covers', 'Ceiling')
    for (x, y) in ((1500, 2300), (4200, 2300), (2800, 4600), (6900, 5600), (7100, 1900), (10000, 1800), (12900, 2600), (5000, 8000), (6900, 8000), (2700, 7300), (9900, 5600), (12000, 5700)):
        CYL(it, x, y, 48, 2643, 2650, 'vent0', 24)
    it = c.item('Smoke_Detector', 'Ceiling'); CYL(it, 3000, 3500, 58, 2612, 2650, 'white', 28)


GROUPS = [('HDB optional items', [('', 'Not taken – cement floors, no room doors, basins or showers (this flat)', ['Tour_Flat_Finishes', 'Tour_Flat_Doors']),
                                 ('.tour', 'Taken – as in the HDB tour flat', ['Bare_Flat_Points'])])]
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living – towards the windows', (2800, 6200, 1600), (2900, 1200, 1250), 80, ''),
 ('Living – corridor and window wall', (900, 5600, 1600), (6200, 2600, 1300), 82, ''),
 ('Living – with HDB floor finishes and doors, as in the tour', (900, 5600, 1600), (6200, 2600, 1300), 82, '', '.tour'),
 ('Living – entrance, shelter and open kitchen', (4600, 1500, 1600), (3300, 7600, 1250), 78, ''),
 ('Kitchen – from the dining area', (5300, 4700, 1600), (7300, 8800, 1150), 80, ''),
 ('Kitchen – towards the living room', (7000, 8700, 1600), (3000, 2800, 1300), 82, ''),
 ('Service yard – pipes, tap and open parapet', (8250, 7150, 1550), (8650, 9300, 1350), 88, ''),
 ('Service yard – wall opposite the pipes', (8500, 8800, 1550), (8800, 6950, 1300), 88, ''),
 ('Bedroom corridor', (7600, 4450, 1600), (10600, 4500, 1200), 78, ''),
 ('Bedroom corridor – with HDB doors, as in the tour', (7600, 4450, 1600), (10600, 4500, 1200), 78, '', '.tour'),
 ('Bedroom 3', (8150, 3300, 1650), (5850, 700, 1100), 85, ''),
 ('Bedroom 2', (9200, 3300, 1600), (11300, 1000, 1000), 80, ''),
 ('Master bedroom', (11900, 4500, 1600), (13700, 300, 1150), 82, ''),
]
LABELS = VC.COMMON_LABELS + [('Living', 2880, 3000), ('Dining', 6150, 5600), ('Bedroom 3', 7000, 1500)]
DIMS = []
NO_CEIL_VARIANTS = True
# finishes of the show flat, by shell material name
FLOOR_MATS = {'Floor_Homogeneous_Cream_600x600': ('Floor_Cement_Bare', 194, 191, 185, 255),
              'Floor_Kitchen_Tile_600x600': ('Floor_Kitchen_Tile_Grey_600x600', 168, 165, 159, 255),
              'Main_Door_Woodgrain_Greige_Laminate': ('Main_Door_Oak_Grey_Brown', 152, 144, 134, 255), 'Door_Matt_Greige_Lacquer': ('Door_Oak_Grey_Brown', 186, 176, 164, 255)}
INFO = ("Plan 0. The bare unit as handed over without HDB's optional floor finishes, internal doors and sanitary fittings: cement floors in the living area and bedrooms, "
        "open doorways to the bedrooms and bathrooms, and capped water points where the basins and showers will go. The kitchen, service yard, bathrooms and shelter are tiled, the kitchen is open, "
        "and the yard is open with its pipes, tap, rail and drying rack. Matched to HDB's virtual tour of this flat type; switch 'HDB optional items' in the Design tab to see the tour flat's finishes.")
