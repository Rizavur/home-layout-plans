"""The pictures on the walls: our own designs, painted in code with brush, wash and plaster texture, saved to ../assets/art/<name>.jpg.
    python3 art_gen.py          (about 20 s; same result every time)
planlib.painting() hangs them; the app maps material 'Art_Print_<name>' to the file."""
import os
import cv2
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'art')
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0


def noise(h, w, cell, seed, octaves=4, stretch=(1.0, 1.0)):
    """Smooth fractal noise, 0..1. cell: size of the largest patches in px; stretch: longer along x or y."""
    r = np.random.RandomState(seed); out = np.zeros((h, w), np.float32); a = 1.0; t = 0.0
    for _ in range(octaves):
        gh, gw = max(2, int(h / (cell * stretch[1])) + 3), max(2, int(w / (cell * stretch[0])) + 3)
        out += a * cv2.resize(r.rand(gh, gw).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= 0.5; cell = max(1.5, cell / 2.1)
    return np.clip(out / t, 0, 1)


def ramp(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mix(img, col, m): return img * (1 - m[..., None]) + (col if isinstance(col, np.ndarray) and col.ndim == 3 else np.asarray(col, np.float32)[None, None]) * m[..., None]


def relight(img, height, k=1.0):
    """Side light over a relief (paint ridges, plaster): light from the upper left."""
    gy, gx = np.gradient(cv2.GaussianBlur(height.astype(np.float32), (0, 0), 0.8)); return img * np.clip(1 + k * (-gx - gy), 0.72, 1.22)[..., None]


def paper(img, seed, k=0.03):
    h, w = img.shape[:2]; g = np.random.RandomState(seed).rand(h, w).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 0.7) - 0.5
    return img * (1 + k * 3.2 * g)[..., None]


def canvas_weave(img, k=0.022):
    h, w = img.shape[:2]; y, x = np.mgrid[0:h, 0:w]; return img * (1 + k * (np.sin(x * 2.1) * np.sin(y * 2.1)))[..., None]


def save(name, img): cv2.imwrite(os.path.join(OUT, name + '.jpg'), (np.clip(img, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86]); print(name, img.shape[1::-1])


def ridge(w, base, amp, seed, cell):
    n = noise(8, w, cell, seed, 5)[4]; return base - amp * (n - 0.45)


def hills():
    """Morning hills: washes that fade into mist, a pale sun."""
    h, w = 640, 1150; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    img = mix(np.ones((h, w, 3), np.float32) * rgb('#efe6d8'), rgb('#e2cdb4'), ramp(y, 60, 420) * 0.8); img *= (1 + 0.05 * (noise(h, w, 300, 1) - 0.5))[..., None]
    d = np.hypot(x - 800, y - 175); img = mix(img, rgb('#f7efe0'), np.exp(-(d / 210) ** 2) * 0.55); img = mix(img, rgb('#d9936b'), (1 - ramp(d, 61, 65)) * (0.80 + 0.2 * noise(h, w, 60, 3)))
    cols = ['#cdbfa9', '#b3aa95', '#94937f', '#74796a', '#565e55', '#3c443f']
    for k, c in enumerate(cols):
        top = ridge(w, 250 + 62 * k, 150 - 12 * k, 20 + k, 430 - 30 * k); m = ramp(y - top[None, :], -1.2, 1.6 + 0.3 * (5 - k))
        fade = np.clip((y - top[None, :]) / (150.0 + 12 * k), 0, 1); wash = noise(h, w, 170, 40 + k, 5, (1.8, 0.8))
        img = mix(img, rgb(c), m * (0.98 - 0.62 * fade ** 1.3 * (1 if k < 5 else 0.35)) * (0.86 + 0.22 * wash))
        img = mix(img, rgb('#efe6d8'), m * ramp(wash, 0.62, 0.86) * 0.16)
    save('hills', paper(img, 5, 0.03))


def flow():
    """A pair: broad plaster arcs that run on from one canvas to the other, one dark brush line and a clay disc."""
    h, w, gap = 1000, 815, 70; W = 2 * w + gap; y, x = np.mgrid[0:h, 0:W].astype(np.float32)
    img = np.ones((h, W, 3), np.float32) * rgb('#ebe3d5'); hgt = noise(h, W, 120, 2, 6) * 5 + noise(h, W, 16, 3, 3, (3.0, 0.7)) * 2.2
    def arc(cx, cy, r0, r1, col, seed, a=0.95):
        nonlocal img, hgt
        wob = (noise(h, W, 190, seed) - 0.5) * 26; d = np.hypot(x - cx, y - cy) + wob; m = ramp(d, r0, r0 + 4) * (1 - ramp(d, r1 - 4, r1)); ang = np.arctan2(y - cy, x - cx)
        comb = np.interp(d, np.linspace(r0, r1, 90), np.random.RandomState(seed).rand(90)) ; img = mix(img, rgb(col) * (0.95 + 0.09 * comb)[..., None], m * a); hgt = hgt * (1 - m) + m * (7 + 5 * comb + 2 * noise(h, W, 30, seed + 9))
    arc(640, 1120, 520, 900, '#d8c4a6', 11); arc(1210, -90, 430, 700, '#c9b9a4', 12); arc(960, 1010, 250, 430, '#b98a68', 13, 0.92); 
    d = np.hypot(x - 330, y - 180) + 9 * (noise(h, W, 120, 14) - 0.5); m = 1 - ramp(d, 146, 150); st = noise(h, W, 13, 15, 3, (16, 0.5)); img = mix(img, rgb('#a4553a') * (0.92 + 0.16 * st)[..., None], m * 0.94); hgt = hgt * (1 - m) + m * (6 + 7 * st)
    # a loaded brush: dark, streaky, running dry to the right
    t = np.clip((x - 150) / (W - 330.0), 0, 1); cy = 640 - 300 * np.sin(t * 2.5 + 0.25) + 60 * np.sin(t * 6.0); half = 30 * (1 - 0.35 * t); dd = (y - cy) / half
    strand = noise(120, W, 5, 31, 2, (110.0, 0.7)); hair = cv2.remap(strand, x, ((dd + 1) * 59).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)          # bristles follow the stroke
    dry = ramp(hair + 0.95 * (1 - t) ** 0.8, 0.50, 0.72); body = 1 - ramp(np.abs(dd) + 0.10 * (hair - 0.5), 0.93, 1.02); ends = ramp(x + 34 * hair, 158, 172) * (1 - ramp(x - 150 * (hair - 0.5), W - 290, W - 200)); m = body * dry * ends
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8); img = mix(img, rgb('#2f2b29'), m * 0.95); hgt += 6 * m * hair
    img = canvas_weave(relight(img, hgt, 0.085), 0.012); save('flow_a', img[:, :w]); save('flow_b', img[:, w + gap:])


def wash():
    """Ink wash: three wide sweeps of a flat brush over warm paper."""
    h, w = 640, 1170; y, x = np.mgrid[0:h, 0:w].astype(np.float32); img = np.ones((h, w, 3), np.float32) * rgb('#f0eadf') * (1 + 0.05 * (noise(h, w, 260, 1) - 0.5))[..., None]
    def sweep(cy, half, x0, x1, bend, col, seed, load=1.0):
        nonlocal img
        t = np.clip((x - x0) / float(x1 - x0), 0, 1); c = cy + bend * np.sin(t * np.pi) + 10 * np.sin(t * 7 + seed); u = (y - c) / half
        edge = (noise(h, w, 40, seed, 3, (4, 1)) - 0.5) * 0.18; body = (np.abs(u) + edge < 1).astype(np.float32); hair = noise(h, w, 10, seed + 1, 2, (90.0, 0.4)); pool = noise(h, w, 150, seed + 2, 4, (2.5, 1))
        dry = ramp(hair + 0.75 * load * (1 - t ** 1.6), 0.42, 0.72); ends = ramp(x + 40 * hair, x0, x0 + 26) * (1 - ramp(x - 90 * hair, x1 - 130, x1)); a = body * dry * ends * (0.50 + 0.42 * pool + 0.12 * (np.abs(u) > 0.86))
        img = mix(img, rgb(col), cv2.GaussianBlur(np.clip(a, 0, 1).astype(np.float32), (0, 0), 1.0))
    sweep(205, 88, 90, 1040, -26, '#b9a68c', 7, 1.1); sweep(330, 70, 190, 1110, 30, '#7d776d', 17, 0.95); sweep(452, 60, 60, 900, 18, '#2e2c2b', 27, 0.9)
    d = np.hypot(x - 965, y - 168) + 10 * (noise(h, w, 50, 5) - 0.5); img = mix(img, rgb('#b4603f'), (1 - ramp(d, 46, 50)) * (0.78 + 0.25 * noise(h, w, 40, 6)))
    save('wash', paper(img, 9, 0.032))


def sails():
    """For the children's room: small sails on calm water under a big soft sun."""
    h, w = 620, 950; y, x = np.mgrid[0:h, 0:w].astype(np.float32); img = mix(np.ones((h, w, 3), np.float32) * rgb('#f3ead9'), rgb('#ecd3b6'), ramp(y, 40, 360))
    d = np.hypot(x - 620, y - 250); img = mix(img, rgb('#e8a06c'), (1 - ramp(d, 128, 131)) * (0.86 + 0.2 * noise(h, w, 70, 2))); ph = noise(h, w, 90, 3, 4, (5, 0.6))
    for k, (y0, c) in enumerate(((330, '#b8c7c4'), (385, '#93aeb0'), (455, '#6d9097'), (535, '#4c7079'))):
        top = y0 + 7 * np.sin(x / (120.0 + 24 * k) + k * 1.7) + 3 * np.sin(x / 41.0 + k); m = ramp(y, top - 1, top + 1.5); img = mix(img, rgb(c), m * (0.93 + 0.07 * ph)); img = mix(img, rgb('#f6efe2'), m * ramp(ph, 0.66, 0.74) * 0.30)
    img = mix(img, rgb('#f3c79b'), (np.abs(x - 620) < 70 - 0.12 * (y - 330)) * (y > 345) * ramp(noise(h, w, 14, 8, 2, (9, 0.5)), 0.52, 0.62) * 0.55)
    def boat(cx, cy, s, c1, c2):
        nonlocal img
        for pts, c in (([(cx - 4 * s, cy - 6 * s), (cx - 4 * s, cy - 92 * s), (cx - 50 * s, cy - 6 * s)], c1), ([(cx + 3 * s, cy - 6 * s), (cx + 3 * s, cy - 76 * s), (cx + 36 * s, cy - 6 * s)], c2), ([(cx - 48 * s, cy), (cx + 42 * s, cy), (cx + 26 * s, cy + 17 * s), (cx - 32 * s, cy + 17 * s)], '#5b4636')):
            m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(np.array(pts) * 16, np.int32)], 255, cv2.LINE_AA, 4); img = mix(img, rgb(c), m.astype(np.float32) / 255 * (0.92 + 0.1 * ph))
    boat(270, 402, 1.25, '#fbf6ec', '#c8694a'); boat(455, 362, 0.72, '#f7e7cd', '#fbf6ec'); boat(760, 470, 1.6, '#fbf6ec', '#d9a94f')
    save('sails', paper(img, 4, 0.028))


