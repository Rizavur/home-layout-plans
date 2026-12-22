"""Real (scanned) material detail maps from Poly Haven (CC0), replacing the generated ones for the materials
where a procedural pattern reads as fake: marble, walnut, oak, leather, fabric and the throw.

    python3 textures_real.py /path/to/polyhaven /path/to/ambientcg
        Poly Haven: one folder per asset with diff.jpg, nor_gl.jpg; ambientCG: the unzipped 1K-JPG sets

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
    # ambientCG (CC0): folder <asset>/ with <asset>_1K-JPG_Color.jpg and _NormalGL.jpg
    'travertine': ('acg:Travertine009', 1.0, True),
    'quartz': ('acg:Tiles043', 0.6, False),
    'sintered': ('acg:Marble014', 0.9, False),
    'boucle': ('acg:Fabric066', 1.3, True),
    'onyx': ('acg:Onyx015', 1.1, False),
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
    src = sys.argv[1]; acg = sys.argv[2] if len(sys.argv) > 2 else None
    means = json.load(open(os.path.join(OUT, 'means.json')))
    for name, (asset, contrast, nrm) in SETS.items():
        if asset.startswith('acg:'):
            if not acg: continue
            a = asset[4:]; cpath = os.path.join(acg, a, a + '_1K-JPG_Color.jpg'); npath = os.path.join(acg, a, a + '_1K-JPG_NormalGL.jpg')
        else:
            cpath = os.path.join(src, asset, 'diff.jpg'); npath = os.path.join(src, asset, 'nor_gl.jpg')
        d = cv2.imread(cpath)
        if d is None: print('missing', asset); continue
        d = cv2.resize(d, (1024, 1024), interpolation=cv2.INTER_AREA)
        m = neutral(d, contrast)
        cv2.imwrite(os.path.join(OUT, name + '.jpg'), m, [cv2.IMWRITE_JPEG_QUALITY, 88])
        means[name] = round(float(cv2.cvtColor(m, cv2.COLOR_BGR2GRAY).mean() / 255), 3)
        if nrm:
            n = cv2.imread(npath)
            if n is not None:
                cv2.imwrite(os.path.join(OUT, name + '_n.jpg'), cv2.resize(n, (1024, 1024), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(name, asset, means[name])
    json.dump(means, open(os.path.join(OUT, 'means.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
