"""Finishes for the open kitchen's folding front (doorway pair + four panels over the counter), after the four kitchens in the
reference reel: oak slats, white frames with arched bars, brass frames with reeded glass, and a white grid under a fixed arched
window. Every finish is drawn closed on its own layer 'Kitchen_Glass_Closed_<Name>' (doors.py hangs the leaves) with its track,
pelmet or fixed parts on 'Kitchen_Glass_Head_<Name>'; the page shows one finish at a time."""
import math
import planlib as P

YC = 6750                                                          # plane of the panels; the dining side is towards smaller y
DOORWAY, COUNTER = (3990.0, 4939.0, 2, 0.0), (4940.0, 7240.0, 4, 900.0)           # x from, to, leaves, sill (doors.GLASS_SETS)
TOP = 2215.0
NAMES = {'black': 'Black', 'white': 'White', 'slat': 'Slat', 'arch': 'Arch', 'brass': 'Brass', 'grid': 'Grid'}


def layers(): return ['Kitchen_Glass_%s_%s' % (p, n) for n in NAMES.values() for p in ('Closed', 'Head')]


def mats(c):
    M = c.MATS
    M['oslat'] = ('Oak_Slat_Natural', 186, 154, 118, 255); M['oslatd'] = ('Shadow_Gap_Oak_Slat', 92, 73, 56, 255)
    M['kwhite'] = ('Kitchen_Frame_White', 240, 240, 237, 255); M['kclear'] = ('Glass_Kitchen_Clear', 214, 226, 224, 44); M['kwall'] = ('Wall_Paint_White', 243, 243, 241, 255)
    M['kbrass'] = ('Brass_Brushed_Frame', 186, 152, 98, 255); M['kreed'] = ('Glass_Fluted_Reeded', 222, 230, 230, 150); M['krib'] = ('Glass_Fluted_Rib', 176, 190, 192, 120)


def leaves(s):
    (x0, x1, n, z) = s; w = (x1 - x0) / n
    return [(x0 + k * w + (1 if k else 0), x0 + (k + 1) * w - (1 if k < n - 1 else 0), k) for k in range(n)]


def frame(c, it, a, b, z0, z1, t, fr, m, rail=None):
    y0, y1 = YC - t / 2.0, YC + t / 2.0; rb = rail or fr
    c.B(it, a, a + fr, y0, y1, z0, z1, m); c.B(it, b - fr, b, y0, y1, z0, z1, m)
    c.B(it, a + fr, b - fr, y0, y1, z0, z0 + rb, m); c.B(it, a + fr, b - fr, y0, y1, z1 - fr, z1, m)


def arc(it, cx, cz, r, a0, a1, w, t, m, n=16):
    """A curved glazing bar: r is its outer radius, angles in degrees from +x."""
    y0, y1 = YC - t / 2.0, YC + t / 2.0; R = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n); q = lambda r_: (cx + r_ * math.cos(a), cz + r_ * math.sin(a)); i, o = q(r - w), q(r)
        R.append([(i[0], y0, i[1]), (o[0], y0, o[1]), (o[0], y1, o[1]), (i[0], y1, i[1])])
    P.sweep(it, R, m)


def lever(c, it, x, z, s, m):
    """Small window lever on the dining and the kitchen face (s: which way it points along x)."""
    for d in (-1, 1):
        y = YC + d * 17; P.tube(it, [(x, y, z), (x, y + d * 26, z)], 7, m, 12); P.tube(it, [(x, y + d * 24, z + 6), (x, y + d * 24, z - 88)], 6, m, 12)


def slats(c, it, a, b, y0, y1, z0, z1, n):
    """n oak battens filling a..b, with a dark gap between."""
    p = (b - a) / float(n)
    for k in range(n): c.B(it, a + k * p + 6, a + (k + 1) * p - 6, y0, y1, z0, z1, 'oslat')


def finish_slat(c):
    """1 - Oak slats: when shut the kitchen reads as one slatted wall; the counter front and the pelmet carry the same slats."""
    it = c.item('Kitchen_Folding_Panels_Oak_Slats_CLOSED', 'Kitchen_Glass_Closed_Slat')
    for (s, n) in ((DOORWAY, 13), (COUNTER, 16)):
        for (a, b, k) in leaves(s):
            z0 = s[3] + (6 if s is DOORWAY else 3)
            c.B(it, a, b, YC - 4, YC + 12, z0, TOP - 3, 'oslat'); c.B(it, a, b, YC - 6, YC - 4, z0, TOP - 3, 'oslatd'); slats(c, it, a, b, YC - 24, YC - 6, z0, TOP - 3, n)
    it = c.item('Kitchen_Oak_Slat_Pelmet_and_Counter_Front', 'Kitchen_Glass_Head_Slat')
    x0, x1 = DOORWAY[0], COUNTER[1]; n = int(round((x1 - x0) / 36.0))
    c.B(it, x0, x1, 6735, 6765, 2217, 2250, 'metal')
    c.B(it, x0, x1, 6689, 6699, 2134, 2248, 'oslatd'); slats(c, it, x0, x1, 6672, 6689, 2134, 2248, n); c.B(it, x0, x1, 6699, 6712, 2190, 2248, 'oslatd')
    c.B(it, COUNTER[0], x1, 6697, 6699.5, 104, 868, 'oslatd'); slats(c, it, COUNTER[0], x1, 6691, 6697, 104, 868, 64)


