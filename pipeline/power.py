"""Power sockets and what plugs into them. The sockets HDB leaves in the flat were read off the virtual tour (wall, corner and number of outlets; the last
few hundred mm are an estimate); each plan says what uses them and what it has to add. The viewer draws the plates and their labels from this list.
python3 power.py a b ... writes the list into data/plan_<key>.json without rebuilding the model.

HDB: a flat with a 40 A main switch may have new 13 A and 15 A points without a permit; nothing may be rated above 15 A; a 20 A isolator is for aircon only;
a licensed electrical worker does the wiring."""
import json, sys

RATE = {'twin': 100, 'single': 90, 'own': 130, 'move': 80}          # S$ a point: published 2025-26 price lists run 60-130 for 13 A and 105-245 for 15 A or an oven / hob point
ALLOWANCE = 2000                                                    # "Electrical A&A" in the quote and in the estimate
WATTS = {'Fridge': 150, 'Induction hob': 3400, 'Oven': 2900, 'Dishwasher': 2000, 'Microwave': 1300, 'Kettle': 2200, 'Rice cooker': 700, 'Air fryer': 1700, 'Cooker hood': 250, 'Washer': 2000,
         'Dryer': 900, 'Coffee machine': 1450, 'TV': 200, 'Hair dryer': 1800, 'Robot vacuum': 50, 'Computer': 150, 'Water heater': 3300}      # typical rating plates

# id: (room, axis, plane, side the plate faces, along the wall, height, outlets)
HDB = {
 'e1': ('Living room', 'x', 5550, -1, 1700, 300, 4), 'e2': ('Living room', 'x', 5550, -1, 3800, 300, 2), 'w1': ('Living room', 'x', 250, 1, 1400, 300, 2), 'w2': ('Living room', 'x', 250, 1, 4330, 300, 2),
 'din': ('Dining', 'x', 8400, -1, 5250, 300, 2), 'door': ('Main door', 'x', 3740, -1, 7050, 300, 1),
 'k1': ('Kitchen', 'y', 9285, -1, 5290, 1150, 3), 'k2': ('Kitchen', 'y', 9285, -1, 6250, 1150, 1), 'hood': ('Kitchen', 'y', 9285, -1, 6250, 1950, 0), 'k3': ('Kitchen', 'x', 7840, -1, 7000, 1150, 2),
 'yard': ('Service yard', 'y', 9285, -1, 8750, 1250, 2),
 'b3e': ('Bedroom 3', 'x', 8550, -1, 800, 300, 2), 'b3w': ('Bedroom 3', 'x', 5850, 1, 480, 300, 1), 'b3d': ('Bedroom 3', 'x', 5650, 1, 2600, 300, 1),
 'b2w': ('Bedroom 2', 'x', 8650, 1, 600, 300, 2), 'b2e': ('Bedroom 2', 'x', 11350, -1, 480, 300, 1),
 'mw': ('Master bedroom', 'x', 11450, 1, 560, 300, 2), 'me': ('Master bedroom', 'x', 14350, -1, 610, 300, 2), 'md': ('Master bedroom', 'x', 14350, -1, 3800, 300, 2),
 'wc': ('Bathrooms', 'y', 5000, -1, 8700, 1200, 0), 'ens': ('Bathrooms', 'y', 5000, -1, 12520, 1200, 0),
}
SOFA = 'Sofa side: lamp, phones'
FRONT = 'The panel on this wall needs a cut-out for it.'

def have(i, what, note='', on=None, **k):
    r, ax, pl, s, a, z, n = HDB[i]; return dict(id=i + ('' if not on else '-' + on), room=k.get('room', r), what=what, p=[ax, pl, s, a, z], n=n, kind='have', note=note, on=on)
def add(i, room, what, p, t='twin', note='', on=None, **k):
    return dict(k, id=i, room=room, what=what, p=list(p), n={'twin': 2, 'single': 1, 'own': 1, 'move': 2}[t], kind='own' if t == 'own' else 'move' if t == 'move' else 'new', cost=RATE[t], note=note, on=on)

