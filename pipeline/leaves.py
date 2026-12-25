"""How far every cabinet door and drawer can open. Reads what joinery.py recorded for each front in data/plan_<k>.json, opens it step by step
against everything standing in the room, and stores the result where the app needs it:

  leaves[i] = {k: 'door'|'drawer'|'flap'|'slide', n: what it is, r: room, l: layer, b: the front's box [x0, x1, y0, y1, z0, z1],
               p, a (door: pivot [x, y] and angle, radians about the vertical as three.js turns) | s (drawer, slide: [dx, dy] when open) |
               p, ax, a (flap: pivot [x, y, z], level axis [x, y] and angle),
               lim: {layer: how far it opens (0..1) while that layer is shown}, w: [the doors it sits behind], st: [stack, place from the top]}

    python3 leaves.py [a b ...]     after export.py and doors.py (build.py does it); prints every front that opens less than half way"""
import base64, json, math, sys
import numpy as np

CELL = 25.0; X0, Y0 = -300.0, -300.0; NX, NY, NZ = 620, 420, 112
SKIP = ('Ceiling', 'False_Ceiling', 'Lighting', 'LED_Strips', 'Ceiling_Wood', 'Curtains', 'Win_', 'Aircon_Trunking', 'Power_Points', 'Network', 'Floor', 'Bath_Tank_Ceiling', 'Corridor_Star', 'Kitchen_Glass_Head')


def _tris(ch): return np.frombuffer(base64.b64decode(ch['b64']), dtype=np.int16).reshape(-1, 3, 3).astype(np.float32)[:, :, [0, 2, 1]]          # -> x, y, z


def _cells(P):
    i = np.floor((P - np.array([X0, Y0, 0.0])) / CELL).astype(np.int64); ok = ((i >= 0) & (i < np.array([NX, NY, NZ]))).all(-1); return i[..., 0] * NY * NZ + i[..., 1] * NZ + i[..., 2], ok


