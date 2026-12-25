# Views shared by every plan (same camera = easy comparison between plans)
HEAD = [
 ('Overview', (-3500, 14500, 15500), (7300, 4800, 0), 40, 'top'),
 ('Plan (annotated)', (7300, 4800, 60000), (7300, 4799, 0), 11.5, 'plan'),
 ('CMP 1 · Living from dining side', (5000, 4300, 1650), (2400, 2300, 900), 80, ''),
 ('CMP 2 · Living from window side', (3300, 1700, 1650), (5400, 3800, 700), 85, ''),
 ('CMP 3 · Hall towards kitchen', (4300, 4100, 1600), (7000, 6000, 700), 80, ''),
 ('CMP 4 · Hall from the foyer', (3000, 8050, 1600), (1500, 5200, 1150), 70, ''),
]
def tail(br3_view=True):
    v = [
     ('Corridor – outside the main door', (3450, 11020, 1600), (2550, 8300, 1050), 84, '', '', {'d:Main door': True}),
     ('Corridor – along the open side', (3000, 10300, 1550), (-8000, 10300, 1300), 80, ''),
     ('Corridor – lift lobby', (-600, 8700, 1550), (-2600, 2500, 1300), 85, ''),
     ('Foyer – from main door', (2700, 8000, 1650), (2400, 5000, 900), 88, ''),
     ('Foyer – towards the main door', (2850, 6560, 1600), (2750, 8600, 1000), 82, ''),
     ('Foyer – shoe bench', (2450, 6620, 1550), (3700, 7700, 800), 72, ''),
     ('Foyer – curved bench close-up', (2350, 6450, 1350), (3650, 6950, 520), 72, ''),
     ('Household shelter – helper mattress', (1450, 6640, 1850), (1000, 8250, 0), 84, ''),
    ]
    if br3_view: v += [('Bedroom 3 – queen bed and painting', (8350, 3450, 1650), (5850, 1450, 1200), 88, ''),
                       ('Bedroom 3 – towards the door', (6150, 700, 1600), (8100, 3300, 1000), 85, '')]
    v += [
     ('Bedroom 2 – kids floor bed', (9200, 3300, 1600), (11300, 1700, 900), 78, ''),
     ('Bedroom 2 – Haven sofa bed', (9100, 3000, 1550), (11300, 1450, 650), 80, '', '.sofabed'),
     ('Bedroom 2 – sofa bed pulled out', (9050, 3100, 1700), (10600, 1450, 300), 82, '', '.sofabed_open'),
     ('Bedroom 2 – towards the door', (9800, 650, 1600), (10300, 3500, 900), 85, ''),
     ('Master – bed, painting, wall lights', (11950, 2560, 1550), (14350, 2560, 1450), 85, ''),
     ('Master – organic wave mirror', (13300, 2300, 1500), (11450, 850, 1050), 70, ''),
     ('Master – from the bedside', (14050, 4050, 1600), (11800, 1300, 1000), 85, ''),
     ('Hall – bedroom corridor', (7750, 4470, 1550), (10150, 4450, 1950), 72, ''),
     ('Common bathroom', (9100, 5300, 1600), (9350, 6800, 1250), 80, ''),
     ('Common bathroom – toilet corner', (9200, 6250, 1550), (10700, 5400, 1450), 80, ''),
     ('Common bathroom – shower', (9250, 5650, 1550), (10820, 6260, 1450), 74, ''),
     ('Ensuite', (12150, 5300, 1650), (10950, 6700, 650), 85, ''),
     ('Service yard', (8300, 8450, 1650), (8900, 7000, 900), 85, ''),
     ('Service yard – towards the kitchen', (9150, 7650, 1500), (7600, 8400, 900), 85, ''),
     ('Service yard – water heater', (8860, 8500, 1550), (8680, 6950, 1560), 76, ''),
     ('NIGHT · Living', (5000, 4300, 1650), (1500, 2500, 1000), 85, 'night'),
     ('NIGHT · Master bedroom', (11950, 2560, 1550), (14350, 2560, 1450), 85, 'night'),
     ('SERVICES · Power and appliances', (7300, 5900, 23500), (7300, 4850, 0), 38, 'power'),
     ('SERVICES · Aircon trunking', (-2500, 13500, 13000), (7300, 4800, 0), 40, 'services'),
     ('SERVICES · Network points and Wi-Fi', (7300, 5900, 23500), (7300, 4850, 0), 38, 'network'),
    ]
    return v