def common(key):
    """Kitchen, yard, bedrooms 2 and 3, master: the same shell in every plan."""
    kc = 'Kitchen' if key in 'ah' else 'Kitchen_Closed'
    out = [
     have('k1', 'Kettle, rice cooker, air fryer', 'Three outlets over the worktop. Run the kettle and the air fryer one after the other.'),
     have('k2', 'Blender, toaster', 'It has a splash cover. The two switches beside it: ask HDB what they control.'),
     have('hood', 'Cooker hood', 'A blank plate under the ceiling, beside the hood. Check at key collection that it is wired.'),
     have('k3', 'Microwave', 'Inside the tall cabinet; the cable goes up through a shelf.'),
     add('fridge', 'Kitchen', 'Fridge', ('y', 9285, -1, 4400, 2050), 'single', 'In the cupboard over the fridge, so that you can reach the plug.', **{'from': [5050, 7450]}),
     add('hob', 'Kitchen', 'Induction hob', ('y', 9285, -1, 5330, 450), 'own', '15 A point on its own circuit, behind the drawers beside the oven. Buy a hob rated 15 A (about 3,400 W) or less: HDB allows nothing above that.'),
     add('oven', 'Kitchen', 'Oven', ('y', 9285, -1, 6130, 450), 'own', '13 A on its own circuit, behind the spice pull-out. HDB left a plate about here; if it is wired, this point costs nothing.'),
     add('dish', 'Kitchen', 'Dishwasher', ('y', 9285, -1, 6950, 500), 'own', '13 A on its own circuit, in the sink cabinet and clear of the pipes.'),
     add('garage', 'Kitchen', 'Small appliances on the dining-side worktop', ('y', 6815, 1, 6580, 1050), 'twin', 'Inside the appliance garage.', on=kc),
     add('laun', 'Service yard', 'Washer, dryer', ('y', 6950, 1, 8620, 1150), 'own', 'Beside the stack. It comes through the wall from the kitchen socket, on its own circuit.', on='Yard_Laundry_North'),
     have('yard', 'Spare: iron, vacuum', 'Two outlets with splash covers, by the pipes.', on='Yard_Laundry_North'),
     have('yard', 'Washer', 'Two outlets with splash covers, by the pipes.', on='Yard_Laundry_Split'),
     add('dry', 'Service yard', 'Dryer', ('y', 6950, 1, 8610, 450), 'single', 'Under the counter.', on='Yard_Laundry_Split'),
     have('yard', 'Washer, dryer', 'With the stack by the pipes nothing has to be added here.', on='Yard_Laundry_Stack'),
     have('wc', 'Water heater', 'A switch by the bathroom door, only for an electric heater. A heater never goes on a 13 A plug.'), have('ens', 'Water heater', 'A switch by the bathroom door, only for an electric heater. A heater never goes on a 13 A plug.'),
     have('b2w', 'Desk lamp, computer, Wi-Fi unit'), have('b2e', 'Night light, fan'),
     have('mw', 'Hair dryer, vacuum'), have('me', 'Dressing table or cabinet lights', 'Behind the furniture by the window.'), have('md', 'Bedside, door side'),
     add('mbed', 'Master bedroom', 'Bedside, window side', ('x', 14350, -1, 1300, 600)),
     have('door', 'Main Wi-Fi unit', 'The fibre box and the router stay in the cupboard beside it; check for sockets in there at key collection.')]
    return out

def bed3(kind):
    if kind == 'study':
        return [have('b3w', 'Desk 1: lamp, phone'), add('b3a', 'Bedroom 3', 'Desk 1: two screens, computer', ('x', 5850, 1, 680, 300), note='Next to the socket already there.'),
                have('b3e', 'Desk 2: two screens, computer'), add('b3b', 'Bedroom 3', 'Desk 2: lamp, phone, desk motor', ('x', 8550, -1, 1020, 300), note='Next to the socket already there.'), have('b3d', 'Vacuum')]
    if kind == 'options':
        A, D = 'Option_A_Bedroom3_Bed', 'Option_B_Bedroom3_Desks'
        return [have('b3w', 'Bedside, window side', on=A), have('b3d', 'Bedside, door side', on=A), have('b3e', 'Fan, vacuum', on=A),
                have('b3e', 'Desk 1: screen, computer', on=D), add('b3c', 'Bedroom 3', 'Desk 2: screen, computer', ('x', 8550, -1, 1900, 300), on=D), have('b3w', 'Lamp', on=D), have('b3d', 'Vacuum', on=D)]
    return [have('b3w', 'Bedside, window side'), have('b3d', 'Bedside, door side'), have('b3e', 'Fan, vacuum')]

