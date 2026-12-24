// The world outside the flat, set out from the development's published site plan and storey plan: the neighbouring blocks at their
// real outlines, angles and heights, the courtyard with its playgrounds, linkways and trees eight storeys below, the older
// estates beyond, and (commonArea.ts) the corridor and lift lobby outside the main door.
// Plan +x points real west and plan +y real north: the living room and bedrooms face south over the courtyard, the main door north.
//
// Only shown when the camera is inside the flat; plan and overview shots keep the plain background.
import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { commonArea } from './commonArea';

/** height of the flat's floor above the ground (8th storey over a void deck) */
export const FLOOR_HEIGHT = 20600;
export const STOREY = 2800;
const DECK = FLOOR_HEIGHT - 6 * STOREY;                    // ground-floor void deck: 3.8 m
export const GROUND = -FLOOR_HEIGHT;

/** A block wing: an oriented rectangle. a = angle (degrees), L along it, D deep; front: which long side has the living rooms. */
interface Wing { x: number; y: number; L: number; D: number; a: number; storeys: number; front: 1 | -1; units: number; old?: boolean }

type V2 = [number, number];
const A = 103.5, ax = (px: number) => (680 - px) * A, ay = (py: number) => (497 - py) * A;       // courtyard details, off the enlarged site plan
// 1 — the blocks of our own precinct: their outlines traced corner by corner off the site plan at its printed scale (67.3 mm a pixel), in plan
// millimetres and turned to our flat's own axes. The nearest corner of the block opposite stands 17 m from the bedroom windows, 22-23 m from the living room.
// p: outline, s: storeys, f: the way its living rooms face (null: lift and stair cores)
interface Block { p: V2[]; s: number; f: V2 | null }
const NORTH: V2 = [0, 1], SOUTH: V2 = [0, -1];
const BLOCKS: Block[] = [
  { s: 17, f: NORTH, p: [[11970, -17180], [6000, -19570], [6240, -20370], [-4780, -24560], [-5080, -23770], [-10850, -26010], [-9410, -30400], [-7540, -29990], [-6650, -32040], [-3710, -33210], [3400, -30580], [11150, -27180], [11000, -25240], [13470, -24470]] },
  { s: 17, f: NORTH, p: [[-14180, -28690], [-20090, -27440], [-20270, -28120], [-32350, -25550], [-32380, -24880], [-38210, -23890], [-38970, -28500], [-37780, -31490], [-35890, -31750], [-35680, -33560], [-28210, -35160], [-20070, -36730], [-19780, -35510], [-17420, -35620], [-16830, -33380], [-15220, -33310]] },
  { s: 17, f: SOUTH, p: [[24310, -40210], [22450, -35570], [19880, -33650], [16170, -33460], [3720, -38980], [-1060, -40720], [-500, -43190], [-3470, -44650], [-3900, -47360], [-2120, -51670], [5960, -48120], [16220, -43550]] },
  { s: 17, f: SOUTH, p: [[-22340, -44360], [-25300, -44480], [-24900, -42440], [-39150, -39760], [-42130, -41080], [-42710, -43460], [-44390, -43530], [-45110, -47660], [-33060, -49350], [-29710, -48690], [-29640, -50700], [-23530, -51950]] },
  { s: 17, f: NORTH, p: [[49880, -13510], [44040, -13860], [44100, -15550], [40740, -15680], [40680, -14200], [35100, -14410], [35660, -22070], [50170, -21100]] },
  { s: 17, f: SOUTH, p: [[51590, -23000], [36820, -24040], [37310, -31630], [42820, -31220], [42960, -29600], [46320, -29470], [46510, -30940], [52090, -30590]] },
  { s: 17, f: NORTH, p: [[27430, -19890], [24690, -18650], [19850, -20650], [22340, -27490], [29100, -24740]] },
  { s: 18, f: null, p: [[35330, -32580], [32150, -25230], [26570, -27330], [30360, -34800]] },
  { s: 17, f: [0.7, 0.7], p: [[-40460, -23240], [-44500, -19620], [-45530, -20810], [-46540, -19100], [-48930, -16630], [-47960, -15450], [-52500, -11180], [-57130, -16880], [-54670, -17860], [-56270, -19940], [-45950, -29310]] },
  { s: 11, f: [-0.6, 0.8], p: [[-56140, -9360], [-60690, -3140], [-65530, -6960], [-65100, -7690], [-66850, -9240], [-62620, -14330], [-57720, -12180]] },
  { s: 11, f: [-0.6, 0.8], p: [[-65310, -16250], [-70110, -10300], [-74430, -13770], [-73640, -14880], [-75310, -15280], [-78050, -17610], [-79110, -16310], [-84010, -20200], [-79980, -25230], [-76200, -25350], [-73290, -24160]] },
  { s: 17, f: [-0.7, -0.7], p: [[-57720, -20870], [-63100, -26260], [-58500, -30330], [-54050, -25240]] },
  { s: 18, f: null, p: [[-49340, -25060], [-52860, -21160], [-54050, -25240], [-58500, -30330], [-51980, -35270], [-45730, -31520]] },
];
// 2 — the rest of the site and the older estates, off the full site plan (258.8 mm a pixel, same corner at 500, 276.8)
const B = 258.8, bx = (px: number) => (500 - px) * B, by = (py: number) => (276.8 - py) * B;
const far = (px: number, py: number, L: number, D: number, a: number, storeys: number, units: number, old = false): Wing => ({ x: bx(px), y: by(py), L: L * B, D: D * B, a, storeys, front: 1, units, old });
const FAR: Wing[] = [
  far(1113, 690, 130, 42, -42, 17, 2), far(1065, 617, 104, 44, -42, 17, 2), far(1165, 585, 92, 42, 42, 12, 2), far(998, 742, 64, 86, 25, 17, 1), far(875, 797, 108, 42, 27, 17, 2),
  far(835, 858, 98, 42, 27, 17, 2), far(995, 887, 68, 62, 10, 17, 1), far(1112, 822, 95, 42, -13, 17, 2), far(1210, 785, 72, 72, 45, 17, 1), far(1278, 745, 98, 38, 33, 11, 2),
  far(1145, 877, 84, 38, -13, 17, 2), far(815, 1103, 90, 40, -28, 18, 2), far(765, 1038, 90, 42, -28, 18, 2), far(932, 1000, 68, 62, -12, 18, 1),
  far(66, 660, 150, 34, -33, 12, 6, true), far(456, 742, 34, 190, -29, 12, 1, true), far(620, 832, 160, 40, -32, 12, 6, true), far(80, 1005, 112, 36, -30, 12, 4, true), far(355, 830, 112, 36, -30, 12, 4, true),
  far(465, 1165, 112, 36, -30, 12, 4, true), far(335, 1245, 112, 36, -30, 12, 4, true), far(405, 950, 36, 210, -32, 12, 1, true), far(160, 1120, 36, 190, -32, 12, 1, true), far(560, 640, 130, 34, -32, 12, 5, true),
  far(90, 500, 34, 90, -32, 12, 1, true), far(1280, 1075, 110, 40, -30, 11, 4, true), far(1528, 1110, 40, 170, -28, 11, 1, true), far(1430, 1225, 80, 70, -30, 11, 2, true),
  far(120, 785, 240, 120, -33, 4, 6, true), far(120, 160, 190, 50, 12, 4, 6, true), far(40, 90, 60, 150, 12, 4, 1, true), far(330, 70, 150, 40, -9, 4, 5, true),
];

