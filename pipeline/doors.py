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
    ('Bedroom 3', (7552, 8447, 3830, 3870), 'x1', '-y', 'hinged'),
    ('Bedroom 2', (8753, 9647, 3830, 3870), 'x0', '-y', 'hinged'),
    ('Master', (10180, 10220, 4053, 4847), 'y0', '+x', 'hinged'),
    ('Common bath', ((8903, 9348), (9352, 9797), 5030, 5070), 'x0', '+y', 'bifold'),
    ('Ensuite', ((11866, 12312), (11418, 11864), 5030, 5070), 'x1', '+y', 'bifold'),
]
TARGET = {'hinged': math.radians(90), 'bifold': math.radians(80)}

# Openable windows (casements open out by 70°, the bathroom windows are top-hung and tilt out 30°).
# (room, pane box x0, x1, y0, y1, z0, z1, hinge side, outward side, has its own sash frame in the model)
#   south windows: the glass is drawn straight into the fixed frame, so each opening pane gets a slim black sash frame
#   and a handle here; the yard casements and the bathroom windows already have sashes.
WINDOWS = [
    ('Living – west window', (600, 1092, 1060, 1130, 1085, 1815), 'x0', '-y', False),
    ('Living – west window', (1708, 2200, 1060, 1130, 1085, 1815), 'x1', '-y', False),
    ('Living – east window', (2870, 3335, 1060, 1130, 1085, 1815), 'x0', '-y', False),
    ('Living – east window', (4465, 4930, 1060, 1130, 1085, 1815), 'x1', '-y', False),
    ('Bedroom 3', (6200, 6725, 40, 110, 1050, 1815), 'x0', '-y', False),
    ('Bedroom 3', (7375, 7900, 40, 110, 1050, 1815), 'x1', '-y', False),
    ('Bedroom 2', (9400, 9925, 40, 110, 1050, 1815), 'x0', '-y', False),
    ('Bedroom 2', (10575, 11100, 40, 110, 1050, 1815), 'x1', '-y', False),
    ('Master bedroom', (12050, 12575, 40, 110, 1050, 1815), 'x0', '-y', False),
    ('Master bedroom', (13225, 13750, 40, 110, 1050, 1815), 'x1', '-y', False),
    ('Common bath', (10172, 10668, 6875, 6925, 1652, 2098), 'top', '+y', True),
    ('Ensuite', (11792, 12288, 6875, 6925, 1652, 2098), 'top', '+y', True),
    ('Service yard', (9320, 9390, 7152, 7611, 1052, 2348), 'y0', '+x', True),
    ('Service yard', (9320, 9390, 8689, 9148, 1052, 2348), 'y1', '+x', True),
]
FRAME_MAT, HANDLE_MAT = 'Window_Frame_Aluminium_Black', 'Brushed_Steel'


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
            if side in ('-y', '+y') and not sash:
                m &= (ch['mat'] == 'Glass')
            if not m.any(): continue
            found[k].setdefault(ch['mat'], []).append(a[m]); keep &= ~m
        if keep.any():
            ch = dict(ch); ch['b64'] = _encode(a[keep]); ch['n'] = int(keep.sum() * 3); out.append(ch)
    res = []
    for k, (room, (x0, x1, y0, y1, z0, z1), hinge, side, sash) in enumerate(WINDOWS):
        parts = found[k]
        if not parts: continue
        if not sash:          # slim sash frame round the glass, and a handle on the inside at the free edge
            g = np.concatenate(parts.get('Glass', [np.zeros((0, 3, 3), np.int16)]))
            gy0, gy1 = int(g[:, :, 2].min()), int(g[:, :, 2].max())
            fy0, fy1, w = gy0 - 14, gy1 + 14, 38
            fr = [_box_tris(x0, x1, fy0, fy1, z0, z0 + w), _box_tris(x0, x1, fy0, fy1, z1 - w, z1),
                  _box_tris(x0, x0 + w, fy0, fy1, z0 + w, z1 - w), _box_tris(x1 - w, x1, fy0, fy1, z0 + w, z1 - w)]
            parts.setdefault(FRAME_MAT, []).append(np.concatenate(fr))
            hx = (x1 - 70) if hinge == 'x0' else (x0 + 50)
            parts.setdefault(HANDLE_MAT, []).append(np.concatenate([_box_tris(hx, hx + 20, fy1, fy1 + 45, 1380, 1400), _box_tris(hx, hx + 20, fy1 + 25, fy1 + 45, 1250, 1400)]))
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
        if kind == 'hinged':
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
    # undo an earlier run, so the split starts from the plain layer
    old = d.get('doors') or []
    old_win = [i for i, x in enumerate(old) if x.get('kind') == 'window']
    for ch in d['chunks']:
        if not ch.get('synth'): ch.pop('door', None)
    d['doors'] = []
    specs = _leaf_specs()
    occ = audit.occupancy(key, all_modes=True)
    angles = {}
    for k, s in enumerate(specs):
        if s[4] is None: angles[k] = _clear_angle(specs, k, occ, audit.X0, audit.Y0, audit.CELL)
    # pull every leaf's triangles (and handles on it) out of the Doors chunks
    out = []; pieces = {}
    for ch in d['chunks']:
        if ch['layer'] != 'Doors' or ch.get('v'):
            out.append(ch); continue
        a = _decode(ch); keep = np.ones(len(a), bool)
        x, y, z = a[:, :, 0], a[:, :, 2], a[:, :, 1]
        for k, (name, (x0, x1, y0, y1), P, th, parent, kind) in enumerate(specs):
            m = ((x.min(1) >= x0 - 3) & (x.max(1) <= x1 + 3) & (y.min(1) >= y0 - 110) & (y.max(1) <= y1 + 110) & (z.max(1) <= 2074) & (z.min(1) >= 5)) & keep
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
    if any(ch.get('synth') for ch in out):        # windows were split by an earlier run: keep them, renumbered after the doors
        base = len(d['doors']); remap = {o: base + j for j, o in enumerate(old_win)}
        d['doors'] += [old[o] for o in old_win]
        for ch in out:
            if ch.get('synth'): ch['door'] = remap[ch['door']]
        d['chunks'] = out
        open(path, 'w').write(json.dumps(d, separators=(',', ':')))
        return d['doors']
    out, wins = _windows(out)
    for (entry, parts) in wins:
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
