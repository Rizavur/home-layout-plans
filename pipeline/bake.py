"""Bake daylight bounce into lightmaps for the web viewer (Blender / Cycles, CPU).

    python3 bake.py d [--size 2048] [--samples 64]

Writes data/lm/plan_<key>.json (per baked chunk: base64 uint16 lightmap UVs; emax) and data/lm/plan_<key>.jpg.

What is baked: the fixed parts of the flat (shell, built-ins, the default false ceiling) as they stand in the default
layout. Doors, windows that open, curtains, glass, glowing parts, loose furniture that changes with the style and
anything a layout option switches stay live in the viewer.

The lightmap holds the light that is not the sun's direct light: sky light through the windows plus every bounce
(of sun and sky). The viewer keeps the sun live (with its shadow map) and uses the lightmap instead of its flat
ambient / environment light. Stored as irradiance E (three.js units: E = pi * Cycles' diffuse light pass),
encoded sqrt(E / emax) in an 8-bit JPEG.
"""
import base64, json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')

# the viewer's realistic-mode sun (Viewer.ts): DirectionalLight 0xffe9cc, 3.0, from target + (-3500, 13000, -4950) (three: x, up, plan y)
SUN_DIR_THREE = (-3500.0, 13000.0, -4950.0)
SUN_COL = (0xff / 255, 0xe9 / 255, 0xcc / 255)
SUN_E = 3.0
SKY_R = 0.26          # sky radiance above the horizon (E on open ground ~ pi * 0.26 = 0.8, about a quarter of the sun)
GROUND_R = 0.09       # below the horizon: ground and the blocks around
# indoor lights left on during the day (an interior photographer's usual setting): emission radiance per glowing material
EMIT = {'Light_Diffuser_Opal': 1.2}
PROBE_STEP = 0.4      # light-probe grid spacing (m) for the parts that are not baked (furniture, doors, curtains ...)
PROBE_Z = (0.35, 1.1, 1.85)
SMALL_LAYERS = {'Power_Points', 'Network', 'Decor', 'LED_Strips', 'Lighting'}     # tiny parts: not worth lightmap space


def decode(b64):
    q = np.frombuffer(base64.b64decode(b64), dtype='<i2').astype(np.float64).reshape(-1, 3)
    # three: (x, up, plan y) in mm  ->  Blender: (x, -plan y, up) in m
    return np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1) / 1000.0


def srgb2lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# Only the room's own surfaces get a lightmap: their large, smooth UV islands denoise cleanly. Joinery and small
# parts (many small islands, each with its own residual noise, read as a patchy, 'rustic' finish) take their light
# from the probes instead, which blend smoothly; they still block and bounce light in the bake.
SHELL = {'Walls_and_Beams', 'Floor', 'Ceiling', 'False_Ceiling', 'Ceiling_Wood', 'Toilet_Pipe_Boxups'}


def pick(plan, shell=True):
    """Indices of the chunks to bake (shell=True) or of the other fixed parts that only cast and bounce light."""
    opt = set(h for m in plan['modes'].values() for h in m['hide']) | set(plan.get('hideDefault') or [])
    out = []
    for i, ch in enumerate(plan['chunks']):
        m = plan['mats'][ch['mat']]
        if 'door' in ch or ch['layer'] in opt or ch.get('v', 0) == 1: continue
        if ch['layer'] in SMALL_LAYERS or ch['layer'].startswith(('Curtains_', 'Win_')): continue
        if m['a'] < 0.99 or m.get('e'): continue
        if (ch['layer'] in SHELL) != shell: continue
        out.append(i)
    return out


