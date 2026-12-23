"""Grey-brown wood-look vinyl planks for Plan 0's bedrooms (as in the HDB show flat): 1200 x 150 planks along x.
Writes assets/tex/vinylplank.jpg (2400 x 2400 mm, 1024 px), cement.jpg (bare cement floor, 3000 mm) and their means."""
import json, os
import numpy as np
from PIL import Image
g = {'__file__': os.path.abspath(__file__), '__name__': 'tex'}
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures_gen.py')).read(); exec(src[:src.index('meta = {}')], g)
OUT, N = g['OUT'], 1024
rng = np.random.default_rng(3)
def tileable(sx, sy, seed):          # band-limited noise that repeats at the edges, stretched along x like wood grain
    f = np.fft.fft2(np.random.default_rng(seed).normal(size=(N, N))); fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij')
    r = np.fft.ifft2(f * np.exp(-(fx / sx) ** 2 - (fy / sy) ** 2)).real; return r / r.std()
grain = 0.030 * tileable(5, 220, 1) + 0.022 * tileable(3, 60, 2) + 0.012 * tileable(30, 400, 4)
rows, L = 16, N // 2; h = N // rows; out = np.zeros((N, N))
for j in range(rows):
    off = int(rng.integers(N)); band = np.zeros((h, N))
    for k in range(2):
        sh = (int(rng.integers(N)), int(rng.integers(N))); band[:, k * L:(k + 1) * L] = np.roll(grain, sh, (0, 1))[:h, :L] + 0.80 + rng.normal(0, 0.030); band[:, k * L] = 0.60
    band[0, :] = 0.62; out[j * h:(j + 1) * h] = np.roll(band, off, 1)
out = np.clip(out, 0, 1); Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(OUT, 'vinylplank.jpg'), quality=86)
r2 = np.random.default_rng(9)
cem = 0.80 + 0.014 * tileable(4, 4, 21) + 0.012 * tileable(14, 14, 22) + 0.014 * tileable(70, 70, 23) + 0.010 * r2.normal(size=(N, N)) - 0.05 * np.clip(tileable(9, 9, 24) - 1.6, 0, 1)
cem = np.clip(cem, 0, 1); Image.fromarray((cem * 255).astype(np.uint8)).save(os.path.join(OUT, 'cement.jpg'), quality=82)
p = os.path.join(OUT, 'means.json'); m = json.load(open(p)); m['vinylplank'] = round(float(out.mean()), 3); m['cement'] = round(float(cem.mean()), 3); json.dump(m, open(p, 'w'), indent=1); print(m['vinylplank'])