def blocks():
    """For the desk: quarter rounds and bars on a grid, printed slightly off register."""
    h, w = 620, 860; y, x = np.mgrid[0:h, 0:w].astype(np.float32); img = np.ones((h, w, 3), np.float32) * rgb('#efe8dc'); s, ox, oy = 155, 42, 0
    C = ['#c0694a', '#2f4a4d', '#d8b06a', '#8c9a83', '#cdb9a0', '#3a3532']
    cells = [(0, 0, 'q0', 0), (1, 0, 'q3', 4), (2, 0, 'b', 1), (3, 0, 'q1', 2), (4, 0, 'c', 3), (0, 1, 'c', 1), (1, 1, 'q1', 2), (2, 1, 'q2', 0), (3, 1, 'b', 5), (4, 1, 'q0', 4), (0, 2, 'q2', 3), (1, 2, 'b', 0), (2, 2, 'c', 2), (3, 2, 'q3', 1), (4, 2, 'q2', 0), (0, 3, 'b', 4), (1, 3, 'q0', 5), (2, 3, 'q1', 3), (3, 3, 'c', 0), (4, 3, 'q3', 2)]
    ink = noise(h, w, 9, 3, 3)
    for (i, j, t, c) in cells:
        u, v = (x - ox - i * s) / s, (y - oy - j * s) / s; box = (u > 0.025) & (u < 0.975) & (v > 0.025) & (v < 0.975); P = lambda e: ramp(e * s, -0.7, 0.7)
        if t == 'c': m = P(0.40 - np.hypot(u - 0.5, v - 0.5))
        elif t == 'b': m = P(0.09 - np.abs(((v if (i + j) % 2 else u) * 3) % 1 - 0.5) * 0.5 + 0.05)
        else: cx, cy = {'0': (0, 0), '1': (1, 0), '2': (1, 1), '3': (0, 1)}[t[1]]; r = np.hypot(u - cx, v - cy); m = P(0.95 - r)
        img = mix(img, rgb(C[c]), m * box * (0.90 + 0.14 * ink) * (1 - 0.5 * ramp(ink, 0.80, 0.92)))
    save('blocks', paper(img, 6, 0.03))