/** The typical 5-room flat of the storey plan (this one): the outer faces of its walls, 15 mm of cladding included, in plan millimetres. */
export const FLAT: V2[] = [[0, 1005], [5535, 1005], [5535, -15], [14615, -15], [14615, 5265], [13425, 5265], [13425, 6965], [9425, 6965], [9425, 9550], [3740, 9550], [3740, 8600], [1850, 8600], [1850, 8900], [0, 8900]];
/** our own windows on the courtyard side: x0, x1, sill, head */
const WINDOWS: [number, number, number, number][] = [[550, 2250, 500, 2250], [2820, 4980, 500, 2250], [6150, 7950, 1000, 2250], [9350, 11150, 1000, 2250], [12000, 13800, 1000, 2250]];
const mirrorX = (p: V2[], m: number): V2[] => p.map(([x, y]): V2 => [m - x, y]).reverse();
const flipY = (p: V2[], m: number): V2[] => p.map(([x, y]): V2 => [x, m - y]).reverse();
/** its neighbours on the same floor: across the lifts, the pair to the north, and the wings at either end of the corridor */
const WEST = -8310;                                          // the storey plan mirrors about the lift core: x -> -8310 - x
const NEIGHBOUR = mirrorX(FLAT, WEST);
const NORTH_A = flipY(FLAT, 29110).map(([x, y]): V2 => [x - 8410, y]), NORTH_B = mirrorX(NORTH_A, 2 * -8410);
const EAST_WING: V2[] = [[-28900, 700], [-33900, 1200], [-38700, 27200], [-33500, 27700], [-32900, 25500], [-28900, 25100], [-26200, 18300], [-27200, 6000]];
const wing2 = (cx: number, cy: number, L: number, D: number, deg: number): V2[] => {
  const c = Math.cos(deg * Math.PI / 180), s = Math.sin(deg * Math.PI / 180);
  return ([[-L / 2, -D / 2], [L / 2, -D / 2], [L / 2, D / 2], [-L / 2, D / 2]] as V2[]).map(([u, v]): V2 => [cx + u * c - v * s, cy + u * s + v * c]);
};
const WEST_WINGS = [wing2(28300, 7600, 14400, 7300, -10), wing2(30300, 18400, 6900, 8000, -10), wing2(21400, 20400, 7200, 8300, -10)];

// ---------------------------------------------------------------- facades
const FW = 1024, FH = 768, F_STOREYS = 4, UNIT = 14600;      // one picture = one flat wide, four storeys high
const rng = (seed: number) => () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

type Kind = 'front' | 'rear' | 'gable' | 'old';
function facadeCanvas(kind: Kind, night: boolean): HTMLCanvasElement {
  const c = document.createElement('canvas'); c.width = FW; c.height = FH;
  const g = c.getContext('2d')!, X = FW / 14.6, Z = FH / (F_STOREYS * 2.8), rnd = rng(kind === 'front' ? 11 : kind === 'rear' ? 29 : kind === 'old' ? 5 : 17);
  const rect = (x: number, z: number, w: number, h: number, col: string) => { g.fillStyle = col; g.fillRect(x * X, FH - (z + h) * Z, w * X, h * Z); };   // metres, z up
  const C = night
    ? { wall: '#34343a', dark: '#1b1c20', frame: '#0c0d0f', blue: '#2b4450', slab: '#28282d', sh: 'rgba(0,0,0,.35)' }
    : kind === 'old' ? { wall: '#d9d2c4', dark: '#b7a892', frame: '#77736b', blue: '#b7a892', slab: '#c4bcae', sh: 'rgba(70,64,56,.28)' }
      : { wall: '#e9e8e4', dark: '#5b5d62', frame: '#2a2b2e', blue: '#9cc9dc', slab: '#d6d5d0', sh: 'rgba(40,44,52,.30)' };
  const glass = (x: number, z: number, w: number, h: number, panes: number, top = 0) => {
    rect(x - 0.05, z - 0.05, w + 0.1, h + 0.1, C.frame);
    const lit = night && rnd() < 0.5, warm = rnd() < 0.7;
    const y0 = FH - (z + h) * Z, gr = g.createLinearGradient(0, y0, 0, y0 + h * Z);
    if (lit) { gr.addColorStop(0, warm ? '#ffe2b0' : '#f2f1ea'); gr.addColorStop(1, warm ? '#f3c585' : '#d9dbd8'); }
    else if (night) { gr.addColorStop(0, '#20242b'); gr.addColorStop(1, '#14161a'); }
    else { gr.addColorStop(0, '#a9bac6'); gr.addColorStop(0.45, '#6d7f8b'); gr.addColorStop(1, '#46525b'); }
    g.fillStyle = gr; g.fillRect(x * X, y0, w * X, h * Z);
    // curtains drawn back or across, and what little one sees of the rooms
    const k = rnd(), cw = k < 0.3 ? w : k < 0.75 ? w * (0.16 + rnd() * 0.2) : 0, tone = ['#d8d1c4', '#c3bcb1', '#e6e2da', '#a9a39b', '#b9c1c4'][Math.floor(rnd() * 5)];
    if (cw && kind !== 'gable') { g.globalAlpha = lit ? 0.35 : night ? 0.12 : cw === w ? 0.62 : 0.72; rect(x, z, cw, h, tone); if (cw < w) rect(x + w - cw, z, cw, h, tone); g.globalAlpha = 1; }
    for (let m = 1; m < panes; m++) rect(x + (w * m) / panes - 0.025, z, 0.05, h, C.frame);
    if (top) rect(x, z + h - top, w, 0.05, C.frame);
    if (!night) { g.fillStyle = 'rgba(20,24,30,.28)'; g.fillRect(x * X, y0, w * X, 0.1 * Z); }              // shade of the head
  };
  rect(0, 0, 14.6, 11.2, C.wall);
  // faint weathering so large walls are not one flat colour
  for (let k = 0; k < 90; k++) { g.fillStyle = `rgba(${night ? '0,0,0' : '90,92,96'},${0.012 + rnd() * 0.02})`; g.fillRect(rnd() * FW, rnd() * FH, 20 + rnd() * 160, 40 + rnd() * 260); }
  for (let s = 0; s < F_STOREYS; s++) {
    const z = s * 2.8;
    if (kind === 'front') {
      // this flat type's own windows, metres from the lift side: living (two, down to 0.5 m), then bedroom, bedroom, master; charcoal
      // bays between white piers with a waving edge
      const bays: [number, number, number, number, number, number, number][] = [[0.3, 2.385, 0.55, 1.7, 0.5, 1.75, 3], [2.685, 5.25, 2.82, 2.16, 0.5, 1.75, 4], [5.7, 8.5, 6.15, 1.8, 1.0, 1.25, 3], [8.8, 11.42, 9.35, 1.8, 1.0, 1.25, 3], [11.73, 14.3, 12.0, 1.8, 1.0, 1.25, 3]];
      for (const [b0, b1, x, w, zb, h, n] of bays) {
        rect(b0, z + 0.02, b1 - b0, 2.76, C.dark);
        for (let q = 0; q < 20; q++) { g.fillStyle = night ? 'rgba(255,255,255,.02)' : 'rgba(255,255,255,.05)'; g.fillRect(b0 * X, FH - (z + 0.1 + q * 0.13) * Z, (b1 - b0) * X, 1); }
        glass(x, z + zb, w, h, n, 0.41); if (zb < 0.9) rect(x, z + 1.04, w, 0.05, C.frame);
        rect(x - 0.1, z + zb - 0.09, w + 0.2, 0.07, C.slab);
      }
    } else if (kind === 'rear') {
      rect(0, z + 2.62, 14.6, 0.16, C.slab); g.fillStyle = C.sh; g.fillRect(0, FH - (z + 2.62) * Z, FW, 0.07 * Z);
      glass(2.1, z + 1.65, 0.5, 0.5, 1); glass(3.75, z + 1.65, 0.5, 0.5, 1);                                      // bathrooms
      rect(1.3, z + 0.25, 3.3, 0.9, C.slab); for (const u of [1.45, 2.95]) { rect(u, z + 0.32, 0.95, 0.72, night ? '#3b3c40' : '#c9cac8'); g.strokeStyle = C.frame; g.beginPath(); g.arc((u + 0.36) * X, FH - (z + 0.68) * Z, 0.24 * X, 0, 7); g.stroke(); }
      rect(5.15, z + 1.05, 1.35, 1.35, night ? '#26272b' : '#4d555b'); for (let q = 0; q < 6; q++) rect(5.15, z + 1.12 + q * 0.22, 1.35, 0.035, C.slab);      // service yard, laundry behind the rails
      if (!night) for (let q = 0; q < 4; q++) if (rnd() < 0.75) rect(5.25 + q * 0.3, z + 1.45 + rnd() * 0.12, 0.2, 0.62, ['#e6e2da', '#8fa9b8', '#c98f7a', '#d9c89a', '#7f8790'][Math.floor(rnd() * 5)]);
      rect(6.7, z + 0.02, 0.35, 2.6, night ? '#2b2b30' : '#dcdbd6');
      glass(9.0, z + 1.05, 1.5, 1.2, 3); rect(11.6, z, 1.6, 2.62, night ? '#2c2d32' : '#d3d6d6');                                             // a window and a recessed bay
      if (!night) rect(11.6, z, 0.09, 2.62, C.sh);
    } else if (kind === 'gable') {
      rect(0, z + 2.7, 14.6, 0.05, C.sh.replace(/[\d.]+\)$/, '.10)')); rect(5.4, z, 2.2, 2.8, C.blue); rect(5.4, z + 2.7, 2.2, 0.05, C.slab);
      glass(6.1, z + 1.05, 0.8, 1.2, 1);
    } else {                                                                                       // the older slabs around: long corridors of windows, painted bands
      rect(0, z, 14.6, 0.95, C.dark); rect(0, z + 2.62, 14.6, 0.18, C.slab); g.fillStyle = C.sh; g.fillRect(0, FH - (z + 2.62) * Z, FW, 0.12 * Z);
      for (const [x, w] of [[0.6, 2.6], [4.1, 1.8], [7.3, 2.6], [11.0, 2.7]]) glass(x, z + 1.0, w, 1.25, 4);
    }
  }
  if (kind === 'front') {                                                                          // the piers' waving white edge runs over all four storeys
    g.fillStyle = C.wall;
    for (const [x, w0] of [[-0.05, 0.35], [2.385, 0.3], [5.25, 0.45], [8.5, 0.3], [11.42, 0.31], [14.3, 0.35]]) {
      g.beginPath();
      for (let k = 0; k <= 48; k++) { const v = k / 48, e = 0.13 * Math.sin(v * Math.PI * 2 + x); g.lineTo((x - 0.02 - e) * X, FH * (1 - v)); }
      for (let k = 48; k >= 0; k--) { const v = k / 48, e = 0.13 * Math.sin(v * Math.PI * 2 + x + 1.1); g.lineTo((x + w0 + 0.05 + e) * X, FH * (1 - v)); }
      g.fill();
    }
  }
  return c;
}

