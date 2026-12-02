"""Interior clearance audit of every plan (default layout option), using the rules of thumb from the
interior-design-expert skill:
  sofa to coffee table 450-500 mm, 900 mm behind dining chairs, 600 mm beside beds,
  main walkways 900-1200 mm, between furniture 600-900 mm, 450 mm only as a squeeze point.
Walls come from the built plan data (data/plan_<k>.json), furniture from the model's items (boxes and shapes).

    python3 audit.py [a b ...]      -> prints findings per plan
"""
import sys, json, base64, array, math
import numpy as np
from scipy import ndimage
import export

CELL = 25                    # grid cell in mm
X0, Y0, W, H = -200, -200, 15200, 10000
NX, NY = W // CELL, H // CELL
SKIP_LAYERS = {'Ceiling', 'False_Ceiling', 'Lighting', 'Curtains', 'Aircon_Trunking', 'Power_Points', 'Ceiling_Wood', 'Windows', 'Decor', 'LED_Strips', 'Aircon'}


def bbox(it):
    xs, ys, zs = [], [], []
    for bs in it['boxes'].values():
        for b in bs: xs += [b[0], b[1]]; ys += [b[2], b[3]]; zs += [b[4], b[5]]
    for (ax, pts, a0, a1, m) in it['prisms']:
        if ax == 2:
            for (u, v) in pts: xs.append(u); ys.append(v)
            zs += [a0, a1]
        elif ax == 3:
            for q in pts[0] + pts[1]: xs.append(q[0]); ys.append(q[1]); zs.append(q[2])
        elif ax == 4:
            for r in pts[0]:
                for q in r: xs.append(q[0]); ys.append(q[1]); zs.append(q[2])
    if not xs: return None
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def walls_grid(key):
    """Occupancy of walls, partitions, fixed kitchen walls and sanitary fittings at 300-1500 mm height."""
    d = json.load(open('../data/plan_%s.json' % key))
    modes = d.get('modes', {}); first = list(modes.values())[0] if modes else {'hide': []}
    hide = set(first.get('hide', []))
    g = np.zeros((NY, NX), bool)
    for ch in d['chunks']:
        lay = ch.get('layer', '')
        if lay in hide or lay not in ('Walls_and_Beams', 'Partitions', 'Kitchen', 'Kitchen_Closed', 'Kitchen_Open', 'Sanitary', 'Toilet_Pipe_Boxups', 'Fixtures', 'Kitchen_Glass_Closed', 'Kitchen_Door_Closed'):
            continue
        a = array.array('h'); a.frombytes(base64.b64decode(ch['b64']))
        for t in range(0, len(a), 9):
            p = [(a[t + k * 3], a[t + k * 3 + 2], a[t + k * 3 + 1]) for k in range(3)]     # three.js (x, height, plan y) -> (x, y, z)
            zs = [q[2] for q in p]
            if max(zs) < 300 or min(zs) > 1500: continue
            for i in range(3):
                (x1, y1, _), (x2, y2, _) = p[i], p[(i + 1) % 3]
                n = int(max(abs(x2 - x1), abs(y2 - y1)) / (CELL / 2)) + 1
                for s in range(n + 1):
                    x = x1 + (x2 - x1) * s / n; y = y1 + (y2 - y1) * s / n
                    cx, cy = int((x - X0) / CELL), int((y - Y0) / CELL)
                    if 0 <= cx < NX and 0 <= cy < NY: g[cy, cx] = True
    return g


def furniture(modname):
    ch, mats, boxes, mod = export.build_plan(modname)
    modes = getattr(mod, 'MODES', {}); hide = set(list(modes.values())[0]['hide']) if modes else set()
    out = []
    for it in export.build_plan.items:
        if it['layer'] in hide or it['layer'] in SKIP_LAYERS: continue
        b = bbox(it)
        if b: out.append((it['name'], it['layer'], b))
    return out, mod


