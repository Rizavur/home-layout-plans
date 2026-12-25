"""Openable doors: split each interior door leaf (and its handles) out of the 'Doors' layer into its own chunk,
and record where it is hinged and how far it can open without hitting furniture.

    python3 doors.py [a b ...]      -> rewrites data/plan_<k>.json in place (safe to run again)

Chunk field 'door' = index into data['doors']. Each door: {'p': [x, y] pivot (plan mm), 'a': open angle
(radians, three.js rotation about the vertical axis)}; the second leaf of a bi-fold also has 'parent' (the
first leaf, whose free end carries this leaf's pivot along as it folds).
"""
import sys, json, base64, math
import numpy as np

# (leaf box x0, x1, y0, y1 in plan mm, hinge end, swing side, kind)
#  bedroom doors swing into the bedrooms, bathroom bi-folds fold into the bathrooms.
#  Hinge sides follow the handles in the base model (sketchup_src/05_library.py build_fixtures).
LEAVES = [
    ('Bedroom 3', (7550, 8449, 3830, 3870), 'x1', '-y', 'hinged'),
    ('Bedroom 2', (8751, 9649, 3830, 3870), 'x0', '-y', 'hinged'),
    ('Master', (10180, 10220, 4051, 4849), 'y0', '+x', 'hinged'),
    ('Common bath', ((8876, 9349), (9351, 9824), 5030, 5070), 'x0', '+y', 'bifold'),
    ('Ensuite', ((11866, 12339), (11391, 11864), 5030, 5070), 'x1', '+y', 'bifold'),
    # the main door's wide leaf swings into the foyer (hinges on the kitchen side); the narrow leaf stays bolted
    ('Main door', (2410, 3199, 8270, 8320), 'x1', '-y', 'hinged'),
    # the household shelter's steel door swings out into the foyer
    ('Household shelter', (1705, 1745, 6701, 7399), 'y1', '+x', 'shelter'),
]
TARGET = {'hinged': math.radians(90), 'bifold': math.radians(88), 'shelter': math.radians(84)}
JIB = (2080, 7448)                                                       # hinge of the concealed panel in front of the shelter door

# Openable windows: every casement opens out by 70° and every top-row pane is top-hung and tilts out 30°, as in
# the show flat; only the bottom row of the living-room windows is fixed (clear glass, as in the tour).
# (room, pane box x0, x1, y0, y1, z0, z1, hinge side, outward side, has its own sash frame in the model)
#   south windows and the middle yard panes: the glass sits straight in the fixed frame, so each opening pane gets a
#   slim sash frame and a handle here; the outer yard casements, the kitchen side lights and the bathroom windows
#   already have sashes (the side lights get a handle here).
def _south(room, cols, y0, y1, rows):
    out = []
    for i, (x0, x1) in enumerate(cols):
        hinge = 'x0' if i < (len(cols) + 1) // 2 else 'x1'
        for (z0, z1, kind) in rows:
            out.append((room, (x0, x1, y0, y1, z0, z1), hinge if kind == 'casement' else 'top', '-y', False))
    return out
_LIV_ROWS = [(1085, 1815, 'casement'), (1865, 2200, 'top')]
_BED_ROWS = [(1050, 1815, 'casement'), (1865, 2200, 'top')]
WINDOWS = (_south('Living – west window', [(600, 1092), (1142, 1658), (1708, 2200)], 1060, 1130, _LIV_ROWS)
           + _south('Living – east window', [(2870, 3335), (3385, 3875), (3925, 4415), (4465, 4930)], 1060, 1130, _LIV_ROWS)
           + _south('Bedroom 3', [(6200, 6725), (6775, 7325), (7375, 7900)], 40, 110, _BED_ROWS)
           + _south('Bedroom 2', [(9400, 9925), (9975, 10525), (10575, 11100)], 40, 110, _BED_ROWS)
           + _south('Master bedroom', [(12050, 12575), (12625, 13175), (13225, 13750)], 40, 110, _BED_ROWS)
           + [('Common bath', (10172, 10668, 6875, 6925, 1652, 2098), 'top', '+y', True),
              ('Ensuite', (11792, 12288, 6875, 6925, 1652, 2098), 'top', '+y', True),
              ('Service yard', (9320, 9390, 7152, 7611, 1052, 2348), 'y0', '+x', True),
              ('Service yard', (9320, 9390, 7662, 8125, 1050, 2350), 'y0', '+x', False),
              ('Service yard', (9320, 9390, 8175, 8638, 1050, 2350), 'y1', '+x', False),
              ('Service yard', (9320, 9390, 8689, 9148, 1052, 2348), 'y1', '+x', True),
              ('Kitchen side lights', (7865, 7915, 7338, 7574, 1052, 2248), 'y0', '+x', 'handle'),
              # the glazed yard door (its lever sticks out to x 7950): hinged by the pipes, opens into the yard
              ('Service yard door', (7868, 7952, 7679, 8524, 10, 2247), 'y1', '+x', True)])
FRAME_MAT, HANDLE_MAT = 'Window_Frame_Powder_Coat_Grey', 'Window_Handle_Dark_Grey'
NEW_MATS = {HANDLE_MAT: {'c': [52, 54, 57], 'a': 1.0, 'e': False}}


GLASS_SETS = [(4940, 7240, 4, '+x'), (3990, 4939, 2, '-x')]     # open-kitchen bi-folds: run, panels, stacking end
GLASS_SETS_BY_PLAN = {}
GLASS_YC, GLASS_FOLD = 6750, math.radians(86)


