"""Keep daylight on its own side of the outer walls. The grid of light probes (400 mm) runs on outside the flat, and the
smoothing after a bake blends each probe with its neighbours, so outdoor light seeped through solid walls: a glowing main door,
kitchen corner and window wall. For every outer wall with outdoor probes behind it, the light that falls ON that wall is taken
from the first clean probes further into the room. Light is only ever taken away, never added.
bake.py calls seal() on a new bake; run this file to treat the stored light files in place (safe to repeat)."""
import base64, glob, json, os
import numpy as np

PX, NX, PY, NY = 0, 1, 2, 3          # sides of a probe: light on a surface facing +x, -x, +y (south), -y
ALL = slice(None)


def seal(grid, pv):
    """pv[z][y][x][side][rgb] on the plan-axis grid (mm)."""
    ys = grid['y0'] + grid['step'] * np.arange(grid['ny']); xs = grid['x0'] + grid['step'] * np.arange(grid['nx'])
    J = lambda y: int(np.argmin(abs(ys - y))); I = lambda x: int(np.argmin(abs(xs - x)))

    def rows(y_from, y_to, x_from, x_to, src, sides=ALL, gain=1.0):          # rows y_from..y_to take row src
        c = (xs >= x_from) & (xs <= x_to); ref = pv[:, J(src)][:, c][:, :, sides].astype(float) * gain
        for j in range(J(y_from), J(y_to) + 1):
            if j != J(src) or gain < 1: b = pv[:, j][:, c]; b[:, :, sides] = np.minimum(b[:, :, sides], ref); pv[:, j, c] = b

    def cols(x_from, x_to, y_from, y_to, src, sides=ALL):                    # columns x_from..x_to take column src
        r = (ys >= y_from) & (ys <= y_to); ref = pv[:, r][:, :, I(src)][:, :, sides]
        for i in range(I(x_from), I(x_to) + 1): b = pv[:, r, i]; b[:, :, sides] = np.minimum(b[:, :, sides], ref); pv[:, r, i] = b

    rows(7750, 9350, 0, 3900, 7350)                                          # main door and shelter end wall (y 8250)
    cols(3800, 4200, 8550, 9350, 4600)                                       # kitchen side wall beside the entrance (x 3990)
    rows(150, 1750, 0, 5500, 2150, PY)                                       # living window wall (y 1170): only the light on the wall itself
    rows(150, 1350, 0, 5500, 1750, [PX, NX, 4, 5], 1.25); rows(150, 950, 0, 5500, 1350, NY)
    cols(5800, 6600, 150, 1350, 7000, PX)                                    # bedroom 3 wall beside the living windows (x 5850)
    rows(150, 1350, 5600, 14300, 1750, PY, 1.1)                              # bedroom window walls (y 150)
    rows(6550, 9350, 9700, 14300, 6150, NY); rows(6550, 9350, 9700, 14300, 6150, [PX, NX, PY, 4, 5], 1.1)      # bathrooms' window wall (y 6850)
    cols(13000, 14200, 5350, 6950, 12600)                                    # ensuite end wall
    rows(4550, 5350, 13300, 14300, 4150)                                     # master bedroom wall past the ensuite (y 5000)
    return pv


if __name__ == '__main__':
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/lm/plan_*.json'))):
        d = json.load(open(f)); g = d['probes']; a = np.frombuffer(base64.b64decode(g['b64']), np.uint8).reshape(len(g['z']), g['ny'], g['nx'], 6, 3)
        lin = seal(g, (a / 255.0) ** 2)                                      # stored as square roots
        g['b64'] = base64.b64encode(np.minimum(a, np.round(np.sqrt(lin) * 255)).astype(np.uint8).tobytes()).decode()
        json.dump(d, open(f, 'w'), separators=(',', ':')); print(os.path.basename(f))
