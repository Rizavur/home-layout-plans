// Wi-Fi signal estimate at 5 GHz: distance, plus what the walls on the way take. The same sum as pipeline/wifi.py; for comparing places, not a survey.
import type { NetworkPlan, PowerPoint, WifiSet } from '../types';

/** dBm from which a phone or laptop still gets a fast connection. */
export const GOOD = -65;
/** strongest first: [from dBm, colour, name] */
export const BANDS: [number, string, string][] = [[-45, '#1f7a55', 'Very strong'], [-55, '#6fbf8a', 'Strong'], [GOOD, '#cfe6b8', 'Good'], [-75, '#f0a868', 'Slow'], [-Infinity, '#b9b6b0', 'Weak']];
const EIRP = 23;

/** What a straight line loses in the walls. */
function wallLoss(walls: number[][], ax: number, ay: number, x: number, y: number): number {
  const dx = x - ax, dy = y - ay; let loss = 0;
  for (const [x0, x1, y0, y1, dB] of walls) {
    let lo = 0, hi = 1;
    if (Math.abs(dx) < 1e-6) { if (ax <= x0 || ax >= x1) continue; } else { const a = (x0 - ax) / dx, b = (x1 - ax) / dx; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b)); }
    if (Math.abs(dy) < 1e-6) { if (ay <= y0 || ay >= y1) continue; } else { const a = (y0 - ay) / dy, b = (y1 - ay) / dy; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b)); }
    if (lo < hi) loss += dB;
  }
  return loss;
}

export const unitsOf = (net: NetworkPlan, set: WifiSet): PowerPoint[] => net.points.filter((p) => p.sig && p.sets?.includes(set));

/** The strongest unit's signal at a spot, in dBm. */
export function signalAt(net: NetworkPlan, units: PowerPoint[], x: number, y: number): number {
  let best = -Infinity;
  for (const u of units) { const [ux, uy, uz, off] = u.sig!, d = Math.max(0.5, Math.hypot((x - ux) / 1000, (y - uy) / 1000, uz - 1)); best = Math.max(best, EIRP - 47.2 - 20 * Math.log10(d) - off - wallLoss(net.walls, ux, uy, x, y)); }
  return best;
}

/** Share of the flat, and of every room, with a good signal (0-1). */
export function coverage(net: NetworkPlan, set: WifiSet): { all: number; rooms: [string, number][] } {
  const units = unitsOf(net, set); let good = 0, n = 0;
  const rooms = Object.entries(net.rooms).map(([name, [x0, x1, y0, y1]]): [string, number] => {
    let g = 0, k = 0; for (let x = x0 + 50; x < x1; x += 100) for (let y = y0 + 50; y < y1; y += 100) { k++; if (signalAt(net, units, x, y) > GOOD) g++; }
    good += g; n += k; return [name, g / k];
  });
  return { all: good / n, rooms };
}