/** Canvas -> plain RGBA data texture (the path tracer handles data textures reliably; canvas textures got mixed up). */
export function canvasTexture(c: HTMLCanvasElement): THREE.DataTexture {
  const src = c.getContext('2d')!.getImageData(0, 0, c.width, c.height).data, w = c.width, h = c.height;
  const d = new Uint8Array(w * h * 4);
  for (let j = 0; j < h; j++) d.set(src.subarray((h - 1 - j) * w * 4, (h - j) * w * 4), j * w * 4);   // first row = bottom
  const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8;
  t.needsUpdate = true; return t;
}

/** Collects quads per material. */
class Mesher {
  parts = new Map<string, { p: number[]; n: number[]; u: number[] }>();
  private of(m: string) { let q = this.parts.get(m); if (!q) this.parts.set(m, (q = { p: [], n: [], u: [] })); return q; }
  /** wall standing on the line a -> b (plan mm), outside on its right; u0..u1 and v0..v1 are the picture's span */
  wall(m: string, a: V2, b: V2, z0: number, z1: number, u = [0, 1], v = [0, 1]) {
    const q = this.of(m), dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = dy / L, ny = -dx / L;
    const P = [[a[0], z0, a[1], u[0], v[0]], [b[0], z0, b[1], u[1], v[0]], [b[0], z1, b[1], u[1], v[1]], [a[0], z1, a[1], u[0], v[1]]];
    for (const k of [0, 2, 1, 0, 3, 2]) { const w = P[k]; q.p.push(w[0], w[1], w[2]); q.n.push(nx, 0, ny); q.u.push(w[3], w[4]); }
  }
  flat(m: string, poly: V2[], z: number, up = true, uv = 1000) {
    const q = this.of(m), pts = poly.map(([x, y]) => new THREE.Vector2(x, y));
    for (const t of THREE.ShapeUtils.triangulateShape(pts, [])) {
      const [i, j, k] = t, cr = (pts[j].x - pts[i].x) * (pts[k].y - pts[i].y) - (pts[j].y - pts[i].y) * (pts[k].x - pts[i].x);
      for (const w of (cr > 0) === up ? [i, k, j] : [i, j, k]) { q.p.push(pts[w].x, z, pts[w].y); q.n.push(0, up ? 1 : -1, 0); q.u.push(pts[w].x / uv, pts[w].y / uv); }
    }
  }
  /** upright prism over a polygon; the sides take one material */
  prism(m: string, poly: V2[], z0: number, z1: number, caps = true) {
    const area = poly.reduce((s, p, i) => { const n = poly[(i + 1) % poly.length]; return s + p[0] * n[1] - n[0] * p[1]; }, 0), q = area > 0 ? poly : [...poly].reverse();
    q.forEach((p, i) => { const b = q[(i + 1) % q.length]; this.wall(m, p, b, z0, z1, [0, Math.hypot(b[0] - p[0], b[1] - p[1]) / 1000], [z0 / 1000, z1 / 1000]); });
    if (caps) { this.flat(m, q, z1, true); this.flat(m, q, z0, false); }
  }
  box(m: string, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) { this.prism(m, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], z0, z1); }
  geometry(m: string): THREE.BufferGeometry {
    const q = this.parts.get(m)!, g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(q.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(q.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(q.u, 2));
    return g;
  }
}
export type { Mesher, V2 };

/** pieces of the pictures, metres [from, to], that hold one whole window (front) or one group of openings (rear), so none is cut at a corner */
const FRONT: [number, number][] = [[2.535, 5.45], [5.45, 8.65], [8.65, 11.575], [0, 2.535], [11.575, 14.6]], REAR: [number, number][] = [[1.0, 4.9], [8.2, 11.3], [4.9, 7.1]];
const V0 = GROUND + DECK, VH = F_STOREYS * STOREY;
/** a front or rear wall of any length, filled with whole pieces */
function fill(M: Mesher, k: Kind, a: V2, b: V2, z0: number, z1: number, start = 0) {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]) / 1000, set = k === 'front' ? FRONT : REAR, v = [(z0 - V0) / VH, (z1 - V0) / VH], pick: [number, number][] = [];
  if (L < 1.9) { M.wall('white', a, b, z0, z1, [0, L], [z0 / 1000, z1 / 1000]); return; }
  let sum = 0; for (let i = start; sum < L - 1.3 || !pick.length; i++) { const s = set[i % set.length]; pick.push(s); sum += s[1] - s[0]; }
  let at = 0; for (const [m0, m1] of pick) {
    const t0 = at / sum, t1 = (at + m1 - m0) / sum; at += m1 - m0;
    M.wall(k, [a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0], [a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1], z0, z1, [m0 / 14.6, m1 / 14.6], v);
  }
}
/** counter-clockwise, so that the outside is on the right of every edge */
const ccw = (p: V2[]): V2[] => p.reduce((s, q, i) => { const n = p[(i + 1) % p.length]; return s + q[0] * n[1] - n[0] * q[1]; }, 0) > 0 ? p : [...p].reverse();