def _glazed_leaf(x0, x1, y0, y1, z0, z1):
    """A grey aluminium glazed door leaf standing across y (thin in x): stiles, bottom, mid and top rails, two panes."""
    fr = [_box_tris(x0, x1, y0, y0 + 60, z0, z1), _box_tris(x0, x1, y1 - 60, y1, z0, z1),
          _box_tris(x0, x1, y0 + 60, y1 - 60, z0, z0 + 100), _box_tris(x0, x1, y0 + 60, y1 - 60, 1170, 1230),
          _box_tris(x0, x1, y0 + 60, y1 - 60, z1 - 60, z1)]
    xm = (x0 + x1) // 2
    gl = [_box_tris(xm - 4, xm + 4, y0 + 60, y1 - 60, z0 + 100, 1170), _box_tris(xm - 4, xm + 4, y0 + 60, y1 - 60, 1230, z1 - 60)]
    return np.concatenate(fr), np.concatenate(gl)


def _lever(xf, s, yc, z):
    """A lever handle on the face x = xf, sticking out towards s (±1), pointing along y."""
    xa, xb = sorted([xf, xf + s * 12]); xc, xd = sorted([xf + s * 12, xf + s * 55]); xe, xg = sorted([xf + s * 45, xf + s * 60])
    return np.concatenate([_box_tris(xa, xb, yc - 20, yc + 20, z - 70, z + 70), _box_tris(xc, xd, yc - 9, yc + 9, z - 9, z + 9),
                           _box_tris(xe, xg, yc - 9, yc + 110, z - 9, z + 9)])


YD_Y0, YD_Y1, YD_Z0, YD_Z1, YD_FOLD = 7679, 8524, 10, 2240, math.radians(86)


def true_windows(d):
    """HDB's windows as in the virtual tour: every living-room pane is clear, the frames are near-black powder coat."""
    for ch in d['chunks']:
        if ch['layer'] == 'Windows' and ch['mat'] == 'Glass_Frosted': ch['mat'] = 'Glass'
    if 'Window_Frame_Powder_Coat_Grey' in d['mats']: d['mats']['Window_Frame_Powder_Coat_Grey']['c'] = [66, 66, 69]


def _show_flat(d):
    """Plan 0 as in HDB's virtual tour: the service yard has no windows, the room doors have timber-look frames (main door and
    shelter keep white ones) and every handle is steel."""
    out = []
    for ch in d['chunks']:
        if ch['layer'] == 'Windows':
            a = _decode(ch); m = (a[:, :, 0].min(1) > 9200) & (a[:, :, 0].max(1) < 9500) & (a[:, :, 2].min(1) > 6900)
            if m.any(): a = a[~m]; ch = dict(ch, b64=_encode(a), n=int(len(a) * 3))
            if not len(a): continue
        elif ch['layer'] == 'Walls_and_Beams':                               # the common bathroom's niche partition is built in the renovation
            a = _decode(ch); x, y = a[:, :, 0], a[:, :, 2]
            m = (x.min(1) >= 9870) & (x.max(1) <= 9990) & (y.min(1) >= 6140) & (y.max(1) <= 6860)
            if m.all(): continue
            if m.any(): ch = dict(ch, b64=_encode(a[~m]), n=int((~m).sum() * 3))
        elif ch['layer'] == 'Doors' and ch['mat'] == 'Champagne_Gold_Brushed': ch = dict(ch, mat='Brushed_Steel')
        elif ch['layer'] == 'Doors' and ch['mat'] == 'Door_Frame_White':
            a = _decode(ch); m = a[:, :, 2].min(1) > 6000
            out.append(dict(ch, mat='Door_Frame_Oak_Grey_Brown', b64=_encode(a[~m]), n=int((~m).sum() * 3)))
            if not m.any(): continue
            ch = dict(ch, b64=_encode(a[m]), n=int(m.sum() * 3))
        out.append(ch)
    # the second side light, on the pipe side of the yard door: same frame, sash and glass as the first
    y0, y1, z0, z1 = 8577, 8920, 1000, 2300
    fr = []
    for (xa, xb, e, w) in ((7855, 7925, 0, 50), (7862, 7918, 50, 38)):
        ya, yb, za, zb = y0 + e, y1 - e, z0 + e, z1 - e
        fr += [_box_tris(xa, xb, ya, yb, za, za + w), _box_tris(xa, xb, ya, yb, zb - w, zb), _box_tris(xa, xb, ya, ya + w, za + w, zb - w), _box_tris(xa, xb, yb - w, yb, za + w, zb - w)]
    if not any(ch.get('sidelight') for ch in out):
        arr = _box_tris(9880, 9980, 6851, 6900, -60, 2650)                # the wall tiles behind that partition
        out.append({'layer': 'Walls_and_Beams', 'v': 0, 'mat': 'Wall_Toilet_Tile_300x600', 'n': int(len(arr) * 3), 'b64': _encode(arr)})
        for (mat, arr) in ((FRAME_MAT, np.concatenate(fr)), ('Glass', _box_tris(7886, 7894, y0 + 88, y1 - 88, z0 + 88, z1 - 88)), (HANDLE_MAT, _box_tris(7838, 7862, y0 + 58, y0 + 76, 1560, 1700))):
            out.append({'layer': 'Windows', 'v': 0, 'mat': mat, 'n': int(len(arr) * 3), 'b64': _encode(arr), 'sidelight': True})
    for k, v in NEW_MATS.items(): d['mats'].setdefault(k, v)
    d['mats'].setdefault('Door_Frame_Oak_Grey_Brown', {'c': [178, 167, 154], 'a': 1.0, 'e': False}); d['mats'].setdefault('Brushed_Steel', {'c': [176, 178, 180], 'a': 1.0, 'e': False})
    d['chunks'] = out