def finish_arch(c):
    """2 - White frames, clear glass; each pair of leaves shares one arch, with a slim margin at its sides."""
    it = c.item('Kitchen_Folding_Panels_White_Arched_Bars_CLOSED', 'Kitchen_Glass_Closed_Arch'); W = 'kwhite'; fr, t, bar = 46, 34, 20
    for s in (DOORWAY, COUNTER):
        for (a, b, k) in leaves(s):
            z0, z1 = s[3] + (6 if s is DOORWAY else 3), TOP - 3; frame(c, it, a, b, z0, z1, t, fr, W, 90 if s is DOORWAY else 60)
            left = k % 2 == 0; j = b if left else a                                            # the joint in the middle of the pair
            r = (b - a) * .70; e = j - r if left else j + r; zs = z1 - fr - r - 2                # arch leg and springing line
            y0, y1 = YC - 12, YC + 12; B = lambda u, v, p, q: c.B(it, min(u, v), max(u, v), y0, y1, p, q, W)
            B(e, e + (bar if left else -bar), z0 + fr, zs)
            lim = math.degrees(math.acos((fr - 4) / r)); arc(it, j, zs, r, 180 if left else 0, (180 - lim) if left else lim, bar, 24, W)
            ia, ib = a + fr, b - fr; B(ia, ib, zs - bar / 2.0, zs + bar / 2.0)
            if s is DOORWAY: B(ia, ib, 890, 910)
            c.B(it, ia, ib, YC - 3, YC + 3, z0 + fr, z1 - fr, 'kclear')
    lever(c, it, COUNTER[0] + 24, 1420, 1, 'steel'); lever(c, it, DOORWAY[1] - 24, 1080, 1, 'steel')
    it = c.item('Kitchen_White_Track_and_Jambs', 'Kitchen_Glass_Head_Arch'); c.B(it, 3990, 7240, 6728, 6772, TOP, 2250, 'kwhite')


def finish_brass(c):
    """3 - Slim brass frames with reeded glass: plain panes over the counter, an arch and three bars in the doorway."""
    it = c.item('Kitchen_Folding_Panels_Brass_Reeded_Glass_CLOSED', 'Kitchen_Glass_Closed_Brass'); W = 'kbrass'; fr, t, bar = 24, 26, 12
    for s in (DOORWAY, COUNTER):
        for (a, b, k) in leaves(s):
            z0, z1 = s[3] + (6 if s is DOORWAY else 3), TOP - 3; frame(c, it, a, b, z0, z1, t, fr, W); ia, ib = a + fr, b - fr
            c.B(it, ia, ib, YC - 3, YC + 3, z0 + fr, z1 - fr, 'kreed'); n = int((ib - ia) / 26.0); p = (ib - ia) / n
            for i in range(1, n): c.B(it, ia + i * p - 1.5, ia + i * p + 1.5, YC - 4.6, YC + 4.6, z0 + fr, z1 - fr, 'krib')
            if s is DOORWAY:
                left = k % 2 == 0; j = b if left else a; r = (b - a) - 78; zs = z1 - fr - r - 40; e = j - r if left else j + r
                c.B(it, min(e, e + (bar if left else -bar)), max(e, e + (bar if left else -bar)), YC - 9, YC + 9, z0 + fr, zs, W)
                lim = math.degrees(math.acos((fr - 3) / r)); arc(it, j, zs, r, 180 if left else 0, (180 - lim) if left else lim, bar, 18, W)
                for z in (560, 1090, 1620): c.B(it, ia, ib, YC - 9, YC + 9, z - bar / 2.0, z + bar / 2.0, W)
    for (x, z) in ((COUNTER[0] + 12, 1500), (DOORWAY[1] - 12, 1060)): c.B(it, x - 6, x + 6, YC - 40, YC - 28, z - 110, z + 110, W); [c.B(it, x - 5, x + 5, YC - 30, YC - 12, z + q - 5, z + q + 5, W) for q in (-90, 90)]
    it = c.item('Kitchen_Brass_Track', 'Kitchen_Glass_Head_Brass'); c.B(it, 3990, 7240, 6734, 6766, TOP, 2250, 'kbrass')