KITCHEN_OPEN_VIEWS = [
 ('OPEN kitchen – glass folded away', (5800, 4300, 1650), (6300, 8500, 900), 80, '', 'open', {'d:Kitchen glass – doorway': True, 'd:Kitchen glass – counter': True}),
 ('OPEN kitchen – glass closed (cooking)', (5800, 4300, 1650), (6300, 8500, 900), 80, '', 'open', {'d:Kitchen glass – doorway': False, 'd:Kitchen glass – counter': False}),
 ('OPEN kitchen – counter and tall units', (5300, 7300, 1650), (7700, 7100, 1100), 80, '', 'open'),
 ('OPEN kitchen – stove side top cabinets', (6000, 7550, 1650), (6200, 9300, 1400), 80, '', 'open'),
 ('OPEN kitchen – towards dining and living', (6600, 8550, 1600), (4800, 4600, 1000), 85, '', 'open'),
 ('OPEN kitchen – from the service yard end', (7550, 8050, 1600), (3900, 7600, 1000), 85, '', 'open'),
 ('Kitchen (closed) – inside', (4250, 7650, 1650), (7800, 9050, 800), 88, '', 'closed'),
 ('Kitchen (closed) – from the service yard end', (7550, 8050, 1600), (3900, 7600, 1000), 85, '', 'closed'),
 ('Kitchen (closed) – towards the door', (7300, 8600, 1600), (4300, 6800, 1000), 85, '', 'closed'),
 ('Kitchen (closed) – from the dining side', (3000, 5200, 1600), (4600, 6900, 1100), 70, '', 'closed'),
]
KMODES = {
    'open': {'label': 'Open kitchen', 'hide': ['Kitchen_Closed', 'Kitchen_Door_Closed', 'Kitchen_Door_Open']},
    'closed': {'label': 'Closed kitchen', 'hide': ['Kitchen_Door_Open', 'Kitchen_Open', 'Kitchen_Glass_Open', 'Kitchen_Glass_Closed']},
}
# ---------------------------------------------------------------- layout options that mix and match
# A plan lists GROUPS: (label, [(key part, option label, layers it hides), ...]). Every combination is a mode; its key is
# the parts joined (so 'open' or 'optA_door' stay the keys they always were while the other groups are on their first
# option). A view may name a partial key ('closed', '.sofabed'): only the groups it names change.
KITCHEN = ('Kitchen', [(k, v['label'], v['hide']) for k, v in KMODES.items()])
BR2_SOFA = ['BR2_Sofa_Bed', 'BR2_Sofa_Bed_Open', 'BR2_Sofa_Bed_Art']
# finishes of the open kitchen's folding front; the page switches them on its own (viewer: setKitchenDoor), the first is the default
KITCHEN_DOORS = ['black', 'white', 'slat', 'arch', 'brass', 'grid']
# the kitchen options name the folding front without a finish: they cover all of them
import kitchen_doors as _KD
_TINTED = {'Kitchen_Glass_Closed': _KD.layers()}
BR2 = ('Bedroom 2', [
    ('', 'Kids floor bed', ['BR2_Sofa_Bed', 'BR2_Sofa_Bed_Open', 'BR2_Sofa_Bed_Art']),
    ('.sofabed', 'Haven 3-seater sofa bed', ['BR2_Kids_Bed', 'BR2_Sofa_Bed_Open']),
    ('.sofabed_open', 'Sofa bed pulled out for a guest', ['BR2_Kids_Bed', 'BR2_Sofa_Bed']),
])


# Bedroom windows, for all three bedrooms (blocks.curtains_bed builds every version)
_BW = {v: ['Win_%s_%s' % (r, v) for r in ('BR3', 'BR2', 'MBR')] for v in ('V1', 'V2', 'V3', 'V4')}
_LEDGE = ['Ledge_BR3', 'Ledge_BR2', 'Ledge_MBR']
BED_WINDOWS = ('Bedroom windows', [
    ('', 'Curtains to the floor, under the beam', _BW['V2'] + _BW['V3'] + _BW['V4'] + _LEDGE),
    ('.ledge', 'Ledge cabinets, curtains from the ceiling over them', _BW['V1'] + _BW['V3'] + _BW['V4']),
    ('.ledge_beam', 'Ledge cabinets, short curtains under the beam', _BW['V1'] + _BW['V2'] + _BW['V4']),
    ('.ledge_blind', 'Ledge cabinets, roller blinds under the beam', _BW['V1'] + _BW['V2'] + _BW['V3'])])


def dining(big):
    """Dining table option: the plan's own table, or a 1.6 m table for 6 (blocks.dining6)."""
    return ('Dining', [('', big, ['Dining_Small']), ('.dining6', 'Table 1.6 m for 6', ['Dining_Large'])])


# An option may carry a fourth field: another name for its key part. Views use it to name a group's first option, whose part is ''.
_NORTH = ['Yard_Heater_North', 'Yard_Tank_North', 'Yard_Laundry_North', 'Yard_Mattress_Day_North', 'Yard_Mattress_Night_North']
_BY_DOOR = 'Stacked by the yard door, away from the pipes'
YARD = [('Service yard', [('', 'Day – helper mattress folded under the counter', ['Yard_Mattress_Night', 'Yard_Mattress_Night_Split', 'Yard_Mattress_Night_North'], '.day'),
                          ('.mat', 'Night – helper mattress laid out', ['Yard_Mattress_Day', 'Yard_Mattress_Day_North'])]),
        ('Washer & dryer', [('', _BY_DOOR, ['Yard_Heater', 'Yard_Tank', 'Yard_Laundry_Split', 'Yard_Laundry_Stack', 'Yard_North_Counter', 'Yard_Bay_Door_A', 'Yard_Bay_Door_B',
                                            'Yard_Mattress_Day', 'Yard_Mattress_Night', 'Yard_Mattress_Night_Split'], '.north'),
                            ('.split', 'Dryer under the counter, washer by the pipes', ['Yard_Laundry_Stack', 'Yard_Mattress_Night'] + _NORTH),
                            ('.stack', 'Stacked by the pipes', ['Yard_Laundry_Split', 'Yard_Mattress_Night_Split', 'Yard_Bay_Door_A', 'Yard_Bay_Door_B'] + _NORTH)])]
