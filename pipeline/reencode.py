"""Re-encode a plan's lightmap from its raw bake (no re-bake).

    python3 reencode.py d [raw.npy]

bake.py keeps the raw, un-denoised lightmap as /tmp/lm_raw_<key>.npy (rows top-down). This script rebuilds the
island coverage from the saved UVs, denoises as bake.py does, and writes the lightmap as a lossless PNG
(data/lm/plan_<key>.png): JPEG blocks and ringing, small on their own, turn into visible mottling on flat walls
once the viewer brightens indoor light for its exposure.
"""
import base64, json, os, sys
import numpy as np, cv2
import bake


def coverage_from_uvs(lm, size):
    cov = np.zeros((size, size), np.uint8)
    for b in lm['uv'].values():
        U = np.frombuffer(base64.b64decode(b), '<u2').astype(np.float64).reshape(-1, 3, 2) / 65535.0
        P = np.stack([U[..., 0] * size, (1 - U[..., 1]) * size], -1)
        for tri in P:
            cv2.fillConvexPoly(cov, np.round(tri * 4).astype(np.int32), 1, lineType=cv2.LINE_8, shift=2)
    return cov


def main():
    key = sys.argv[1]
    raw = sys.argv[2] if len(sys.argv) > 2 else '/tmp/lm_raw_%s.npy' % key
    p = os.path.join(bake.DATA, 'lm', 'plan_%s.json' % key)
    lm = json.load(open(p)); size = lm['size']
    E = np.load(raw).astype(np.float32)
    cov = coverage_from_uvs(lm, size)
    E = bake.calm(bake.denoise(bake.denoise_oidn(E), cov), cov)
    emax = float(np.percentile(E[cov > 0], 99.5)) * 1.1
    enc = np.round(np.sqrt(np.clip(E / emax, 0, 1)) * 255).astype(np.uint8)
    cv2.imwrite(os.path.join(bake.DATA, 'lm', 'plan_%s.png' % key), cv2.cvtColor(enc, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    lm['emax'] = round(emax, 4); lm['img'] = 'plan_%s.png' % key
    json.dump(lm, open(p, 'w'), separators=(',', ':'))
    old = os.path.join(bake.DATA, 'lm', 'plan_%s.jpg' % key)
    print(key, 'emax %.3f' % emax, 'png %d KB' % (os.path.getsize(os.path.join(bake.DATA, 'lm', 'plan_%s.png' % key)) // 1024),
          'jpg %d KB' % (os.path.getsize(old) // 1024 if os.path.exists(old) else 0))


if __name__ == '__main__':
    main()