/** An outline with a facade on every side, from storey s0 up to s1 (storey 1 stands on the void deck). at: where along the flat a front wall starts and ends, metres */
function tower(M: Mesher, poly: V2[], z0: number, z1: number, faceOf: (a: V2, b: V2, L: number) => Kind, at?: (p: V2) => number) {
  const H = F_STOREYS * STOREY, base = GROUND + DECK, q = ccw(poly);
  q.forEach((p, i) => {
    const b = q[(i + 1) % q.length], L = Math.hypot(b[0] - p[0], b[1] - p[1]), k = faceOf(p, b, L), v: number[] = [(z0 - base) / H, (z1 - base) / H];
    if (L < 1700) { M.wall('white', p, b, z0, z1, [0, L / 1000], [z0 / 1000, z1 / 1000]); return; }
    if (k === 'front' && at) { M.wall(k, p, b, z0, z1, [at(p) / 14.6, at(b) / 14.6], v); return; }
    if (k === 'front' || k === 'rear') { fill(M, k, p, b, z0, z1); return; }
    const n = L / UNIT, mid = 0.445 - n / 2;
    M.wall(k, p, b, z0, z1, [mid, mid + n], v);
  });
  M.flat('roof', q, z1, true);
}

/** One of the precinct's blocks: void deck on columns, facades on its traced outline, sun ledges, a parapet and a tank house. */
function block(M: Mesher, w: Block) {
  const q = ccw(w.p), z0 = GROUND + DECK, z1 = z0 + (w.s - 1) * STOREY, c: V2 = [q.reduce((s, p) => s + p[0], 0) / q.length, q.reduce((s, p) => s + p[1], 0) / q.length], f = w.f;
  const inset = (k: number): V2[] => q.map(([x, y]): V2 => [c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k]);
  const face = (a: V2, b: V2): Kind => { if (!f) return 'gable'; const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, d = ((b[1] - a[1]) * f[0] - (b[0] - a[0]) * f[1]) / L; return d > 0.6 ? 'front' : d < -0.6 ? 'rear' : 'gable'; };
  tower(M, q, z0, z1, face); M.flat('soffit', q, z0, false); M.prism('deck', inset(0.72), GROUND, z0, false);
  q.forEach((a, i) => {
    const b = q[(i + 1) % q.length], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), nx = dy / L, ny = -dx / L, on = (t: number, d: number): V2 => [a[0] + dx * t + nx * d, a[1] + dy * t + ny * d];
    M.prism('white', [on(0, 0), on(1, 0), on(1, -230), on(0, -230)], z1, z1 + 1100);
    for (let k = 0; k < Math.round(L / 4800); k++) { const t = (k + 0.5) / Math.round(L / 4800), e = 230 / L; M.prism('white', [on(t - e, -150), on(t + e, -150), on(t + e, -600), on(t - e, -600)], GROUND, z0, false); }
    if (face(a, b) !== 'front' || L < 4000) return;
    for (let st = 0; st < w.s - 1; st++) M.prism(L > 5500 ? 'ledge' : 'blue', [on(0.03, 0), on(0.97, 0), on(0.97, 300), on(0.03, 300)], z0 + st * STOREY + 2340, z0 + st * STOREY + 2400);
  });
  if (q.length > 5) M.prism('blue', inset(0.4), z1, z1 + 3600);
}

/** Our own storey from outside: the same cladding as the flats above and below, with openings where our windows are. */
function ownStorey(M: Mesher, z0: number, z1: number) {
  const v = (z: number) => (z - V0) / VH, piece = (x0: number, x1: number, y: number, a: number, b: number) => { if (x1 > x0 && b > a) M.wall('front', [x0, y], [x1, y], a, b, [x0 / 14600, x1 / 14600], [v(a), v(b)]); };
  for (const [xa, xb, y] of [[0, 5535, 1005], [5535, 14615, -15]] as const) {
    let x: number = xa; for (const [w0, w1, s, h] of WINDOWS) { if (w0 < xa || w1 > xb) continue; piece(x, w0, y, z0, z1); piece(w0, w1, y, z0, s); piece(w0, w1, y, h, z1); x = w1; }
    piece(x, xb, y, z0, z1);
  }
  const n = 5280 / UNIT, mid = 0.445 - n / 2, side = (a: V2, b: V2) => M.wall('white', a, b, z0, z1);
  side([5535, 1005], [5535, -15]); M.wall('gable', [14615, -15], [14615, 5265], z0, z1, [mid, mid + n], [v(z0), v(z1)]); side([14615, 5265], [13425, 5265]); side([13425, 5265], [13425, 6965]);
  // the bathrooms' outer wall, open at its two small windows, and the end of the yard
  let x = 13425; for (const [w1, w0] of [[12340, 11740], [10720, 10120]]) { side([x, 6965], [w1, 6965]); M.wall('white', [w1, 6965], [w0, 6965], z0, 1600); M.wall('white', [w1, 6965], [w0, 6965], 2150, z1); x = w0; }
  side([x, 6965], [9425, 6965]);
}

/** One wing of a block: void deck on columns, facades, a parapet and a tank house. */
function wing(M: Mesher, w: Wing) {
  const c = Math.cos(w.a * Math.PI / 180), s = Math.sin(w.a * Math.PI / 180), at = (u: number, v: number): V2 => [w.x + u * c - v * s, w.y + u * s + v * c];
  const L = w.L / 2, D = w.D / 2, z0 = GROUND + DECK, z1 = z0 + (w.storeys - 1) * STOREY, quad = (u0: number, u1: number, v0: number, v1: number): V2[] => [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)];
  const body = quad(-L, L, -D, D), H = F_STOREYS * STOREY, v = [0, (z1 - z0) / H], n = Math.max(1, w.units), old = !!w.old;
  const sides: Kind[] = old ? ['old', 'gable', 'old', 'gable'] : w.front > 0 ? ['rear', 'gable', 'front', 'gable'] : ['front', 'gable', 'rear', 'gable'];
  body.forEach((p, i) => {
    const b = body[(i + 1) % 4], k = old ? 'old' : sides[i], len = Math.hypot(b[0] - p[0], b[1] - p[1]);
    const r = i % 2 ? len / UNIT : n * (n === 1 && w.L < 9500 ? 0.6 : 1), m0 = 0.445 - r / 2;
    M.wall(k, p, b, z0, z1, i % 2 && !old ? [m0, m0 + r] : old ? [0, Math.max(1, Math.round(len / UNIT))] : [0, r], v);
  });
  M.flat('roof', body, z1, true); M.prism('white', quad(-L, L, -D, -D + 250), z1, z1 + 1100); M.prism('white', quad(-L, L, D - 250, D), z1, z1 + 1100); M.prism('white', quad(-L, -L + 250, -D, D), z1, z1 + 1100); M.prism('white', quad(L - 250, L, -D, D), z1, z1 + 1100);
  if (w.L > 9000) M.prism(old ? 'white' : 'blue', quad(-L * 0.35, L * 0.1, -D * 0.5, D * 0.5), z1, z1 + 4200);
  M.prism('deck', quad(-L + 1500, L - 1500, -D + 1800, D - 1800), GROUND, z0, false); M.flat('soffit', body, z0, false);
}