def gap(a, b):
    dx = max(a[0] - b[1], b[0] - a[1], 0); dy = max(a[2] - b[3], b[2] - a[3], 0)
    return math.hypot(dx, dy)


def ray_free(occ, x, y, dx, dy, maxd=2500):
    """Free distance from (x, y) in direction (dx, dy) until the first occupied cell."""
    for s in range(0, maxd, CELL // 2):
        cx, cy = int((x + dx * s - X0) / CELL), int((y + dy * s - Y0) / CELL)
        if not (0 <= cx < NX and 0 <= cy < NY) or occ[cy, cx]: return s
    return maxd


def side_free(occ, b, side, step=150, end=120):
    """Smallest free distance outward from one side of a box, sampled along that side (ignoring `end` mm at each end)."""
    x0, x1, y0, y1 = b[:4]
    vals = []
    if side in ('-x', '+x'):
        x = x0 - 13 if side == '-x' else x1 + 13; d = -1 if side == '-x' else 1
        for y in np.arange(y0 + end, y1 - end + 1, step): vals.append(ray_free(occ, x, y, d, 0))
    else:
        y = y0 - 13 if side == '-y' else y1 + 13; d = -1 if side == '-y' else 1
        for x in np.arange(x0 + end, x1 - end + 1, step): vals.append(ray_free(occ, x, y, 0, d))
    vals.sort()
    return vals[len(vals) // 4] if vals else 0      # lower quartile: robust to a lamp or a chair leg


def audit(key):
    walls = walls_grid(key)
    items, mod = furniture('plan_' + key)
    def occ_without(*skip):
        g = walls.copy()
        for (n, lay, b) in items:
            if any(s in n for s in skip) or b[4] > 1200 or b[5] < 150 or 'Rug' in n or 'Mattress' in n and 'laid' in n: continue
            cx0, cx1 = int((b[0] - X0) / CELL), int((b[1] - X0) / CELL); cy0, cy1 = int((b[2] - Y0) / CELL), int((b[3] - Y0) / CELL)
            g[max(0, cy0):cy1 + 1, max(0, cx0):cx1 + 1] = True
        return g
    find = lambda *pats: [(n, b) for (n, lay, b) in items if all(p in n for p in pats)]
    out = []
    # sofa to coffee table
    for (tn, tb) in find('Coffee_Table'):
        sofas = [(n, b) for (n, b) in find('Sofa') if gap(b, tb) < 1500] + [(n, b) for (n, b) in find('Loveseat') if gap(b, tb) < 1500]
        for (sn, sb) in sofas:
            g = gap(sb, tb)
            if g < 400 or g > 600: out.append(('sofa-table', '%s to %s: %d mm (aim 450-500)' % (sn, tn, g), sn, tn, g))
    # dining chairs: 900 mm behind them from the table edge
    for (tn, tb) in [(n, b) for (n, b) in find('Dining') if 'Table' in n and 'Place' not in n]:
        occ = occ_without('Dining', 'Chair', 'Pendant', 'Bench')
        seats = [b for (n, lay, b) in items if ('Chair' in n or 'Bench' in n) and 'Dining' in n]
        for side in ('-x', '+x', '-y', '+y'):
            # the 900 mm push-back applies where people sit: skip a side (e.g. a table end) with no chairs beyond it
            beyond = {'-x': lambda b: b[0] < tb[0] - 100, '+x': lambda b: b[1] > tb[1] + 100, '-y': lambda b: b[2] < tb[2] - 100, '+y': lambda b: b[3] > tb[3] + 100}[side]
            if not any(beyond(b) for b in seats): continue
            f = side_free(occ, tb, side)
            if f < 900 and f > 60: out.append(('dining', '%s, %s side: %d mm from table edge to wall/furniture (aim 900)' % (tn, side, f), tn, side, f))
    # beds: 600 mm on any long side that is not against a wall
    for (bn, bb) in [(n, b) for (n, b) in find('Bed') if not any(s in n for s in ('Painting', 'Bedside', 'Bedroom', 'Wall_Bed', 'Headboard')) or n.startswith(('Bedroom', 'Master')) and n.endswith('Bed')]:
        if any(s in bn for s in ('Painting', 'Bedside', 'Rug', 'Lamp', 'Nook')): continue
        occ = occ_without(bn, 'Bedside', 'Rug', 'Bench', 'Pendant')
        long_x = (bb[1] - bb[0]) < (bb[3] - bb[2])          # long sides face +-x
        for side in (('-x', '+x') if long_x else ('-y', '+y')):
            f = side_free(occ, bb, side, end=450)      # the 450 mm at the head is the bedside-table zone
            if 40 < f < 600: out.append(('bed', '%s, %s side: %d mm free (aim 600)' % (bn, side, f), bn, side, f))
    return out


if __name__ == '__main__':
    keys = sys.argv[1:] or list('abcdefgh')
    for k in keys:
        res = audit(k)
        print('== Plan %s: %d finding(s)' % (k.upper(), len(res)))
        for r in res: print('  -', r[1])


def occupancy(key, all_modes=False):
    """Everything standing on the floor between 150 and 1200 mm high, rasterised from the built model (filled footprints).
    all_modes: every layout option at once (default: the first option only)."""
    d = json.load(open('../data/plan_%s.json' % key))
    modes = d.get('modes', {}); first = list(modes.values())[0] if modes else {'hide': []}
    hide = set() if all_modes else set(first.get('hide', []))
    skip = {'Floor', 'Ceiling', 'False_Ceiling', 'Ceiling_Wood', 'Curtains', 'Decor', 'Power_Points', 'Aircon_Trunking', 'LED_Strips', 'Windows', 'Aircon', 'Doors'}
    g = np.zeros((NY, NX), bool)
    for ch in d['chunks']:
        lay = ch.get('layer', '')
        if lay in hide or lay in skip: continue
        a = np.frombuffer(base64.b64decode(ch['b64']), dtype=np.int16).astype(np.float32).reshape(-1, 3, 3)
        zmin, zmax = a[:, :, 1].min(1), a[:, :, 1].max(1)          # stored as three.js (x, height, plan y)
        a = a[(zmax >= 150) & (zmin <= 1200)]
        for t in a:
            xs = (t[:, 0] - X0) / CELL; ys = (t[:, 2] - Y0) / CELL
            c0, c1 = int(max(0, xs.min())), int(min(NX - 1, xs.max() + 1)); r0, r1 = int(max(0, ys.min())), int(min(NY - 1, ys.max() + 1))
            if c1 < c0 or r1 < r0: continue
            area = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0])
            if abs(area) >= 0.5 and ((c1 - c0) <= 1 or (r1 - r0) <= 1): g[r0:r1 + 1, c0:c1 + 1] = True; continue
            if abs(area) < 0.5:          # vertical face: a line in plan – but only where the face is 150-1200 mm high
                zs = t[:, 1]
                n = int(max(xs.max() - xs.min(), ys.max() - ys.min()) * 2) + 2
                for i in range(n + 1):
                    for j in range(n + 1 - i):
                        w0, w1 = i / n, j / n; w2 = 1 - w0 - w1
                        z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
                        if 150 <= z <= 1200:
                            x = w0 * xs[0] + w1 * xs[1] + w2 * xs[2]; y = w0 * ys[0] + w1 * ys[1] + w2 * ys[2]
                            g[min(NY - 1, max(0, int(y))), min(NX - 1, max(0, int(x)))] = True
                continue
            yy, xx = np.mgrid[r0:r1 + 1, c0:c1 + 1] + 0.5
            def e(i, j): return (xs[j] - xs[i]) * (yy - ys[i]) - (ys[j] - ys[i]) * (xx - xs[i])
            e0, e1, e2 = e(0, 1), e(1, 2), e(2, 0)
            inside = ((e0 >= 0) & (e1 >= 0) & (e2 >= 0)) | ((e0 <= 0) & (e1 <= 0) & (e2 <= 0))
            g[r0:r1 + 1, c0:c1 + 1] |= inside
    return g


