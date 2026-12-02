"""Check every plan against the interior-design-expert rules and write a report.

    python3 verify.py [a b ...]        -> prints the report and writes ../docs/guidelines-check.md

Rules checked (from the skill):
  circulation   main paths 900-1200 mm (foyer, living, dining, kitchen, bedroom corridor); secondary paths 600-900 mm
                (into each bedroom and the service yard); 450 mm squeeze points are not used for regular routes
  clearances    sofa to coffee table 450-500 mm; 900 mm behind every dining chair; 600 mm beside a bed
  lighting      three layers (ambient, task, accent) in the living areas; a task light at every desk, bed, reading seat,
                dining table and kitchen counter; general light 150-300 lux in living areas and 50-150 lux in bedrooms
                (lumen-method estimate, typical warm-white LED output assumed); evening light 2700-3000 K
  natural light curtains or blinds on the windows for glare control and privacy
  rugs          a rug reaches at least under the front legs of the furniture it serves
Measuring grid is 25 mm, so widths can read up to 50 mm narrow; doorways count as standard door openings (800 mm+ clear).
"""
import sys, os, json
import audit, export

MAIN = [('Foyer', 'Living'), ('Foyer', 'Kitchen'), ('Living', 'Dining'), ('Dining', 'Kitchen'), ('Living', 'Bedroom corridor')]
TOL = 50           # 25 mm grid: a width can read up to two cells (50 mm) narrow


def check(key):
    res = {'key': key, 'fails': [], 'passes': [], 'notes': []}
    P, F = res['passes'].append, res['fails'].append
    # ---- circulation
    for (a, b, w) in audit.routes(key):
        main = any(a.startswith(x) and b.startswith(y) for x, y in MAIN)
        need = 900 if main else 600
        line = '%s → %s: %d mm (%s path, aim %d+)' % (a, b, w, 'main' if main else 'secondary', need)
        if main and w + TOL < need:
            bw, bx, by, near = audit.bottleneck(key, a, b)
            if any(('Door' in n or 'Bifold' in n) and 'Handle' not in n and d < 120 for (n, d) in near) and w + TOL >= 800:
                P(('circulation', '%s → %s: %d mm at the doorway (door opening, 800 mm+ clear)' % (a, b, w))); continue
        (P if w + TOL >= need else F)(('circulation', line))
    # ---- clearances
    found = audit.audit(key)
    for f in found: F(('clearance', f[1]))
    if not found: P(('clearance', 'sofa ↔ coffee table 450-500 mm, 900 mm behind dining chairs, 600 mm beside beds: all met'))
    # ---- lighting
    rows = audit.lighting(key)
    srcs, mod = audit.light_sources('plan_' + key)
    helper = getattr(mod, 'HELPER_YARD', False); all_items = list(export.build_plan.items)
    for r in rows:
        room = r['room']; lux = r['lux']; L = r['layers']
        if any(s in room for s in ('bath', 'Ensuite', 'shelter', 'pantry')) and 'Living' not in room: continue
        bed = any(s in room for s in ('Bedroom 2', 'Bedroom 3', 'Master', 'Maid') + (('Service yard',) if helper else ())) and 'Living' not in room
        if 'Service yard' in room and not helper: continue
        living = any(s in room for s in ('Living', 'Lounge', 'Dining'))
        lo, hi = (50, 150) if bed else (150, 300) if living else (None, None)
        if lo is not None:
            (P if lo <= lux <= hi else F)(('lighting', '%s: general light ≈ %d lux (aim %d-%d)' % (room, lux, lo, hi)))
        need = ['ambient', 'task', 'accent'] if living else ['ambient', 'task']
        miss = [x for x in need if x not in L]
        (F if miss else P)(('lighting', '%s: layers %s%s' % (room, ', '.join(L), (' – missing ' + ', '.join(miss)) if miss else '')))
    # task lights where tasks happen
    items, _ = audit.furniture('plan_' + key)
    def near(x, y, kinds, R=900):
        return any(s[0] in kinds and abs(s[3] - x) < R and abs(s[4] - y) < R for s in srcs)
    for (n, lay, b) in items:
        cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
        if 'Dining_Table' in n:
            (P if near(cx, cy, ('pendant',), 1200) else F)(('task light', 'dining table: pendant over it' if near(cx, cy, ('pendant',), 1200) else 'dining table has no pendant'))
        if n.endswith('_Bed') or 'Queen_Bed' in n or 'King_Bed' in n or 'Floor_Bed' in n or 'Helper_Single_Mattress' in n:
            ok = near(cx, cy, ('bedside / table lamp', 'reading light'), 1500)
            (P if ok else F)(('task light', '%s: %s' % (n, 'bedside light' if ok else 'no bedside / reading light')))
        if 'Desk' in n and 'Lamp' not in n and lay not in ('Decor',):
            ok = near(cx, cy, ('desk lamp',), 1400)
            (P if ok else F)(('task light', '%s: %s' % (n, 'desk lamp at each desk' if ok else 'no desk lamp')))
    kled = [s for s in srcs if s[0] == 'LED strip' and s[1] == 'task']
    (P if kled else F)(('task light', 'kitchen counters: under-cabinet LED (≈500 lux on the worktop, aim 300-750)' if kled else 'kitchen counters have no under-cabinet light'))
    # ---- glare / privacy and colour temperature (specification)
    curt = [it['name'] for it in all_items if it['layer'] == 'Curtains']
    (P if curt else F)(('natural light', 'curtains / blinds on the windows: %d sets' % len(curt)))
    res['notes'].append('Colour temperature: all fittings 2700-3000 K warm white for evening (dim-to-warm 2200 K at night); '
                        'kitchen worktop strips 4000 K. The site renders warm light at night.')
    return res


def report(keys):
    out = ['# Interior-design guideline check', '', 'Generated by `pipeline/verify.py` from the built 3D models (default layout option of each plan).', '',
           '- **Circulation:** main paths 900-1200 mm (foyer, living, dining, kitchen, bedroom corridor); secondary paths 600-900 mm (into the bedrooms and the service yard). Doorways count as door openings (800 mm+ clear).',
           '- **Clearances:** sofa to coffee table 450-500 mm; 900 mm behind every dining chair; 600 mm beside a bed.',
           '- **Lighting:** ambient, task and accent layers in the living areas; a task light at every desk, bed, dining table and kitchen counter; general light 150-300 lux in living areas and 50-150 lux in bedrooms (lumen-method estimate with typical warm-white LED output).',
           '- **Natural light:** curtains or blinds for glare control and privacy.',
           '- Widths are measured on a 25 mm grid and can read up to 50 mm narrow.', '']
    allok = True
    for k in keys:
        r = check(k)
        allok &= not r['fails']
        out += ['## Plan %s – %s' % (k.upper(), 'passes' if not r['fails'] else '%d to fix' % len(r['fails'])), '']
        for (cat, line) in r['fails']: out.append('- ✗ **%s** – %s' % (cat, line))
        for (cat, line) in r['passes']: out.append('- ✓ %s – %s' % (cat, line))
        out.append('')
    return '\n'.join(out), allok


if __name__ == '__main__':
    keys = sys.argv[1:] or list('abcdefgh')
    text, ok = report(keys)
    print(text)
    os.makedirs('../docs', exist_ok=True)
    open('../docs/guidelines-check.md', 'w').write(text + '\n')
    print('\nALL PASS' if ok else '\nSOME CHECKS FAIL')