ROBOT = have('din', 'Robot vacuum', 'In the open bay under the sideboard.')
def bar(plane=8400, a=6400): return add('bar', 'Dining', 'Coffee machine, water dispenser', ('x', plane, -1, a, 1000), note='Over the sideboard top.')
def tv(plane, a, z=450): return add('tv', 'Living room', 'TV, soundbar', ('x', plane, 1, a, z), note='Behind the console, so that no cable shows.')
def desks_west(c4330=True):
    """Plans C and G: the study's new wall lands on HDB's plate; it moves into the study."""
    n = 'The new study wall lands on this plate, so it moves about half a metre into the study.'
    return [add('d1', 'Study', 'Desk 1: two screens, computer', ('x', 290, 1, 4875, 650), 'move', n, **{'from': [1750, 5350]}), add('d2', 'Study', 'Desk 2: two screens, computer', ('x', 290, 1, 5825, 650))]
def study_room(robot):
    A, B = 'Option_A_Study_Desks', 'Option_B_Study_Single_Bed'
    return [add('s1', 'Study', 'Desk 1: two screens, computer', ('y', 6700, -1, 6170, 650), on=A), add('s2', 'Study', 'Desk 2: two screens, computer', ('y', 6700, -1, 7250, 650), on=A),
            have('din', 'Printer', on=A, room='Study'), have('din', 'Fan, phone', on=B, room='Study')] + robot