_INSIDE = {}
def _inside(key):
    """Cells inside the flat (any closed area that has a room label in it)."""
    if key not in _INSIDE:
        lab, names = zones(key); _INSIDE[key] = ndimage.binary_dilation(np.isin(lab, list(names)), iterations=3)
    return _INSIDE[key]


def _nudge(p, dist, key):
    inside = _inside(key)
    r, c = int((p[1] - Y0) / CELL), int((p[0] - X0) / CELL); R = 1800 // CELL
    r0, c0 = max(0, r - R), max(0, c - R)
    win = dist[r0:r + R + 1, c0:c + R + 1]; ins = inside[r0:r + R + 1, c0:c + R + 1]
    yy, xx = np.mgrid[0:win.shape[0], 0:win.shape[1]]; d2 = (yy + r0 - r) ** 2 + (xx + c0 - c) ** 2
    for need in (500, 450, 300):
        ok = (win >= need) & ins
        if ok.any(): i, j = np.unravel_index(np.argmin(np.where(ok, d2, 1e12)), win.shape); break
    else: i, j = np.unravel_index(np.argmax(np.where(ins, win, -1)), win.shape)
    return (X0 + (c0 + j + .5) * CELL, Y0 + (r0 + i + .5) * CELL)


def routes(key):
    """Narrowest clear width (mm) along the best route between room points, walls and furniture (150-1200 mm high) in the way."""
    occ = occupancy(key)
    dist = ndimage.distance_transform_edt(~occ) * CELL            # mm to the nearest obstacle
    pts = {n: (x, y) for (n, x, y) in json.load(open('../data/plan_%s.json' % key))['pano']}
    def cell(p): return (int((p[1] - Y0) / CELL), int((p[0] - X0) / CELL))
    def best(a, b):
        lo, hi = 0, 1600
        while hi - lo > 25:
            w = (lo + hi) // 2
            lab, _ = ndimage.label(dist >= w / 2)
            ca, cb = cell(a), cell(b)
            if lab[ca] and lab[ca] == lab[cb]: lo = w
            else: hi = w
        return lo
    # move each point to standing room: the nearest spot inside the flat within 1.2 m with 450 mm free all round
    # (a 900 mm circle – so a point inside a seating group moves to the open floor beside it), else 300 mm
    for n, p in list(pts.items()): pts[n] = _nudge(p, dist, key)
    pairs = [('Foyer', 'Living'), ('Foyer', 'Kitchen'), ('Living', 'Dining'), ('Dining', 'Kitchen'), ('Living', 'Bedroom corridor'),
             ('Bedroom corridor', 'Master bedroom'), ('Bedroom corridor', 'Bedroom 2 (kids)'), ('Bedroom corridor', 'Bedroom 3'), ('Kitchen', 'Service yard')]
    out = []
    for a, b in pairs:
        ka = next((k for k in pts if k.startswith(a)), None); kb = next((k for k in pts if k.startswith(b)), None)
        if ka and kb: out.append((ka, kb, best(pts[ka], pts[kb])))
    return out


