import numpy as np
import math
import json, base64, struct, sys, importlib, math
import core, mesh, planlib, joinery
import views_common as VC
EMISSIVE = {'Light_Panel_Bright', 'Paper_Shade_Washi', 'Cove_Wash_Warm', 'Cove_Wash_Soft', 'LED_Strip_Warm_3000K', 'Cove_Light_Warm', 'Light_Diffuser_Opal', 'Onyx_Backlit_Honey', 'Halo_Arch_Near', 'Halo_Arch_Far', 'Halo_Panel_Near', 'Halo_Panel_Far'}

import re as _re
_MAP = [
    (r'^CMP (\d) · ', r'Compare \1 – '), (r'^NIGHT · ', 'Night – '), (r'^SERVICES · Network', 'Services – network'), (r'^SERVICES · Power points \+ aircon trunking', 'Services – power points and aircon trunking'),
    (r'^OPEN kitchen', 'Open kitchen'), (r'^Kitchen \(closed\)', 'Closed kitchen'),
    (r'^D1 Bedroom 3 study – ', 'Bedroom 3 D1 – '), (r'^D2 Bedroom 3 – ', 'Bedroom 3 D2 – '),
    (r'Option ([AB]) ', r'option \1, '), (r'\bDOWN\b', 'down'), (r'\bFOLDED\b', 'folded'),
]
_KEEP = ('TV', 'D1', 'D2')
_SIMPLE = {'Bedroom 2 – kids floor bed': 'Bedroom 2 – kids bed', 'Bedroom 3 D1 – desks facing window': 'Bedroom 3 – desks only', 'Bedroom 3 D1 – from window side': 'Bedroom 3 – desks only, from window', 'Bedroom 3 D2 – desks with wall bed folded': 'Bedroom 3 – desks, wall bed up', 'Bedroom 3 D2 – wall bed down': 'Bedroom 3 – wall bed down', 'Bedroom 3 D2 – wall bed down from door': 'Bedroom 3 – wall bed down, from door', 'Bedroom 3 D2 – wall bed folded': 'Bedroom 3 – wall bed up', 'Bedroom 3 – as study (2 standing desks)': 'Bedroom 3 – study desks', 'Bedroom 3 – option A, queen bed': 'Bedroom 3 – queen bed', 'Bedroom 3 – option B, two standing desks': 'Bedroom 3 – standing desks', 'Bedroom 3 – queen bed and painting': 'Bedroom 3 – bed and painting', 'Closed kitchen – door shut': 'Closed kitchen – from dining', 'Kitchen – door shut': 'Kitchen – from dining', 'Compare 1 – living from dining side': 'Compare 1 – living from dining', 'Compare 3 – hall towards kitchen': 'Compare 3 – hall to kitchen', 'Compare 4 – hall from the foyer': 'Compare 4 – hall from entrance', 'Dining – coffer ceiling and fan': 'Dining – ceiling', 'Dining – false ceiling, pendant, fan': 'Dining – ceiling and lights', 'Dining – from pantry end': 'Dining – from pantry', 'Dining – table for 7 by the shelter': 'Dining – table for 7', 'Dining – table for 8 outside kitchen': 'Dining – table for 8', 'Dry pantry – mirror and robot bay': 'Dry pantry – mirror and robot vacuum', 'Entrance partition – from foyer': 'Entrance screen – from entrance', 'Entrance partition – from lounge': 'Entrance screen – from lounge', 'Foyer – shoe bench': 'Foyer – shoe bench and cabinet', 'Foyer – shoe cabinet': 'Foyer – shoe cabinet', 'Hall – corner niche towards shelter': 'Hall – corner niche', 'Hall – tall cabinets with display bay': 'Hall – tall cabinets', 'Hall – key niche by the study door': 'Hall – key niche', 'Living – TV wall and console': 'Living – TV wall', 'Living – TV wall now on the east side': 'Living – TV wall', 'Living – angled TV wall with storage behind': 'Living – angled TV wall', 'Living – lounge seating from the TV corner': 'Living – sofas from TV', 'Living – organic wave ceiling': 'Living – ceiling', 'Living – seamless marble TV wall': 'Living – marble TV wall', 'Living – sofas on the west side': 'Living – sofas', 'Living – sofas, pebble table, rug': 'Living – sofas', 'Living – wave ceiling over the seating': 'Living – ceiling', 'Lounge – backlit onyx feature wall': 'Lounge – onyx wall', 'Lounge – from living room': 'Lounge – from living', 'Lounge – pendant and dome ceiling': 'Lounge – ceiling', 'Master – bed, painting, wall lights': 'Master – bed', 'Master – organic wave mirror': 'Master – mirror', 'Night – master bedroom': 'Night – master', 'Open kitchen – counter and tall units': 'Open kitchen – counter', 'Open kitchen – glass closed (cooking)': 'Open kitchen – glass closed', 'Open kitchen – glass folded away': 'Open kitchen – glass open', 'Open kitchen – stove side top cabinets': 'Open kitchen – stove side', 'Plan (annotated)': 'Plan view', 'Services – power points and aircon trunking': 'Services – power and aircon', 'Study door – clear approach from the lounge': 'Study – door from lounge', 'Study room – option A, two standing desks': 'Study – desks', 'Study room – option B, single bedroom': 'Study – single bed', 'Study – from living through glass': 'Study – from living', 'Study – from living through half glass': 'Study – from living', 'Study – towards half-glass wall': 'Study – glass wall', 'Study – two standing desks': 'Study – desks', 'Study – wall flush with shelter cabinets, sliding door': 'Study – sliding door', 'TV corner – cabinets around and behind the TV': 'Living – TV cabinets'}
def norm_name(n):
    for a, b in _MAP: n = _re.sub(a, b, n)
    if ' – ' in n:
        head, tail = n.split(' – ', 1)
        w = tail.split(' ', 1)[0]
        if w not in _KEEP and not (len(w) > 1 and w.isupper()): tail = tail[:1].lower() + tail[1:]
        n = head + ' – ' + tail
    return _SIMPLE.get(n, n)

