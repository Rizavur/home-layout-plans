// The common parts of the 8th floor outside the main door, off the storey plan: the recess at the door, the 1.6 m corridor along the
// north side, the lift lobby between this flat and the next one (three lifts, stairs behind), the link to the flats to the
// north and the refuse chutes. Every storey gets its slab and parapet, so the view across is right too.
import type { Mesher, V2 } from './context';
import { GROUND, STOREY } from './context';

const Y0 = 9550, Y1 = 11150;                         // corridor between the flats' wall and its parapet
const XE = -26200, XW = 16300;                       // it runs from the east wing to the west wing
const LOBBY_X = -3015, LIFT_X = -5810, STAIR_X = -8310, LOBBY_Y = 1500;
const LINK: [number, number] = [-8310, -6765], LINK_Y = 18700;
const CEIL = 2650;

export function commonArea(M: Mesher): void {
  // ---- floors, slabs and parapets of every storey
  const wash: [number, number] = [11200, 14240];
  const slabs: V2[][] = [
    [[XE, Y0], [XW + 1400, Y0], [XW, Y1], [XE, Y1]],                                                      // corridor
    [[LOBBY_X, LOBBY_Y], [0, LOBBY_Y], [0, Y0], [LOBBY_X, Y0]],                                           // lobby
    [[LINK[0], Y1], [LINK[1], Y1], [LINK[1], LINK_Y], [LINK[0], LINK_Y]],                                 // link north
    [[-11990, LINK_Y], [-4800, LINK_Y], [-4800, 20500], [-11990, 20500]],                                 // landing of the north flats
    [[wash[0], Y1], [wash[1], Y1], [wash[1], 16640], [wash[0], 16640]],                                   // refuse chutes and wash area
    [[XW + 1400, Y0], [19400, 17300], [17900, 17500], [XW, Y1]],                                          // bend towards the west wing
    [[1850, 8600], [3740, 8600], [3740, Y0], [1850, Y0]], [[0, 8900], [1850, 8900], [1850, Y0], [0, Y0]],                                       // recess at the main door, riser cupboard
    [[-11990, 8600], [-10160, 8600], [-10160, Y0], [-11990, Y0]], [[LIFT_X, 8900], [LOBBY_X, 8900], [LOBBY_X, Y0], [LIFT_X, Y0]], [[-10160, 8900], [LIFT_X, 8900], [LIFT_X, Y0], [-10160, Y0]],
  ];
  const parapet = (z: number, m: string, rail: boolean) => {
    const wall = (a: V2, b: V2) => {
      const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), nx = (-dy / L) * 60, ny = (dx / L) * 60, q: V2[] = [[a[0] - nx, a[1] - ny], [b[0] - nx, b[1] - ny], [b[0] + nx, b[1] + ny], [a[0] + nx, a[1] + ny]];
      M.prism(m, q, z, z + 1020);
      if (rail) { const r: V2[] = q.map(([x, y], i): V2 => [x - (i < 2 ? -1 : 1) * nx * 0.55, y - (i < 2 ? -1 : 1) * ny * 0.55]); M.prism('crail', r, z + 1100, z + 1145); for (let k = 0; k <= Math.floor(L / 1500); k++) { const t = Math.min(1, (k * 1500 + 40) / L), x = a[0] + dx * t, y = a[1] + dy * t; M.box('crail', x - 14, x + 14, y - 14, y + 14, z + 1020, z + 1100); } }
    };
    wall([XE + 700, Y1], [LINK[0], Y1]); wall([LINK[1], Y1], [wash[0], Y1]); wall([wash[1], Y1], [XW, Y1]); wall([XW, Y1], [17900, 17500]); wall([XW + 1400, Y0], [19400, 17300]); wall([9450, Y0 + 60], [XW + 1400, Y0 + 60]);
    wall([LINK[0], Y1], [LINK[0], LINK_Y]); wall([LINK[1], LINK_Y], [LINK[1], Y1]); wall([LOBBY_X, LOBBY_Y], [0, LOBBY_Y]); wall([XE + 700, Y0 + 60], [-17760, Y0 + 60]);
    wall([-11990, 20500], [-11990, LINK_Y]); wall([-11990, LINK_Y], [LINK[0], LINK_Y]); wall([LINK[1], LINK_Y], [-4800, LINK_Y]); wall([-4800, LINK_Y], [-4800, 20500]);
  };
  for (let s = 0; s < 16; s++) {
    const z = -6 * STOREY + s * STOREY; if (s === 6) continue;                                             // our own storey is drawn in full below
    slabs.forEach((p) => M.prism('slab', p, z - 130, z)); parapet(z, 'white', false);
  }
  // the lift and stair core runs through every storey, from the void deck to its machine room on the roof
  const core: V2[] = [[STAIR_X, LOBBY_Y], [LOBBY_X, LOBBY_Y], [LOBBY_X, 8900], [STAIR_X, 8900]];
  M.prism('white', core, GROUND, -170); M.prism('white', core, STOREY, 10 * STOREY + 3200); M.box('white', STAIR_X, LIFT_X, LOBBY_Y, 8880, -170, STOREY);
  M.wall('white', [STAIR_X, LOBBY_Y - 8], [LOBBY_X, LOBBY_Y - 8], -170, STOREY); M.wall('white', [LOBBY_X, LOBBY_Y - 68], [0, LOBBY_Y - 68], -170, 1014);
  // ---- this storey
  const Z = -6;                                                                                             // a hair below the flat's floor finish
  for (const p of slabs) { M.flat('cfloor', p, Z, true, 6000); M.prism('slab', p, -170, Z - 4); M.flat('cceil', p, CEIL, false, 1200); M.prism('slab', p, CEIL + 4, STOREY); }
  parapet(Z, 'cwall', true);
  const box = (m: string, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => M.box(m, x0, x1, y0, y1, z0, z1);
  // flats' walls along the corridor: a dado band at the foot, door number plates left blank
  const T = 12;
  box('cwall', 3740, 9450, Y0, Y0 + T, 0, CEIL); box('cdado', 3740, 9450, Y0 + T, Y0 + T + 4, 0, 1100);                                    // our kitchen wall
  box('cwall', -17760, -12050, Y0, Y0 + T, 0, CEIL); box('cdado', -17760, -12050, Y0 + T, Y0 + T + 4, 0, 1100);                          // the neighbour's
  box('cwall', -T, 0, LOBBY_Y, 8900, 0, CEIL); box('cdado', -T - 4, -T, LOBBY_Y, 8900, 0, 1100);                                            // our living-room wall, lobby side
  // riser cupboards beside the main door and mirrored at the neighbour's
  const riser = (a: number, b: number) => { box('cwall', a, b, 8900, Y0 - 40, 0, CEIL); const w = (b - a - 120) / 2; for (const k of [0, 1]) { const x = a + 50 + k * (w + 20); box('criser', x, x + w, Y0 - 40, Y0 - 18, 60, 2350); box('cgate', x + (k ? 40 : w - 70), x + (k ? 70 : w - 40), Y0 - 18, Y0 - 8, 1050, 1180); } };
  riser(0, 1850); riser(-10160, STAIR_X);
  // main door recess: side walls, and the neighbour's door with a gate
  box('cwall', 3728, 3740, 8600, Y0, 0, CEIL); box('cwall', 1850, 1862, 8600, Y0 - 40, 0, CEIL);
  box('cwall', -12050, -12038, 8600, Y0, 0, CEIL); box('cwall', -10172, -10160, 8600, Y0 - 40, 0, CEIL); box('cwall', -12050, -10160, 8560, 8600, 0, CEIL);
  const nd = (x0: number, x1: number) => { box('cdoor', x0, x1, 8600, 8618, 10, 2060); box('cwall', x0 - 60, x0, 8600, 8630, 0, 2110); box('cwall', x1, x1 + 60, 8600, 8630, 0, 2110); box('cwall', x0 - 60, x1 + 60, 8600, 8630, 2060, 2110); for (let x = x0 + 30; x < x1 - 10; x += 110) box('cgate', x, x + 14, 8650, 8664, 40, 2040); for (const z of [40, 700, 1050, 1400, 2026]) box('cgate', x0 + 10, x1 - 10, 8648, 8666, z, z + 26); };
  nd(-11600, -10480);
  // ---- lift lobby: three lifts facing the flat, call panel, floor indicator, stair door
  box('cwall', LIFT_X, LOBBY_X, LOBBY_Y, 8900, 0, CEIL);
  for (const c of [2735, 5195, 7660]) {
    box('cframe', LOBBY_X, LOBBY_X + 26, c - 640, c - 550, 0, 2210); box('cframe', LOBBY_X, LOBBY_X + 26, c + 550, c + 640, 0, 2210); box('cframe', LOBBY_X, LOBBY_X + 26, c - 640, c + 640, 2120, 2210);
    box('clift', LOBBY_X, LOBBY_X + 10, c - 550, c - 3, 0, 2120); box('clift', LOBBY_X, LOBBY_X + 10, c + 3, c + 550, 0, 2120); box('cnum', LOBBY_X, LOBBY_X + 16, c - 160, c + 160, 2290, 2400);
  }
  for (const c of [3965, 6430]) { box('cframe', LOBBY_X, LOBBY_X + 12, c - 60, c + 60, 900, 1260); for (const z of [1010, 1130]) box('clamp', LOBBY_X + 12, LOBBY_X + 16, c - 18, c + 18, z, z + 36); }
  box('cwall', STAIR_X, LIFT_X, 8880, 8900, 0, CEIL); box('criser', -7350, -6400, 8900, 8920, 0, 2080); box('cgate', -7290, -7260, 8920, 8960, 980, 1010); box('cgreen', -7050, -6700, 8900, 8925, 2180, 2330);
  // ---- lamps along the ceiling
  for (let x = 14500; x > XE + 1500; x -= 4300) box('clamp', x - 600, x + 600, 10290, 10390, CEIL - 60, CEIL - 1);
  for (const y of [2900, 5200, 7500]) box('clamp', -1560, -1460, y - 600, y + 600, CEIL - 60, CEIL - 1);
  for (const y of [13200, 16400]) box('clamp', -7590, -7490, y - 500, y + 500, CEIL - 60, CEIL - 1);
  box('clamp', 2650, 2950, 9000, 9100, CEIL - 60, CEIL - 1);
  // ---- refuse chutes
  box('cwall', wash[0], wash[0] + 100, Y1, 16640, 0, CEIL); box('cwall', wash[0], wash[1], 16540, 16640, 0, CEIL); box('cwall', wash[1] - 100, wash[1], Y1, 16640, 0, 1100);
  for (const y of [13100, 16000]) box('chute', wash[0] + 100, wash[0] + 170, y - 330, y + 330, 800, 1500);
}