def _raster(T):
    """Every cell a set of triangles passes through."""
    if not len(T): return np.zeros(0, np.int64)
    e = np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 0], axis=1)); e = np.maximum(e, np.linalg.norm(T[:, 2] - T[:, 1], axis=1)); n = np.ceil(e / (CELL * .7)).astype(int).clip(1, 700); out = []
    for k in np.unique(n):
        t = T[n == k]; u, v = np.meshgrid(np.arange(k + 1) / k, np.arange(k + 1) / k); m = u + v <= 1 + 1e-6; u, v = u[m], v[m]
        for a in range(0, len(t), max(1, 400000 // len(u))):
            q = t[a:a + max(1, 400000 // len(u))]; P = q[:, None, 0] + (q[:, None, 1] - q[:, None, 0]) * u[None, :, None] + (q[:, None, 2] - q[:, None, 0]) * v[None, :, None]; c, ok = _cells(P); out.append(np.unique(c[ok]))
    return np.unique(np.concatenate(out))


def apply(key, verbose=True):
    path = '../data/plan_%s.json' % key; d = json.load(open(path)); raw = d.get('leaves') or []
    if not raw or 'k' in raw[0]: return
    lays = sorted({ch['layer'] for ch in d['chunks'] if not ch['layer'].startswith(SKIP)}); grid = np.zeros((NX * NY * NZ,), np.uint64); assert len(lays) < 64; bit = {l: np.uint64(1 << i) for i, l in enumerate(lays)}
    # the insides of cabinets are not in the way of anything outside; neither are room doors, which open too
    who = np.full(len(grid), -1, np.int32); names = [l['layer'] for l in raw]                                    # the other fronts, shut: which one is in a cell
    for ch in d['chunks']:
        if ch['layer'] not in bit or ch.get('in') or ch.get('shut') or ch.get('v') == 2 or (ch.get('door') is not None and not ch['layer'].startswith('Partitions')): continue
        T = _tris(ch)
        if 'leafs' in ch:
            for (i, a, n) in ch['leafs']: who[_raster(T[a // 3:(a + n) // 3])] = i
        else: grid[_raster(T)] |= bit[ch['layer']]
    modes = d.get('modes') or {}; first = next(iter(modes.values()))['hide'] if modes else []
    default = {l for l in lays if l not in first and l not in ('Bath_Tank', 'Heater_Instant', 'Yard_Tank', 'Yard_Tank_North', 'Shower_Screen_Clear', 'Shower_Screen_Low_Wall')}
    def limits(l, pose, me):
        """The first step at which the moving front meets something, for each layer: {layer: fraction}. pose(f) -> points of the front, opened to f."""
        (ax, ay), (bx, by), z0, z1, N = l['front']; got = {}; steps = 24
        for q in range(1, steps + 1):
            P = pose(q / float(steps)); far = (P[:, 0] - ax) * N[0] + (P[:, 1] - ay) * N[1] > 42                                                                     # clear of its own row of fronts
            c, ok = _cells(P[far]); c = c[ok]; hit = np.bitwise_or.reduce(grid[c]) if len(c) else np.uint64(0)
            for j in set(np.unique(who[c]).tolist()) - {-1, me}: hit |= bit[names[j]]
            for lay, b in bit.items():
                if lay not in got and hit & b: got[lay] = max(0.0, (q - 1) / float(steps) - .02)
            if len(got) == len(bit): break
        return got
    fixed = {l for l in lays if not any(l in m['hide'] for m in modes.values()) and l in default}; out = []; short = []
    for i, l in enumerate(raw):
        (ax, ay), (bx, by), z0, z1, N = l['front']; w = math.hypot(bx - ax, by - ay); U = ((bx - ax) / w, (by - ay) / w); k = l['kind']
        a = np.arange(32, max(33, w - 30), 24.0); z = np.arange(z0 + 26, max(z0 + 27, z1 - 20), 40.0); A, Z = [q.ravel() for q in np.meshgrid(a, z)]; F = np.stack([ax + U[0] * A, ay + U[1] * A, Z], 1); Nn = np.array([N[0], N[1], 0.0])
        e = {'k': k, 'n': l['label'], 'r': l['room'], 'l': l['layer'], 'b': [round(v) for v in (min(ax, bx), max(ax, bx), min(ay, by), max(ay, by), z0, z1)]}
        if k in ('drawer', 'slide'):
            s = np.array([l['s'][0], l['s'][1], 0.0]); e['s'] = [round(float(v), 1) for v in l['s']]; lim = limits(l, lambda f: F + s * f + Nn * 6, i) if k == 'drawer' else {}
        elif k == 'flap':
            p = np.array(l['p']); kx, ky = l['axis']; ang = math.radians(l['ang']); h = F[:, 2] - p[2]
            e.update(p=[round(v, 1) for v in l['p']], ax=[kx, ky], a=round(ang, 4)); lim = limits(l, lambda f: np.stack([F[:, 0] + N[0] * np.sin(ang * f) * h, F[:, 1] + N[1] * np.sin(ang * f) * h, p[2] + np.cos(ang * f) * h], 1), i)
        else:
            best = None
            for (p, sgn) in l['hinges']:
                ang = math.radians(l['ang']); R = (F[:, 0] - p[0]) * U[0] + (F[:, 1] - p[1]) * U[1]
                def turn(f, p=p, R=R, sgn=sgn):
                    t = sgn * ang * f; c, s_ = math.cos(t), math.sin(t); dx, dy = R * U[0], R * U[1]; return np.stack([p[0] + dx * c - dy * s_ + N[0] * 4, p[1] + dx * s_ + dy * c + N[1] * 4, F[:, 2]], 1)
                g = limits(l, turn, i); score = min([v for q, v in g.items() if q in default] or [1.0]) + .01 * min(g.values() or [1.0])
                if best is None or score > best[0] + .03: best = (score, p, sgn, g, ang)
            _, p, sgn, lim, ang = best; e.update(p=[round(v, 1) for v in p], a=round(-sgn * ang, 4))                                                                      # three.js turns the other way
        lim = {q: round(v, 2) for q, v in lim.items()}
        if lim: e['lim'] = lim
        if l['within']: e['w'] = l['within']
        out.append(e); near = (default if l['layer'] in default else fixed) | {l['layer']}; f = min([v for q, v in lim.items() if q in near] or [1.0])
        if f < .5: short.append('%3d%%  %-9s %-16s %-60s %s' % (100 * f, l['label'], l['room'], l['name'][:60], e['b']) + '  <- ' + ', '.join(q for q, v in lim.items() if v <= f + .01 and q in near))
    stacks = {}
    for i, (l, e) in enumerate(zip(raw, out)):
        if e['k'] == 'drawer': stacks.setdefault((l['item'], e['l'], round((e['b'][0] + e['b'][1]) / 30), round((e['b'][2] + e['b'][3]) / 30), bool(l['within'])), []).append(i)
    for n, (_, ids) in enumerate(sorted(stacks.items(), key=lambda kv: kv[1][0])):
        if len(ids) > 1:
            for place, i in enumerate(sorted(ids, key=lambda i: -out[i]['b'][5])): out[i]['st'] = [n, place]
    import glob
    for p2 in glob.glob('../data/plan_%s.*.json' % key):                                       # furniture styles bring bedside tables of their own; nothing stands in front of those
        v = json.load(open(p2))
        if v.get('leaves') and 'k' not in v['leaves'][0]:
            v['leaves'] = [{'k': 'drawer', 'n': l['label'], 'r': l['room'], 'l': l['layer'], 'b': [round(q) for q in (*sorted((l['front'][0][0], l['front'][1][0])), *sorted((l['front'][0][1], l['front'][1][1])), l['front'][2], l['front'][3])], 's': [round(float(q), 1) for q in l['s']]} for l in v['leaves']]
            open(p2, 'w').write(json.dumps(v, separators=(',', ':')))
    d['leaves'] = out; open(path, 'w').write(json.dumps(d, separators=(',', ':')))
    if verbose:
        print('plan', key.upper(), len(out), 'fronts;', len(short), 'open less than half way')
        for s in short: print('   ', s)


if __name__ == '__main__':
    for k in sys.argv[1:] or list('abcdefghijk'): apply(k)