def build(plan, idx, name='flat', reset=True):
    import bpy, bmesh
    if reset: bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {}
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    tag = bm.faces.layers.int.new('src')          # original triangle: chunk slot * 2^21 + triangle
    for slot, i in enumerate(idx):
        ch = plan['chunks'][i]
        P = decode(ch['b64'])
        if ch['mat'] not in mats:
            col = srgb2lin(np.array(plan['mats'][ch['mat']]['c'], float))
            mt = bpy.data.materials.new(name + ':' + ch['mat']); mt.use_nodes = True
            bs = mt.node_tree.nodes['Principled BSDF']
            bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = 1.0
            ob.data.materials.append(mt); mats[ch['mat']] = len(mats)
        mi = mats[ch['mat']]
        vs = [bm.verts.new(p) for p in P]
        for t in range(len(P) // 3):
            try: f = bm.faces.new((vs[3 * t], vs[3 * t + 1], vs[3 * t + 2]))
            except ValueError: continue          # degenerate
            f.material_index = mi; f[tag] = slot * (1 << 21) + t
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0006)
    bm.to_mesh(me); bm.free()
    return ob, mats


def default_chunks(plan):
    """Indices of the chunks shown in the default layout (default furniture and ceiling, nothing an option adds)."""
    opt = set(h for m in plan['modes'].values() for h in m['hide']) | set(plan.get('hideDefault') or [])
    return [i for i, ch in enumerate(plan['chunks']) if 'door' not in ch and ch['layer'] not in opt]