def _yard_door(d, out):
    """Service yard door as built: a two-leaf glazed bi-fold, hinged by the pipes and folding into the yard."""
    def add(layer, mat, tris, door=None):
        ch = {'layer': layer, 'v': 0, 'mat': mat, 'n': int(len(tris) * 3), 'b64': _encode(tris), 'synth': True}
        if door is not None: ch['door'] = door
        out.append(ch)
    mid = (YD_Y0 + YD_Y1) // 2
    a = len(d['doors'])
    d['doors'].append({'name': 'Service yard', 'kind': 'door', 'p': [7890, YD_Y1], 'a': round(-YD_FOLD, 4), 'layer': 'Yard_Door_Bifold'})
    d['doors'].append({'name': 'Service yard leaf', 'kind': 'door', 'p': [7890, mid], 'a': round(YD_FOLD, 4), 'parent': a, 'link': a})
    for k, (y0, y1) in enumerate(((mid + 1, YD_Y1), (YD_Y0, mid - 1))):
        fr, gl = _glazed_leaf(7868, 7912, y0, y1, YD_Z0, YD_Z1)
        if k == 1: fr = np.concatenate([fr, _lever(7868, -1, y0 + 100, 1050), _lever(7912, 1, y0 + 100, 1050)])
        add('Yard_Door_Bifold', FRAME_MAT, fr, a + k); add('Yard_Door_Bifold', 'Glass', gl, a + k)


# the two slim side lights either side of the yard door (box of the frame and sash, then the opening in the wall)
SMALL_WINDOWS = [((7820, 7990, 8575, 8920, 995, 2305), (8577, 8917)), ((7820, 7990, 7284, 7627, 995, 2305), (7286, 7629))]


def _close_small_windows(d, out):
    """Leave the yard door on its own: take out both side lights and brick the openings in, tiled on the kitchen side and
    painted on the yard side."""
    keep = []
    for ch in out:
        if ch['layer'] != 'Windows': keep.append(ch); continue
        a = _decode(ch); gone = np.zeros(len(a), bool)
        for (x0, x1, y0, y1, z0, z1), _ in SMALL_WINDOWS:
            gone |= ((a[:, :, 0].min(1) >= x0) & (a[:, :, 0].max(1) <= x1) & (a[:, :, 2].min(1) >= y0) & (a[:, :, 2].max(1) <= y1)
                     & (a[:, :, 1].min(1) >= z0) & (a[:, :, 1].max(1) <= z1))
        if gone.all(): continue
        keep.append(dict(ch, b64=_encode(a[~gone]), n=int((~gone).sum() * 3)) if gone.any() else ch)
    if any(ch['layer'] == 'Walls_and_Beams' for ch in keep) and not any(ch.get('fill') for ch in keep):
        wm = sorted(set(ch['mat'] for ch in keep if ch['layer'] == 'Walls_and_Beams'))        # a plan may rename the shell's paint and tile (FLOOR_MATS)
        pick = lambda pre, dflt: next((m for m in wm if m.startswith(pre)), dflt)
        for (mat, xa, xb) in ((pick('Wall_Kitchen_Tile', 'Wall_Kitchen_Tile_300x600'), 7840, 7842), (pick('Wall_Paint', 'Wall_Paint_White'), 7842, 7940)):
            t = np.concatenate([_box_tris(xa, xb, y0, y1, 1000, 2300) for _, (y0, y1) in SMALL_WINDOWS])
            keep.append({'layer': 'Walls_and_Beams', 'v': 0, 'mat': mat, 'n': int(len(t) * 3), 'b64': _encode(t), 'fill': True})   # not 'synth': that marks a re-run
    return keep


CURTAIN_TONE = {'Curtain_Sheer_Light': ('light curtain', 'x'), 'Curtain_Blackout_Dark': ('dark curtain', 'x'),
                'Blind_Light_Screen': ('light blind', 'z'), 'Blind_Dark_Blackout': ('dark blind', 'z')}
CURTAIN_ROOM = {'BR3': 'Bedroom 3', 'BR2': 'Bedroom 2', 'MBR': 'Master bedroom', 'Curtains_Living': 'Living room',
                'Curtains_Study': 'Study', 'Curtains_Maid_Room': 'Maid room'}


def _curtains(d, out):
    """Curtains and blinds are drawn closed in the model. Each half curtain hangs on a pivot at its outer end and the
    viewer squeezes it towards that end (gathered open); a blind squeezes up into its cassette. Switches: one per
    curtain (the light and the dark separately) per room; switched on = drawn closed."""
    groups = {}
    keep = []
    for ch in out:
        if ch['mat'] in CURTAIN_TONE and (ch['layer'].startswith('Win_') or ch['layer'].startswith('Curtains_')):
            groups.setdefault((ch['layer'], ch['mat']), []).append(ch)
        else: keep.append(ch)
    order = lambda kv: (kv[0][0], 0 if ('Sheer' in kv[0][1] or 'Light' in kv[0][1]) else 1)   # light before dark
    for (lay, mat), chs in sorted(groups.items(), key=order):
        tone, ax = CURTAIN_TONE[mat]
        room = CURTAIN_ROOM.get(lay.split('_')[1] if lay.startswith('Win_') else lay, lay)
        a = np.concatenate([_decode(ch) for ch in chs])
        x0, x1 = int(a[:, :, 0].min()), int(a[:, :, 0].max()); yc = round(float(a[:, :, 2].mean()), 1)
        base = dict(chs[0])
        name = '%s – %s' % (room, tone)
        if ax == 'z':
            zt = int(a[:, :, 1].max())
            i = len(d['doors'])
            d['doors'].append({'name': name, 'kind': 'curtain', 'p': [x0, yc], 'h': zt, 'a': 0, 'squash': 0.04, 'sqax': 'z', 'layer': lay})
            keep.append(dict(base, b64=_encode(a), n=int(len(a) * 3), door=i))
            continue
        half = (x1 - x0) / 2.0
        s = round(min(max(0.25 * half, 260), 450) * (0.7 if 'Sheer' in mat else 1.0) / half, 3)          # a sheer bunches up tighter and sits behind the drape, not as a white sliver beside it
        cx = a[:, :, 0].mean(1)
        i = len(d['doors'])
        d['doors'].append({'name': name, 'kind': 'curtain', 'p': [x0, yc], 'a': 0, 'squash': s, 'layer': lay})
        d['doors'].append({'name': name + ' (right)', 'kind': 'curtain', 'p': [x1, yc], 'a': 0, 'squash': s, 'parent': i})
        for k, m in enumerate((cx < (x0 + x1) / 2.0, cx >= (x0 + x1) / 2.0)):
            h = a[m].astype(float); px = x0 if k == 0 else x1                             # the halves overlap by 50 mm, or a line of daylight shows between them
            h[:, :, 0] = px + (h[:, :, 0] - px) * (half + 25.0) / half
            keep.append(dict(base, b64=_encode(np.round(h).astype(a.dtype)), n=int(m.sum() * 3), door=i + k))
    return keep