// ---------------------------------------------------------------- the ground
const LAWN: V2[] = ([[342, 175], [640, 92], [735, 200], [860, 290], [1060, 440], [1290, 680], [1370, 790], [1350, 805], [1200, 945], [900, 1135], [780, 1238], [648, 1025], [830, 690], [690, 550], [560, 525], [240, 425]] as V2[]).map(([x, y]) => [bx(x), by(y)]);
function strip(pts: V2[], width: number): V2[] {            // a road or roof of constant width along a line
  const L: V2[] = [], R: V2[] = [];
  pts.forEach((p, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
    L.push([p[0] - (dy / l) * width / 2, p[1] + (dx / l) * width / 2]); R.push([p[0] + (dy / l) * width / 2, p[1] - (dx / l) * width / 2]);
  });
  return [...L, ...R.reverse()];
}
const smooth = (pts: V2[], n = 6): V2[] => new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(x, 0, y))).getPoints(pts.length * n).map((p): V2 => [p.x, p.z]);
const P = (l: V2[]): V2[] => l.map(([x, y]) => [ax(x), ay(y)]);
const blob = (px: number, py: number, rx: number, ry: number, a: number, wob = 0.12): V2[] => {
  const out: V2[] = []; for (let k = 0; k < 36; k++) { const t = k / 36 * Math.PI * 2, r = 1 + wob * Math.sin(3 * t + px) + wob * 0.6 * Math.sin(5 * t); const u = rx * r * Math.cos(t), v = ry * r * Math.sin(t), c = Math.cos(a), s = Math.sin(a); out.push([ax(px + u * c - v * s), ay(py + u * s + v * c)]); }
  return out;
};

function ground(M: Mesher) {
  M.flat('field', [[-900000, -900000], [900000, -900000], [900000, 900000], [-900000, 900000]], GROUND - 60, true, 9000);
  M.flat('lawn', LAWN, GROUND, true, 9000);
  // the fire-engine access way that loops round the precinct, and the main road by the lake gardens
  M.flat('paving', strip(smooth(P([[985, 140], [760, 150], [560, 205], [330, 262], [225, 430], [180, 610], [128, 760], [170, 880], [330, 940], [560, 1000], [800, 1060], [1000, 1090], [1150, 1130], [1300, 1010]])), 5800), GROUND + 25, true, 3000);
  M.flat('road', strip(smooth([[690, -40], [735, 90], [850, 200], [1000, 300], [1180, 430], [1330, 590], [1430, 760], [1500, 860], [1640, 960]].map(([x, y]): V2 => [bx(x), by(y)])), 24000), GROUND + 30, true, 6000);
  M.flat('road', strip(smooth([[1440, 830], [1180, 1000], [940, 1160], [700, 1310]].map(([x, y]): V2 => [bx(x), by(y)])), 18000), GROUND + 32, true, 6000);
  M.flat('water', ([[1085, 0], [1130, 90], [1230, 180], [1380, 260], [1540, 310], [1700, 330], [2600, 330], [2600, -900], [1085, -900]] as V2[]).map(([x, y]): V2 => [bx(x), by(y)]), GROUND + 20, true, 20000);
  // play areas in the courtyard: rubber floor in two tones, equipment, shelters
  const play: [V2[], string][] = [[blob(685, 590, 60, 38, 0.2), 'sand'], [blob(890, 640, 92, 62, 0.1, 0.09), 'rubber'], [blob(890, 640, 58, 38, 0.1, 0.09), 'rubber2'], [blob(1045, 568, 66, 44, -0.2), 'sand']];
  play.forEach(([p, m], i) => M.flat(m, p, GROUND + 40 + i * 4, true, 3000));
  for (const l of [[[700, 520], [690, 556]], [[740, 610], [800, 640]], [[980, 610], [1010, 590]], [[545, 610], [625, 590]], [[880, 700], [850, 790], [860, 860]], [[800, 700], [740, 720], [690, 690], [640, 640]]] as V2[][]) M.flat('path', strip(smooth(P(l)), 1900), GROUND + 36, true, 3000);
  const E = (px: number, py: number, w: number, d: number, z0: number, z1: number, m: string) => M.box(m, ax(px) - w / 2, ax(px) + w / 2, ay(py) - d / 2, ay(py) + d / 2, GROUND + z0, GROUND + z1);
  for (const [px, py] of [[868, 630], [912, 648]]) { for (const [dx, dy] of [[-900, -900], [900, -900], [900, 900], [-900, 900]]) M.box('blue', ax(px) + dx - 60, ax(px) + dx + 60, ay(py) + dy - 60, ay(py) + dy + 60, GROUND, GROUND + 3100); E(px, py, 2100, 2100, 1400, 1500, 'slide'); E(px, py, 2500, 2500, 3100, 3240, 'slide'); }
  M.prism('slide', strip(P([[868, 630], [890, 640], [912, 648]]), 700), GROUND + 1400, GROUND + 1500);
  for (const [px, py] of [[668, 585], [690, 600], [712, 588], [1030, 560], [1058, 578], [1080, 560]]) { E(px, py, 90, 90, 0, 1500, 'steel'); E(px, py, 1100, 90, 1150, 1230, 'steel'); }
  const roof = (p: V2[], h: number, t = 260) => { M.prism('linkway', p, GROUND + h, GROUND + h + t); };
  // linkways, pavilion, drop-off porches: flat brown roofs on slim posts
  const link = (l: V2[], w = 3000) => { const q = P(l); roof(strip(q, w), 2900); for (let i = 0; i + 1 < q.length; i++) { const n = Math.max(1, Math.round(Math.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]) / 4200)); for (let k = 0; k <= n; k++) { const x = q[i][0] + (q[i + 1][0] - q[i][0]) * k / n, y = q[i][1] + (q[i + 1][1] - q[i][1]) * k / n; M.box('white', x - 90, x + 90, y - 90, y + 90, GROUND, GROUND + 2900); } } };
  link([[527, 470], [527, 650], [500, 740], [470, 800]]); link([[665, 850], [800, 905], [880, 885], [1060, 850]]); link([[860, 905], [838, 1020], [826, 1110]], 4200); link([[1000, 510], [1190, 478], [1265, 530]]); link([[1140, 480], [1205, 355]]); link([[362, 512], [527, 505]]);
  roof(P([[360, 508], [518, 520], [516, 645], [368, 652]]), 4300, 420); for (const [px, py] of [[375, 525], [440, 528], [505, 532], [378, 640], [440, 638], [505, 634]]) E(px, py, 420, 420, 0, 4300, 'white');
  roof(P([[262, 510], [358, 508], [362, 585], [315, 632], [240, 572]]), 4300, 420); for (const [px, py] of [[275, 520], [345, 520], [315, 615]]) E(px, py, 420, 420, 0, 4300, 'white');
  // the 7-storey car park with its roof garden, at about eye level
  const cp = wing2(bx(898), by(540), 262 * B, 172 * B, 42); for (let k = 0; k < 7; k++) { M.prism('slab', cp, GROUND + 2950 * k + 2300, GROUND + 2950 * k + 3500, k === 6); if (k < 6) M.prism('deck', wing2(bx(898), by(540), 250 * B, 160 * B, 42), GROUND + 2950 * k + 3500, GROUND + 2950 * k + 5250, false); }
  M.flat('lawn', wing2(bx(898), by(540), 240 * B, 150 * B, 42), GROUND + 21260, true, 9000);
}

