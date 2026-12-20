"""Real (scanned) material detail maps from Poly Haven (CC0), replacing the generated ones for the materials
where a procedural pattern reads as fake: marble, walnut, oak, leather, fabric and the throw.

    python3 textures_real.py /path/to/polyhaven      (one folder per asset: diff.jpg, nor_gl.jpg)

The viewer keeps its scheme (textures.ts): the theme gives a material its colour, and the map only adds pattern.
So each scan is made nearly neutral: its brightness variation is kept whole, its colour variation at 35 %, its
average colour removed. means.json gets each map's mean brightness, so the viewer can keep the average tone.
"""
import json, os, sys
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'tex')

# output name -> (Poly Haven asset, contrast of the brightness pattern, keep a normal map)
SETS = {
    'marble': ('white_marble', 1.0, False),
    'walnut': ('walnut_veneer', 1.0, True),
    'oak': ('oak_veneer_01', 1.0, True),
    'leather': ('leather_white', 1.6, True),
    'fabric': ('rough_linen', 1.3, True),
    'rug': ('hessian_230', 1.0, True),
}


def neutral(img, contrast, chroma=0.35):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    Lm = L.mean()
    # brightness pattern around a light mean (the theme colour carries the tone), colour variation reduced
    L2 = np.clip(232 + (L - Lm) * contrast * (232 / max(Lm, 1)) ** 0.5, 0, 255)
    a2 = 128 + (a - a.mean()) * chroma; b2 = 128 + (b - b.mean()) * chroma
    out = cv2.cvtColor(np.dstack([L2, a2, b2]).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return out


def main():
    src = sys.argv[1]
    means = json.load(open(os.path.join(OUT, 'means.json')))
    for name, (asset, contrast, nrm) in SETS.items():
        d = cv2.imread(os.path.join(src, asset, 'diff.jpg'))
        if d is None: print('missing', asset); continue
        d = cv2.resize(d, (1024, 1024), interpolation=cv2.INTER_AREA)
        m = neutral(d, contrast)
        cv2.imwrite(os.path.join(OUT, name + '.jpg'), m, [cv2.IMWRITE_JPEG_QUALITY, 88])
        means[name] = round(float(cv2.cvtColor(m, cv2.COLOR_BGR2GRAY).mean() / 255), 3)
        if nrm:
            n = cv2.imread(os.path.join(src, asset, 'nor_gl.jpg'))
            if n is not None:
                cv2.imwrite(os.path.join(OUT, name + '_n.jpg'), cv2.resize(n, (1024, 1024), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(name, asset, means[name])
    json.dump(means, open(os.path.join(OUT, 'means.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