def _mode_key(mod, tag):
    """A view's layout tag (possibly naming only some option groups) as a full mode key."""
    if getattr(mod, 'GROUPS', None): return VC.full_key(mod.GROUPS, tag)
    return tag or list(mod.MODES.keys())[0]


def _view_json(mod, v):
    tag = v[5] if len(v) > 5 else None
    out = {'name': norm_name(v[0]), 'eye': v[1], 'target': v[2], 'fov': v[3], 'tag': v[4], 'mode': _mode_key(mod, tag) if tag else None}
    if tag and getattr(mod, 'GROUPS', None): out['sel'] = {str(k): o for k, o in VC.view_sel(mod.GROUPS, tag).items()}
    if len(v) > 6: out['openings'] = v[6]
    return out


def build_plan(modname, style='lux', only=None, ceil='wave'):
    planlib.STYLE = style; planlib.CEIL = ceil; SIG = {}
    core.CAPTURE[:] = []
    st = core.new_state(); core.run_shell(st)
    L = st['L']; LQ = st['LQ']
    c = planlib.setup(L, LQ)
    L['ITEMS'][:] = []
    mod = importlib.import_module(modname)
    mod.build(c)
    if modname != 'plan_0' and only is None and not getattr(mod, 'NO_PLANT', False):          # an olive tree in the living room, where the floor is free
        def _faces(it):
            r, p = L['item_faces'](it, st['fns']['vx_mesh'], st['fns']['vx_clusters'])
            return [[(q[0], -q[1], q[2]) for q in f[3]] for fs in list(r.values()) + list(p.values()) for f in fs]   # faces carry y negated
        _walls = [[(q[0], -q[1], q[2]) for q in o] for cap in core.CAPTURE if (cap['layer'] or 'Walls_and_Beams') == 'Walls_and_Beams' for (_rgba, o, _h) in cap['faces']]
        print('olive tree at', planlib.place_living_plant(c, L, _faces, _walls, [(v[1], v[2]) for v in getattr(mod, 'VIEWS', [])]))
    # no rugs or carpets on the floors (the rug materials still cover cushions and pillows)
    for it in L['ITEMS']:
        it['prisms'] = [p for p in it['prisms'] if not (p[4] in ('rug1', 'rug2') and p[3] <= 15)]
    M = L['MATS']
    chunks = {}   # (layer, matname, kind) -> list of floats; kind: '' fixed, 'i' inside a cabinet, 'f' a front that moves, 'c' what moves with it inside, 's' the joints round it
    mats = {}
    leaves = []; ranges = {}       # the fronts, and which vertices of the 'f' and 'c' chunks belong to which: key -> [[leaf, start, count], ...]
    def add(layer, rgba, faces, kind='', lf=None):
        key = (layer, rgba[0], kind)
        mats[rgba[0]] = list(rgba[1:])
        arr = chunks.setdefault(key, []); n0 = len(arr) // 3
        for (outer, holes) in faces:
            for (A, Bp, C) in mesh.triangulate(outer, holes):
                for p in (A, Bp, C): arr.extend((p[0], p[2], -p[1]))
        if lf is not None and len(arr) // 3 > n0: ranges.setdefault(key, []).append([lf, n0, len(arr) // 3 - n0])
    for cap in (core.CAPTURE if only is None else []):
        lay = cap['layer'] or 'Walls_and_Beams'
        if cap['name'] == 'Beams_Highlight' or cap['name'] == 'Structural_Highlight': continue
        byrgba = {}
        fm = getattr(mod, 'FLOOR_MATS', {})
        for (rgba, o, h) in cap['faces']: byrgba.setdefault(fm.get(rgba[0], rgba), []).append((o, h))
        for rgba, fs in byrgba.items(): add(lay, rgba, fs)
    boxes = []
    for idx, it in enumerate(L['ITEMS']):
        r, p = L['item_faces'](it, st['fns']['vx_mesh'], st['fns']['vx_clusters'])
        SIG[idx] = hash(repr((sorted((m, repr(fs)) for m, fs in r.items()), sorted((m, repr(fs)) for m, fs in p.items()), [(q['boxes'], q['prisms']) for q in joinery.parts(it)[1:]])))
        var = 'v' if (only is not None or (VARIABLE is not None and idx in VARIABLE)) else ''
        if only is None and CVAR is not None and idx in CVAR: var = 'c'
        if only is not None and idx not in only: continue
        for m, fs in list(r.items()) + list(p.items()):
            if m not in M: raise KeyError(m)
            add(it['layer'] + ('|' + var if var else ''), M[m], [(f[3], f[4]) for f in fs])
        lay = it['layer'] + ('|' + var if var else '')
        if 'inner' in it:
            for m, fs in joinery.faces(L, it['inner']).items(): add(lay, M[m], fs, 'i')
        local = {}
        for lf in it.get('leaves', []):
            k = local[id(lf)] = len(leaves); leaves.append(dict(lf['pose'], item=idx, name=it['name'], layer=it['layer'], front=lf['front'], within=[local[id(w)] for w in lf['within']]))
            for m, fs in joinery.faces(L, lf).items(): add(lay, M[m], fs, 'f', k)
            for m, fs in joinery.faces(L, lf['inner']).items(): add(lay, M[m], fs, 'c', k)
            for m, fs in joinery.faces(L, lf['seal']).items(): add(lay, M[m], fs, 's', k)
            for m, bs in lf['boxes'].items():
                for b in bs: boxes.append((it['name'], b, it['layer']))
        for m, bs in it['boxes'].items():
            if m in ('glass', 'fglass', 'led', 'cove', 'lightw', 'rug1', 'rug2'): continue
            for b in bs: boxes.append((it['name'], b, it['layer']))
    build_plan.sig = SIG; build_plan.items = L['ITEMS']; build_plan.leaves = leaves; build_plan.ranges = ranges
    return chunks, mats, boxes, mod