def _pocket_glass(d, out):
    """Plan J: a telescopic sliding door. Each leaf runs on its own rail and slides east into the pocket behind the flush
    panel; one opening, 'Kitchen glass'."""
    import plan_j
    leaves = plan_j.pocket_leaves(); w = leaves[0][1] - leaves[0][0]
    root = len(d['doors']); keep = []
    for k, (x0, x1, yr) in enumerate(leaves):
        e = {'name': 'Kitchen glass' if k == 0 else 'Kitchen glass panel', 'kind': 'door', 'p': [0, 0], 'a': 0, 'slide': [round(plan_j.POCKET_X - x0, 1), 0]}
        if k == 0: e['layer'] = 'Kitchen_Open'
        else: e['parent'] = root
        d['doors'].append(e)
    for ch in out:
        if ch['layer'] != 'Kitchen_Glass_Closed_White': keep.append(ch); continue
        a = _decode(ch); cy = (a[:, :, 2].min(1) + a[:, :, 2].max(1)) / 2.0
        which = np.array([min(range(len(leaves)), key=lambda k: abs(leaves[k][2] - y)) for y in cy])
        for k in range(len(leaves)):
            m = which == k
            if m.any(): keep.append(dict(ch, b64=_encode(a[m]), n=int(m.sum() * 3), door=root + k))
    return keep


def _kitchen_glass(d, out, key=None):
    """Split the closed bi-fold glass into its panels and hang them as folding chains: each set folds into the kitchen
    and stacks at one end. Two openings, the doorway and the counter; each tint has its own chain (a pivot sits in one layer)."""
    lays = sorted({ch['layer'] for ch in out if ch['layer'].startswith('Kitchen_Glass_Closed_')})
    if not lays: return out
    if key == 'j': return _pocket_glass(d, out)
    roots = {}; keep = []                                                            # one opening for the doorway pair, one for the counter set
    panels = {}
    for lay in lays:
        sets, yc = GLASS_SETS_BY_PLAN.get(key, (GLASS_SETS, GLASS_YC))
        for (x0, x1, n, end) in sets:
            w = (x1 - x0) / n; prev = -1; part = 'doorway' if n == 2 else 'counter'; root = roots.get(part)
            for k in range(n):
                if end == '+x': a, b, h, th = x1 - (k + 1) * w, x1 - k * w, x1 - k * w, (-1 if k % 2 == 0 else 1)
                else: a, b, h, th = x0 + k * w, x0 + (k + 1) * w, x0 + k * w, (1 if k % 2 == 0 else -1)
                i = len(d['doors'])
                door = {'name': 'Kitchen glass – ' + part if root is None else 'Kitchen glass panel', 'kind': 'door', 'p': [round(h, 1), yc],
                        'a': round(-th * GLASS_FOLD, 4)}
                if root is None: root = roots[part] = i; door['layer'] = 'Kitchen_Open'
                else: door['parent'] = root; door['link'] = prev
                d['doors'].append(door); panels.setdefault(lay, []).append((a - 0.5, b + 0.5, i)); prev = i
    for ch in out:
        if ch['layer'] not in panels: keep.append(ch); continue
        a = _decode(ch); cx = a[:, :, 0].mean(1); left = np.ones(len(a), bool)
        for (pa, pb, i) in panels[ch['layer']]:
            m = left & (cx >= pa) & (cx < pb)
            if m.any():
                keep.append(dict(ch, b64=_encode(a[m]), n=int(m.sum() * 3), door=i)); left &= ~m
        if left.any(): keep.append(dict(ch, b64=_encode(a[left]), n=int(left.sum() * 3)))
    return keep


