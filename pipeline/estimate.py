"""Cost estimate for every plan.

Renovation: unit rates from the two contractor quotes (Q1 = first contractor quote, Q2 = second contractor quote), always the lower
of the two for the same kind of work; quantities measured from each plan's 3D model (default layout option).
Furniture & appliances: Singapore retail prices (mid-range), Nov 2026.

python3 estimate.py   -> writes ../data/costs.json (full breakdown) and prints the totals
"""
import blocks as K
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quantities
import power

FT = 304.8

# ---------------------------------------------------------------- renovation rates (lower of the two quotes)
R = {
    'haulage':        (1500, 'lump', 'Q1 #1 haulage & debris (Q2 only quotes it inside hacking)'),
    'cleaning':       (500, 'lump', 'Q2 #47 whole-house cleaning (Q1 #2 $600)'),
    'floor_tiles':    (8100, 'lump', 'Q2 #5 + #5a + #6: tiles $6,000 + resin grout $1,600 + skirting $500 (Q1 #3 $10,000)'),
    'plinth':         (400, 'lump', 'Q1 #4 = Q2 #10'),
    'kerb_washer':    (300, 'lump', 'Q2 #29d (Q1 #5 $400)'),
    'close_window':   (450, 'lump', 'estimate per window: remove the frame, brick in, plaster, tile/paint both sides'),
    'bay_slide':      (380, 'lump', 'estimate: two laminate panels on a top track'),
    'washer_run':     (300, 'lump', 'estimate: water supply and drain run 3 m from the pipes to the yard door, with a cover'),
    'dryer_point':    (200, 'lump', 'estimate: 13 A socket + condensate hose to the floor trap'),
    'remove_yard':    (500, 'lump', 'Q1 #6 (Lakeside scope)'),
    'cb_wall':        (950, 'lump', 'Q1 #7 (Lakeside scope)'),
    'mb_overlay':     (950, 'lump', 'Q1 #8 (Lakeside scope)'),
    'hack_wall':      (950, 'lump', 'Q2 #52 wall demolition incl. PE endorsement'),
    'wardrobe':       (270, 'ft', 'Q2 #11/#12 $3,100 / 11.5 ft, $3,780 / 14 ft (Q1 $290/ft)'),
    'l_surcharge':    (550, 'lump', 'Q1 #16 L-shape corner surcharge'),
    'tall':           (270, 'ft', 'Full-height casement cabinet at the wardrobe rate, Q2 #12 (Q2 tall shoe/kitchen $337/ft)'),
    'half':           (170, 'ft', 'Q1 #13 $950 / 1.7 m incl. laminate top'),
    'top':            (168, 'ft', 'Q2 #30 $420 / 2.5 ft (Q2 #18 $200/ft)'),
    'mirror_cab':     (180, 'ft', 'Q1 #19 $1,620 / 9 ft (Q2 $200/ft)'),
    'vanity':         (350, 'ft', 'Q2 #19 $700 / 2 ft with integrated basin'),
    'kitchen_tb':     (305, 'ft', 'Q1 #22 $2,900 / 9.5 ft (Q2 $337/ft)'),
    'sint_tb':        (178, 'ft', 'Q2 #29a top + backing $1,560 / 8.75 ft (Q1 top + backsplash $240/ft)'),
    'sint_top':       (120, 'ft', 'Q1 #23 $1,140 / 9.5 ft'),
    'tv_feature':     (338, 'ft', 'Q2 #24 $2,700 / 8 ft TV console + backdrop + strip light'),
    'tile_feature':   (680, 'lump', 'Q2 #24aa marble-look tile on the feature wall'),
    'fluted':         (400, 'ft', 'Q2 #15 $3,200 / 8 ft fluted feature wall'),
    'backing':        (1000, 'lump', 'Q2 #23b laminate backing panel'),
    'partition':      (71, 'ft', 'Q2 #21 $600 / 8.5 ft full-height 2-sided partition'),
    'fixed_glass':    (400, 'panel', 'Q1 #29 aluminium-framed fixed glass'),
    'mirror':         (600, 'lump', 'Q1 #14 mirror with laminate frame (Q2 #54 $1,900)'),
    'db_door':        (300, 'lump', 'Q1 #10 DB door in matching laminate'),
    'hs_feature':     (2800, 'lump', 'Q2 #27 HS feature wall with casement storage (Q1 #11 $4,000)'),
    'pipe_box':       (450, 'lump', 'Q2 #49 box up pipes'),
    'bedroom_door':   (400, 'each', 'Q2 #35/#36 laminate swing door (Q1 $500)'),
    'toilet_door':    (400, 'each', 'Q2 #37 aluminium slide & swing (Q1 $500)'),
    'kitchen_bifold': (2100, 'lump', 'Q1 #27 slide & fold aluminium door + window at kitchen entrance'),
    'kitchen_slide':  (1300, 'lump', 'Q2 #39 glass pocket sliding door'),
    'glass_slide':    (1200, 'panel', 'Q2 #31a $4,800 / 4 slim-frame glass panels'),
    'yard_door':      (800, 'lump', 'Q1 #28 sliding door to yard'),
    'yard_glass':     (400, 'lump', 'Q1 #29 fixed glass beside the yard door'),
    'yard_window':    (900, 'lump', 'Q1 #30 yard sliding window'),
    'shower_screen':  (600, 'each', 'Q1 #31 tempered glass shower screen'),
    'plumbing':       (560, 'lump', 'Q1 #32 + #33 $280 + $280 (Q2 #45 $700)'),
    'electrical':     (2000, 'lump', 'Q1 #34 electrical A&A estimate (Q2 A&A $3,300)'),
    'downlight':      (20, 'each', 'Q2 #58 downlight housing'),
    'led':            (12, 'm', 'Q2 #63 COB strip light'),
    'driver':         (9, 'm', 'Q2 #64 drivers $420 / 46 m'),
    'profile':        (10, 'm', 'Q2 #65 strip housing $330 / 33 m'),
    'ceil_board':     (120, 'm2', 'Timber-look boards lining a ceiling recess, supplied and fixed (estimate, not in a quote)'),
    'fceil':          (640, 'zone', 'Q2 #33 $3,200 / 5 zones incl. curtain pelmets (Q1 $4,200)'),
    'aircon5':        (7000, 'set', 'Q2 #32 Mitsubishi Starmex, 2 x System 3, 5 fan coils (Q1 $7,500)'),
    'aircon_extra':   (1400, 'unit', 'Pro-rata of Q2 #32 ($7,000 / 5) per extra fan coil'),
    'painting':       (1600, 'lump', 'Q2 #46 Nippon Vinilex 5000, whole house'),
    'grille_living':  (1000, 'lump', 'Q2 #50 invisible grille, living'),
    'grille_beds':    (1600, 'lump', 'Q2 #56 invisible grilles, 3 bedrooms'),
    'wifi':           (2100, 'lump', 'Q2 #66 5 access points, PoE switch, controller, set-up'),
    'curve':          (150, 'each', 'estimate: curved laminate end for a cabinet, not in either quote'),
    'data_new':       (120, 'point', 'estimate: new Cat 6 point, published prices S$80-150'),
    'data_move':      (80, 'point', 'estimate: Cat 6 point moved about 4 m, S$50 first metre + S$10 a metre'),
    'fridge_kerb':    (200, 'lump', 'Q2 #28b kerb with tiles for fridge'),
}

