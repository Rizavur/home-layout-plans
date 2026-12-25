"""The home network: HDB's network points (read off the virtual tour), what each plan adds or moves, and where the fibre box, the network switch and the Wi-Fi
units go, for three set-ups: two units on shelves, a third one in the kitchen, or two units in the wall. Positions in mm; the tour gives the wall and the corner,
the last few hundred mm are an estimate. The viewer draws it all, and works out the signal map from the walls in wifi.py.
python3 network.py a b ... writes it into data/plan_<key>.json without rebuilding the model."""
import json, sys

HUB = (3515, 7850)                  # the cupboard with the distribution board and the fibre point
Z = 2590                            # new cables run above the false ceiling
STUDY = [(3515, 5850), (6710, 5850), (6710, 6690)]; DESKS_W = [(3515, 6060), (270, 6060), (270, 5385)]
# what a plan adds: (what for, new or moved, plate, route from its start, label, room)
ADD = {
 'a': [('Study desks (not needed if the desks go in bedroom 3)', 'new', ('y', 6700, -1, 6710, 650), [HUB] + STUDY, 'Study desks', 'Study')],
 'h': [('Study desks (not needed if the desks go in bedroom 3)', 'new', ('y', 6700, -1, 6710, 650), [HUB] + STUDY, 'Study desks', 'Study')],
 'b': [('Television on the study partition', 'new', ('x', 2440, 1, 3560, 300), [HUB, (3515, 5000), (2600, 5000), (2600, 3560), (2450, 3560)], 'TV', 'Living room')],
 'c': [('Study desks: the living room point, moved along the same wall', 'moved', ('x', 290, 1, 5385, 650), [(270, 1400), (270, 5385)], 'Study desks', 'Study')],
 'e': [('Television in the corner cabinet', 'new', ('x', 1700, 1, 6120, 300), [HUB, (3515, 6120), (1720, 6120)], 'TV', 'Living room')],
 'f': [('Study desks', 'new', ('x', 290, 1, 5385, 650), [HUB] + DESKS_W, 'Study desks', 'Study')],
 'g': [('Study desks', 'new', ('x', 290, 1, 5385, 650), [HUB] + DESKS_W, 'Study desks', 'Study'),
       ('Television on the maid room wall', 'new', ('x', 2125, 1, 3330, 300), [HUB, (3515, 5000), (2300, 5000), (2300, 3330), (2135, 3330)], 'TV', 'Living room')],
}
RATE = {'new': 120, 'moved': 80}   # S$: mid of the published S$80-150 a point; S$50 for the first metre moved and S$10 for each one after
NICHE = {'a': (3600, 7455, 2092), 'd': (3600, 7455, 2092), 'k': (3640, 7120, 1003)}           # where unit 1 stands; else in the open niche beside the cupboard
BED2 = (8730, 600, 1398); KITCHEN = (5080, 9160, 890)
SHELF, THREE, WALL = 'shelf', 'shelf3', 'wall'; ALL = [SHELF, THREE, WALL]
CUP = dict(cup=1, **{'from': [2420, 7900, 1500]})

def points(key): return [(a[0], a[1], RATE[a[1]]) for a in ADD.get(key, [])]

