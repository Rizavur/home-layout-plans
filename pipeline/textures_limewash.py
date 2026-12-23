"""Limewash: soft overlapping brush marks in one tone, for the plaster walls of Plan A. Writes assets/tex/limewash.jpg
(2400 mm, 1024 px, tileable) and its mean brightness."""
import json, os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'tex'); N = 1024
fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij')
def noise(sx, sy, ang, seed):
    a = np.radians(ang); u = fx * np.cos(a) + fy * np.sin(a); v = -fx * np.sin(a) + fy * np.cos(a)
    f = np.fft.fft2(np.random.default_rng(seed).normal(size=(N, N))); r = np.fft.ifft2(f * np.exp(-(u / sx) ** 2 - (v / sy) ** 2)).real; return r / r.std()
cloud = noise(4, 4, 0, 1) * 0.5 + noise(9, 9, 0, 2) * 0.35
w = 0.5 + 0.5 * np.tanh(noise(6, 6, 0, 3) * 0.8); strokes = w * noise(14, 30, 48, 4) + (1 - w) * noise(14, 30, -42, 5)        # soft crossing brush marks
img = 0.90 + 0.017 * cloud + 0.0055 * strokes + 0.004 * noise(90, 90, 0, 6)
img = np.clip(img, 0, 1); Image.fromarray((img * 255).astype(np.uint8)).save(os.path.join(OUT, 'limewash.jpg'), quality=86)
p = os.path.join(OUT, 'means.json'); m = json.load(open(p)); m['limewash'] = round(float(img.mean()), 3); json.dump(m, open(p, 'w'), indent=1); print(m['limewash'])
