"""Light samples, room by room. The bake leaves a grid of samples (400 mm) that the app blends between; samples inside a wall, outside a
window or in the next room leaked into the blend and showed as pale or dark bands on plain walls. Here every sample is given a room (rooms
end at walls, windows and closed doors), the light is smoothed within its own room only, and samples that belong to no room (inside a
wall, outside) take over the light of the nearest room on the side they are seen from.
    python3 probes_rooms.py [a b ...]       reads the untouched samples kept under 'raw' in data/lm/plan_<k>.json, so it can be run again"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
DOORS = [((7499, 3850), (8500, 3850)), ((8700, 3850), (9700, 3850)), ((8850, 5050), (9850, 5050)), ((10200, 4000), (10200, 4900)), ((11365, 5050), (12365, 5050)), ((1720, 6650), (1720, 7450)), ((2040, 8420), (3250, 8420)), ((7880, 7280), (7880, 8580)),
         ((9355, 7000), (9355, 9300))]                                   # interior doors, main and shelter door, yard door, the yard's window


FLAT = [(0, 1020), (5550, 1020), (5550, 0), (14600, 0), (14600, 5250), (13410, 5250), (13410, 6950), (9410, 6950), (9410, 9550), (3740, 9550), (3740, 8600), (1850, 8600), (1850, 8900), (0, 8900)]


def indoors(x, y):
    c = False
    for (xa, ya), (xb, yb) in zip(FLAT, FLAT[1:] + FLAT[:1]):
        if (ya > y) != (yb > y) and x < (xb - xa) * (y - ya) / (yb - ya) + xa: c = not c
    return c


def walls(key):
    """Every wall as segments on the floor plan at 400 mm (under the sills, so windows count as wall), the plan's own partitions and the doors."""
    import core, mesh, export
    export.build_plan('plan_' + key); out = [tuple(map(tuple, s)) for s in DOORS]
    for cap in core.CAPTURE:
        if (cap['layer'] or 'Walls_and_Beams') != 'Walls_and_Beams': continue
        for (_c, o, holes) in cap['faces']:
            if min(q[2] for q in o) > 400 or max(q[2] for q in o) < 400: continue
            for t in mesh.triangulate(o, holes):
                e = [(p[0] + (q[0] - p[0]) * (400 - p[2]) / (q[2] - p[2]), -p[1] - (q[1] - p[1]) * (400 - p[2]) / (q[2] - p[2])) for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if (p[2] - 400) * (q[2] - 400) < 0]
                if len(e) == 2 and math.dist(*e) > 5: out.append((e[0], e[1]))
    for it in export.build_plan.items:
        if not (it['layer'].startswith('Partitions') or (it['name'].startswith('Kitchen_Front_Wall') and it['layer'] == 'Kitchen')): continue
        for bs in it['boxes'].values():
            for b in bs:
                if b[4] < 300 and b[5] > 2000: out += [((b[0], b[2]), (b[1], b[3])), ((b[0], b[3]), (b[1], b[2]))]
    return np.array(out, float)


def crossed(W, p, q):
    a, b = W[:, 0], W[:, 1]; side = lambda o, d, c: (d[..., 0] - o[..., 0]) * (c[..., 1] - o[..., 1]) - (d[..., 1] - o[..., 1]) * (c[..., 0] - o[..., 0])
    p, q = np.array(p, float)[None], np.array(q, float)[None]
    return bool(((side(p, q, a) * side(p, q, b) <= 0) & (side(a, b, p) * side(a, b, q) <= 0)).any())