# ---------------------------------------------------------------- furniture & appliance prices (SGD, Nov 2026)
F = {
    'washer':     (860, 'LG 9 kg front-load FB1209S6M, Harvey Norman'),
    'dryer':      (1140, 'Midea 9 kg heat-pump dryer, Courts'),
    'stack_kit':  (60, 'Stacking kit (estimate)'),
    'fridge':     (1450, 'Panasonic 497 L 2-door NR-BW530XMMS, Courts'),
    'hob':        (800, '60 cm induction hob (estimate, mid-range)'),
    'hood':       (504, 'Samsung 60 cm telescopic hood (launch price)'),
    'oven':       (578, 'Fujioh 70 L built-in oven FV-EL61'),
    'dishwasher': (910, 'Bosch Series 2 60 cm fully integrated, Courts'),
    'microwave':  (200, 'Countertop microwave (estimate)'),
    'wifi_pair':  (289, 'TP-Link Deco BE25, 2 units, router included'),
    'net_switch': (30, 'Plain 8-port gigabit switch, S$29-36 at Challenger and Courts'),
    'heater':     (650, 'Rubine BENE 10FE gas heater $400 + BTO installation $250'),
    'tv75':       (1299, 'LG 75-inch UHD 4K, Harvey Norman'),
    'tv65':       (999, '65-inch UHD 4K TV (estimate)'),
    'sofa_cloud3': (2499, 'Cloud-style deep 3-seater sofa, ivory fabric (estimate)'),
    'sofa_cloud': (2899, 'Cloud-style modular sofa with chaise, cream fabric (estimate)'),
    'sofa_l':     (2497, 'Castlery Lena L-shape sectional'),
    'sofa_3':     (1199, 'Castlery Adams 3-seater'),
    'sofa_curve': (2899, 'Curved boucle sofa, 3-seater (estimate)'),
    'lounge_ch':  (899, 'Swivel lounge chair (estimate)'),
    'halo_mirror': (180, 'Round mirror with halo light (estimate)'),
    'pouf':       (150, 'Upholstered stool (estimate)'),
    'round_light': (250, 'Round wall light, 70 cm (estimate)'),
    'sofa_bed':   (2199, 'Castlery Haven 3 Seater Sofa Bed (queen, 150 x 190 cm mattress), castlery.com/sg'),
    'sofa_2':     (999, '2-seater / loveseat (estimate)'),
    'sofa_mod':   (749, 'Castlery Tovi armless module'),
    'coffee':     (500, 'Coffee table (estimate)'),
    'olive':      (250, 'Olive tree about 1.6 m in a ceramic planter (estimate)'),
    'side_table': (379, 'Castlery Lavine marble side table'),
    'dining_tbl': (1599, 'Castlery Kelsey marble dining table 180 cm'),
    'dining_ch':  (330, 'Castlery Kelsey leather chair (from the 4-chair set price)'),
    'stool':      (150, 'Counter stool (estimate)'),
    'king_bed':   (1299, 'Castlery Dalton king bed frame'),
    'king_mat':   (1340, 'Princebed Imperial Deluxe pocketed spring, king'),
    'queen_bed':  (1099, 'Castlery Joseph queen bed frame'),
    'queen_mat':  (990, 'Princebed Imperial Deluxe, queen'),
    'ss_bed':     (600, 'Upholstered super-single floor bed (estimate)'),
    'ss_mat':     (810, 'Princebed Imperial Deluxe, super single'),
    'single_bed': (300, 'Single bed frame (estimate)'),
    'single_mat': (730, 'Princebed Imperial Deluxe, single'),
    'trifold':    (122, 'Princebed Para Foam 3-fold single, 4 inch'),
    'okemia':     (45, 'JIJI.SG OKEMIA foldable mattress, 2 inch, 70 x 180 cm, with pillow (jiji.sg)'),
    'bedside':    (449, 'Castlery Vento bedside table'),
    'desk':       (599, 'TTRacing Titus electric standing desk'),
    'chair':      (350, 'Mid-range ergonomic chair'),
    'kid_desk':   (329, 'Kids study desk 90 x 55 cm with a lamp (estimate)'),
    'kid_chair':  (189, 'Kids ergonomic study chair (estimate)'),
    'monitor':    (449, 'Acer DA271K 27-inch 4K'),
    'fan':        (299, 'Fanztec 52-inch DC ceiling fan with LED, Courts'),
    'fan_less':   (499, 'Bladeless tower fan (estimate)'),
    'pendant':    (350, 'Dining linear pendant (estimate)'),
    'pend_clust': (600, 'Sculptural pendant cluster (estimate)'),
    'floor_lamp': (200, 'Floor lamp (estimate)'),
    'sconce':     (120, 'Wall sconce (estimate)'),
    'ceil_light': (100, 'Ceiling light (estimate)'),
    'curtain':    (400, 'Day + night curtains per window (S$280-750 range)'),
    'wc':         (300, 'Toilet bowl (S$200-400 range)'),
    'shower':     (350, 'Rain shower set (estimate)'),
    'basin_tap':  (150, 'Basin mixer (estimate)'),
    'sink_tap':   (400, 'Kitchen sink + tap (estimate)'),
    'bath_acc':   (200, 'Bathroom accessories, both bathrooms (estimate)'),
    'rack':       (350, 'Ceiling drying rack (estimate)'),
    'robot':      (600, 'Robot vacuum for the pantry bay (estimate)'),
    'art':        (150, 'Wall art (estimate)'),
}