def dunes(name, cols, sky, seed):
    """Sand dunes with a lit and a shaded side, fine wind ripples, in thin plaster."""
    h, w = 740, 1190; y, x = np.mgrid[0:h, 0:w].astype(np.float32); img = mix(np.ones((h, w, 3), np.float32) * rgb(sky[0]), rgb(sky[1]), ramp(y, 0, 380)); hgt = noise(h, w, 40, seed, 5) * 3
    xs = np.arange(w, dtype=np.float32)
    for k, c in enumerate(cols):
        ph = seed * 1.3 + k * 1.9; top = 235 + 98 * k + (70 - 6 * k) * np.sin(xs / (235.0 + 34 * k) + ph) + 26 * np.sin(xs / (92.0 + 15 * k) + ph * 2.1); m = ramp(y - top[None], -1, 1.6)
        slope = np.gradient(top)[None]; dy = np.clip((y - top[None]) / 210.0, 0, 1); lit = 0.5 - 1.15 * slope * (1 - dy) + 0.10 * (noise(h, w, 210, seed + k, 3) - 0.5); base = rgb(c)
        col = base[None, None] * (0.80 + 0.36 * np.clip(lit, 0, 1))[..., None]; rip = np.sin((y - top[None] * 0.9) / (4.6 + 0.9 * k) + 4.5 * noise(h, w, 150, seed + 7 + k, 3)); col = col * (1 + 0.024 * rip * (0.4 + 0.6 * dy))[..., None]
        img = mix(img, col.astype(np.float32), m); edge = np.exp(-((y - top[None] + 5) / 9.0) ** 2) * (1 - m); img = img * (1 - 0.13 * edge)[..., None]; hgt = hgt * (1 - m) + m * (4 * (k + 1) + noise(h, w, 30, seed + 20 + k, 4) * 3)
    save(name, paper(relight(img, hgt, 0.05), seed, 0.022))