def finish_grid(c):
    """4 - White grid windows folding under a fixed window with rounded top corners; the doorway pair has the same grid."""
    it = c.item('Kitchen_Folding_Windows_White_Grid_CLOSED', 'Kitchen_Glass_Closed_Grid'); W = 'kwhite'; fr, t, bar = 42, 34, 18; ZT = 1806.0
    for s in (DOORWAY, COUNTER):
        for (a, b, k) in leaves(s):
            z0, z1 = s[3] + (6 if s is DOORWAY else 3), (TOP if s is DOORWAY else ZT) - 3; rows = 6 if s is DOORWAY else 3; low = 110 if s is DOORWAY else fr
            frame(c, it, a, b, z0, z1, t, fr, W, low); ia, ib, m = a + fr, b - fr, (a + b) / 2.0
            c.B(it, m - bar / 2.0, m + bar / 2.0, YC - 11, YC + 11, z0 + low, z1 - fr, W); h = (z1 - fr - z0 - low) / rows
            for i in range(1, rows): z = z0 + low + i * h; c.B(it, ia, ib, YC - 10, YC + 10, z - bar / 2.0, z + bar / 2.0, W)
            c.B(it, ia, ib, YC - 3, YC + 3, z0 + low, z1 - fr, 'kclear')
    lever(c, it, COUNTER[0] + 21, 1380, 1, 'steel'); lever(c, it, DOORWAY[1] - 21, 1080, 1, 'steel')
    it = c.item('Kitchen_Fixed_Arched_Window_over_the_Counter', 'Kitchen_Glass_Head_Grid'); x0, x1 = COUNTER[0], COUNTER[1]; z0, z1, r = ZT, 2250.0, 330.0
    y0, y1 = YC - 19, YC + 19
    c.B(it, x0, x1, y0, y1, z0, z0 + 42, W); c.B(it, x0, x0 + 40, y0, y1, z0 + 42, z1 - r, W); c.B(it, x1 - 40, x1, y0, y1, z0 + 42, z1 - r, W); c.B(it, x0 + r, x1 - r, y0, y1, z1 - 40, z1, W)
    arc(it, x0 + r, z1 - r, r, 180, 90, 40, 38, W); arc(it, x1 - r, z1 - r, r, 0, 90, 40, 38, W)
    for (cx, s) in ((x0 + r, -1), (x1 - r, 1)):                                                     # plaster in the two corners, flush with the wall above
        pts = [(cx + s * r * math.sin(math.pi / 2 * k / 14), z1 - r + r * math.cos(math.pi / 2 * k / 14)) for k in range(15)]
        for (p, q) in zip(pts, pts[1:]):
            ring = [p, q, (q[0], z1), (p[0], z1)]; ring = ring if s > 0 else ring[::-1]
            P.sweep(it, [[(x, y, z) for (x, z) in ring] for y in (6700.5, 6800)], 'kwall')
    gx0, gx1, gz = x0 + 40, x1 - 40, z0 + 42; c.B(it, gx0, gx1, YC - 3, YC + 3, gz, z1 - r, 'kclear'); c.B(it, x0 + r, x1 - r, YC - 3, YC + 3, z1 - r, z1 - 40, 'kclear')
    for (cx, s) in ((x0 + r, -1), (x1 - r, 1)):
        for k in range(8):
            u0, u1 = (r - 40) * k / 8.0, (r - 40) * (k + 1) / 8.0; c.B(it, min(cx + s * u0, cx + s * u1), max(cx + s * u0, cx + s * u1), YC - 3, YC + 3, z1 - r, z1 - r + math.sqrt(max(0.0, (r - 40) ** 2 - u1 ** 2)) + 6, 'kclear')
    n = 8; w = (x1 - x0) / n; zm = (z0 + 42 + z1 - 40) / 2.0
    for k in range(1, n):
        x = x0 + k * w; top = z1 - 40
        for cx in (x0 + r, x1 - r):
            if (cx == x0 + r and x < cx) or (cx == x1 - r and x > cx): top = z1 - r + math.sqrt((r - 40) ** 2 - (x - cx) ** 2)
        c.B(it, x - 9, x + 9, YC - 11, YC + 11, gz, top + 3, W)
    e = r - math.sqrt(r * r - max(0.0, zm - (z1 - r)) ** 2) if zm > z1 - r else 0
    c.B(it, x0 + 40 + e, x1 - 40 - e, YC - 10, YC + 10, zm - 9, zm + 9, W)
    c.B(it, DOORWAY[0], DOORWAY[1], 6728, 6772, TOP, 2250, W)


def all_(c):
    """The two opaque glass finishes the plans always had, and the four from the reel."""
    mats(c)
    c.MATS['gl_black'] = ('Kitchen_Glass_Black_Opaque', 30, 31, 34, 255); c.MATS['gl_white'] = ('Kitchen_Glass_White_Opaque', 240, 240, 237, 255)
    for (n, gm) in (('Black', 'gl_black'), ('White', 'gl_white')):
        it = c.item('Kitchen_Glass_Track_and_Head_' + n, 'Kitchen_Glass_Head_' + n); c.B(it, 3990, 7240, 6735, 6765, 2215, 2250, 'metal')
        it = c.item('Kitchen_Bifold_Glass_CLOSED_' + n, 'Kitchen_Glass_Closed_' + n)
        # drawn closed; the viewer folds the panels (counter set to the tall units, doorway pair to the wall)
        P.bifold(c, it, 4940, 7240, YC, 900, 2215, 4, 'closed', glass=gm); P.bifold(c, it, 3990, 4939, YC, 0, 2215, 2, 'closed', glass=gm)
    finish_slat(c); finish_arch(c); finish_brass(c); finish_grid(c)