def _handle(side, hinge, x0, x1, y0, y1, z0, z1, face):
    """Casement handle on the inside face of the free stile (plate, boss and a lever turned down), or for a
    top-hung pane a cockspur on the bottom rail. face: the inside face coordinate (y for south panes, x for the yard)."""
    s = 1 if face > (y1 if side == '-y' else x0) - 1 else -1
    if side == '-y':
        if hinge == 'top':
            hx = x1 - 90
            return np.concatenate([_box_tris(hx - 12, hx + 12, face, face + 8, z0 + 30, z0 + 90), _box_tris(hx - 8, hx + 8, face + 8, face + 30, z0 + 50, z0 + 66),
                                   _box_tris(hx - 8, hx + 80, face + 22, face + 34, z0 + 52, z0 + 64)])
        hx = (x1 - 60) if hinge == 'x0' else (x0 + 36)
        zc = (z0 + z1) // 2
        return np.concatenate([_box_tris(hx, hx + 24, face, face + 8, zc - 45, zc + 55), _box_tris(hx + 4, hx + 20, face + 8, face + 30, zc + 22, zc + 38),
                               _box_tris(hx + 5, hx + 19, face + 22, face + 34, zc - 80, zc + 36)])
    hy = (y1 - 60) if hinge == 'y0' else (y0 + 36)
    zc = (z0 + z1) // 2
    return np.concatenate([_box_tris(face - 8, face, hy, hy + 24, zc - 45, zc + 55), _box_tris(face - 30, face - 8, hy + 4, hy + 20, zc + 22, zc + 38),
                           _box_tris(face - 34, face - 22, hy + 5, hy + 19, zc - 80, zc + 36)])


def _box_tris(x0, x1, y0, y1, z0, z1):
    """12 triangles of a box, as (tri, vertex, (x, height, plan y)) like the chunks."""
    v = lambda x, y, z: (x, z, y)
    q = [((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)), ((x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)),
         ((x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)),
         ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), ((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0))]
    t = []
    for (a, b, c, d) in q: t += [(v(*a), v(*b), v(*c)), (v(*a), v(*c), v(*d))]
    return np.array(t, dtype=np.int16)


def _windows(chunks):
    """Split the opening panes out of the Windows chunks. -> (chunks, [(door entry, {mat: tris})])."""
    found = [dict() for _ in WINDOWS]
    out = []
    for ch in chunks:
        if ch['layer'] != 'Windows' or ch.get('v'):
            out.append(ch); continue
        a = _decode(ch); keep = np.ones(len(a), bool)
        x, y, z = a[:, :, 0], a[:, :, 2], a[:, :, 1]
        for k, (room, (x0, x1, y0, y1, z0, z1), hinge, side, sash) in enumerate(WINDOWS):
            pad = 80 if side in ('+x', '-x') else 3     # yard: the handles stand off the inside face
            m = (x.min(1) >= x0 - (65 if side == '+x' else 3)) & (x.max(1) <= x1 + 3) & (y.min(1) >= y0 - 3) & (y.max(1) <= y1 + 3) & (z.min(1) >= z0 - 3) & (z.max(1) <= z1 + 3) & keep
            if sash is False:
                m &= (ch['mat'] == 'Glass')
            if not m.any(): continue
            found[k].setdefault(ch['mat'], []).append(a[m]); keep &= ~m
        if keep.any():
            ch = dict(ch); ch['b64'] = _encode(a[keep]); ch['n'] = int(keep.sum() * 3); out.append(ch)
    res = []
    for k, (room, (x0, x1, y0, y1, z0, z1), hinge, side, sash) in enumerate(WINDOWS):
        parts = found[k]
        if not parts: continue
        if sash is False and side in ('-y', '+y'):      # slim sash frame round the glass, and a handle inside
            g = np.concatenate(parts.get('Glass', [np.zeros((0, 3, 3), np.int16)]))
            gy0, gy1 = int(g[:, :, 2].min()), int(g[:, :, 2].max())
            fy0, fy1, w = gy0 - 14, gy1 + 14, 38
            fr = [_box_tris(x0, x1, fy0, fy1, z0, z0 + w), _box_tris(x0, x1, fy0, fy1, z1 - w, z1),
                  _box_tris(x0, x0 + w, fy0, fy1, z0 + w, z1 - w), _box_tris(x1 - w, x1, fy0, fy1, z0 + w, z1 - w)]
            parts.setdefault(FRAME_MAT, []).append(np.concatenate(fr))
            parts.setdefault(HANDLE_MAT, []).append(_handle(side, hinge, x0, x1, y0, y1, z0, z1, fy1))
            y0, y1 = fy0, fy1
        elif sash is False:                               # yard panes glazed straight into the frame
            g = np.concatenate(parts.get('Glass', [np.zeros((0, 3, 3), np.int16)]))
            gx0, gx1 = int(g[:, :, 0].min()), int(g[:, :, 0].max())
            fx0, fx1, w = gx0 - 14, gx1 + 14, 40
            fr = [_box_tris(fx0, fx1, y0, y1, z0, z0 + w), _box_tris(fx0, fx1, y0, y1, z1 - w, z1),
                  _box_tris(fx0, fx1, y0, y0 + w, z0 + w, z1 - w), _box_tris(fx0, fx1, y1 - w, y1, z0 + w, z1 - w)]
            parts.setdefault(FRAME_MAT, []).append(np.concatenate(fr))
            parts.setdefault(HANDLE_MAT, []).append(_handle(side, hinge, x0, x1, y0, y1, z0, z1, fx0))
        elif sash == 'handle':
            parts.setdefault(HANDLE_MAT, []).append(_handle(side, hinge, x0, x1, y0, y1, z0, z1, x0))
        if hinge == 'top':
            entry = {'name': room, 'room': room, 'kind': 'window', 'ax': 'x', 'p': [x0, y1 if side == '+y' else y0], 'h': z1, 'a': round(-math.radians(30) if side == '+y' else math.radians(30), 4)}
        elif side in ('-y', '+y'):
            P = (x0 if hinge == 'x0' else x1, y0 if side == '-y' else y1)
            th = (-1 if hinge == 'x0' else 1) * (1 if side == '-y' else -1)
            entry = {'name': room, 'room': room, 'kind': 'window', 'p': list(P), 'a': round(-th * math.radians(70), 4)}
        else:
            P = (x1 if side == '+x' else x0, y0 if hinge == 'y0' else y1)
            th = (-1 if hinge == 'y0' else 1) * (1 if side == '+x' else -1)
            entry = {'name': room, 'room': room, 'kind': 'window', 'p': list(P), 'a': round(-th * math.radians(70), 4)}
        res.append((entry, {m: np.concatenate(v) for m, v in parts.items()}))
    return out, res