// ---------------------------------------------------------------- trees and planting
interface Plants { crowns: THREE.BufferGeometry; trunks: THREE.BufferGeometry }
function plants(): Plants {
  const rnd = rng(11), crowns: THREE.BufferGeometry[] = [], trunks: THREE.BufferGeometry[] = [];
  const own: V2[][] = [FLAT, NEIGHBOUR, NORTH_A, NORTH_B, EAST_WING, ...WEST_WINGS, ...BLOCKS.map((w) => w.p)];
  const inPoly = (x: number, y: number, p: V2[]) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < ((p[j][0] - p[i][0]) * (y - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
  const clearOf = (x: number, y: number, m: number) => {
    if (own.some((p) => inPoly(x, y, p) || inPoly(x + m, y, p) || inPoly(x - m, y, p) || inPoly(x, y + m, p) || inPoly(x, y - m, p))) return false;
    return !(x > ax(530) && x < ax(230) && y > ay(660) && y < ay(495));                              // pavilion and porch
  };
  const soft = (r: number, squash: number, seed: number, tint: THREE.Color): THREE.BufferGeometry => {
    const raw = new THREE.IcosahedronGeometry(1, 3); raw.deleteAttribute('uv'); raw.deleteAttribute('normal');
    const g = mergeVertices(raw, 1e-3), p = g.attributes.position as THREE.BufferAttribute, col = new Float32Array(p.count * 3), v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i); const n = Math.sin(v.x * 9 + seed) * Math.sin(v.y * 10 + seed * 2) * Math.sin(v.z * 9 + seed * 3) + 0.5 * Math.sin(v.x * 21 + seed * 5) * Math.sin(v.z * 19 + seed) * Math.sin(v.y * 17), k = 1 + 0.17 * n; p.setXYZ(i, v.x * r * k, v.y * r * squash * k, v.z * r * k);
      const sh = 0.5 + 0.5 * (v.y * 0.5 + 0.5) + 0.34 * n; col.set([tint.r * sh, tint.g * sh, tint.b * sh], i * 3);
    }
    const uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) uv.set([(p.getX(i) + p.getZ(i) * 0.7) / 2600, (p.getY(i) + p.getZ(i) * 0.5) / 2600], i * 2);
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
  };
  const GREENS = [0x5f7d3d, 0x6d8a45, 0x4f7038, 0x7c9450, 0x58763f].map((h) => new THREE.Color(h));
  const tree = (x: number, y: number, s: number, kind: number) => {
    const h = (kind === 1 ? 7600 : 9800) * s, r = (kind === 1 ? 2300 : 3300) * s, t = new THREE.CylinderGeometry(110 * s, 200 * s, h * 0.62, 6); t.translate(x, GROUND + h * 0.31, y); trunks.push(t);
    const parts = kind === 1 ? [[0, 0, 0, 1, 1.35]] : [[0, 0, 0, 1, 0.7], [0.62, -0.12, 0.2, 0.72, 0.7], [-0.5, -0.05, -0.5, 0.75, 0.7], [-0.2, -0.16, 0.66, 0.66, 0.7]];
    for (const [dx, dy, dz, k, sq] of parts) { const c = soft(r * k, sq, rnd() * 20, GREENS[Math.floor(rnd() * GREENS.length)]); c.translate(x + dx * r, GROUND + h * 0.72 + dy * r, y + dz * r); crowns.push(c); }
  };
  const shrub = (x: number, y: number, r: number) => { const c = soft(r, 0.6, rnd() * 20, GREENS[Math.floor(rnd() * GREENS.length)]); c.translate(x, GROUND + r * 0.3, y); crowns.push(c); };
  // courtyard: groups round the play areas and along the blocks, as on the plan and in the artist's impression
  for (const [px, py, n, sp] of [[600, 545, 5, 38], [760, 545, 5, 34], [770, 690, 5, 34], [590, 640, 4, 30], [980, 680, 5, 34], [1090, 640, 5, 40], [820, 540, 4, 30], [1010, 660, 3, 24], [560, 560, 3, 22], [700, 660, 4, 28], [930, 520, 3, 24], [1120, 540, 3, 24]] as const)
    for (let k = 0, t = 0; k < n && t < 60; t++) { const x = ax(px + (rnd() - 0.5) * 2 * sp), y = ay(py + (rnd() - 0.5) * 2 * sp * 0.7); if (!clearOf(x, y, 3000)) continue; tree(x, y, 0.75 + rnd() * 0.5, rnd() < 0.25 ? 1 : 0); k++; }
  for (let k = 0; k < 150; k++) { const t = rnd() * Math.PI * 2, q = [[685, 590, 74, 50], [890, 640, 108, 76], [1045, 568, 82, 56]][k % 3], x = ax(q[0] + q[2] * Math.cos(t) + (rnd() - 0.5) * 14), y = ay(q[1] + q[3] * Math.sin(t) + (rnd() - 0.5) * 14); if (clearOf(x, y, 900)) shrub(x, y, 500 + rnd() * 650); }
  for (let k = 0; k < 90; k++) {                                       // beds along the fronts of the blocks
    const w = BLOCKS[k % 7], q = ccw(w.p), i = Math.floor(rnd() * q.length), a = q[i], b = q[(i + 1) % q.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, t = rnd(), d = 1500 + rnd() * 1300;
    const x = a[0] + (b[0] - a[0]) * t + ((b[1] - a[1]) / L) * d, y = a[1] + (b[1] - a[1]) * t - ((b[0] - a[0]) / L) * d; if (clearOf(x, y, 500)) shrub(x, y, 450 + rnd() * 500);
  }
  // along the boundary, the road and the lake gardens beyond it
  for (let i = 0; i < LAWN.length; i++) { const a = LAWN[i], b = LAWN[(i + 1) % LAWN.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let d = 4000; d < L; d += 9500 + rnd() * 3500) { const x = a[0] + (b[0] - a[0]) * d / L + (rnd() - 0.5) * 2500, y = a[1] + (b[1] - a[1]) * d / L + (rnd() - 0.5) * 2500; if (clearOf(x, y, 2500)) tree(x, y, 0.85 + rnd() * 0.5, 0); } }
  for (let k = 0; k < 90; k++) tree(bx(1080 + rnd() * 560), by(330 + rnd() * 160 + (rnd() - 0.5) * 40), 1 + rnd() * 0.5, 0);
  for (let k = 0; k < 70; k++) tree(bx(rnd() * 720), by(560 + rnd() * 720), 0.8 + rnd() * 0.5, 0);
  return { crowns: mergeGeometries(crowns), trunks: mergeGeometries(trunks) };
}

/** Grass, paving and water as small speckled pictures, so the ground is not one flat colour. */
function speckle(base: string, spots: [string, number, number, number][], size = 256): THREE.DataTexture {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d')!, rnd = rng(7); g.fillStyle = base; g.fillRect(0, 0, size, size);
  for (const [col, n, r0, r1] of spots) { g.fillStyle = col; for (let k = 0; k < n; k++) { const x = rnd() * size, y = rnd() * size, r = r0 + rnd() * (r1 - r0); for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) { if (x + dx > -r && x + dx < size + r && y + dy > -r && y + dy < size + r) { g.beginPath(); g.arc(x + dx, y + dy, r, 0, 7); g.fill(); } } } }
  return canvasTexture(c);
}

/** Equirectangular sky with clouds. scale = radiance of the horizon (path tracer ~4.5, raster background ~1). */
const WARM = new THREE.Color(1, 0.88, 0.72);