def L(it):
    """Length of an item along its longer side, ft."""
    return max(it['x1'] - it['x0'], it['y1'] - it['y0']) / FT


def _sockets(key, layers, hide):
    pts = [p for p in power.points(key) if not p.get('on') or (p['on'] in layers.values() and p['on'] not in hide)]
    return 'Includes the sockets to add: %d points, about S$%s' % (sum(p['kind'] != 'have' for p in pts), format(sum(p.get('cost', 0) for p in pts), ','))

def estimate(key):
    its, mod = quantities.items('plan_' + key)
    down, cove, led = quantities.extras()
    names = [n for n, _ in quantities.names('plan_' + key)]
    hide = set(list(getattr(mod, 'MODES', {}).values())[0]['hide']) if getattr(mod, 'MODES', None) else set()
    layers = dict(quantities.names('plan_' + key))
    shown = [n for n in names if layers.get(n) not in hide]
    by = {i['name']: i for i in its if i['layer'] not in hide}
    has = lambda n: n in shown
    reno, furn = [], []

    def add(cat, item, rate, qty=1, note=''):
        r, unit, src = R[rate]
        reno.append({'cat': cat, 'item': item, 'qty': round(qty, 1), 'unit': unit, 'rate': r, 'amount': int(r * round(qty, 1) + 0.5), 'source': src, 'note': note})

    def buy(cat, item, k, qty=1, note=''):
        p, src = F[k]
        if qty: furn.append({'cat': cat, 'item': item, 'qty': qty, 'price': p, 'amount': p * qty, 'source': src, 'note': note})

    # ---- preliminaries & tiling (Lakeside scope)
    add('Preliminaries', 'Haulage and clearing of debris', 'haulage')
    add('Preliminaries', 'General cleaning (end of works)', 'cleaning')
    add('Tiling & masonry', '60 x 60 polished homogeneous floor tiles, skirting, resin grout – living, dining, 3 bedrooms (and study/hall areas)', 'floor_tiles')
    add('Tiling & masonry', 'Cement plinth for kitchen cabinets', 'plinth')
    add('Tiling & masonry', 'Kerb for washer and dryer', 'kerb_washer')
    add('Tiling & masonry', 'Remove existing yard door/window, make good', 'remove_yard')
    add('Tiling & masonry', 'Close up both narrow windows beside the yard door', 'close_window', 2)
    add('Tiling & masonry', 'Brick partition with alcove at common bathroom', 'cb_wall')
    add('Tiling & masonry', 'Overlay master bathroom floor', 'mb_overlay')
    counter = has('KitchenOpen_Counter_facing_Dining_Fluted_Walnut_Back')
    arched = has('Kitchen_Arched_Glass_Windows_x3')              # Plan K: half wall + arched glass in place of the front wall
    open_k = counter or has('Kitchen_Pocket_Door_Lining')
    # HDB hands the flat over with an open kitchen (floor plan and virtual tour), so nothing is hacked; a closed kitchen needs a new wall
    if not open_k and not arched: add('Tiling & masonry', 'New wall between kitchen and dining (closed kitchen)', 'partition', 2900 / FT)

    # ---- carpentry: bedrooms
    light = has('Bedroom3_Wardrobe')                            # Plans A and D: no tall cabinet by the master window, straight bedroom 3 wardrobe
    if light:
        add('Carpentry – bedrooms', 'Master wardrobe, full height', 'wardrobe', L(by['Master_Wardrobe']))
        add('Carpentry – bedrooms', 'Bedroom 2 wardrobe, full height', 'wardrobe', L(by['Bedroom2_Wardrobe']))
        add('Carpentry – bedrooms', 'Bedroom 3 wardrobe, straight, full height', 'wardrobe', L(by['Bedroom3_Wardrobe']))
        add('Carpentry – bedrooms', 'Master headboard wall: reeded lower panel with a ledge, 2.9 m', 'half', L(by['Master_Headboard_Wall_Reeded_with_Ledge']))
        if has('Master_Dressing_Table_by_Window'): add('Carpentry – bedrooms', 'Master dressing table, floating, with drawer', 'top', 1200 / FT)
        else: add('Carpentry – bedrooms', 'Master tall cabinet by the window, full height', 'wardrobe', L(by['Master_Tall_Cabinet_by_Window']))
        if has('Bedroom3_Study_Open_Shelves'): add('Carpentry – bedrooms', 'Bedroom 3 study: three open shelves', 'top', 1140 / FT)
    else:
        mw = L(by['Master_Wardrobe']) + L(by['Master_Tall_Cabinet'])
        add('Carpentry – bedrooms', 'Master wardrobe + tall cabinet, full height', 'wardrobe', mw)
        add('Carpentry – bedrooms', 'Bedroom 2 wardrobe, full height', 'wardrobe', L(by['Bedroom2_Wardrobe']))
        b3 = by['Bedroom3_L_Wardrobe']; b3l = ((b3['x1'] - b3['x0']) + (b3['y1'] - b3['y0']) - 600) / FT
        add('Carpentry – bedrooms', 'Bedroom 3 L-shaped wardrobe, full height', 'wardrobe', b3l)
        add('Carpentry – bedrooms', 'L-shape corner surcharge (bedroom 3)', 'l_surcharge')
        add('Carpentry – bedrooms', 'Bedroom 3 bedside nook, half height', 'half', L(by['Bedroom3_Bedside_Nook_Open_to_Room']))
    if 'Maid_Room_Wardrobe' in by: add('Carpentry – bedrooms', 'Maid room wardrobe, full height', 'wardrobe', L(by['Maid_Room_Wardrobe']))

    # ---- carpentry: foyer, shelter, living
    if arched: add('Carpentry – foyer & shelter', 'Tall shoe cabinets with rounded end and open oak niche', 'tall', 830 / FT)
    elif has('Foyer_Open_Bench_Nook_Reeded_Back'): add('Carpentry – foyer & shelter', 'Open bench nook: reeded back, bench with shoe shelves', 'tall', L(by['Foyer_Open_Bench_Nook_Reeded_Back']))
    else: add('Carpentry – foyer & shelter', 'Shoe cabinet with niche + curved shoe bench and top cabinet', 'tall', L(by['Foyer_Shoe_Cabinet_with_Grab_and_Go_Niche']) + L(by['Foyer_Shoe_Bench_Curved']))
    add('Carpentry – foyer & shelter', 'DB box door in matching laminate', 'db_door')
    add('Carpentry – foyer & shelter', 'Shelter feature wall: concealed jib panel + cabinet run with display', 'hs_feature')
    add('Carpentry – foyer & shelter', 'Full-length mirror on the shelter jib panel', 'mirror')
    add('Carpentry – foyer & shelter', 'Freestanding cabinets inside the shelter (not fixed)', 'tall', L(by['Shelter_Freestanding_Cabinets_not_fixed_to_walls']))
    tvw = [n for n in by if n.startswith('TV_Feature_Wall')]
    if tvw:
        cons = [L(by[n]) for n in by if n.startswith('TV_Console')]
        if has('TV_Console_Long_Reeded_Walnut_Travertine_Top'): cons.append(4242 / FT)             # Plan D: runs on under the shelves
        add('Carpentry – living', 'TV feature wall with console (%s)' % tvw[0].replace('TV_Feature_Wall_', '').replace('_', ' ').lower(), 'tv_feature', max([L(by[tvw[0]])] + cons))   # priced on the longer of wall panel and console
        if 'Limewash' in tvw[0]: add('Carpentry – living', 'Limewash plaster on the TV wall (feature-tile rate as a stand-in)', 'tile_feature')
        elif 'Travertine' in tvw[0]: add('Carpentry – living', 'Travertine-look large-format tile on the TV wall', 'tile_feature')
        elif 'Plain_Panel' not in tvw[0]: add('Carpentry – living', 'Marble-look tile on TV feature wall', 'tile_feature')
    if has('Living_Corner_TV_Wall_with_Storage_Behind'):
        add('Carpentry – living', 'Angled corner TV wall with console', 'tv_feature', 8.5)
        add('Carpentry – living', 'Full-height storage behind the angled TV wall', 'tall', 8.5)
        add('Carpentry – living', 'Marble-look tile on TV feature wall', 'tile_feature')
    for n, label in (('Joinery_Living_Tall_Cabinets_with_Corner_Niche', 'Living tall cabinets with corner niche'),
                     ('Joinery_Living_Tall_Cabinets_with_Rounded_Corner', 'Hall tall cabinets with rounded corner'),
                     ('Joinery_TV_Wall_Tall_Cabinet_and_Display_Bay', 'Tall cabinet and display bay beside the TV'),
                     ('Living_Tall_Storage_Cabinet', 'Living tall storage cabinet'),
                     ('Study_Full_Height_Cabinet_Sliding_Doors', 'Study full-height cabinet')):
        if n in by: add('Carpentry – living', label, 'tall', L(by[n]) + (230 / FT if has('Living_Open_Bookshelf_on_Uprights') else 0))   # Plan D's reeded round end is an extrusion, not in the box
    if 'Lounge_Feature_Wall_Backlit_Onyx_with_Fluted_Walnut' in by:
        add('Carpentry – living', 'Lounge feature wall, fluted walnut (backlit onyx panel extra)', 'fluted', L(by['Lounge_Feature_Wall_Backlit_Onyx_with_Fluted_Walnut']), 'Onyx slab not in either quote')

    if 'West_Wall_Linen_Panels_Fluted_Bay' in by:                # Plan K: 4.8 m sofa wall
        add('Carpentry – living', 'Sofa wall: linen-look laminate panels with brass lines, 3.6 m', 'backing', 2, 'two backing panels as a stand-in')
        add('Carpentry – living', 'Sofa wall: fluted bay, full height', 'fluted', 1160 / FT)

    if has('Living_Open_Bookshelf_on_Uprights'): add('Carpentry – living', 'Open walnut shelves on bronze uprights, reeded back', 'tall', L(by['Living_Open_Bookshelf_on_Uprights']))
    if has('Living_Sofa_Wall_Reeded_Walnut_Dado_and_Ledge'): add('Carpentry – living', 'Sofa wall: low reeded panel with a stone ledge', 'half', L(by['Living_Sofa_Wall_Reeded_Walnut_Dado_and_Ledge']))
    if has('Dining_Banquette_Channelled_Freestanding'): add('Carpentry – dining', 'Upholstered dining bench, freestanding (1.6 m)', 'half', L(by['Dining_Banquette_Channelled_Freestanding']), 'upholstery not in either quote')

    # ---- study fit-out (wall cabinets over the desks)
    for n in ('Study_Two_Standing_Desks_on_West_Wall', 'Study_Nook_Wall_Cabinets_and_Shelf'):
        if n in by: add('Carpentry – study', 'Wall cabinets over the desks', 'top', L(by[n]))

    # ---- dining / pantry
    if 'Coffee_Station_Tall_Cabinets_Lit_Niche' in by:          # Plan I: base + tall doors with a lit open niche, 1.7 m
        add('Carpentry – dining', 'Coffee station: base and upper cabinets, lit open niche with shelf (1.7 m)', 'tall', 5.6)
    elif has('Dining_Coffee_Ledge_Oak_with_Reeded_Dado'):       # Plan A: no pantry cabinet
        add('Carpentry – dining', 'Coffee ledge with a low reeded panel (1.7 m)', 'half', L(by['Dining_Coffee_Ledge_Oak_with_Reeded_Dado']))
    elif has('Coffee_Bar_Floating_Walnut_Travertine'):          # Plan D
        add('Carpentry – dining', 'Coffee bar: floating cabinet with top (1.7 m)', 'half', L(by['Coffee_Bar_Floating_Walnut_Travertine']))
        add('Carpentry – dining', 'Coffee bar: reeded walnut wall and two shelves', 'fluted', L(by['Coffee_Bar_Floating_Walnut_Travertine']))
    elif arched:
        add('Carpentry – dining', 'Dry-pantry sideboard with top (1.7 m)', 'half', 5.6)
        add('Carpentry – dining', 'Lit fluted arch over the sideboard (1.5 m)', 'fluted', 4.9)
    else:
        add('Carpentry – dining', 'Dry pantry: half-height cabinet with top (1.7 m)', 'half', 5.6)
        add('Carpentry – dining', 'Pantry mirror with frame', 'mirror')

    # ---- kitchen & yard
    base = L(by['Kitchen_Base_Hob_Oven_Sink_Dishwasher']); upper = L(by['Kitchen_Wall_Cabinets_Stove_Side_KEPT'])
    add('Kitchen & yard', 'Hob/sink wall: top + bottom cabinets', 'kitchen_tb', base)
    add('Kitchen & yard', 'Extra wall cabinets over the fridge', 'top', max(0, upper - base))
    add('Kitchen & yard', 'Sintered stone top + backsplash, hob/sink wall', 'sint_tb', base)
    if 'Dryer_under_Yard_Counter' in by:
        add('Kitchen & yard', 'Dryer under the yard counter: socket + condensate hose', 'dryer_point')
    if arched:
        kc = L(by['Kitchen_Counter_along_Arched_Windows'])
        add('Kitchen & yard', 'Base cabinets under the arched windows', 'half', kc)
        add('Kitchen & yard', 'Sintered stone top under the arched windows', 'sint_top', kc)
        add('Kitchen & yard', 'Half wall under the arched windows', 'partition', 2900 / FT)
        add('Kitchen & yard', 'Framed panels on the half wall, matching the door (backing-panel rate as a stand-in)', 'backing')
    elif open_k and not counter:                                   # Plan J: no island; tall larder beside the pocket door
        add('Kitchen & yard', 'Tall larder with microwave by the yard door', 'tall', L(by['Kitchen_Tall_Larder_with_Microwave_by_Yard_Door']))
    elif open_k:
        add('Kitchen & yard', 'Counter facing dining, half height', 'half', L(by['KitchenOpen_Counter_facing_Dining_Fluted_Walnut_Back']))
        add('Kitchen & yard', 'Sintered stone top for the counter', 'sint_top', L(by['KitchenOpen_Counter_facing_Dining_Fluted_Walnut_Back']))
        if has('Kitchen_Counter_Reeded_Walnut_Face'): add('Kitchen & yard', 'Reeded walnut face on the counter (half height, half the full-height rate)', 'fluted', L(by['Kitchen_Counter_Reeded_Walnut_Face']) / 2)
        else: add('Kitchen & yard', 'White laminate back panel on the counter', 'backing')
        tu = by['KitchenOpen_Tall_Units_at_Yard_End_Larder_Microwave']; add('Kitchen & yard', 'Tall units at the yard end (larder, microwave)', 'tall', (tu['x1'] - tu['x0']) / FT)
    else:
        dw = L(by['Kitchen_Base_Drawers_Dining_Wall'])
        add('Kitchen & yard', 'Dining-wall top + bottom cabinets', 'kitchen_tb', dw)
        add('Kitchen & yard', 'Sintered stone top + backsplash, dining wall', 'sint_tb', dw)
        add('Kitchen & yard', 'Tall larder with microwave', 'tall', L(by['Kitchen_Tall_Larder_Dry_Goods_with_Microwave_and_Door_Pocket']))
    if 'Dryer_under_Yard_Counter' in by: add('Kitchen & yard', 'Yard: counter top over the dryer and the mattress bay', 'kitchen_tb', 1.5)
    if 'Yard_Table_Top_over_Washer' in by: add('Kitchen & yard', 'Yard: table top over the washer', 'kitchen_tb', 0.5)
    if 'Yard_Top_Cabinet_over_Washer' in by: add('Kitchen & yard', 'Yard: top cabinet over the washer', 'kitchen_tb', 1.0)
    north = 'Washer_and_Dryer_Stacked_by_Yard_Door' in by            # the default in every plan
    if north:
        add('Kitchen & yard', 'Yard: washer supply and drain to the yard door, covered', 'washer_run')
        add('Kitchen & yard', 'Yard: top cabinet over the stacked washer and dryer', 'top', L(by['Yard_Top_Cabinet_over_Stack']))
        if has('Yard_Base_Cabinet_under_Short_Counter'): add('Kitchen & yard', 'Yard: base cabinet under the short counter', 'half', L(by['Yard_Base_Cabinet_under_Short_Counter']))
        add('Kitchen & yard', 'Yard: sintered stone tops (short counter, table top by the pipes)', 'sint_top', (730 + 660) / FT)
    elif 'Mattress_Bay_Sliding_Panel' in by: add('Kitchen & yard', 'Yard: sliding panels closing the mattress bay', 'bay_slide')
    else: add('Kitchen & yard', 'Yard: top + bottom cabinet', 'kitchen_tb', 1.7 if 'Washer_and_Dryer_Stacked' in by else 2.3)
    if not north:
        add('Kitchen & yard', 'Yard: top cabinet over gas heater', 'top', 2.1)
        add('Kitchen & yard', 'Yard: sintered stone tops', 'sint_top', 4.4)
    add('Kitchen & yard', 'Box up yard pipes', 'pipe_box')

    # ---- bathrooms
    cv = L(by['Common_Bath_Vanity_3_Mirror_Cabinets_with_Display_Ledge']); ev = L(by['Ensuite_Vanity_5_Mirror_Cabinets_with_Display_Ledge'])
    add('Bathrooms', 'Common bath vanity with integrated basin', 'vanity', cv)
    add('Bathrooms', 'Common bath mirror cabinets', 'mirror_cab', cv)
    add('Bathrooms', 'Ensuite vanity with integrated basin', 'vanity', ev)
    add('Bathrooms', 'Ensuite mirror cabinets', 'mirror_cab', ev)
    add('Bathrooms', 'Tempered glass shower screen, master bathroom', 'shower_screen')

    # ---- partitions & glass
    for n, label in (('Study_Partition_Walls', 'Study partition walls'), ('Study_TV_Partition_Half_Wall_and_Framed_Glass', 'Study partition (half wall + glass)'),
                     ('Study_East_Wall_Flush_with_Shelter', 'Study wall flush with shelter'), ('Study_North_Half_Glass_Wall_Framed', 'Study half-glass wall'),
                     ('West_Rooms_East_Wall_Window_to_Shelter', 'New wall from window to shelter'), ('Maid_Room_and_Study_Dividing_Wall', 'Maid room / study dividing wall')):
        if n in by:
            it = by[n]; ln = ((it['x1'] - it['x0']) + (it['y1'] - it['y0'])) / FT if 'Partition_Walls' in n or 'Half_Wall' in n else L(it)
            add('Partitions & glass', label, 'partition', ln)
    if 'Study_TV_Partition_Half_Wall_and_Framed_Glass' in by: add('Partitions & glass', 'Framed glass panels on the study half wall', 'fixed_glass', 2)
    if has('Study_Fluted_Glass_Lights_Oak_Frames'): add('Partitions & glass', 'Fluted glass lights in the study partition', 'fixed_glass', 2)
    if 'Study_North_Half_Glass_Wall_Framed' in by: add('Partitions & glass', 'Framed glass panels on the study half wall', 'fixed_glass', 2)
    if 'Entry_Glass_Partition_Flush_with_Shelter_Wall' in by: add('Partitions & glass', 'Entrance partition with glass', 'fixed_glass', 1)

    # ---- doors & windows
    add('Doors & windows', 'Bedroom doors (master, bedroom 2, bedroom 3)', 'bedroom_door', 3)
    if has('Maid_Room_Concealed_Door_Fluted_Walnut'): add('Doors & windows', 'Maid room door (concealed in fluted wall)', 'bedroom_door', 1)
    add('Doors & windows', 'Bathroom doors', 'toilet_door', 2)
    if arched:
        add('Doors & windows', 'Arched framed glass folding windows, 6 leaves over the half wall (slide-and-fold quote as a stand-in, arches will cost more)', 'kitchen_bifold')
        add('Doors & windows', 'Arched framed glass kitchen door (sliding-door quote as a stand-in)', 'kitchen_slide')
    kglass = not arched and any('Kitchen' in n and 'Glass' in n for n in by)
    if not arched and (not open_k or kglass):                                   # an open kitchen with no glass (Plan J) needs no door
        add('Doors & windows', ('Kitchen telescopic sliding pocket door, 6 leaves, white opaque glass (slide-and-fold quote as a stand-in)' if not counter else 'Kitchen bi-fold glass, black or white opaque (open kitchen)') if open_k else 'Kitchen sliding pocket door (closed kitchen)', 'kitchen_bifold' if open_k else 'kitchen_slide')
    sd = 2 if 'Study_Sliding_Doors_Fluted_Glass' in by or 'Study_Sliding_Doors_Black_Glass' in by else 1 if 'Study_Sliding_Door_Fluted_Glass' in by else 0
    if sd: add('Doors & windows', 'Study sliding door, black opaque glass' if 'Study_Sliding_Doors_Black_Glass' in by else 'Study sliding door, fluted glass', 'glass_slide', sd)
    add('Doors & windows', 'Sliding door to yard (no bottom track)', 'yard_door')
    add('Doors & windows', 'Yard sliding window', 'yard_window')

    # ---- ceilings, lighting, electrical, aircon, plumbing, painting
    zones = len([n for n in shown if layers.get(n) == 'False_Ceiling' and 'Patches' not in n])
    add('Ceilings & lighting', 'False ceiling zones with curtain pelmets (%d zones)' % zones, 'fceil', zones, 'Curved cove designs may cost more')
    if has('False_Ceiling_Walnut_Lined_Tray'): add('Ceilings & lighting', 'Walnut-look boards inside the living ceiling recess', 'ceil_board', 5.1)
    nd = sum(down.values()); add('Ceilings & lighting', 'Downlight housings', 'downlight', nd)
    cm = sum(cove.values()) / 1000; lm = sum(v for k, v in led.items()) / 1000
    add('Ceilings & lighting', 'LED strips: coves and carpentry (%.0f m + %.0f m)' % (cm, lm), 'led', cm + lm)
    add('Ceilings & lighting', 'LED drivers', 'driver', cm + lm)
    add('Ceilings & lighting', 'Aluminium profiles for carpentry LED strips', 'profile', lm)
    add('Electrical & plumbing', 'Electrical additions & alterations incl. fitting installation', 'electrical', note=_sockets(key, layers, hide))
    import network
    for (what, kind, _) in network.points(key): add('Electrical & plumbing', 'Network point: ' + what[0].lower() + what[1:], 'data_new' if kind == 'new' else 'data_move')
    nc = sum(i.get('_curves', 0) for i in quantities._L['L']['ITEMS'] if i['layer'] not in hide)
    if nc: add('Carpentry – curved corners', 'Rounded free ends of wardrobes, counter and sideboard', 'curve', nc)
    add('Electrical & plumbing', 'Install sanitary fittings, taps, sink, washer', 'plumbing')
    fcu = len([n for n in shown if layers.get(n) in ('Aircon', 'Fixtures') and ('Aircon' in n)])
    add('Air-conditioning', 'Mitsubishi Starmex system, 5 fan coils', 'aircon5')
    if fcu > 5: add('Air-conditioning', 'Extra fan coils (%d units in total)' % fcu, 'aircon_extra', fcu - 5)
    add('Painting', 'Whole-house painting', 'painting')

    # ---- optional extras (not in the Lakeside scope; listed, not in the total)
    opt = []
    for k, label in (('grille_living', 'Invisible grille, living'), ('grille_beds', 'Invisible grilles, 3 bedrooms'), ('wifi', 'Contractor’s Wi-Fi package, 5 access points, instead of the pair in the total'), ('fridge_kerb', 'Kerb for fridge')):
        r, unit, src = R[k]; opt.append({'cat': 'Optional', 'item': label, 'qty': 1, 'unit': unit, 'rate': r, 'amount': r, 'source': src, 'note': ''})
    if any(n.startswith('Ledge_Cabinet_under_Window_') for n in names):   # Design > Bedroom windows
        ft = round(sum(x1 - x0 for (_, x0, x1, _) in K.BED_WINDOWS) / 304.8, 1)
        opt.append({'cat': 'Optional', 'item': 'Bedroom windows: ledge cabinets under all 3 windows (1 m high, 200 deep, small doors, timber ledge)', 'qty': ft, 'unit': 'ft',
                    'rate': 160, 'amount': round(160 * ft), 'source': 'estimate: low laminate cabinet, per foot run', 'note': ''})
        opt.append({'cat': 'Optional', 'item': 'Bedroom windows: day + night roller blinds instead of curtains (3 windows)', 'qty': 3, 'unit': 'pair',
                    'rate': 280, 'amount': 840, 'source': 'estimate: screen + blackout roller blind pair per window', 'note': 'about the same as curtains'})
    if 'Bedroom2_Haven_3_Seater_Sofa_Bed' in names:    # Design > Bedroom 2: sofa bed in place of the kids floor bed + mattress
        r, src = F['sofa_bed']; kid = F['ss_bed'][0] + F['ss_mat'][0]
        opt.append({'cat': 'Optional', 'item': 'Bedroom 2: Haven 3-seater sofa bed instead of the kids floor bed (S$%s, less S$%s for the floor bed + mattress)' % (format(r, ','), format(kid, ',')),
                    'qty': 1, 'unit': 'each', 'rate': r - kid, 'amount': r - kid, 'source': src, 'note': ''})

    # ---------------------------------------------------------------- furniture & appliances
    buy('Appliances', 'Washing machine', 'washer'); buy('Appliances', 'Dryer', 'dryer')
    if north or has('Washer_and_Dryer_Stacked'): buy('Appliances', 'Stacking kit', 'stack_kit')
    buy('Appliances', 'Fridge', 'fridge'); buy('Appliances', 'Induction hob', 'hob'); buy('Appliances', 'Cooker hood', 'hood')
    buy('Appliances', 'Built-in oven', 'oven'); buy('Appliances', 'Dishwasher', 'dishwasher'); buy('Appliances', 'Microwave', 'microwave')
    buy('Appliances', 'Gas water heater (installed)', 'heater'); buy('Appliances', '65-inch TV', 'tv65') if has('TV_65_inch') else buy('Appliances', '75-inch TV', 'tv75')
    buy('Appliances', 'Wi-Fi units, pair on shelves, router included', 'wifi_pair'); buy('Appliances', 'Network switch, 8 ports', 'net_switch')
    if has('Dry_Pantry_on_Toilet_Wall_Cabinet_Mirror_Robot_Bay') or any(n.startswith('Robot_Vacuum_Dock') for n in shown): buy('Appliances', 'Robot vacuum', 'robot')
    sofas = {'Living_L_Sofa_Boucle_with_Chaise': 'sofa_l', 'Living_L_Sofa_West_Side_Facing_TV': 'sofa_l', 'Living_L_Sofa_on_Bedroom_Wall_Chaise_to_Dining': 'sofa_l',
             'Living_Loveseat_by_Window': 'sofa_2', 'Living_2_Seater_Sofa_by_Window': 'sofa_2', 'Living_3_Seater_Sofa_along_Wall': 'sofa_3',
             'Lounge_Sofa_outside_Study': 'sofa_3', 'Living_West_Sofa_Facing_East': 'sofa_2', 'Living_East_Long_Sofa_Facing_West': 'sofa_3', 'Living_Cloud_Sofa_with_Chaise': 'sofa_cloud', 'Living_Cloud_Sofa_3_Seater': 'sofa_cloud3', 'Living_Curved_Boucle_Sofa': 'sofa_curve', 'Living_Lounge_Chair_by_Window': 'lounge_ch', 'Reading_Corner_Lounge_Chair': 'lounge_ch', 'Reading_Corner_Side_Table': 'side_table', 'Living_Boxy_Boucle_Sofa_3_Seater': 'sofa_3'}
    for n, k in sofas.items():
        if has(n): buy('Living & dining', n.replace('Living_', '').replace('Lounge_', 'Lounge ').replace('_', ' '), k)
    if has('Living_Window_Seats_x3_Modular'): buy('Living & dining', 'Window seat modules', 'sofa_mod', 3)
    if any(has(n) for n in ('Living_Coffee_Table_Travertine_Pebble', 'Living_Round_Coffee_Table_Travertine', 'Living_Round_Coffee_Table_Travertine_Fluted', 'Living_Coffee_Table_Organic_Stone_Walnut', 'Living_Coffee_Table_Organic_Stone_Bronze')): buy('Living & dining', 'Coffee table', 'coffee')
    if has('Living_Coffee_Tables_Travertine_and_Oak') or has('Living_Coffee_Tables_Travertine_Drum_and_Walnut'): buy('Living & dining', 'Coffee tables, pair', 'coffee', 2)
    if has('Living_Olive_Tree_in_Planter'): buy('Living & dining', 'Olive tree in planter', 'olive')
    if has('Living_Side_Table_Round_Bronze'): buy('Living & dining', 'Round side table', 'side_table')
    if has('Lounge_Side_Table_Sculpture'): buy('Living & dining', 'Lounge side table', 'side_table')
    buy('Living & dining', 'Dining table', 'dining_tbl')
    buy('Living & dining', 'Dining chairs', 'dining_ch', 4 if key == 'a' else 6 if key in ('i', 'j', 'k') else 8)
    if counter and not has('Kitchen_Counter_Reeded_Walnut_Face'): buy('Living & dining', 'Counter stools', 'stool', 3)
    buy('Bedrooms', 'King bed frame (master)', 'king_bed'); buy('Bedrooms', 'King mattress', 'king_mat')
    buy('Bedrooms', 'Bedside tables (master)', 'bedside', 2)
    q3 = has('Bedroom3_Queen_Bed') or has('OptA_Bedroom3_Queen_Bed')
    if q3: buy('Bedrooms', 'Queen bed frame (bedroom 3)', 'queen_bed'); buy('Bedrooms', 'Queen mattress', 'queen_mat')
    buy('Bedrooms', 'Super-single floor bed (bedroom 2)', 'ss_bed'); buy('Bedrooms', 'Super-single mattress', 'ss_mat')
    if has('Maid_Room_Single_Bed'): buy('Bedrooms', 'Single bed frame (maid room)', 'single_bed'); buy('Bedrooms', 'Single mattress (maid room)', 'single_mat')
    buy('Bedrooms', 'Helper tri-fold mattress (shelter)', 'trifold')
    if has('Bedroom2_Kids_Study_Desk_and_Chair'): buy('Bedrooms', 'Kids study desk and lamp (bedroom 2)', 'kid_desk'); buy('Bedrooms', 'Kids study chair (bedroom 2)', 'kid_chair')
    if has('Yard_Foldable_Mattress_Folded_under_Counter') or has('Yard_Foldable_Mattress_Folded_under_Short_Counter'): buy('Bedrooms', 'Helper foldable mattress (yard)', 'okemia')
    desks = 2 if any(has(n) for n in ('Study_Two_Standing_Desks_on_West_Wall', 'Bedroom3_Study_Two_Standing_Desks_Facing_Window', 'Study_Nook_Two_Standing_Desks_on_West_Wall', 'OptA_Study_Two_Standing_Desks')) else 0
    buy('Study', 'Electric standing desks', 'desk', desks); buy('Study', 'Ergonomic chairs', 'chair', desks); buy('Study', '27-inch 4K monitors', 'monitor', desks)
    fans = len([n for n in shown if n.startswith('Ceiling_Fan')])
    buy('Lighting & fans', 'Ceiling fans with light', 'fan', fans); 
    if has('Dining_Bladeless_Tower_Fan'): buy('Lighting & fans', 'Bladeless tower fan (dining)', 'fan_less')
    buy('Lighting & fans', 'Dining pendant', 'pendant')
    if has('Lounge_Sculptural_Pendant_Cluster'): buy('Lighting & fans', 'Lounge pendant cluster', 'pend_clust')
    buy('Lighting & fans', 'Floor lamps', 'floor_lamp', len([n for n in shown if n.endswith('Floor_Lamp') or 'Floor_Lamp_' in n or n == 'Reading_Corner_Arc_Lamp']))
    buy('Lighting & fans', 'Bedside wall sconces', 'sconce', 2)
    wl = 2 * sum(has(n) for n in ('Living_Alabaster_Wall_Lights', 'Dining_Wall_Lights_Plaster_Discs'))
    if wl: buy('Lighting & fans', 'Wall lights (living and dining)', 'sconce', wl)
    if has('Coffee_Bar_Eclipse_Wall_Light'): buy('Lighting & fans', 'Round wall light over the coffee bar', 'round_light')
    if has('Master_Dressing_Table_by_Window'): buy('Bedrooms', 'Round mirror with halo light (dressing table)', 'halo_mirror'); buy('Bedrooms', 'Dressing stool', 'pouf')
    if has('Study_Ceiling_Light'): buy('Lighting & fans', 'Study ceiling light', 'ceil_light')
    buy('Soft furnishing & decor', 'Day + night curtains', 'curtain', len([n for n in shown if n.startswith('Curtains_')]))
    buy('Soft furnishing & decor', 'Wall art', 'art', 4 if has('Living_Wall_Art_Marble_Diptych') or not has('TV_65_inch') else 2)
    buy('Sanitary & fittings', 'Toilet bowl (master bathroom)', 'wc'); buy('Sanitary & fittings', 'Rain shower sets', 'shower', 2)
    buy('Sanitary & fittings', 'Basin mixers', 'basin_tap', 2); buy('Sanitary & fittings', 'Kitchen sink and tap', 'sink_tap')
    buy('Sanitary & fittings', 'Bathroom accessories', 'bath_acc'); buy('Sanitary & fittings', 'Ceiling drying rack', 'rack')

    tot = lambda rows: sum(r['amount'] for r in rows)
    return {'reno': reno, 'optional': opt, 'furn': furn, 'reno_total': tot(reno), 'optional_total': tot(opt), 'furn_total': tot(furn)}


if __name__ == '__main__':
    out = {'generated': 'Nov 2026', 'rates': {k: {'rate': v[0], 'unit': v[1], 'source': v[2]} for k, v in R.items()},
           'prices': {k: {'price': v[0], 'source': v[1]} for k, v in F.items()}, 'plans': {}}
    for k in 'abcdefghijk':
        out['plans'][k] = estimate(k)
        p = out['plans'][k]
        print(k, 'reno', p['reno_total'], 'optional', p['optional_total'], 'furniture', p['furn_total'], 'total', p['reno_total'] + p['furn_total'])
    out['summary'] = {k: {'reno': p['reno_total'], 'items': p['furn_total'], 'appliances': sum(l['amount'] for l in p['furn'] if l['cat'] == 'Appliances'), 'furniture': sum(l['amount'] for l in p['furn'] if l['cat'] != 'Appliances'), 'total': p['reno_total'] + p['furn_total'], 'optional': p['optional_total']} for k, p in out['plans'].items()}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'costs.json'), 'w'), indent=1)