def bottleneck(key, a, b):
    """Where the best route from point a to point b is narrowest: (width mm, x, y, nearby things)."""
    from collections import deque
    occ = occupancy(key); dist = ndimage.distance_transform_edt(~occ) * CELL
    pts = {n: (x, y) for (n, x, y) in json.load(open('../data/plan_%s.json' % key))['pano']}
    w = None
    for (ka, kb, ww) in routes(key):
        if ka.startswith(a) and kb.startswith(b): w = ww; pa, pb = ka, kb
    def nud(p):
        q = _nudge(p, dist, key); return (int((q[1] - Y0) / CELL), int((q[0] - X0) / CELL))
    s, t = nud(pts[pa]), nud(pts[pb])
    m = dist >= w / 2
    prev = {s: None}; q = deque([s])
    while q:
        u = q.popleft()
        if u == t: break
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v = (u[0] + dr, u[1] + dc)
            if 0 <= v[0] < NY and 0 <= v[1] < NX and m[v] and v not in prev: prev[v] = u; q.append(v)
    path = []; u = t
    while u is not None and u in prev: path.append(u); u = prev[u]
    r, c = min(path, key=lambda p: dist[p])
    x, y = X0 + (c + .5) * CELL, Y0 + (r + .5) * CELL
    items, mod = furniture('plan_' + key)
    near = sorted([(gap(bb, (x, x, y, y)), n) for (n, lay, bb) in items if bb[4] < 1200 and bb[5] > 150 and 'Rug' not in n])[:3]
    return w, round(x), round(y), [(n, round(g)) for g, n in near]