PLAN = {
 'a': lambda: [tv(276, 2590), have('w1', 'Game console, lamp'), have('w2', 'Vacuum', FRONT), have('e1', SOFA), have('e2', SOFA)] + study_room([
     add('bar', 'Dining', 'Coffee machine', ('x', 5550, -1, 6250, 1050), note='Over the coffee ledge.'), add('robot', 'Dining', 'Robot vacuum', ('x', 5550, -1, 6520, 300), 'single', 'Under the coffee ledge.')]) + bed3('options'),
 'h': lambda: [tv(293, 2740), have('w1', 'Game console, lamp'), have('w2', 'Dining: laptop, hotpot'), have('e1', SOFA), have('e2', SOFA)] + study_room([
     add('bar', 'Dining', 'Coffee machine, water dispenser', ('x', 5550, -1, 6300, 1000), note='Over the sideboard top.'), add('robot', 'Dining', 'Robot vacuum', ('x', 5550, -1, 5300, 300), 'single', 'In the open bay under the sideboard.')]) + bed3('options'),
 'b': lambda: [tv(2440, 2760), have('w1', 'Desk 1: two screens, computer', room='Study'), add('d2', 'Study', 'Both desks', ('x', 250, 1, 2425, 650), note='Between the two desks.'), have('w2', 'Reading corner: lamp, phones'),
               have('e1', SOFA), have('e2', SOFA), ROBOT, bar()] + bed3('bed'),
 'c': lambda: [have('e1', 'TV, soundbar', FRONT), have('e2', 'Game console', FRONT), have('w1', SOFA), ROBOT, bar()] + desks_west() + bed3('bed'),
 'd': lambda: [have('w2', 'TV, soundbar', 'Behind the long console; the cables run inside it to the TV.'), have('w1', 'Game console, lamp'), have('e1', SOFA), have('e2', SOFA), have('din', 'Robot vacuum', 'Under the coffee bar.'), bar(8368, 6300)] + bed3('study'),
 'e': lambda: [have('w2', 'TV, soundbar', 'Behind the corner cabinet; the cables run inside it. Nothing is fixed to the shelter wall.'), have('w1', SOFA), have('e1', SOFA), have('e2', SOFA), ROBOT, bar()] + bed3('options'),
 'f': lambda: [tv(296, 2640), have('w1', 'Game console, lamp'), have('w2', 'Desk 1: two screens, computer', room='Study'), add('d2', 'Study', 'Both desks', ('x', 250, 1, 5050, 650), note='Between the two desks.'), have('e1', SOFA), have('e2', SOFA), ROBOT, bar()] + bed3('bed'),
 'g': lambda: [tv(2120, 2430), have('w1', 'Bedside, fan', room='Maid room'), have('e1', SOFA), have('e2', SOFA), ROBOT, bar()] + desks_west() + bed3('bed'),
 'i': lambda: [tv(300, 2540), have('w1', 'Game console, lamp'), have('w2', 'Display cabinet lights', FRONT), have('e1', SOFA), have('e2', SOFA), have('din', 'Spare', 'Inside the coffee station.'), bar(8380, 6300)] + bed3('study'),
 'j': lambda: [have('w2', 'TV, soundbar', 'Behind the long console; the cables run inside it to the TV.'), have('w1', 'Game console, lamp'), have('e1', SOFA), have('e2', SOFA), have('din', 'Spare', 'Inside the tall cabinet.'),
               add('bar', 'Dining', 'Coffee machine, water dispenser', ('x', 8180, -1, 5900, 1000), note='At the back of the niche.'),
               add('lard', 'Kitchen', 'Air fryer, rice cooker', ('x', 7822, -1, 7300, 420), note='At the back of the tall cabinet, over the pull-out trays.', on='Kitchen_Open', **{'from': [5950, 8080]}),
               add('isl', 'Kitchen', 'Island: mixer, laptop', ('x', 6360, 1, 7290, 650), note='At the end of the island. The cable runs under the floor, so decide before the tiles go down.', on='Kitchen_Island')] + bed3('study'),
 'k': lambda: [have('e1', 'TV, soundbar', FRONT), have('e2', 'Game console', FRONT), have('w1', SOFA), have('w2', SOFA), have('din', 'Spare', 'Inside the sideboard.'), bar(8356)] + bed3('study'),
}

def points(key):
    if key not in PLAN: return None
    out = PLAN[key]() + common(key); ids = [p['id'] for p in out]; assert len(set(ids)) == len(ids), sorted(ids)
    if key == 'j':
        for p in out:
            if p['id'] == 'k1': p['what'] = 'Kettle, toaster, blender'
            if p['id'] == 'k2': p['what'] = 'Spare'
    for p in out:
        if p['id'] == 'laun': p['n'] = 2
        p['w'] = max([w for n, w in WATTS.items() if n.lower() in p['what'].lower()] or [0])
    return out

def apply(key):
    """Put the list into the plan's data file, and take out the plain markers of older builds."""
    path = '../data/plan_%s.json' % key; d = json.load(open(path)); pts = points(key)
    d['chunks'] = [c for c in d['chunks'] if c['layer'] != 'Power_Points']
    if pts: d['power'] = {'points': [{k: v for k, v in p.items() if v not in ('', None)} for p in pts], 'allowance': ALLOWANCE}
    open(path, 'w').write(json.dumps(d, separators=(',', ':')))
    return pts

if __name__ == '__main__':
    for k in sys.argv[1:] or list('abcdefghijk'):
        pts = apply(k); d = json.load(open('../data/plan_%s.json' % k)); m = list(d['modes'].values())[0]; layers = {c['layer'] for c in d['chunks']}
        on = [p for p in pts if not p.get('on') or (p['on'] in layers and p['on'] not in m['hide'])]
        print(k, 'there', sum(p['kind'] == 'have' for p in on), 'to add', sum(p['kind'] != 'have' for p in on), 'S$', sum(p.get('cost', 0) for p in on), '| layers missing:', sorted({p['on'] for p in pts if p.get('on') and p['on'] not in layers}))
