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
    ('Helper nook', (7270, 7310, 7934, 8706), 'y0', '+x', 'hinged'),        # only in plans with the helper's yard nook
]
TARGET = {'hinged': math.radians(90), 'bifold': math.radians(80)}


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
    if d.get('doors'):
        for ch in d['chunks']: ch.pop('door', None)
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
    present = sorted(set(k for (k, _) in pieces))            # leaves this plan actually has
    index = {k: i for i, k in enumerate(present)}
    for k in present:
        name, box, P, th, parent, kind = specs[k]
        a = angles[parent] if parent is not None else angles[k]
        door = {'name': name, 'p': [round(P[0], 1), round(P[1], 1)], 'a': round(-th * a, 4)}     # three.js turns the other way
        if parent is not None: door['parent'] = index[parent]
        d['doors'].append(door)
        for (kk, mat), arrs in sorted(pieces.items()):
            if kk != k: continue
            arr = np.concatenate(arrs)
            out.append({'layer': 'Doors', 'v': 0, 'mat': mat, 'n': int(len(arr) * 3), 'b64': _encode(arr), 'door': index[k]})
    d['chunks'] = out
    open(path, 'w').write(json.dumps(d, separators=(',', ':')))
    if verbose:
        print('plan', key.upper(), ', '.join('%s %d°' % (specs[k][0], round(math.degrees(angles[k]))) for k in angles if k in index))
    return d['doors']


if __name__ == '__main__':
    for k in (sys.argv[1:] or list('abcdefgh')): apply(k)
