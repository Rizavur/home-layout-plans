"""Wi-Fi coverage estimate of the flat at 5 GHz: free-space loss plus what the walls on the way take. An estimate for comparing places, not a survey.
Walls (x0, x1, y0, y1, dB) are the bare flat's, measured off the model; concrete is taken as 10 dB per 100 mm."""
import math, itertools
import numpy as np
WALLS = [(5550, 5850, 0, 2250, 25), (5550, 5650, 2250, 3900, 10), (8550, 8650, 350, 3900, 10), (11350, 11450, 150, 3900, 10),
         (5550, 7500, 3800, 3900, 10), (7500, 8500, 3830, 3870, 3), (8500, 8700, 3800, 3900, 10), (8700, 9700, 3830, 3870, 3), (9700, 11450, 3800, 3900, 10), (11380, 11420, 3900, 5000, 3),
         (8400, 8850, 5000, 5100, 10), (8850, 9850, 5030, 5070, 3), (9850, 11350, 5000, 5100, 10), (11350, 12350, 5030, 5070, 3), (12350, 14350, 5000, 5100, 10),
         (8400, 8800, 5100, 6850, 20), (10820, 10920, 5100, 6850, 10), (13150, 13400, 5100, 6950, 20), (7850, 13400, 6850, 6950, 10), (7840, 7940, 6950, 7300, 10), (7870, 7910, 7300, 9000, 3),
         (0, 1850, 6300, 6550, 28), (1600, 1850, 6550, 6800, 28), (1690, 1750, 6800, 7450, 20), (1600, 1850, 7450, 8900, 28), (3740, 4000, 6700, 9300, 25)]
ROOMS = {'Living': (250, 5550, 1170, 6300), 'Dining and hall': (3740, 8400, 3900, 6700), 'Kitchen': (4000, 7840, 6700, 9300), 'Service yard': (7940, 9300, 6950, 9300), 'Household shelter': (250, 1600, 6550, 8650),
         'Bedroom 3': (5850, 8550, 150, 3800), 'Bedroom 2': (8650, 11350, 350, 3800), 'Master bedroom': (11450, 14350, 150, 5000), 'Common bathroom': (8800, 10820, 5100, 6850), 'Ensuite': (10920, 13150, 5100, 6850), 'Entrance': (1850, 3740, 6300, 8250), 'Corridor': (8400, 11450, 3900, 5000)}
P = {'living W': (300, 1400, .6), 'living E': (5500, 1500, .6), 'kitchen': (4800, 9230, 1.15), 'master': (11500, 600, .6), 'bedroom 2': (8700, 600, .6), 'bedroom 3': (8500, 800, .6), 'foyer D7': (3690, 7050, .6), 'DB cupboard': (3500, 7850, 1.5)}
NEW = {'ceiling, corridor mouth': (7900, 4450, 2.5), 'ceiling, corridor middle': (10000, 4450, 2.5), 'ceiling, dining': (6600, 5000, 2.5)}
EXTRA = {'DB cupboard': 8}          # inside the cupboard with the distribution board

def crosses(ax, ay, X, Y, w):
    """Whether the straight line from (ax, ay) to each grid point passes through a wall, and the loss."""
    x0, x1, y0, y1, L = w; dx, dy = X - ax, Y - ay
    with np.errstate(divide='ignore', invalid='ignore'):
        tx0, tx1 = np.where(dx == 0, np.where((ax > x0) & (ax < x1), -np.inf, np.inf), (x0 - ax) / dx), np.where(dx == 0, np.where((ax > x0) & (ax < x1), np.inf, -np.inf), (x1 - ax) / dx)
        ty0, ty1 = np.where(dy == 0, np.where((ay > y0) & (ay < y1), -np.inf, np.inf), (y0 - ay) / dy), np.where(dy == 0, np.where((ay > y0) & (ay < y1), np.inf, -np.inf), (y1 - ay) / dy)
    lo = np.maximum(np.minimum(tx0, tx1), np.minimum(ty0, ty1)); hi = np.minimum(np.maximum(tx0, tx1), np.maximum(ty0, ty1))
    return np.where((lo < hi) & (hi > 0) & (lo < 1), L, 0)

def rssi(p, X, Y, eirp=23.0, extra=0, k=1.0):
    d = np.maximum(.5, np.hypot(np.hypot(X - p[0], Y - p[1]) / 1000.0, p[2] - 1.0)); loss = 47.2 + 20 * np.log10(d)
    return eirp - loss - extra - k * sum(crosses(p[0], p[1], X, Y, w) for w in WALLS)

def grid(s=100): return np.meshgrid(np.arange(7.3, 14700, s), np.arange(7.7, 9500, s))      # never exactly level with a unit
def inside(X, Y): return np.any([(X >= a) & (X <= b) & (Y >= c) & (Y <= d) for a, b, c, d in ROOMS.values()], axis=0)
def cover(names, X, Y): return np.max([rssi({**P, **NEW}[n], X, Y, extra=EXTRA.get(n, 0)) for n in names], axis=0)

if __name__ == '__main__':
    X, Y = grid(); I = inside(X, Y); allp = {**P, **NEW}
    def row(ns):
        S = cover(ns, X, Y); w = {r: float(np.mean(S[(X >= a) & (X <= b) & (Y >= c) & (Y <= d)])) for r, (a, b, c, d) in ROOMS.items()}
        return float(np.mean(S[I] > -65)), float(np.percentile(S[I], 5)), w
    for n in (1, 2, 3):
        R = sorted(((row(c)[:2], c) for c in itertools.combinations(allp, n)), reverse=True)[:7]
        for (g, p5), c in R: print('%d  good %.0f%%  weakest 5%% %.0f dBm  %s' % (n, g * 100, p5, ' + '.join(c)))
        R = sorted(((row(c)[:2], c) for c in itertools.combinations(P, n)), reverse=True)[:6]; print('   existing points only:')
        for (g, p5), c in R: print('   good %.0f%%  weakest 5%% %.0f dBm  %s' % (g * 100, p5, ' + '.join(c)))
    us = [(3668, 7300, 1.1), (8730, 600, 1.5)]                                          # the two units as drawn in the plans
    for k in (.7, 1.0, 1.4): print('walls x %.1f: cupboard %.0f%%, two units %.0f%%' % (k, 100 * np.mean(rssi(P['DB cupboard'], X, Y, extra=8, k=k)[I] > -65), 100 * np.mean(np.max([rssi(u, X, Y, k=k) for u in us], axis=0)[I] > -65)))
    for c in (('DB cupboard',), ('living W',), ('living W', 'master'), ('living W', 'bedroom 2'), ('living E', 'bedroom 2')): print(c, {k: round(v) for k, v in row(c)[2].items()}, '%.0f%%' % (row(c)[0] * 100))
