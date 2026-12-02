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
            p = [(a[t + k * 3], a[t + k * 3 + 1], a[t + k * 3 + 2]) for k in range(3)]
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


def side_free(occ, b, side, step=150):
    """Smallest free distance outward from one side of a box, sampled along that side (ignoring 120 mm at each end)."""
    x0, x1, y0, y1 = b[:4]
    vals = []
    if side in ('-x', '+x'):
        x = x0 - 13 if side == '-x' else x1 + 13; d = -1 if side == '-x' else 1
        for y in np.arange(y0 + 120, y1 - 119, step): vals.append(ray_free(occ, x, y, d, 0))
    else:
        y = y0 - 13 if side == '-y' else y1 + 13; d = -1 if side == '-y' else 1
        for x in np.arange(x0 + 120, x1 - 119, step): vals.append(ray_free(occ, x, y, 0, d))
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
        for side in ('-x', '+x', '-y', '+y'):
            chairs = [b for (n, lay, b) in items if ('Chair' in n or 'Bench' in n) and 'Dining' in n]
            f = side_free(occ, tb, side)
            if f < 900 and f > 60: out.append(('dining', '%s, %s side: %d mm from table edge to wall/furniture (aim 900)' % (tn, side, f), tn, side, f))
    # beds: 600 mm on any long side that is not against a wall
    for (bn, bb) in [(n, b) for (n, b) in find('Bed') if not any(s in n for s in ('Painting', 'Bedside', 'Bedroom', 'Wall_Bed', 'Headboard')) or n.startswith(('Bedroom', 'Master')) and n.endswith('Bed')]:
        if any(s in bn for s in ('Painting', 'Bedside', 'Rug', 'Lamp', 'Nook')): continue
        occ = occ_without(bn, 'Bedside', 'Rug', 'Bench', 'Pendant')
        long_x = (bb[1] - bb[0]) < (bb[3] - bb[2])          # long sides face +-x
        for side in (('-x', '+x') if long_x else ('-y', '+y')):
            f = side_free(occ, bb, side)
            if 40 < f < 600: out.append(('bed', '%s, %s side: %d mm free (aim 600)' % (bn, side, f), bn, side, f))
    return out


if __name__ == '__main__':
    keys = sys.argv[1:] or list('abcdefg')
    for k in keys:
        res = audit(k)
        print('== Plan %s: %d finding(s)' % (k.upper(), len(res)))
        for r in res: print('  -', r[1])
