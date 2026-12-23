"""600 x 1200 marble-look floor tile for Plan K: warm mottling with fine white veins, a different cut in every tile.
Writes assets/tex/tilemarble.jpg (2400 x 2400 mm, 2048 px) and creamstone.jpg (the slab without joints) and adds its mean to means.json."""
import json, os, sys, types
import numpy as np
from PIL import Image
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures_gen.py')).read()
g = {'__file__': os.path.abspath(__file__), '__name__': 'tex'}; exec(src[:src.index('meta = {}')], g)
fbm, veins, OUT = g['fbm'], g['veins'], g['OUT']
N = 2048
cloud = np.clip(fbm(N, 5, 6, 0.55, seed=501), -2.2, 2.2); soft = np.clip(fbm(N, 2, 3, 0.5, seed=511), -2, 2)
v = np.clip(1.0 * veins(N, 3, 0.022, 0.9, 520) + 0.7 * veins(N, 6, 0.016, 0.8, 540) + 0.35 * veins(N, 4, 0.10, 0.9, 560), 0, 1)
stone = 0.875 + 0.010 * cloud + 0.008 * soft + 0.115 * v
cols, rows = 2, 4                                   # 1200 along x (u), 600 along y (v)
tw, th = N // cols, N // rows
r = np.random.default_rng(5); out = np.zeros((N, N))
for j in range(rows):
    for i in range(cols):
        cut = np.roll(stone, (int(r.integers(N)), int(r.integers(N))), (0, 1))[:th, :tw]
        if r.random() < 0.5: cut = cut[:, ::-1]
        if r.random() < 0.5: cut = cut[::-1, :]
        out[j * th:(j + 1) * th, i * tw:(i + 1) * tw] = cut + r.normal(0, 0.005)
for j in range(rows): out[j * th:j * th + 2, :] = 0.76
for i in range(cols): out[:, i * tw:i * tw + 2] = 0.76
out = np.clip(out, 0, 1)
Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(OUT, 'tilemarble.jpg'), quality=86)
slab = np.clip(0.90 + 0.014 * cloud + 0.010 * soft + 0.060 * v - 0.035 * np.clip(veins(N, 5, 0.05, 1.0, 610), 0, 1), 0, 1)      # the same stone as one slab: TV panel
Image.fromarray((slab * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, 'creamstone.jpg'), quality=86)
p = os.path.join(OUT, 'means.json'); m = json.load(open(p)); m['tilemarble'] = round(float(out.mean()), 3); m['creamstone'] = round(float(slab.mean()), 3); json.dump(m, open(p, 'w'), indent=1)
print(m['tilemarble'], os.path.getsize(os.path.join(OUT, 'tilemarble.jpg')))
