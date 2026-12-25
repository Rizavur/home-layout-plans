"""The home network: the network points HDB leaves in the flat (read off the virtual tour), what each plan adds or moves, and the two Wi-Fi units.
Fibre, router and patch panel are at the main-door cupboard. Positions in mm; the tour gives the wall and corner, the last few hundred mm are an estimate."""
import planlib as P

HUB = (3515, 7850)                  # the cupboard with the distribution board and the fibre point
# name: (wall axis, plane, side the plate faces, along the wall, height)
GIVEN = {'Living room, west wall by the window': ('x', 250, 1, 1400, 300), 'Living room, east wall by the window': ('x', 5550, -1, 1500, 300),
         'Kitchen, hob wall near the fridge': ('y', 9285, -1, 5110, 1150), 'Master bedroom, by the window': ('x', 11450, 1, 560, 300),
         'Bedroom 2, by the window': ('x', 8650, 1, 600, 300), 'Bedroom 3, by the window': ('x', 8550, -1, 800, 300), 'By the main-door cupboard (D7)': ('x', 3740, -1, 7050, 300)}
Z = 2590                            # new cables run above the false ceiling
STUDY = [(3515, 5850), (6710, 5850), (6710, 6690)]; DESKS_W = [(3515, 6060), (270, 6060), (270, 5385)]
# what a plan adds: (what for, new or moved, plate, route from its start)
ADD = {
 'a': [('Study desks (not needed if the desks go in bedroom 3)', 'new', ('y', 6700, -1, 6710, 650), [HUB] + STUDY)],
 'h': [('Study desks (not needed if the desks go in bedroom 3)', 'new', ('y', 6700, -1, 6710, 650), [HUB] + STUDY)],
 'b': [('Television on the study partition', 'new', ('x', 2430, 1, 3560, 300), [HUB, (3515, 5000), (2600, 5000), (2600, 3560), (2440, 3560)])],
 'c': [('Study desks: the living room point, moved along the same wall', 'moved', ('x', 290, 1, 5385, 650), [(270, 1400), (270, 5385)])],
 'e': [('Television in the corner cabinet', 'new', ('x', 1700, 1, 6120, 300), [HUB, (3515, 6120), (1720, 6120)])],
 'f': [('Study desks', 'new', ('x', 290, 1, 5385, 650), [HUB] + DESKS_W)],
 'g': [('Study desks', 'new', ('x', 290, 1, 5385, 650), [HUB] + DESKS_W), ('Television on the maid room wall', 'new', ('x', 2125, 1, 3330, 300), [HUB, (3515, 5000), (2300, 5000), (2300, 3330), (2135, 3330)])],
}
RATE = {'new': 120, 'moved': 80}   # S$: mid of the published S$80-150 a point; S$50 for the first metre moved and S$10 for each one after
ROUTER = {'a': (3600, 7455, 2092), 'd': (3600, 7455, 2092), 'k': (3640, 7120, 1003)}          # else in the open niche beside the cupboard

def mats(c):
    for k, v in (('net', ('Network_Plate_White', 248, 248, 246, 255)), ('netold', ('Network_Point_Existing_Blue', 40, 120, 220, 255)), ('netnew', ('Network_Point_New_Orange', 236, 120, 32, 255)),
                 ('netdev', ('Network_Unit_White', 240, 240, 238, 255)), ('netled', ('Network_Unit_Light', 120, 200, 255, 255))): c.MATS.setdefault(k, v)

def plate(c, it, p, mark):
    ax, pl, s, a, z = p; q = lambda d0, d1: sorted((pl + s * d0, pl + s * d1))
    for (d0, d1, h, m) in ((0, 10, 43, 'net'), (10, 14, 22, mark)):
        u, v = q(d0, d1)
        if ax == 'x': c.B(it, u, v, a - h, a + h, z - h, z + h, m)
        else: c.B(it, a - h, a + h, u, v, z - h, z + h, m)

def unit(c, it, x, y, z):
    """A Wi-Fi unit about the size of a mug, standing."""
    P.lathe(it, x, y, z, [(50, 0), (54, 6), (54, 150), (48, 164), (30, 168)], 'netdev', 32); c.CYL(it, x, y, 26, z + 168, z + 170, 'netled', 24)

def dot(c, it, p, mark, r=85, top=3072):
    """A disc over a point, above the ceiling: only the view from above shows it."""
    x, y = (p[1] + p[2] * 130, p[3]) if p[0] == 'x' else (p[3], p[1] + p[2] * 130) if p[0] == 'y' else p[1:3]
    c.CYL(it, x, y, r, 3060, top, mark, 28); c.CYL(it, x, y, r * .45, top, top + 4, 'net', 24)

def draw(c, key):
    mats(c); it = c.item('Network_Points_in_the_Flat', 'Network')
    for p in GIVEN.values(): plate(c, it, p, 'netold'); dot(c, it, p, 'netold')
    it = c.item('Network_Points_and_Cables_Added', 'Network')
    for (what, kind, p, route) in ADD.get(key, []):
        plate(c, it, p, 'netnew'); dot(c, it, p, 'netnew')
        for (x0, y0), (x1, y1) in zip(route, route[1:]): c.B(it, min(x0, x1) - 12, max(x0, x1) + 12, min(y0, y1) - 12, max(y0, y1) + 12, Z - 12, Z + 12, 'netnew')
        (x, y) = route[-1]; c.B(it, x - 8, x + 8, y - 8, y + 8, p[4], Z, 'netnew')
        if kind == 'moved': (x, y) = route[0]; c.B(it, x - 8, x + 8, y - 8, y + 8, 300, Z, 'netnew')
    it = c.item('Wi_Fi_Unit_by_the_Main_Door_Cupboard', 'Network')
    for (x, y) in (ROUTER.get(key, (3668, 7300, 0))[:2], (8790, 1000)): dot(c, it, ('z', x, y), 'netled', 170, 3064)
    unit(c, it, *ROUTER.get(key, (3668, 7300, 1018)))
    it = c.item('Wi_Fi_Unit_Bedroom_2_on_a_Wall_Shelf', 'Network')
    c.B(it, 8652, 8800, 520, 680, 1380, 1398, 'net'); unit(c, it, 8730, 600, 1398); c.B(it, 8650, 8662, 594, 606, 343, 1380, 'net')          # shelf, unit and a slim cable cover from the point below

def points(key): return [(w, k, RATE[k]) for (w, k, _, _) in ADD.get(key, [])]