def emitters(plan):
    """The glowing parts that light the rooms (downlights): not baked, they only shine."""
    import bpy, bmesh
    me = bpy.data.meshes.new('lamps'); ob = bpy.data.objects.new('lamps', me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); mats = {}
    for i in default_chunks(plan):
        ch = plan['chunks'][i]
        if ch['mat'] not in EMIT: continue
        if ch['mat'] not in mats:
            mt = bpy.data.materials.new('emit_' + ch['mat']); mt.use_nodes = True; nt = mt.node_tree
            for n in list(nt.nodes):
                if n.type == 'BSDF_PRINCIPLED': nt.nodes.remove(n)
            em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.91, 0.80, 1); em.inputs['Strength'].default_value = EMIT[ch['mat']]
            nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
            ob.data.materials.append(mt); mats[ch['mat']] = len(mats)
        P = decode(ch['b64'])
        vs = [bm.verts.new(p) for p in P]
        for t in range(len(P) // 3):
            try: f = bm.faces.new((vs[3 * t], vs[3 * t + 1], vs[3 * t + 2]))
            except ValueError: continue
            f.material_index = mats[ch['mat']]
    bm.to_mesh(me); bm.free()
    print('lamps: %d faces' % len(me.polygons), flush=True)
    return ob


def probes(ob_flat):
    """Six small cards (+x -x +y -y +z -z, Blender axes) per grid point: baked, they give the light arriving from
    each side (an 'ambient cube') for the parts of the model that are not lightmapped."""
    import bpy, bmesh
    bb = np.array([v.co for v in ob_flat.data.vertices]); lo, hi = bb.min(0), bb.max(0)
    xs = np.arange(lo[0] + PROBE_STEP / 2, hi[0], PROBE_STEP); ys = np.arange(lo[1] + PROBE_STEP / 2, hi[1], PROBE_STEP)
    grid = dict(x0=float(xs[0]), y0=float(ys[0]), step=PROBE_STEP, nx=len(xs), ny=len(ys), z=list(PROBE_Z))
    n = len(xs) * len(ys) * len(PROBE_Z); cards = n * 6
    per_row = 256; rows = (cards + per_row - 1) // per_row; W, H = per_row * 4, rows * 4
    me = bpy.data.meshes.new('probes'); ob = bpy.data.objects.new('probes', me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    axes = [np.array(a, float) for a in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    h = 0.01; c = 0
    for k, z in enumerate(PROBE_Z):
        for j, y in enumerate(ys):
            for i, x in enumerate(xs):
                p = np.array([x, y, z])
                for a in axes:
                    u = np.cross(a, (0, 0, 1) if abs(a[2]) < 0.5 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(a, u)
                    q = p + a * h
                    vs = [bm.verts.new(q + h * (su * u + sv * v)) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    f = bm.faces.new(vs)
                    if f.normal.dot(a) < 0: f.normal_flip()
                    bx, by = (c % per_row) * 4, (c // per_row) * 4
                    for lp in f.loops:
                        co = np.array(lp.vert.co) - q; su, sv = np.sign(co.dot(u)), np.sign(co.dot(v))
                        lp[uvl].uv = ((bx + 2 + su * 1.5) / W, (by + 2 + sv * 1.5) / H)
                    c += 1
    bm.to_mesh(me); bm.free()
    ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = ob.visible_transmission = False
    ob.visible_camera = False
    mt = bpy.data.materials.new('probe'); mt.use_nodes = True
    mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1)
    me.materials.append(mt)
    return ob, grid, (W, H), n


def unwrap(ob, margin):
    import bpy
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin_method='FRACTION', margin=margin, rotate=True, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')


def setup_light(scene):
    import bpy
    d = np.array(SUN_DIR_THREE); d = np.array([d[0], -d[2], d[1]]); d /= np.linalg.norm(d)
    L = bpy.data.lights.new('sun', 'SUN'); L.energy = SUN_E; L.color = SUN_COL; L.angle = math.radians(0.53)
    lo = bpy.data.objects.new('sun', L); scene.collection.objects.link(lo)
    # sun light travels along its -Z: point -Z away from the sun
    from mathutils import Vector
    lo.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('sky'); scene.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    # Generated for the world = view direction; Z in -1..1 mapped to 0..1 by the ramp's positions below
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    nt.links.new(sep.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    cr = ramp.color_ramp; cr.interpolation = 'LINEAR'
    g = (GROUND_R, 0.98 * GROUND_R, 0.95 * GROUND_R, 1)
    s0 = (0.97 * SKY_R, 0.985 * SKY_R, 1.0 * SKY_R, 1); s1 = (0.92 * SKY_R, 0.96 * SKY_R, 1.02 * SKY_R, 1)
    cr.elements[0].position = 0.0; cr.elements[0].color = g
    cr.elements[1].position = 0.49; cr.elements[1].color = g
    e = cr.elements.new(0.51); e.color = s0
    e = cr.elements.new(1.0); e.color = s1
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
    return lo


def bake(ob, scene, size, samples, sun, pob, psize):
    import bpy
    img = bpy.data.images.new('lm', size, size, float_buffer=True)
    pim = bpy.data.images.new('probes', psize[0], psize[1], float_buffer=True)
    for o, im in ((ob, img), (pob, pim)):
        for mt in o.data.materials:
            nt = mt.node_tree; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = im; nt.nodes.active = tn
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = samples
    scene.cycles.max_bounces = 6; scene.cycles.diffuse_bounces = 4; scene.cycles.glossy_bounces = 0
    scene.render.threads_mode = 'FIXED'; scene.render.threads = os.cpu_count() or 2
    b = scene.render.bake; b.margin = 2; b.margin_type = 'EXTEND'; b.use_pass_color = False
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True); pob.select_set(True); bpy.context.view_layer.objects.active = ob
    out = np.zeros((size, size, 3), np.float32); pout = np.zeros((psize[1], psize[0], 3), np.float32)
    # 1) every bounce of sun and sky
    b.use_pass_direct = False; b.use_pass_indirect = True
    t = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('indirect bake %.0fs' % (time.time() - t), flush=True)
    out += np.array(img.pixels[:], np.float32).reshape(size, size, 4)[:, :, :3]
    pout += np.array(pim.pixels[:], np.float32).reshape(psize[1], psize[0], 4)[:, :, :3]
    # 2) the direct light of the sky and the lamps (the sun's direct light stays live in the viewer)
    sun.data.energy = 0.0; b.use_pass_direct = True; b.use_pass_indirect = False
    t = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('sky bake %.0fs' % (time.time() - t), flush=True)
    out += np.array(img.pixels[:], np.float32).reshape(size, size, 4)[:, :, :3]
    pout += np.array(pim.pixels[:], np.float32).reshape(psize[1], psize[0], 4)[:, :, :3]
    sun.data.energy = SUN_E
    return out * math.pi, pout * math.pi          # -> irradiance in three.js units


def denoise(E, cov):
    """Smooth the Monte-Carlo noise within each UV island only: a Gaussian that ignores texels of other islands."""
    import cv2
    n, lab = cv2.connectedComponents(cov.astype(np.uint8), connectivity=4)
    out = E
    for r, sig in ((3, 1.8), (3, 1.8)):
        acc = np.zeros_like(out); wsum = np.zeros(lab.shape, np.float32)
        P = np.pad(out, ((r, r), (r, r), (0, 0))); L = np.pad(lab, r, constant_values=0)
        H, W = lab.shape
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                w = math.exp(-(dx * dx + dy * dy) / (2 * sig * sig))
                same = (L[r + dy: r + dy + H, r + dx: r + dx + W] == lab) & (lab > 0)
                ww = same.astype(np.float32) * w
                acc += P[r + dy: r + dy + H, r + dx: r + dx + W] * ww[..., None]; wsum += ww
        out = np.where(wsum[..., None] > 0, acc / np.maximum(wsum, 1e-6)[..., None], out)
    return out


def denoise_oidn(E):
    """Intel Open Image Denoise (the copy that ships with Blender's Python module) on the lightmap."""
    import ctypes, bpy
    lib = '/usr/local/lib/python3.13/site-packages/bpy/lib'
    import importlib.util; sp = importlib.util.find_spec('bpy'); lib = os.path.join(os.path.dirname(sp.origin), 'lib') if sp and os.path.isdir(os.path.join(os.path.dirname(sp.origin), 'lib')) else lib
    ctypes.CDLL(os.path.join(lib, 'libtbb.so.12'), mode=ctypes.RTLD_GLOBAL)
    o = ctypes.CDLL(os.path.join(lib, 'libOpenImageDenoise.so.2'), mode=ctypes.RTLD_GLOBAL)
    o.oidnNewDevice.restype = ctypes.c_void_p; o.oidnNewDevice.argtypes = [ctypes.c_int]
    o.oidnCommitDevice.argtypes = [ctypes.c_void_p]
    o.oidnNewFilter.restype = ctypes.c_void_p; o.oidnNewFilter.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    o.oidnSetSharedFilterImage.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int] + [ctypes.c_size_t] * 5
    o.oidnSetFilterBool.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]
    o.oidnCommitFilter.argtypes = [ctypes.c_void_p]; o.oidnExecuteFilter.argtypes = [ctypes.c_void_p]
    o.oidnGetDeviceError.restype = ctypes.c_int; o.oidnGetDeviceError.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_char_p)]
    dev = o.oidnNewDevice(1); o.oidnCommitDevice(dev)
    src = np.ascontiguousarray(E, np.float32); dst = np.zeros_like(src); h, w = src.shape[:2]
    f = o.oidnNewFilter(dev, b'RT')
    o.oidnSetSharedFilterImage(f, b'color', src.ctypes.data, 3, w, h, 0, 0, 0)
    o.oidnSetSharedFilterImage(f, b'output', dst.ctypes.data, 3, w, h, 0, 0, 0)
    o.oidnSetFilterBool(f, b'hdr', True)
    o.oidnCommitFilter(f); o.oidnExecuteFilter(f)
    msg = ctypes.c_char_p()
    if o.oidnGetDeviceError(dev, ctypes.byref(msg)): raise RuntimeError(msg.value)
    return dst


def coverage(ob, size):
    """Texels covered by triangles in UV space (for the denoiser and dilation)."""
    import cv2
    me = ob.data; uv = me.uv_layers.active.data
    cov = np.zeros((size, size), np.uint8)
    pts = np.array([d.uv for d in uv], np.float64).reshape(-1, 2)
    for poly in me.polygons:
        tri = pts[poly.loop_start: poly.loop_start + poly.loop_total] * size
        tri[:, 1] = size - tri[:, 1]
        cv2.fillConvexPoly(cov, np.round(tri * 4).astype(np.int32), 1, lineType=cv2.LINE_8, shift=2)
    return cov


def calm_colour(E, keep=0.4):
    """Indoor light is close to neutral: keep only part of the colour variation (bounce tints, sky blue), so the bake
    reads as clean light rather than tinted, dirty patches."""
    Y = (0.2126 * E[..., 0] + 0.7152 * E[..., 1] + 0.0722 * E[..., 2])[..., None]
    return Y + keep * (E - Y)


def calm(E, cov):
    """Lightmap: smooth the colour (not the brightness) widely inside each island, then calm it."""
    Y = (0.2126 * E[..., 0] + 0.7152 * E[..., 1] + 0.0722 * E[..., 2])[..., None]
    ratio = E / np.maximum(Y, 1e-5)
    ratio = denoise(denoise(ratio, cov), cov)
    return calm_colour(Y * ratio)


def smooth_probes(pv, n=2):
    """Average each probe with its six neighbours (light varies slowly in a room; this removes the bake noise)."""
    for _ in range(n):
        acc = pv * 2.0; w = 2.0
        for ax in range(3):
            for sh in (-1, 1):
                r = np.roll(pv, sh, axis=ax)
                idx = [slice(None)] * 5; idx[ax] = 0 if sh == 1 else -1; r[tuple(idx)] = pv[tuple(idx)]
                acc = acc + r; w += 1.0
        pv = acc / w
    return pv


def fill_invalid(pv, valid):
    """Give probes inside solids the average of their valid neighbours (repeatedly), so blending never pulls in black."""
    pv = pv.copy(); ok = valid.copy()
    for _ in range(40):
        if ok.all(): break
        acc = np.zeros_like(pv); cnt = np.zeros(ok.shape)
        for ax in range(3):
            for sh in (-1, 1):
                r = np.roll(pv * ok[..., None, None], sh, axis=ax); m = np.roll(ok, sh, axis=ax).astype(float)
                idx = [slice(None)] * 3; idx[ax] = 0 if sh == 1 else -1; r[tuple(idx)] = 0; m[tuple(idx)] = 0
                acc += r; cnt += m
        new = (~ok) & (cnt > 0)
        pv[new] = acc[new] / cnt[new][..., None, None]; ok = ok | new
    return pv


def main():
    key = sys.argv[1]
    size = int(sys.argv[sys.argv.index('--size') + 1]) if '--size' in sys.argv else 2048
    samples = int(sys.argv[sys.argv.index('--samples') + 1]) if '--samples' in sys.argv else 64
    plan = json.load(open(os.path.join(DATA, 'plan_%s.json' % key)))
    idx = pick(plan)
    print('baking %d of %d chunks, %d triangles' % (len(idx), len(plan['chunks']), sum(plan['chunks'][i]['n'] for i in idx) // 3), flush=True)
    import bpy
    t = time.time(); ob, _ = build(plan, idx); build(plan, pick(plan, shell=False), 'occluders', reset=False); print('mesh %.0fs, %d faces' % (time.time() - t, len(ob.data.polygons)), flush=True)
    t = time.time(); unwrap(ob, 3.0 / size); print('unwrap %.0fs' % (time.time() - t), flush=True)
    scene = bpy.context.scene; sun = setup_light(scene); emitters(plan)
    pob, grid, psize, npr = probes(ob)
    E, PE = bake(ob, scene, size, samples, sun, pob, psize)           # rows bottom-up (Blender)
    E = E[::-1]                                       # top-down image rows
    cov = coverage(ob, size)
    np.save('/tmp/lm_raw_%s.npy' % key, E)
    E = calm(denoise(denoise_oidn(E), cov), cov)
    # UVs per original triangle corner, per chunk
    me = ob.data; uv = np.array([d.uv for d in me.uv_layers.active.data], np.float64).reshape(-1, 2)
    src = me.attributes['src'].data
    per = {}
    for poly in me.polygons:
        s = src[poly.index].value; slot, t = s >> 21, s & ((1 << 21) - 1)
        per.setdefault(slot, {})[t] = uv[poly.loop_start: poly.loop_start + 3]
    out = {'v': 1, 'size': size}
    emax = float(np.percentile(E[cov > 0], 99.5)) * 1.1
    out['emax'] = round(emax, 4)
    uvs = {}
    for slot, i in enumerate(idx):
        n = plan['chunks'][i]['n']; a = np.zeros((n, 2), np.float64)
        for t, q in per.get(slot, {}).items(): a[3 * t: 3 * t + 3] = q
        # face order kept by bmesh: the loops of a face follow its original vertex order
        uvs[str(i)] = base64.b64encode(np.clip(np.round(a * 65535), 0, 65535).astype('<u2').tobytes()).decode()
    out['uv'] = uvs
    # the viewer applies a chunk's lightmap only while the chunk is unchanged (rebuilt plans need a new bake)
    out['chk'] = {str(i): plan['chunks'][i]['b64'][:16] + plan['chunks'][i]['b64'][-16:] for i in idx}
    # probes: card c's light at texels (bx+1..bx+2, by+1..by+2) of the probe image (rows bottom-up)
    c = np.arange(npr * 6); bx, by = (c % 256) * 4, (c // 256) * 4
    pv = sum(PE[by + dy, bx + dx] for dy in (1, 2) for dx in (1, 2)) / 4.0      # (cards, 3)
    pv = pv.reshape(len(grid['z']), grid['ny'], grid['nx'], 6, 3)
    # to plan axes (x east, y south, mm): Blender y = -plan y, so flip the rows and swap the +y / -y cards
    pv = pv[:, ::-1][:, :, :, [0, 1, 3, 2, 4, 5]]
    grid = dict(x0=round(grid['x0'] * 1000), y0=round(-(grid['y0'] + (grid['ny'] - 1) * PROBE_STEP) * 1000), step=round(PROBE_STEP * 1000),
                nx=grid['nx'], ny=grid['ny'], z=[round(z * 1000) for z in grid['z']])
    valid = pv.max(axis=(3, 4)) > 2e-4                                           # inside a wall or a closed cabinet: no light at all
    pv = fill_invalid(pv, valid); pv = smooth_probes(pv); pv = calm_colour(pv)
    from probes_fix import seal; pv = seal(grid, pv)                         # outdoor light must not leak in through the outer walls
    pmax = float(np.percentile(pv, 99.5)) * 1.1
    grid['emax'] = round(pmax, 4)
    grid['b64'] = base64.b64encode(np.round(np.sqrt(np.clip(pv / pmax, 0, 1)) * 255).astype(np.uint8).tobytes()).decode()
    grid['valid'] = round(float(valid.mean()), 3)
    out['probes'] = grid
    os.makedirs(os.path.join(DATA, 'lm'), exist_ok=True)
    import cv2
    enc = np.round(np.sqrt(np.clip(E / emax, 0, 1)) * 255)
    cv2.imwrite(os.path.join(DATA, 'lm', 'plan_%s.png' % key), cv2.cvtColor(enc.astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])   # lossless: JPEG noise shows once the viewer brightens indoor light
    out['img'] = 'plan_%s.png' % key
    json.dump(out, open(os.path.join(DATA, 'lm', 'plan_%s.json' % key), 'w'), separators=(',', ':'))
    print('done: emax %.3f, mean E %.3f' % (emax, float(E[cov > 0].mean())), flush=True)


if __name__ == '__main__':
    main()