# ---------------------------------------------------------------- lighting (interior-design-expert: layered light)
# Assumed output of typical warm-white LED fittings; room estimate by the lumen method:
#   E = lumens x utilisation 0.5 x maintenance 0.8 / floor area   (cove light is indirect: half counts)
LUMENS = {'downlight': 550, 'ceiling': 1800, 'fan': 1500, 'cove_per_m': 450, 'pendant_per_m': 1200, 'floor_lamp': 800,
          'desk_lamp': 450, 'sconce': 300, 'reading': 300, 'led_task_per_m': 400, 'led_accent_per_m': 150}


def _poly_len(pts):
    n = len(pts); return sum(math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n))


def _flat(o, acc):
    if isinstance(o, (list, tuple)) and o and isinstance(o[0], (int, float)): acc.append(o)
    elif isinstance(o, (list, tuple)):
        for q in o: _flat(q, acc)
    return acc


def light_sources(modname):
    """[(kind, layer: ambient / task / accent, lumens, x, y, item name)] from the model (default layout option)."""
    ch, mats, boxes, mod = export.build_plan(modname)
    hide = set(list(mod.MODES.values())[0]['hide']) if getattr(mod, 'MODES', None) else set()
    out = []
    for it in export.build_plan.items:
        if it['layer'] in hide: continue
        n = it['name']; lamp_bits = []
        for (ax, pts, a0, a1, m) in it['prisms']:
            if m not in ('lightw', 'cove'): continue
            if ax != 2:
                if m == 'lightw': lamp_bits += _flat(pts, [])
                continue
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys); r = (max(xs) - min(xs)) / 2
            if m == 'cove': out.append(('cove', 'ambient', LUMENS['cove_per_m'] * _poly_len(pts) / 1000.0 * 0.5, cx, cy, n))
            elif 'Fan' in n: out.append(('fan light', 'ambient', LUMENS['fan'], cx, cy, n))
            elif a0 > 2500 and r < 80: out.append(('downlight', 'ambient', LUMENS['downlight'], cx, cy, n))
            elif a0 > 2500 and 'Dimmable' in n: out.append(('small ceiling light', 'ambient', 800, cx, cy, n))
            elif a0 > 2500: out.append(('ceiling light', 'ambient', LUMENS['ceiling'], cx, cy, n))
            elif 'Floor_Lamp' in n: out.append(('floor lamp', 'task', LUMENS['floor_lamp'], cx, cy, n))
            elif 'Reading' in n: out.append(('reading light', 'task', LUMENS['reading'], cx, cy, n))
            else: out.append(('bedside / table lamp', 'task', LUMENS['sconce'], cx, cy, n))
        if lamp_bits:     # tube lamps (desk lamps): one per cluster of pieces
            seen = []
            for q in lamp_bits:
                if all(math.hypot(q[0] - s[0], q[1] - s[1]) > 400 for s in seen): seen.append(q)
            for q in seen: out.append(('desk lamp', 'task', LUMENS['desk_lamp'], q[0], q[1], n))
        for m, bs in it['boxes'].items():
            for b in bs:
                cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2; L = max(b[1] - b[0], b[3] - b[2]) / 1000.0
                if m == 'lightw' and 'Pendant' in n: out.append(('pendant', 'task', LUMENS['pendant_per_m'] * L, cx, cy, n))
                elif m == 'lightw' and b[4] > 2500: out.append(('ceiling light', 'ambient', LUMENS['ceiling'], cx, cy, n))
                elif m == 'led':
                    task = 'Kitchen_LED' in n or 'Under_Wall' in n
                    out.append(('LED strip', 'task' if task else 'accent', LUMENS['led_task_per_m' if task else 'led_accent_per_m'] * L, cx, cy, n))
                elif m in ('cove', 'onyx'): out.append(('backlight', 'accent', LUMENS['led_accent_per_m'] * L, cx, cy, n))
    return out, mod


