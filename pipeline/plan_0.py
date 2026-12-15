"""Plan 0: the bare unit as handed over: original walls (kitchen front wall in place), doors and windows,
toilet fittings and a ceiling light point per room. No furniture, carpentry, false ceilings or new partitions."""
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


def build(c):
    K.fixtures(c)
    K.kitchen_front_wall(c, 'Walls_and_Beams')          # the original kitchen wall; the doorway beside it stays open
    it = c.item('Common_Bath_WC', 'Sanitary'); c.wc(it, '-x', 10820, 5480)
    it = c.item('Common_Bath_Basin', 'Sanitary'); basin(c, it, '-y', 6850, 9340)
    it = c.item('Common_Bath_Shower_Set', 'Sanitary'); c.shower_set(it, 'x', 10820, -1, 6520)
    it = c.item('Ensuite_WC', 'Sanitary'); c.wc(it, '+x', 10920, 6380)
    it = c.item('Ensuite_Basin', 'Sanitary'); basin(c, it, '+x', 10920, 5595)
    it = c.item('Ensuite_Shower_Set', 'Sanitary'); c.shower_set(it, 'y', 6850, -1, 12720)
    K.lights(c, ((2880, 3000), (6150, 5600), (7100, 1900), (10000, 1800), (12900, 2600), (6400, 7900), (8900, 8000),
                 (2700, 7500), (9900, 6000), (12000, 6000), (900, 7600)))


GROUPS = []
MODES, MODE_GROUPS = VC.combine(GROUPS)
VIEWS = VC.HEAD + [
 ('Living and dining – from the window', (1200, 1700, 1650), (6500, 6000, 900), 80, ''),
 ('Living – towards the windows', (5000, 5600, 1650), (2000, 1600, 900), 80, ''),
 ('Kitchen – inside', (4250, 7650, 1650), (7800, 9050, 800), 88, ''),
 ('Kitchen – towards the doorway', (7300, 8600, 1600), (4300, 6800, 1000), 85, ''),
 ('Bedroom 3', (8150, 3300, 1650), (5850, 700, 1100), 85, ''),
 ('Bedroom 2', (9200, 3300, 1600), (11300, 1000, 1000), 80, ''),
 ('Master bedroom', (10800, 4600, 1650), (14200, 900, 1100), 85, ''),
 ('Household shelter and foyer', (3200, 5400, 1650), (1000, 8000, 900), 80, ''),
]
LABELS = VC.COMMON_LABELS + [('Living', 2880, 3000), ('Dining', 6150, 5600), ('Bedroom 3', 7000, 1500)]
DIMS = []
INFO = ("Plan 0. The bare unit as handed over: original walls with the kitchen wall in place, the doors and windows, "
        "toilet fittings and one ceiling light point per room. No furniture, carpentry, false ceilings or new partitions, "
        "so you can see the space itself.")
