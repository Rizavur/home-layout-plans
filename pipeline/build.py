"""Build the data the website shows.

    python3 build.py            rebuild every plan
    python3 build.py c f        rebuild only plans C and F

For each plan this runs export.py (geometry -> JSON), moves the JSON files into ../data/,
splits the door leaves out so they can open (doors.py),
re-renders the home-page preview into ../prev/ when the plan changed, and writes
../data/plans.json (plan list for the home page) and ../data/themes.json (interior themes).
It then rebuilds the web bundle (web/build.mjs), which embeds plans/themes and a cache-busting build id.
"""
import glob, json, os, shutil, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
PREV = os.path.join(HERE, '..', 'prev')

# The plans shown on the home page, in order. Each plan is built by plan_<key>.py.
PLANS = [
 {'key': '0', 'short': 'Bare unit', 'title': 'Plan 0 – Bare unit as handed over', 'bullets': ['As handed over, without HDB\'s optional items', 'Cement floors, no bedroom or bathroom doors', 'Open kitchen and open service yard', 'Switch on the HDB tour finishes to compare']},
 {'key': 'a', 'short': 'Plan A', 'title': 'Plan A – Oak and limewash', 'bullets': ['Study room beside the kitchen (desks or single bed)', 'Limewash TV wall with a lit round niche, curved sofa', 'Oval oak table for 7 with a freestanding bench', 'Open entrance bench and coffee ledge, closed kitchen']},
 {'key': 'b', 'short': 'Plan B', 'title': 'Plan B – Study behind the TV', 'bullets': ['Study behind the TV wall, desks on the west wall', 'Lounge with a sofa outside the study, onyx feature wall', 'New entrance glass partition in line with the shelter', 'Open or closed kitchen with bi-fold glass']},
 {'key': 'c', 'short': 'Plan C', 'title': 'Plan C – Study by the shelter', 'bullets': ['TV wall moved to the east wall', 'Sofas on the west side, art above', 'Study by the shelter, flush with the cabinets, key niche', 'Open or closed kitchen with bi-fold glass'], 'tint': 'green'},
 {'key': 'd', 'short': 'Plan D', 'title': 'Plan D – Walnut and travertine', 'bullets': ['Bedroom 3 is the study, with two standing desks', 'Travertine TV wall, open walnut shelves, reading corner', 'Travertine table for 8 beside a slim coffee bar', 'Open or closed kitchen with bi-fold glass'], 'tint': 'green'},
 {'key': 'e', 'short': 'Plan E', 'title': 'Plan E – U-shaped lounge, corner TV', 'bullets': ['U-shaped lounge around an oval coffee table', 'Angled corner TV wall with storage behind', 'Dining outside the kitchen, rest like Plan A', 'Open or closed kitchen with bi-fold glass'], 'tint': 'red'},
 {'key': 'f', 'short': 'Plan F', 'title': 'Plan F – Open study nook', 'bullets': ['Open study nook for two by the west wall, no extra walls', 'Bedroom 3 kept as a guest bedroom', 'Dining for 8 beside an open kitchen', 'Marble TV wall with tall storage'], 'tint': 'red'},
 {'key': 'g', 'short': 'Plan G', 'title': 'Plan G – Maid room and study', 'bullets': ['Study wall carried to the window: maid room + study', 'TV on the maid-room feature wall, hidden door', 'L-sofa on the bedroom wall, chaise to the dining side', 'Open or closed kitchen with bi-fold glass'], 'tint': 'red'},
 {'key': 'h', 'short': 'Plan H', 'title': 'Plan H – Drawn to the design rules', 'bullets': ['Every main walkway at least 900 mm', 'Dining for 6 by the shelter, 900 mm behind every chair', 'Sofa and loveseat 450 mm from the coffee table', 'Study room by the kitchen, bedroom 3 bed or desks']},
 {'key': 'i', 'short': 'Plan I', 'title': 'Plan I – Warm white minimalist', 'bullets': ['Warm white flush joinery with a rounded end', 'Plain TV wall with LED slots, long floating console', 'Cloud sofa, stone-and-walnut tables, lit curtain pocket', 'Coffee station with a lit niche by the dining table']},
 {'key': 'j', 'short': 'Plan J', 'title': 'Plan J – Soft greige curves', 'bullets': ['One greige laminate on every cabinet, 60 x 60 cm greige floor tiles', 'Handleless storage wall with a deep rounded end', 'Open kitchen, flush sliding pocket door, island as an option', 'Cloud sofa, travertine tables, white shell dining chairs']},
 {'key': 'k', 'short': 'Plan K', 'title': 'Plan K – Latte arches', 'bullets': ['Marble, slat and brass TV wall on the bedroom 3 side', 'Lit fluted arch over a dry-pantry sideboard', 'Kitchen front with folding panels: arched frames or plain laminate', 'Tall entrance cabinets with a rounded corner niche']},
]

# Interior themes: base themes plus the extra ones, in the order shown in the side panel.
ORDER = ['lux', 'japandi', 'nordic', 'midcentury', 'industrial', 'classic', 'wabisabi', 'minimal', 'coastal', 'boho', 'deco', 'dark']


def build_themes():
    themes = json.load(open(os.path.join(HERE, 'themes.json')))
    themes.update(json.load(open(os.path.join(HERE, 'themes_extra.json'))))
    return {k: themes[k] for k in ORDER if k in themes}


def _costs():
    """Per-plan cost summary written by estimate.py (renovation, furniture & appliances, total), if there is one."""
    try: return json.load(open(os.path.join(DATA, 'costs.json')))['summary']
    except Exception: return {}


def build_plan(key):
    print('plan', key.upper())
    subprocess.run([sys.executable, 'export.py', 'plan_' + key], cwd=HERE, check=True)
    for f in glob.glob(os.path.join(HERE, 'plan_%s.json' % key)) + glob.glob(os.path.join(HERE, 'plan_%s.*.json' % key)):
        shutil.move(f, os.path.join(DATA, os.path.basename(f)))
    import doors; doors.apply(key)          # interior door leaves as separate, openable pieces
    import power; power.apply(key)          # sockets and appliances
    import network; network.apply(key)      # network points, switch, Wi-Fi units
    import leaves; leaves.apply(key)        # how far every cabinet door and drawer opens
    # home-page preview: the annotated plan view, seen from above
    out = os.path.join(PREV, 'plan_%s.jpg' % key)
    subprocess.run([sys.executable, 'render.py', os.path.join(DATA, 'plan_%s.json' % key), 'Plan view', '1200'], cwd=HERE, check=True, capture_output=True)
    shot = glob.glob(os.path.join(HERE, 'r_*.png'))[0]
    Image.open(shot).convert('RGB').save(out, quality=82, optimize=True)
    for f in glob.glob(os.path.join(HERE, 'r_*.png')): os.remove(f)


if __name__ == '__main__':
    os.makedirs(DATA, exist_ok=True); os.makedirs(PREV, exist_ok=True)
    keys = sys.argv[1:] or [p['key'] for p in PLANS]
    for k in keys: build_plan(k)
    PLANS_OUT = [dict(p, cost=_costs().get(p['key'])) for p in PLANS]
    json.dump(PLANS_OUT, open(os.path.join(DATA, 'plans.json'), 'w'), indent=1, ensure_ascii=False)
    json.dump(build_themes(), open(os.path.join(DATA, 'themes.json'), 'w'), separators=(',', ':'))
    # rebuild the web bundle too: it embeds plans/themes and the cache-busting build id
    subprocess.run(['node', 'build.mjs'], cwd=os.path.join(HERE, '..', 'web'), check=True)
    print('done (data + web bundle)')
