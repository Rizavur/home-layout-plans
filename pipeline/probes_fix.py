"""Keep daylight on its own side of the front wall. The grid of light probes runs on past the main door, and blending
between neighbours let the outdoor probes light the entrance from inside. Probes in the last row before the door and beyond
it take the light of the row just inside (y 7350). bake.py calls seal_front on a new bake; run this file to treat the
stored light files in place (safe to repeat)."""
import base64, glob, json, os
import numpy as np

INSIDE_Y, FRONT_X = 7350, 3900      # last clean row of the foyer / shelter; west of the kitchen wall


def seal_front(grid, pv):
    """pv[z][y][x][side][rgb] on the plan-axis grid (mm)."""
    ys = grid['y0'] + grid['step'] * np.arange(grid['ny']); xs = grid['x0'] + grid['step'] * np.arange(grid['nx'])
    src = int(np.argmin(abs(ys - INSIDE_Y)))
    for j in np.where(ys > ys[src])[0]: pv[:, j, xs < FRONT_X] = pv[:, src, xs < FRONT_X]
    return pv


if __name__ == '__main__':
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/lm/plan_*.json'))):
        d = json.load(open(f)); g = d['probes']; a = np.frombuffer(base64.b64decode(g['b64']), np.uint8).reshape(len(g['z']), g['ny'], g['nx'], 6, 3).copy()
        g['b64'] = base64.b64encode(seal_front(g, a).tobytes()).decode(); json.dump(d, open(f, 'w'), separators=(',', ':')); print(os.path.basename(f))