export function skyData(night: boolean, scale: number, w = 1024, h = 512): THREE.DataTexture {
  const d = new Float32Array(w * h * 4);
  let seed = 5; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  // value-noise lattice for clouds
  const G = 64, lat = new Float32Array(G * G); for (let i = 0; i < lat.length; i++) lat[i] = rnd();
  const vn = (x: number, y: number) => {
    const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
    const a = lat[((yi % G + G) % G) * G + ((xi % G + G) % G)], b = lat[((yi % G + G) % G) * G + (((xi + 1) % G + G) % G)];
    const c = lat[(((yi + 1) % G + G) % G) * G + ((xi % G + G) % G)], e = lat[(((yi + 1) % G + G) % G) * G + (((xi + 1) % G + G) % G)];
    const sx2 = fx * fx * (3 - 2 * fx), sy2 = fy * fy * (3 - 2 * fy);
    return (a * (1 - sx2) + b * sx2) * (1 - sy2) + (c * (1 - sx2) + e * sx2) * sy2;
  };
  const zen = night ? [0.012, 0.016, 0.03] : [0.36, 0.52, 0.86], hor = night ? [0.03, 0.03, 0.04] : [0.92, 0.95, 1.0];
  const gnd = night ? [0.01, 0.01, 0.01] : [0.35, 0.36, 0.33];
  for (let j = 0; j < h; j++) {
    const el = (0.5 - (j + 0.5) / h) * Math.PI, s = Math.sin(el);
    for (let i = 0; i < w; i++) {
      let c: number[];
      if (s >= 0) {
        const t = Math.pow(s, 0.5); c = hor.map((v, k) => v * (1 - t) + zen[k] * t);
        if (!night && s > 0.02) {
          // clouds projected on a flat cloud layer: bigger near the horizon
          const az = (i / w) * Math.PI * 2, dist = 1 / Math.max(0.08, s);
          const px = Math.cos(az) * dist * 3, py = Math.sin(az) * dist * 3;
          let n = 0, amp = 0.5, f = 1; for (let o = 0; o < 5; o++) { n += amp * vn(px * f + 17, py * f + 9); amp *= 0.5; f *= 2.1; }
          const cov = Math.max(0, Math.min(1, (n - 0.5) * 3.2)) * Math.min(1, s * 6);
          const shade = 0.86 + 0.14 * Math.min(1, (n - 0.5) * 2);
          c = c.map((v, k) => v * (1 - cov) + [1.0, 0.99, 0.97][k] * shade * cov);
        }
      } else { const t = Math.min(1, -s * 8); c = hor.map((v, k) => v * (1 - t) + gnd[k] * t); }
      const o = (j * w + i) * 4; d[o] = c[0] * scale; d[o + 1] = c[1] * scale; d[o + 2] = c[2] * scale; d[o + 3] = 1;
    }
  }
  return halfFloatSky(d, w, h);
}

/** Half-float sky texture: smooth (linear) filtering of full-float textures is missing on many phones and some GPUs,
 *  which then draw the sky as a flat grey; half floats filter everywhere WebGL 2 runs. */
function halfFloatSky(d: Float32Array, w: number, h: number): THREE.DataTexture {
  const hd = new Uint16Array(d.length);
  for (let i = 0; i < d.length; i++) hd[i] = THREE.DataUtils.toHalfFloat(d[i]);
  const t = new THREE.DataTexture(hd, w, h, THREE.RGBAFormat, THREE.HalfFloatType);
  t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
}

/** Distant skyline ring: low HDB-like slabs 500 m - 1.5 km away, in the haze. */
function skyline(): THREE.BufferGeometry {
  let seed = 23; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const gs: THREE.BufferGeometry[] = [];
  for (let k = 0; k < 90; k++) {
    const a = rnd() * Math.PI * 2, r = 500000 + rnd() * 900000;
    const w = 30000 + rnd() * 50000, d = 12000 + rnd() * 6000, hgt = (10 + Math.floor(rnd() * 16)) * STOREY + (rnd() < 0.08 ? 60000 : 0);
    const g = new THREE.BoxGeometry(w, hgt, d); g.rotateY(rnd() * Math.PI);
    g.translate(7000 + Math.cos(a) * r, -FLOOR_HEIGHT + hgt / 2, 4800 + Math.sin(a) * r); gs.push(g);
  }
  return mergeGeometries(gs);
}

/** The real daytime sky (assets/sky/day.jpg, from pipeline/sky.py), decoded to linear radiance x scale. */
export async function realSky(scale: number): Promise<THREE.DataTexture | null> {
  try {
    const img = await new THREE.ImageLoader().loadAsync(`assets/sky/day.jpg?v=${__BUILD__}`);
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(img, 0, 0);
    const px = g.getImageData(0, 0, c.width, c.height).data, n = c.width * c.height, d = new Float32Array(n * 4);
    const L = Math.log2(9);
    for (let i = 0; i < n; i++) {
      for (let k = 0; k < 3; k++) d[i * 4 + k] = (Math.pow(2, (px[i * 4 + k] / 255) * L) - 1) * scale;
      d[i * 4 + 3] = 1;
    }
    return halfFloatSky(d, c.width, c.height);
  } catch { return null; }
}

/** Common corridor and lobby floor: bare cement screed, trowelled, with soft patches and hairlines (one picture = 6 m, no tiles). */
function screedCanvas(): THREE.DataTexture {
  const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d')!, rnd = rng(3);
  g.fillStyle = '#a5a39d'; g.fillRect(0, 0, N, N);
  const wrap = (x: number, y: number, r: number, draw: (x: number, y: number) => void) => { for (const dx of [-N, 0, N]) for (const dy of [-N, 0, N]) if (x + dx > -r && x + dx < N + r && y + dy > -r && y + dy < N + r) draw(x + dx, y + dy); };
  for (let k = 0; k < 130; k++) {                                                            // cloudy patches from the trowel and drying
    const r = 24 + rnd() * 80, light = rnd() < 0.5, a = 0.05 + rnd() * 0.07, sx = 0.6 + rnd() * 0.9;
    wrap(rnd() * N, rnd() * N, r * 1.6, (x, y) => { g.save(); g.translate(x, y); g.scale(sx, 1); const q = g.createRadialGradient(0, 0, 0, 0, 0, r); q.addColorStop(0, light ? `rgba(200,198,190,${a})` : `rgba(116,114,108,${a})`); q.addColorStop(1, 'rgba(160,158,152,0)'); g.fillStyle = q; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); g.restore(); });
  }
  for (let k = 0; k < 9000; k++) { g.fillStyle = rnd() < 0.5 ? 'rgba(90,88,84,.10)' : 'rgba(222,220,212,.10)'; g.fillRect(rnd() * N, rnd() * N, 1.3, 1.3); }
  g.strokeStyle = 'rgba(110,108,102,.10)'; for (let k = 0; k < 26; k++) wrap(rnd() * N, rnd() * N, 90, (x, y) => { g.beginPath(); g.arc(x, y, 40 + (k % 5) * 14, k, k + 0.9); g.stroke(); });      // trowel sweeps
  return canvasTexture(c);
}

export class Outdoors {
  group = new THREE.Group();
  private lit: [THREE.MeshStandardMaterial, THREE.Texture, THREE.Texture][] = [];
  private glow: [THREE.MeshStandardMaterial, number, number][] = [];
  private plain: THREE.MeshStandardMaterial[] = [];
  private unlit: [THREE.MeshStandardMaterial, THREE.Color][] = [];
  daySky: THREE.DataTexture | null = null;
  nightSky: THREE.DataTexture | null = null;

