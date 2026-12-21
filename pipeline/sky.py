"""Real daytime sky for the view out of the windows, from a Poly Haven 'puresky' HDRI (CC0).

    python3 sky.py /path/to/kloofendal_48d_partly_cloudy_puresky_2k.hdr

Writes assets/sky/day.jpg: equirectangular, 2048 x 1024, row 0 = zenith (the layout context.ts's skyData uses),
log-encoded so an 8-bit JPEG holds 0..8: v = log2(1 + x) / log2(9). Brightness is set so the band just above the
horizon averages 0.95, as the procedural sky's horizon does. The photo is turned so its sun stands at the viewer
sun's bearing, and the sun's own glare is capped (the viewer's sun light is separate). Below the horizon: plain
ground (the modelled site covers it).
"""
import math, os, sys
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'sky')
SUN_U = math.atan2(-4950, -3500) / (2 * math.pi) + 0.5          # viewer sun direction (Viewer.ts), as an equirect u
GROUND = np.array([0.33, 0.36, 0.35])                           # BGR, as skyData's ground
CAP = 7.0


def main():
    e = cv2.imread(sys.argv[1], cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR).astype(np.float32)
    e = cv2.resize(e, (2048, 1024), interpolation=cv2.INTER_AREA)
    h, w = e.shape[:2]
    y, x = np.unravel_index(np.argmax(e.sum(2)), (h, w))
    e = np.roll(e, int(round(SUN_U * w)) - x, axis=1)                  # sun to the viewer sun's bearing
    band = e[int(h * 0.44):int(h * 0.5)]
    e *= 0.95 / float(band.mean())
    e = np.minimum(e, CAP)
    rows = np.arange(h)[:, None, None]
    el = 0.5 - (rows + 0.5) / h                                        # +0.5 zenith .. -0.5 nadir
    t = np.clip(-el * 8 * math.pi, 0, 1)                               # below the horizon: blend into ground
    e = e * (1 - t) + GROUND[None, None, :] * t
    v = np.log2(1 + e) / math.log2(1 + CAP + 1)
    os.makedirs(OUT, exist_ok=True)
    cv2.imwrite(os.path.join(OUT, 'day.jpg'), np.round(np.clip(v, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print('sky written; sun moved to u = %.3f; size %d KB' % (SUN_U, os.path.getsize(os.path.join(OUT, 'day.jpg')) // 1024))


if __name__ == '__main__':
    main()