def zones(key):
    """Rooms as closed areas (walls, partitions, closed doors), named by the room labels inside them."""
    d = json.load(open('../data/plan_%s.json' % key))
    g = np.zeros((NY, NX), bool)          # walls only (floor area counts what furniture stands on too)
    for ch in d['chunks']:
        if ch['layer'] not in ('Walls_and_Beams', 'Partitions', 'Doors', 'Kitchen_Door_Closed', 'Kitchen_Glass_Closed', 'Windows', 'Toilet_Pipe_Boxups') and ch['mat'] != 'Wall_Paint_White': continue
        a = np.frombuffer(base64.b64decode(ch['b64']), dtype=np.int16).reshape(-1, 3, 3)
        a = a[(a[:, :, 1].max(1) > 300) & (a[:, :, 1].min(1) < 1500)]
        for t in a:
            xs = (t[:, 0] - X0) / CELL; ys = (t[:, 2] - Y0) / CELL
            g[int(max(0, ys.min())):int(ys.max()) + 2, int(max(0, xs.min())):int(xs.max()) + 2] = True
    lab, n = ndimage.label(~ndimage.binary_dilation(g, iterations=2))
    names = {}
    for (nm, x, y) in d['labels']:
        r, c = int((y - Y0) / CELL), int((x - X0) / CELL); k = lab[r, c]
        if not k:
            win = lab[max(0, r - 40):r + 40, max(0, c - 40):c + 40]; rr, cc = np.nonzero(win)
            if len(rr): j = np.argmin((rr + max(0, r - 40) - r) ** 2 + (cc + max(0, c - 40) - c) ** 2); k = win[rr[j], cc[j]]
        if k: names.setdefault(k, []).append(nm)
    return lab, names


def lighting(key):
    """Per room: floor area, estimated average ambient light (lux) and which layers (ambient, task, accent) it has."""
    lab, names = zones(key)
    srcs, mod = light_sources('plan_' + key)
    rows = []
    for k, nms in names.items():
        area = (lab == k).sum() * CELL * CELL / 1e6
        def zone_of(s):
            r, c = int((s[4] - Y0) / CELL), int((s[3] - X0) / CELL)
            if not (0 <= r < NY and 0 <= c < NX): return 0
            win = lab[max(0, r - 20):r + 21, max(0, c - 20):c + 21]; v = win[win > 0]
            return np.bincount(v).argmax() if len(v) else 0
        inside = [s for s in srcs if zone_of(s) == k]
        amb = sum(s[2] for s in inside if s[1] == 'ambient')
        rows.append({'room': ' + '.join(nms), 'area': round(area, 1), 'lux': round(amb * 0.5 * 0.8 / max(area, 0.5)),
                     'layers': sorted(set(s[1] for s in inside)), 'kinds': sorted(set(s[0] for s in inside))})
    return rows