YARD_VIEWS = [('Yard – washer and dryer stacked by the door', (8900, 8580, 1650), (8330, 7100, 950), 88, '', '.north', {'d:Service yard': True}),
              ('Yard – folded mattress under the counter', (8700, 8500, 1350), (8870, 7250, 300), 80, '', '.day.north'),
              ('Yard – mattress laid out, feet under the tabletop', (8900, 7650, 1500), (8950, 9200, 400), 85, '', '.mat.north', {'d:Service yard': True}),
              ('Yard – apart: washer by the pipes', (8250, 7750, 1550), (8960, 9100, 500), 80, '', '.split'),
              ('Yard – apart: dryer under the counter', (8780, 8400, 1500), (8250, 7100, 450), 80, '', '.split'),
              ('Yard – apart: mattress, legs under the counter', (8870, 8560, 1700), (8870, 7100, 150), 88, '', '.mat.split', {'d:Mattress cupboard': True}),
              ('Yard – stacked by the pipes', (8250, 7750, 1550), (8960, 9100, 1000), 80, '', '.stack'),
              ('Yard – stacked by the pipes: mattress, head under the counter', (8870, 8560, 1700), (8870, 7100, 150), 88, '', '.mat.stack')]
# plans without the helper's mattress in the yard
LAUNDRY = ('Washer & dryer', [('', _BY_DOOR, ['Yard_Heater', 'Yard_Tank', 'Yard_Laundry_Split'], '.north'),
                              ('.split', 'Dryer under the counter, washer by the pipes', _NORTH)])
LAUNDRY_VIEWS = [YARD_VIEWS[0], YARD_VIEWS[3], YARD_VIEWS[4]]


def master_corner(first):
    """The corner between the master window and the bed (refine.master_corner): a tall cabinet or a dressing table; `first` is the plan's own."""
    cab = ('Tall cabinet by the window', ['Master_Corner_Dresser'], '.tallcab'); dress = ('Dressing table by the window', ['Master_Corner_Cabinet'], '.dresser')
    a, b = (cab, dress) if first == 'cabinet' else (dress, cab)
    return ('Master bedroom corner', [('', a[0], a[1], a[2]), (b[2], b[0], b[1])])


MASTER_CORNER_VIEWS = [('Master – tall cabinet by the window', (12100, 2300, 1550), (14200, 800, 1000), 70, '', '.tallcab'),
                       ('Master – dressing table by the window', (12100, 2300, 1550), (14200, 800, 1000), 70, '', '.dresser')]


def combine(groups):
    """-> (MODES, groups for the page). MODES[key] = {'label', 'hide', 'sel': [option index per group]}; the first is all defaults."""
    import itertools
    modes = {}
    for sel in itertools.product(*[range(len(g[1])) for g in groups]):
        opts = [groups[i][1][j] for i, j in enumerate(sel)]
        key = ''.join(o[0] for o in opts)
        hide = []
        for o in opts:
            for h in o[2]:
                for h2 in [h] + _TINTED.get(h, []):
                    if h2 not in hide: hide.append(h2)
        modes[key] = {'label': ' · '.join(o[1] for o in opts), 'hide': hide, 'sel': list(sel)}
    page = [{'label': g[0], 'options': [{'part': o[0], 'label': o[1]} for o in g[1]]} for g in groups]
    return modes, page


def view_sel(groups, tag):
    """Which option of which group a view's mode tag names: {group index: option index}. Parts are matched in group order."""
    out = {}; rest = tag or ''
    for gi, (_, opts) in enumerate(groups):
        best = None
        part = ''
        for oi, o in enumerate(opts):
            for name in (o[0],) + tuple(o[3:]):
                if name and rest.startswith(name) and len(name) > len(part): best, part = oi, name
        if best is not None: out[gi] = best; rest = rest[len(part):]
    assert not rest, 'unknown layout tag %r' % tag
    return out


def full_key(groups, tag):
    sel = [0] * len(groups)
    for gi, oi in view_sel(groups, tag).items(): sel[gi] = oi
    return ''.join(groups[i][1][j][0] for i, j in enumerate(sel))


COMMON_LABELS = [('Kitchen', 5900, 8000), ('Service yard', 8900, 8000), ('Foyer', 2700, 7500), ('Household shelter', 900, 7600),
 ('Bedroom 2 (kids)', 10000, 1800), ('Master bedroom', 12900, 2600), ('Common bath', 9900, 6000), ('Ensuite', 12000, 6000)]