def stems():
    """Three dried stems, brushed in one go each, over a soft round wash."""
    h, w = 620, 900; y, x = np.mgrid[0:h, 0:w].astype(np.float32); img = np.ones((h, w, 3), np.float32) * rgb('#f0e9dc') * (1 + 0.04 * (noise(h, w, 240, 1) - 0.5))[..., None]
    d = np.hypot((x - 520) / 1.05, y - 300) + 22 * (noise(h, w, 120, 2) - 0.5); img = mix(img, rgb('#dcbf9d'), (1 - ramp(d, 205, 214)) * (0.55 + 0.4 * noise(h, w, 160, 3)))
    r = np.random.RandomState(8)
    def leaf(px, py, a, L, W, col):
        nonlocal img
        t = np.linspace(0, 1, 26); half = W * np.sin(np.pi * t ** 0.8) * (1 - 0.25 * t); bx, by = px + L * t * np.cos(a + 0.35 * t), py + L * t * np.sin(a + 0.35 * t); nx, ny = -np.sin(a + 0.35 * t), np.cos(a + 0.35 * t)
        p = np.concatenate([np.stack([bx + nx * half, by + ny * half], 1), np.stack([bx - nx * half, by - ny * half], 1)[::-1]]); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(p * 16, np.int32)], 255, cv2.LINE_AA, 4)
        img = mix(img, rgb(col), m.astype(np.float32) / 255 * (0.60 + 0.4 * noise(h, w, 34, int(px + py) % 997, 3)))
    for (x0, lean, H, n, col, W) in ((330, -0.16, 500, 11, '#6f7259', 15), (455, 0.05, 555, 13, '#a26a4b', 13), (585, 0.22, 470, 10, '#4b5147', 16)):
        pts = [(x0 + lean * H * t + 26 * np.sin(2.2 * t + x0), 612 - H * t) for t in np.linspace(0, 1, 40)]; m = np.zeros((h, w), np.uint8); cv2.polylines(m, [np.array(np.array(pts) * 16, np.int32)], False, 255, 3, cv2.LINE_AA, 4); img = mix(img, rgb(col), m.astype(np.float32) / 255 * 0.9)
        for k in range(n):
            t = 0.22 + 0.76 * k / (n - 1.0); (px, py) = pts[int(t * 39)]; s = 1 if k % 2 else -1; leaf(px, py, -np.pi / 2 + lean + s * (0.95 - 0.45 * t), (92 - 46 * t) * (0.9 + 0.25 * r.rand()), W * (1.05 - 0.5 * t), col)
    save('stems', paper(img, 3, 0.03))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); hills(); flow(); wash(); sails(); blocks(); stems()
    dunes('dunes_clay', ['#dfcdb2', '#d0b08a', '#bd8a66', '#a2674a', '#7f4b38'], ('#f1e8da', '#ead9c2'), 3); dunes('dunes_olive', ['#ddd2ba', '#b9ae8c', '#8d8a68', '#a5714e', '#6d4a37'], ('#efe7d8', '#e5d6bd'), 9)