  constructor() {
    this.group.name = 'Outdoors';
    const M = new Mesher(), std = (name: string, p: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.92, ...p, name: 'Outdoor_' + name });
    ground(M); BLOCKS.forEach((w) => block(M, w)); FAR.forEach((w) => wing(M, w));
    // our own block: the flat above and below ours, the neighbour across the lifts and the rest at full height
    const top = GROUND + DECK + 16 * STOREY, low = GROUND + DECK, south = (a: V2, b: V2, L: number): Kind => (Math.abs(a[1] - b[1]) < 300 && b[0] > a[0] && L > 5000 ? 'front' : 'gable'), north = (a: V2, b: V2, L: number): Kind => (Math.abs(a[1] - b[1]) < 300 && b[0] > a[0] && L > 5000 ? 'rear' : 'gable');
    tower(M, FLAT, low, -150, south, (p) => p[0] / 1000); tower(M, FLAT, 2650, top, south, (p) => p[0] / 1000); M.flat('soffit', FLAT, 2800, false); ownStorey(M, -150, 2650);          // the slab over us stays clear of our own ceiling
    tower(M, NEIGHBOUR, low, top, south, (p) => (WEST - p[0]) / 1000); tower(M, NORTH_A, low, top, north); tower(M, NORTH_B, low, top, north);
    tower(M, EAST_WING, low, low + 11 * STOREY, () => 'rear'); WEST_WINGS.forEach((w) => tower(M, w, low, top, (_a, _b, L) => (L > 7000 ? 'rear' : 'gable')));
    commonArea(M);
    const faces: Record<string, THREE.MeshStandardMaterial> = {};
    for (const k of ['front', 'rear', 'gable', 'old'] as const) {
      const d = canvasTexture(facadeCanvas(k, false)), n = canvasTexture(facadeCanvas(k, true));
      faces[k] = std('Facade_' + k, { map: d, roughness: 0.8, emissive: 0xffffff, emissiveIntensity: 0, emissiveMap: n }); this.lit.push([faces[k], d, n]);
    }
    const mats: Record<string, THREE.MeshStandardMaterial> = {
      ...faces,
      white: std('White', { color: 0xe6e5e0 }), blue: std('Blue', { color: 0x9cc6d8 }), ledge: std('Ledge', { color: 0x6a6c70 }), roof: std('Roof', { color: 0xb9b6ae }), soffit: std('Soffit', { color: 0xc9c7c1 }),
      deck: std('Deck', { color: 0x85837e }), slab: std('Slab', { color: 0xd4d2cb }), linkway: std('Linkway', { color: 0x7d6a56 }), steel: std('Steel', { color: 0xa9adb0, roughness: 0.4, metalness: 0.6 }), slide: std('Slide', { color: 0xcf8a4e }),
      field: std('Field', { map: speckle('#7f8d66', [['rgba(98,116,74,.5)', 60, 8, 30], ['rgba(150,150,120,.35)', 40, 6, 22]]) }), lawn: std('Lawn', { map: speckle('#76924f', [['rgba(94,122,62,.45)', 90, 5, 22], ['rgba(140,164,92,.35)', 70, 4, 16], ['rgba(70,96,48,.3)', 260, 1, 3]]) }),
      paving: std('Paving', { map: speckle('#c6c3bb', [['rgba(170,168,160,.5)', 300, 1, 3], ['rgba(214,212,205,.5)', 200, 1, 3]]) }), path: std('Path', { map: speckle('#cfc6b6', [['rgba(180,170,152,.5)', 300, 1, 3]]) }), road: std('Road', { map: speckle('#6d6d6c', [['rgba(90,90,90,.5)', 400, 1, 3]]) }),
      water: std('Water', { color: 0x86a3ad, roughness: 0.12, metalness: 0.1 }), sand: std('Sand', { color: 0xc9b698 }), rubber: std('Rubber', { color: 0x4f7f96 }), rubber2: std('Rubber2', { color: 0xc58a55 }),
      // corridor and lobby (commonArea.ts)
      cfloor: std('Corridor_Screed', { map: screedCanvas(), color: 0xf1f5fb, roughness: 0.88 }), cwall: std('Corridor_Wall', { color: 0xe9e7e1 }), cdado: std('Corridor_Dado', { color: 0xb4c1c6 }), cceil: std('Corridor_Ceiling', { color: 0xf6f5f1 }), crail: std('Corridor_Rail', { color: 0x8f9498, roughness: 0.4, metalness: 0.6 }),
      cdoor: std('Corridor_Door', { color: 0x7d6a58, roughness: 0.6 }), cgate: std('Corridor_Gate', { color: 0x4a4b4e, roughness: 0.5, metalness: 0.4 }), clift: std('Lift_Door', { color: 0xc2c6c9, roughness: 0.32, metalness: 0.75 }), cframe: std('Lift_Frame', { color: 0x55585c, roughness: 0.4, metalness: 0.6 }),
      criser: std('Riser_Door', { color: 0xd3d2cc }), clamp: std('Corridor_Lamp', { color: 0xffffff, emissive: 0xfff3dd, emissiveIntensity: 0.6 }), cgreen: std('Exit_Sign', { color: 0x2f8f5b, emissive: 0x2f8f5b, emissiveIntensity: 0.5 }), cnum: std('Lift_Panel', { color: 0x232427, emissive: 0xffa24a, emissiveIntensity: 0.05 }), chute: std('Chute', { color: 0xb5b8b6, roughness: 0.4, metalness: 0.5 }),
    };
    this.plain = Object.entries(mats).filter(([k]) => /^c(floor|wall|dado|ceil|door|gate|lift|frame)$|^criser$|^crail$|^chute$/.test(k)).map(([, m]) => m);
    // under the slab above, the sun never reaches the corridor (this scenery takes no shadows, so its direct light is left out)
    for (const m of this.plain) { m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('( NUM_DIR_LIGHTS > 0 )', '( 0 > 1 )')); }; m.customProgramCacheKey = () => 'shade'; }
    this.glow = [[mats.clamp, 0.6, 2.6], [mats.cgreen, 0.5, 1.4], [mats.cnum, 0.05, 0.4]];
    for (const m of M.parts.keys()) this.add(M.geometry(m), mats[m] || mats.white);
    const t = plants(); this.add(t.crowns, std('Tree_Crown', { vertexColors: true, roughness: 1, map: speckle('#c9cdbd', [['rgba(70,84,48,.55)', 700, 1.5, 5], ['rgba(255,255,225,.6)', 620, 1, 4], ['rgba(40,52,28,.5)', 420, 1, 3]]) })); this.add(t.trunks, std('Tree_Trunk', { color: 0x6a5a48 }));
    this.add(skyline(), std('Skyline', { color: 0xc8cdd2 }));
    const lamps = new Set<THREE.Material>([...this.plain, ...this.glow.map(([m]) => m), ...this.lit.map(([m]) => m)]);
    for (const o of this.group.children) { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial; if (!lamps.has(m)) this.unlit.push([m, m.color.clone()]); }
    this.group.visible = false;
  }
  private add(g: THREE.BufferGeometry, m: THREE.Material) {
    const mesh = new THREE.Mesh(g, m); mesh.name = m.name; mesh.castShadow = false; mesh.receiveShadow = false; mesh.matrixAutoUpdate = false; this.group.add(mesh);
  }

  /** Day or night look: lit windows, corridor lamps. */
  setNight(n: boolean): void {
    for (const [m, day, night] of this.lit) { m.map = n ? night : day; m.emissiveIntensity = n ? 1.1 : 0; m.needsUpdate = true; }
    for (const [m, d, k] of this.glow) m.emissiveIntensity = n ? k : d;
    for (const [m, c] of this.unlit) m.color.copy(c).multiplyScalar(n ? 0.13 : 1);                          // no sun out there at night, only what the windows spill
    for (const m of this.plain) {                              // corridor lamps are on at night: a soft even light, well below what a lit room gives (white walls out there used to glare through the windows)
      const c = (m.userData.day ||= m.color.clone()) as THREE.Color; m.color.copy(c).multiplyScalar(n ? 0.42 : 1);
      m.emissive.copy(c).multiplyScalar(m.map ? 0.5 : 1); m.emissiveIntensity = n ? 0.1 : 0.1; if (n) m.emissive.multiply(WARM);
    }
  }

  /** The photographed day sky, once loaded (until then, and at night, the drawn one). */
  private realDay: THREE.DataTexture | null = null;
  /** Load the photographed sky; resolves when it can replace the drawn one. */
  loadRealSky(): Promise<boolean> { return realSky(1.0).then((t) => { this.realDay = t; return !!t; }); }

  /** Sky for the raster view (horizon about 1.0). */
  sky(night: boolean): THREE.DataTexture {
    if (night) return (this.nightSky ||= skyData(true, 1.0, 512, 256));
    return this.realDay ?? (this.daySky ||= skyData(false, 1.0));
  }
}