def _decode(ch):
    return np.frombuffer(base64.b64decode(ch['b64']), dtype=np.int16).reshape(-1, 3, 3)   # tri, vertex, (x, height, plan y)


def _encode(a):
    return base64.b64encode(np.ascontiguousarray(a, dtype='<i2').tobytes()).decode()


def _rot(v, th):      # plan coordinates, counter-clockwise
    c, s = math.cos(th), math.sin(th); return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def _leaf_specs():
    """-> list of (name, (x0, x1, y0, y1) leaf box, pivot, theta_dir (+1 ccw / -1 cw), parent index or None, kind)."""
    out = []
    for name, box, hinge, side, kind in LEAVES:
        if kind != 'bifold':
            x0, x1, y0, y1 = box
            if side in ('-y', '+y'):
                face = y0 if side == '-y' else y1; hx = x1 if hinge == 'x1' else x0
                leaf_dir = -1 if hinge == 'x1' else 1                      # leaf runs from the hinge towards -x / +x
                want = -1 if side == '-y' else 1                           # direction to swing into
                th = 1 if leaf_dir * want > 0 else -1                      # (-1,0)->(0,-1) is ccw; (1,0)->(0,-1) is cw
                out.append((name, box, (hx, face), th, None, kind))
            else:
                face = x1 if side == '+x' else x0; hy = y0 if hinge == 'y0' else y1
                leaf_dir = 1 if hinge == 'y0' else -1
                want = 1 if side == '+x' else -1
                th = -1 if leaf_dir * want > 0 else 1                      # (0,1)->(1,0) is cw
                out.append((name, box, (face, hy), th, None, kind))
        else:
            (a0, a1), (b0, b1), y0, y1 = box
            face = y1 if side == '+y' else y0
            if hinge == 'x0':
                H, J, th = (a0, face), ((a1 + b0) / 2, face), (1 if side == '+y' else -1)
            else:
                H, J, th = (a1, face), ((a0 + b1) / 2, face), (-1 if side == '+y' else 1)
            i = len(out)
            out.append((name, (a0, a1, y0, y1), H, th, None, kind))
            out.append((name + ' (2)', (b0, b1, y0, y1), J, -th, i, kind))
    return out


def _footprints(specs, k, theta):
    """Leaf rectangles (4 corners each) of bi-fold/hinged door k (and its chained leaf) opened by |theta|."""
    name, box, P, th, parent, kind = specs[k]
    x0, x1, y0, y1 = box
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    out = [[(P[0] + q[0], P[1] + q[1]) for q in (_rot((c[0] - P[0], c[1] - P[1]), th * theta) for c in corners)]]
    for j, s in enumerate(specs):
        if s[4] == k:
            _, b2, J, th2, _, _ = s
            Jn = _rot((J[0] - P[0], J[1] - P[1]), th * theta); Jn = (P[0] + Jn[0], P[1] + Jn[1])
            c2 = [(b2[0], b2[2]), (b2[1], b2[2]), (b2[1], b2[3]), (b2[0], b2[3])]
            out.append([(Jn[0] + q[0], Jn[1] + q[1]) for q in (_rot((c[0] - J[0], c[1] - J[1]), th2 * theta) for c in c2)])
    return out


def _clear_angle(specs, k, occ, X0, Y0, CELL):
    """Largest opening (radians, up to the target) at which the leaf misses everything standing in the room."""
    name, box, P, th, parent, kind = specs[k]
    target = TARGET[kind]; best = math.radians(18)
    for deg in range(20, int(math.degrees(target)) + 1, 2):      # the first 20° stays in the doorway
        t = math.radians(deg); hit = False
        for poly in _footprints(specs, k, t):
            # sample the leaf's centre plane, leaving out the 120 mm at the hinge (frame and wall are there)
            a, b, c, d = poly
            for u in np.linspace(0.0, 1.0, 40):
                for v in (0.3, 0.7):
                    x = a[0] + (b[0] - a[0]) * u + (d[0] - a[0]) * v; y = a[1] + (b[1] - a[1]) * u + (d[1] - a[1]) * v
                    if math.hypot(x - P[0], y - P[1]) < 120: continue
                    cx, cy = int((x - X0) / CELL), int((y - Y0) / CELL)
                    if 0 <= cy < occ.shape[0] and 0 <= cx < occ.shape[1] and occ[cy, cx]: hit = True; break
                if hit: break
            if hit: break
        if hit: break
        best = t
    return best