def pano_points(mod, items):
    """Walk-through points: each room label, nudged to a spot with clear floor around it (default layout option)."""
    modes = getattr(mod, 'MODES', {}); hide = set(list(modes.values())[0]['hide']) if modes else set()
    skip = {'Ceiling', 'False_Ceiling', 'Lighting', 'Curtains', 'Aircon_Trunking', 'Power_Points', 'Network', 'Ceiling_Wood', 'Windows', 'Walls_and_Beams', 'Decor', 'Doors'}
    obs = []
    for it in items:
        if it['layer'] in hide or it['layer'] in skip or it['layer'].startswith(('Curtains_', 'Win_')): continue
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
        if not xs or min(zs) > 1700 or max(zs) < 150: continue
        obs.append((min(xs), max(xs), min(ys), max(ys)))
    for it in items:          # hanging lamps at head height
        if it['layer'] != 'Lighting' and not _re.search('Pendant|Lamp', it['name']): continue
        for bs in it['boxes'].values(): obs += [tuple(b[:4]) for b in bs if b[4] < 1950 and b[5] > 1250]
        for (ax, pts, a0, a1, m) in it['prisms']:
            q = [(u, v, z) for (u, v) in pts for z in (a0, a1)] if ax == 2 else list(pts[0]) + list(pts[1]) if ax == 3 else [q for r in pts[0] for q in r] if ax == 4 else []
            if q and min(v[2] for v in q) < 1950 and max(v[2] for v in q) > 1250: obs.append((min(v[0] for v in q), max(v[0] for v in q), min(v[1] for v in q), max(v[1] for v in q)))
    def clear(x, y):
        d = 1e9
        for (x0, x1, y0, y1) in obs:
            dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1); d = min(d, (dx * dx + dy * dy) ** 0.5)
        return d
    def cut(h):
        """The walls as line segments on the floor plan, cut at one height."""
        out = []
        for cap in core.CAPTURE:
            if (cap['layer'] or 'Walls_and_Beams') != 'Walls_and_Beams': continue
            for (_rgba, o, holes) in cap['faces']:
                if min(q[2] for q in o) > h or max(q[2] for q in o) < h: continue
                for tri in mesh.triangulate(o, holes):
                    e = [(p[0] + (q[0] - p[0]) * (h - p[2]) / (q[2] - p[2]), -p[1] - (q[1] - p[1]) * (h - p[2]) / (q[2] - p[2])) for p, q in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])) if (p[2] - h) * (q[2] - h) < 0]          # the captured faces carry y negated
                    if len(e) == 2: out.append(e)
        return out
    walls = cut(400); heads = cut(2400)          # low down the doorways are gaps; up at the beams they are closed, so a spot never wanders into the next room
    for it in items:
        if it['layer'] in hide or not _re.search('Partition|Wall', it['name']): continue
        for bs in it['boxes'].values():
            for b in bs:
                if b[4] < 300 and b[5] > 2000: walls += [((b[0], b[2]), (b[1], b[3])), ((b[0], b[3]), (b[1], b[2]))]
    side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    def seen(x0, y0, x1, y1):
        """No wall between the label and the spot: the walk-through must stay in the room it is named after."""
        p, q = (x0, y0), (x1, y1)
        return not any(side(p, q, a) * side(p, q, b) <= 0 and side(a, b, p) * side(a, b, q) <= 0 for (a, b) in walls + heads)
    def room(x, y):
        """Free space around a spot: to the furniture, and to the walls."""
        d = clear(x, y)
        for (a, b) in walls:
            ux, uy = b[0] - a[0], b[1] - a[1]; L = ux * ux + uy * uy or 1.0; t = max(0.0, min(1.0, ((x - a[0]) * ux + (y - a[1]) * uy) / L)); d = min(d, math.hypot(a[0] + t * ux - x, a[1] + t * uy - y))
        return d
    out = []
    for (name, x, y) in list(mod.LABELS) + [('Bedroom corridor', 8700, 4450), ('Master bedroom entrance', 11600, 4450)]:
        ring = lambda r0, r1: [c for c in ((x + r * math.cos(k * math.pi / 8), y + r * math.sin(k * math.pi / 8)) for r in range(r0, r1, 100) for k in range(16)) if seen(x, y, *c)]
        near = [(x, y)] + ring(100, 700); far = ring(700, 1500) if clear(x, y) < 1 and not _re.match('(Study|Study room|Maid room)$', name) else []          # the label sits on a cabinet or a table: stand beside it (small rooms: stay inside)
        good = next((g for g in ([c for c in cs if room(*c) >= gap] for (gap, cs) in ((330, near), (330, far), (240, near), (160, near))) if g), None)
        best = good[0] if good else max(near, key=lambda c: round(room(*c)))
        out.append([name, round(best[0]), round(best[1])])
    return out