def rooms(W, g):
    nx, ny, st = g['nx'], g['ny'], g['step']; at = lambda i, j: (g['x0'] + i * st + 0.7, g['y0'] + j * st + 0.7); lab = -np.ones((ny, nx), int); n = 0
    a, b = W[:, 0], W[:, 1]; d = b - a; L = np.maximum((d ** 2).sum(1), 1)
    def gap(p): t = np.clip(((np.array(p)[None] - a) * d).sum(1) / L, 0, 1); return np.hypot(*(a + t[:, None] * d - np.array(p)[None]).T).min()
    free = np.array([[gap(at(i, j)) > 60 for i in range(nx)] for j in range(ny)])
    link = lambda i, j, k, l: not crossed(W, at(i, j), at(k, l))
    for j in range(ny):
        for i in range(nx):
            if lab[j, i] >= 0 or not free[j, i]: continue
            todo = [(i, j)]; lab[j, i] = n
            while todo:
                x, y = todo.pop()
                for (u, v) in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= u < nx and 0 <= v < ny and lab[v, u] < 0 and free[v, u] and link(x, y, u, v): lab[v, u] = n; todo.append((u, v))
            n += 1
    out = {lab[j, i] for j in range(ny) for i in range(nx) if not indoors(*at(i, j))}                       # a patch that reaches past the outer walls is outdoors
    for r in range(n):
        q = np.argwhere(lab == r)
        if r in out or len(q) < 3 or (np.ptp(q, axis=0) < 1).any(): lab[lab == r] = -1          # outdoors, or a stray row inside a thick wall
    return lab


def clean(pv, lab, sigma=1.15):
    """pv[z][y][x][side][rgb], linear. Smooth within each room, then fill the rest from the nearest room."""
    nz, ny, nx = pv.shape[:3]; out = pv.copy(); used = [r for r in np.unique(lab) if r >= 0]
    for r in used:
        room = lab == r
        for z in range(nz):
            # samples that ended up inside a cupboard are nearly black: they count for little next to their neighbours
            lum = pv[z].mean((2, 3)); mid = np.array([[np.median(lum[max(0, j - 3):j + 4, max(0, i - 3):i + 4][room[max(0, j - 3):j + 4, max(0, i - 3):i + 4]]) if room[j, i] else 1.0 for i in range(nx)] for j in range(ny)])
            m = room * np.clip(lum / np.maximum(0.75 * mid, 1e-6), 0.02, 1.0) ** 2; w = np.maximum(ndimage.gaussian_filter(m, sigma, mode='constant'), 1e-6)
            for s in range(6):
                for c in range(3): f = ndimage.gaussian_filter(pv[z, :, :, s, c] * m, sigma, mode='constant') / w; out[z][:, :, s, c][lab == r] = f[lab == r]
    YY, XX = np.mgrid[0:ny, 0:nx]; inside = np.argwhere(lab >= 0); src = out.copy()
    # sides 0..3: light on a surface facing +x, -x, +y, -y. Such a surface has its room in front of it, so look for the room that way first.
    way = [(1, 0), (-1, 0), (0, 1), (0, -1), None, None]
    for (j, i) in np.argwhere(lab < 0):
        d = inside - np.array([j, i])[None]; dist = np.hypot(d[:, 0], d[:, 1]).astype(float)
        for s in range(6):
            k = dist.copy()
            if way[s] is not None: ahead = d[:, 1] * way[s][0] + d[:, 0] * way[s][1]; k = k + np.where(ahead >= 0, 0.0, 2.5) - 0.2 * np.clip(ahead, 0, 2)
            near = np.argsort(k)[:3]; near = near[k[near] < k[near[0]] + 0.5]; q = inside[near]; out[:, j, i, s] = src[:, q[:, 0], q[:, 1], s].mean(1)
    return out


def run(key):
    f = os.path.join(HERE, '..', 'data', 'lm', 'plan_%s.json' % key); d = json.load(open(f)); g = d['probes']; g.setdefault('raw', g['b64'])
    a = np.frombuffer(base64.b64decode(g['raw']), np.uint8).reshape(len(g['z']), g['ny'], g['nx'], 6, 3); lab = rooms(walls(key), g)
    lin = clean((a / 255.0) ** 2, lab); g['b64'] = base64.b64encode(np.clip(np.round(np.sqrt(lin) * 255), 0, 255).astype(np.uint8).tobytes()).decode()
    json.dump(d, open(f, 'w'), separators=(',', ':')); print('plan', key, 'rooms', len([r for r in np.unique(lab) if r >= 0])); return lab


if __name__ == '__main__':
    for k in sys.argv[1:] or list('0abcdefghijk'):
        lab = run(k)
        if len(sys.argv) == 2: print('\n'.join(''.join('.' if v < 0 else chr(65 + v % 26) for v in r) for r in lab))