def apply(key, verbose=True):
    import audit
    path = '../data/plan_%s.json' % key
    d = json.load(open(path))
    if key == '0': _show_flat(d)
    # undo an earlier run, so the split starts from the plain layer
    old = d.get('doors') or []
    old_win = [i for i, x in enumerate(old) if x.get('kind') == 'window' or x.get('name', '').startswith('Service yard')]
    for ch in d['chunks']:
        if not ch.get('synth'): ch.pop('door', None)
    d['doors'] = []
    specs = _leaf_specs()
    occ = audit.occupancy(key, all_modes=True)
    angles = {}
    for k, s in enumerate(specs):
        if s[4] is not None: continue
        if s[0] != 'Household shelter': angles[k] = _clear_angle(specs, k, occ, audit.X0, audit.Y0, audit.CELL); continue
        # what swings into the foyer is the concealed panel (800 wide) if there is one, else the steel door; neither may count as its own obstacle
        o2 = occ.copy(); C = audit.CELL
        o2[int((6600 - audit.Y0) / C):int((7500 - audit.Y0) / C), int((1650 - audit.X0) / C):int((2115 - audit.X0) / C)] = False
        sp = specs[:k] + [(s[0], (2058, 2088, 6652, 7448), JIB, s[3], None, s[5])] if any(ch['layer'] == 'Shelter_Jib_Door' for ch in d['chunks']) else specs
        angles[k] = _clear_angle(sp, k, o2, audit.X0, audit.Y0, C)
    # pull every leaf's triangles (and handles on it) out of the Doors chunks
    out = []; pieces = {}
    for ch in d['chunks']:
        if ch['layer'] != 'Doors' or ch.get('v'):
            out.append(ch); continue
        a = _decode(ch); keep = np.ones(len(a), bool)
        x, y, z = a[:, :, 0], a[:, :, 2], a[:, :, 1]
        for k, (name, (x0, x1, y0, y1), P, th, parent, kind) in enumerate(specs):
            px, py = (110, 3) if x1 - x0 < y1 - y0 else (3, 110)             # handles stand off both faces of the leaf, whichever way it runs
            m = ((x.min(1) >= x0 - px) & (x.max(1) <= x1 + px) & (y.min(1) >= y0 - py) & (y.max(1) <= y1 + py) & (z.max(1) <= (2092 if name == 'Main door' else 2078)) & (z.min(1) >= 5)) & keep
            if name in ('Main door', 'Household shelter'): m &= ~np.char.startswith(ch['mat'], 'Door_Frame')
            if not m.any(): continue
            pieces.setdefault((k, ch['mat']), []).append(a[m]); keep &= ~m
        if keep.any():
            ch = dict(ch); ch['b64'] = _encode(a[keep]); ch['n'] = int(keep.sum() * 3); out.append(ch)
    for k, s in enumerate(specs):
        name, box, P, th, parent, kind = s
        a = angles[parent] if parent is not None else angles[k]
        door = {'name': name, 'p': [round(P[0], 1), round(P[1], 1)], 'a': round(-th * a, 4)}     # three.js turns the other way
        if parent is not None: door['parent'] = parent
        d['doors'].append(door)
        for (kk, mat), arrs in sorted(pieces.items()):
            if kk != k: continue
            arr = np.concatenate(arrs)
            out.append({'layer': 'Doors', 'v': 0, 'mat': mat, 'n': int(len(arr) * 3), 'b64': _encode(arr), 'door': k})
    for dd in d['doors']: dd.setdefault('kind', 'door')
    jib = [ch for ch in out if ch['layer'] == 'Shelter_Jib_Door']            # the panel that hides the shelter door opens together with it
    if jib:
        si = next(i for i, x in enumerate(d['doors']) if x['name'] == 'Household shelter')
        d['doors'].append({'name': 'Household shelter panel', 'kind': 'door', 'p': list(JIB), 'a': d['doors'][si]['a'], 'parent': si, 'link': -1})
        for ch in jib: ch['door'] = len(d['doors']) - 1
    true_windows(dict(d, chunks=out))
    if key == '0':                                         # room doors and their frames are an HDB optional item: own layer
        for ch in out:
            if ch['layer'] == 'Doors' and not (ch.get('door') is not None and d['doors'][ch['door']]['name'] in ('Main door', 'Household shelter')) and (ch.get('door') is not None or ch['mat'].startswith('Door_')) and ch['mat'] != 'Door_Frame_White': ch['layer'] = 'Tour_Flat_Doors'
        for ch in [ch for ch in out if ch['layer'] == 'Doors' and ch['mat'] == 'Brushed_Steel' and ch.get('door') is None]:
            a = _decode(ch); m = a[:, :, 0].min(1) > 7000                # handles left over on the room doors
            if m.any():
                out.append(dict(ch, layer='Tour_Flat_Doors', b64=_encode(a[m]), n=int(m.sum() * 3))); ch['b64'] = _encode(a[~m]); ch['n'] = int((~m).sum() * 3)
        for dd in d['doors']:
            if dd['name'] not in ('Main door', 'Household shelter'): dd['layer'] = 'Tour_Flat_Doors'
    # kitchen pocket door (closed kitchen plans): the shut leaf slides 930 mm into the pocket; the separate
    # "in the pocket" copy is no longer needed
    out = [ch for ch in out if ch['layer'] != 'Kitchen_Door_Open']
    out = _kitchen_glass(d, out, key)
    out = _curtains(d, out)
    if any(ch['layer'] == 'Yard_Bay_Door_B' for ch in out):          # Plan D: sliding panels of the mattress bay
        i = len(d['doors'])
        d['doors'].append({'name': 'Mattress cupboard', 'kind': 'door', 'p': [0, 0], 'a': 0, 'slide': [-745, 0], 'layer': 'Yard_Bay_Door_B'})
        d['doors'].append({'name': 'Mattress cupboard panel', 'kind': 'door', 'p': [0, 0], 'a': 0, 'slide': [-375, 0], 'parent': i})
        for ch in out:
            if ch['layer'] == 'Yard_Bay_Door_B': ch['door'] = i
            elif ch['layer'] == 'Yard_Bay_Door_A': ch['door'] = i + 1
    run = {'a': [635, 0], 'h': [635, 0], 'b': [-975, 0], 'c': [0, -890], 'g': [0, -890]}.get(key)
    if run and any(ch['layer'] == 'Partitions_Study_Door' for ch in out):     # study: sliding door; where two panels pass each other a tap on either moves the first one behind the second
        i = len(d['doors']); d['doors'].append({'name': 'Study', 'kind': 'door', 'p': [0, 0], 'a': 0, 'slide': run, 'layer': 'Partitions_Study_Door'})
        two = any(ch['layer'] == 'Partitions_Study_Door_B' for ch in out)
        if two: d['doors'].append({'name': 'Study panel', 'kind': 'door', 'p': [0, 0], 'a': 0, 'slide': [0, 0], 'parent': i})
        for ch in out:
            if ch['layer'] == 'Partitions_Study_Door': ch['door'] = i
            elif ch['layer'] == 'Partitions_Study_Door_B': ch['door'] = i + 1
    if any(ch['layer'] == 'Partitions_Maid_Door' for ch in out):              # Plan G: the hidden door in the fluted wall, hinged at the television end
        i = len(d['doors']); d['doors'].append({'name': 'Maid room', 'kind': 'door', 'p': [2108, 3456], 'a': round(math.radians(92), 4), 'layer': 'Partitions_Maid_Door'})
        for ch in out:
            if ch['layer'] == 'Partitions_Maid_Door': ch['door'] = i
    if any(ch['layer'] == 'Larder_Doors' for ch in out):                      # Plan J: the larder's two lower doors, one behind the other on the same hinge line
        import plan_j
        i = len(d['doors']); d['doors'].append({'name': 'Appliance cupboard', 'kind': 'door', 'p': [7261, 6954], 'a': round(-math.radians(98), 4), 'layer': 'Larder_Doors'})
        for ch in out:
            if ch['layer'] == 'Larder_Doors': ch['door'] = i
    for lay in ('Kitchen_Arch_Door', 'Kitchen_Plain_Door'):                   # Plan K: the kitchen door in either finish, swings into the kitchen against its end wall
        ad = [ch for ch in out if ch['layer'] == lay]
        if ad:
            i = len(d['doors'])
            d['doors'].append({'name': 'Kitchen', 'kind': 'door', 'p': [4026, 6755], 'a': round(-math.radians(88), 4), 'layer': lay})
            for ch in ad: ch['door'] = i
    for lay in ('Kitchen_Arch_Windows', 'Kitchen_Plain_Windows'):             # and its panels over the half wall: six leaves folding over the counter, stacked at the yard end
        aw = [ch for ch in out if ch['layer'] == lay]
        if not aw: continue
        import plan_k as PK
        w = (PK.FOLD_X1 - PK.FOLD_X0) / float(PK.FOLD_N); (yd, yk) = PK.FOLD_Y; root = len(d['doors'])
        for k in range(PK.FOLD_N):                                            # pins sit on the faces that meet, so the leaves close flat on each other
            e = {'name': 'Kitchen folding panels' if k == 0 else 'Kitchen folding leaf', 'kind': 'door', 'p': [round(PK.FOLD_X1 - k * w, 1), yk if k % 2 == 0 else yd],
                 'a': round(math.radians(88) * (1 if k % 2 == 0 else -1), 4), 'layer': lay}
            if k: e['parent'] = root; e['link'] = root + k - 1
            d['doors'].append(e)
        out = [ch for ch in out if ch['layer'] != lay]
        for ch in aw:
            a = _decode(ch); lf = np.clip(((PK.FOLD_X1 - a[:, :, 0].mean(1)) / w).astype(int), 0, PK.FOLD_N - 1)
            for k in range(PK.FOLD_N):
                m = lf == k
                if m.any(): out.append(dict(ch, b64=_encode(a[m]), n=int(m.sum() * 3), door=root + k))
    kd = [ch for ch in out if ch['layer'] == 'Kitchen_Door_Closed']
    if kd:
        i = len(d['doors'])
        d['doors'].append({'name': 'Kitchen', 'kind': 'door', 'p': [0, 0], 'a': 0, 'slide': [930, 0], 'layer': 'Kitchen_Door_Closed'})
        for ch in kd: ch['door'] = i
    if any(ch.get('synth') for ch in out):        # windows were split by an earlier run: keep them, renumbered after the doors
        base = len(d['doors']); remap = {o: base + j for j, o in enumerate(old_win)}
        for o in old_win:
            e = dict(old[o])
            for key in ('parent', 'link'):
                if e.get(key) is not None and e[key] >= 0: e[key] = remap[e[key]]
            d['doors'].append(e)
        for ch in out:
            if ch.get('synth') and ch.get('door') is not None: ch['door'] = remap[ch['door']]
        d['chunks'] = out
        open(path, 'w').write(json.dumps(d, separators=(',', ':')))
        return d['doors']
    if key != '0': out = _close_small_windows(d, out)      # the bare unit keeps its original windows
    out, wins = _windows(out)
    for k, v in NEW_MATS.items(): d['mats'].setdefault(k, v)
    for (entry, parts) in wins:
        if entry['room'] == 'Service yard door':   # the model's single leaf is replaced by the bi-fold
            _yard_door(d, out); continue
        i = len(d['doors']); d['doors'].append(entry)
        for mat, arr in sorted(parts.items()):
            out.append({'layer': 'Windows', 'v': 0, 'mat': mat, 'n': int(len(arr) * 3), 'b64': _encode(arr), 'door': i, 'synth': True})
    d['chunks'] = out
    open(path, 'w').write(json.dumps(d, separators=(',', ':')))
    if verbose:
        print('plan', key.upper(), ', '.join('%s %d°' % (specs[k][0], round(math.degrees(angles[k]))) for k in angles))
    return d['doors']


if __name__ == '__main__':
    for k in (sys.argv[1:] or list('abcdefgh')): apply(k)