VARIABLE = None
CVAR = None
CEILS = ['plain']
FAMILIES = ['japandi', 'scandi', 'midcentury', 'industrial', 'classic']
def _one_face(q):
    """Light painted on a ceiling or wall is a stack of paper-thin slabs, added to what lies behind them. Keep one face of each:
    the second face would add the light twice, and the thin edges drew a bright line between one slab and the next."""
    t = np.array(q, dtype=float).reshape(-1, 3, 3); e = np.ptp(t, axis=1); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    keep = ~((e > 0) & (e <= 1.5)).any(1) & (np.abs(n).sum(1) > 0) & ((n * (1.0, 1.0, 1.0)).sum(1) > 0)
    return [int(v) for v in t[keep].reshape(-1)]
def pack(chunks, mats, mod):
    out = []
    ntri = 0
    for (layer, mname, kind), arr in sorted(chunks.items()):
        q = [int(round(v)) for v in arr]
        if mname.startswith('Cove_Glow'): q = _one_face(q)
        ntri += len(q) // 9
        var = {'|v': 1, '|c': 2}.get(layer[-2:], 0); layer = layer[:-2] if var else layer
        ch = {'layer': layer, 'v': var, 'mat': mname, 'n': len(q) // 3, 'b64': base64.b64encode(struct.pack('<%dh' % len(q), *q)).decode()}
        if kind in ('i', 'c'): ch['in'] = 1                                               # drawn only while something in this layer is open
        if kind == 's': ch['shut'] = 1                                                    # only there while its front is shut
        if kind in ('f', 'c', 's'): ch['leafs'] = build_plan.ranges[(layer + {1: '|v', 2: '|c'}.get(var, ''), mname, kind)]
        out.append(ch)
    M = {}
    for k, v in mats.items(): M[k] = {'c': v[:3], 'a': v[3] / 255.0, 'e': k in EMISSIVE}
    return {'chunks': out, 'mats': M, 'leaves': [dict(l, room=joinery.room(mod.__name__, (l['front'][0][0] + l['front'][1][0]) / 2.0, (l['front'][0][1] + l['front'][1][1]) / 2.0, l['name'])) for l in build_plan.leaves]}, ntri
def cam_check(views, boxes, mod):
    bad = []
    for v in views:
        e = v[1]
        if e[2] > 5000: continue
        hid = set(mod.MODES[_mode_key(mod, v[5] if len(v) > 5 else None)]['hide'])
        for nm, b, lay in boxes:
            if lay in hid: continue
            if b[0] - 120 < e[0] < b[1] + 120 and b[2] - 120 < e[1] < b[3] + 120 and b[4] - 120 < e[2] < b[5] + 120:
                bad.append((v[0], nm, b)); break
    return bad
if __name__ == '__main__':
    modname = sys.argv[1]
    import os
    if len(sys.argv) > 2:      # test mode: full model in one furniture family -> /tmp/st_<family>_<plan>.json
        chunks, mats, boxes, mod = build_plan(modname, sys.argv[2], ceil=(sys.argv[3] if len(sys.argv) > 3 else 'wave')); data, ntri = pack(chunks, mats, mod)
        data['views'] = [_view_json(mod, v) for v in mod.VIEWS]; data['modes'] = mod.MODES
        open('/tmp/st_%s_%s.json' % (sys.argv[3] if len(sys.argv) > 3 else sys.argv[2], modname), 'w').write(json.dumps(data)); sys.exit()
    fams = [f for f in FAMILIES if os.path.exists('style_%s.py' % f)]
    build_plan(modname); base = dict(build_plan.sig); sigs = {}
    for f in fams: build_plan(modname, f); sigs[f] = dict(build_plan.sig)
    VARIABLE = set(i for f in fams for i in base if sigs[f].get(i) != base[i])
    for f in fams:
        chunks, mats, boxes, mod = build_plan(modname, f, only=VARIABLE); fd, nt = pack(chunks, mats, mod)
        open('%s.%s.json' % (modname, f), 'w').write(json.dumps(fd, separators=(',', ':'))); print(' family', f, 'triangles', nt)
    import glob
    import importlib
    # a plan with its own flat ceiling (NO_CEIL_VARIANTS) offers no alternative false-ceiling designs
    ceils = [] if getattr(importlib.import_module(modname), 'NO_CEIL_VARIANTS', False) else list(CEILS); csig = {}
    for cn in ceils: build_plan(modname, ceil=cn); csig[cn] = dict(build_plan.sig)
    cvar = set(i for cn in ceils for i in base if csig[cn].get(i) != base[i])
    for cn in ceils:
        chunks, mats, boxes, mod = build_plan(modname, only=cvar, ceil=cn); fd, nt = pack(chunks, mats, mod)
        open('%s.ceil_%s.json' % (modname, cn), 'w').write(json.dumps(fd, separators=(',', ':'))); print(' ceiling', cn, 'triangles', nt)
    CVAR = cvar
    chunks, mats, boxes, mod = build_plan(modname)
    data, ntri = pack(chunks, mats, mod)
    print('triangles', ntri, 'chunks', len(data['chunks']))
    bad = cam_check(mod.VIEWS, boxes, mod)
    for b in bad: print('CAMERA CLASH', b)
    data['views'] = [_view_json(mod, v) for v in mod.VIEWS]
    data['modeLabel'] = getattr(mod, 'MODE_LABEL', 'Layout option'); data['labels'] = mod.LABELS; data['dims'] = mod.DIMS; data['info'] = mod.INFO; data['modes'] = mod.MODES; data['groups'] = getattr(mod, 'MODE_GROUPS', None); data['kdoors'] = getattr(mod, 'KITCHEN_DOORS', None); data['hideDefault'] = []; data['families'] = fams; data['ceils'] = ceils
    data['pano'] = pano_points(mod, build_plan.items)
    s = json.dumps(data, separators=(',', ':'))
    open(modname + '.json', 'w').write(s)
    print('json MB', len(s) / 1e6)