def layout(key):
    """The labels: HDB's points, the points to add, and the equipment of each set-up."""
    east = key in 'bcg'                                                   # the study or the maid room takes the living room's west wall: its unit goes in the east wall
    tvw, tve = key in 'adfhij', key in 'ck'
    def pt(i, room, p, use, note='', sets=ALL): return dict(id='n-' + i, room=room, what=use if use[0] == 'F' else 'Network point, spare' if use == 'Spare' else 'Network point for the ' + (use if use == 'TV' else use.lower()), short='Network point' if use[0] == 'F' else use, p=list(p), n=0, dev='plate', kind='have', peek=int(room == 'Living room'), note=note, sets=sets, quiet=int(use == 'Spare'))
    out = [pt('d7', 'Main door', ('x', 3740, -1, 7050, 300), 'Spare', 'Beside the cupboard, with a socket: unit 1 can take its power from here.'),
           pt('m', 'Master bedroom', ('x', 11450, 1, 560, 300), 'Spare'),
           pt('b3', 'Bedroom 3', ('x', 8550, -1, 800, 300), 'Desks' if key in 'aehdijk' else 'Spare'),
           pt('k', 'Kitchen', ('y', 9285, -1, 5110, 1150), 'Spare', 'A third Wi-Fi unit can go here if the yard is weak.', [SHELF, WALL]),
           pt('k3', 'Kitchen', ('y', 9285, -1, 5110, 1150), 'Feeds Wi-Fi unit 3', '', [THREE]),
           pt('b2', 'Bedroom 2', ('x', 8650, 1, 600, 300), 'Feeds Wi-Fi unit 2', '', [SHELF, THREE])]
    if key != 'c': out.append(pt('lw', 'Study' if key == 'b' else 'Maid room' if key == 'g' else 'Living room', ('x', 250, 1, 1400, 300), 'TV' if tvw else 'Desks' if key == 'b' else 'Spare', '', ALL if east else [SHELF, THREE]))
    out.append(pt('le', 'Living room', ('x', 5550, -1, 1500, 300), 'TV' if tve else 'Spare', '', [SHELF, THREE] if east else ALL))
    for j, (what, kind, p, route, label, room) in enumerate(ADD.get(key, [])):
        out.append(dict(id='n-add%d' % j, room=room, what='Network point for the ' + (label if label == 'TV' else label.lower()), short=label, p=list(p), n=0, dev='plate', kind='new' if kind == 'new' else 'move', cost=RATE[kind], sets=ALL,
                        note='HDB’s living room point, moved along the same wall.' if kind == 'moved' else 'A new cable from the cupboard, over the false ceiling.' + (' Not needed if the desks go in bedroom 3.' if key in 'ah' else '')))
    def dev(i, room, what, short, d, p, sets, note, kind='new', tag='To buy', **k): return dict(id='n-' + i, room=room, what=what, short=short, dev=d, p=list(p), n=0, kind=kind, tag=tag, note=note, sets=sets, **k)
    F, R, S = (7820, 7985, 8145) if key == 'k' else (7690, 7870, 8060)       # along the cupboard's shelf; plan K's cupboard opens on the right only
    x, y, z = NICHE.get(key, (3668, 7300, 1018)); SH = [SHELF, THREE]
    out += [dev('fibre', 'Main door', 'Fibre box', 'Fibre box', 'box', ('x', 3700, -1, F, 1000), ALL, 'Stays in the cupboard, where HDB brings the fibre in. Moving the fibre point costs extra. It needs a socket: check for one in there at key collection.', 'have', 'From your broadband provider', **CUP),
            dev('switch', 'Main door', 'Network switch, 8 ports', 'Network switch', 'switch', ('x', 3700, -1, S, 1000), SH, 'Joins the router to the network points in the other rooms. A plain 8-port one is enough, about S$29–36.', cost=30, **CUP),
            dev('poe', 'Main door', 'Network switch with power (PoE)', 'Network switch (PoE)', 'switch', ('x', 3700, -1, S, 1000), [WALL], 'Joins the rooms to the router, and powers the wall units through their network cables. About S$62–85.', cost=75, **CUP),
            dev('router', 'Main door', 'Router', 'Router', 'router', ('x', 3700, -1, R, 1000), [WALL], 'The one from your broadband provider with its Wi-Fi turned off, or a basic one for about S$100.', 'have', 'Provider’s, or buy one', **CUP),
            dev('u1', 'Main door', 'Router and Wi-Fi unit 1', 'Wi-Fi unit 1', 'unit', ('x', 3740, -1, y, z), SH, 'On the open shelf beside the cupboard, because its doors would block some of the signal. Price of the pair (TP-Link Deco BE25), router included.', cost=289, xy=[x, y], sig=[x, y, z / 1000 + .1, 0], **({} if key in NICHE else {'from': [2450, 7330, 1400]})),
            dev('u2', 'Bedroom 2', 'Wi-Fi unit 2', 'Wi-Fi unit 2', 'unit', ('x', 8650, 1, BED2[1], BED2[2]), SH, 'The second of the pair, on a small shelf over the network point and the socket.', xy=list(BED2[:2]), shelf=1, sig=[BED2[0], BED2[1], 1.5, 0]),
            dev('u3', 'Kitchen', 'Wi-Fi unit 3', 'Wi-Fi unit 3', 'unit', ('y', 9285, -1, KITCHEN[0], KITCHEN[2]), [THREE], 'On the worktop by the fridge, plugged into the network point and the socket behind it. Worth it only if the yard or the master bathroom is weak.', cost=140, xy=list(KITCHEN[:2]), sig=[KITCHEN[0], KITCHEN[1], 1.0, 0])]
    W = 'Takes the place of HDB’s network plate; no plug and no box in sight. It is about 14 cm wide, so the sockets beside it may need a box of their own. About S$145–182 (TP-Link EAP655-Wall).'
    a = ('x', 5550, -1, 1500, 300) if east else ('x', 250, 1, 1400, 300)
    out += [dev('w1', 'Living room', 'Wi-Fi unit 1, in the wall', 'Wi-Fi unit 1', 'wall', a, [WALL], W + (' The sofa partly covers it in this plan, so expect a little less than the signal map shows.' if key in 'beg' else ''), cost=165, peek=1, sig=[a[1] + 50 * a[2], a[3], .4, 4]),
            dev('w2', 'Bedroom 2', 'Wi-Fi unit 2, in the wall', 'Wi-Fi unit 2', 'wall', ('x', 8650, 1, 600, 300), [WALL], W, cost=165, **{'from': [9700, 950, 520]}, sig=[8700, 600, .4, 4])]
    return out

def cables(key):
    out = []
    for (_, kind, p, route, *_r) in ADD.get(key, []):
        line = [[x, y, Z] for x, y in route] + [[*route[-1], p[4] + 60]]
        out.append(([[*route[0], 360]] if kind == 'moved' else []) + line)
    return out

def apply(key):
    import wifi
    path = '../data/plan_%s.json' % key; d = json.load(open(path)); d['chunks'] = [c for c in d['chunks'] if c['layer'] != 'Network']
    if key != '0':
        L = layout(key); ids = [p['id'] for p in L]; assert len(set(ids)) == len(ids)
        d['network'] = {'points': [{k: v for k, v in p.items() if v not in ('', None) and not (k in ('quiet', 'peek') and not v)} for p in L], 'cables': cables(key), 'walls': wifi.WALLS, 'rooms': wifi.ROOMS}
    open(path, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

if __name__ == '__main__':
    for k in sys.argv[1:] or list('abcdefghijk'): apply(k); print(k, len(layout(k)))
