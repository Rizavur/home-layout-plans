// Cabinet doors and drawers. A plan has around two hundred of them, so they are not separate objects: all fronts of one
// material share a mesh, and a front that opens has just its own vertices moved. What is inside the cabinets is only drawn
// while something in the same part of the model is open.
import * as THREE from 'three';
import type { Chunk, Front } from '../types';

interface Part { mesh: THREE.Mesh; layer: string; ranges: [number, number, number][]; pos: Float32Array; nor: Float32Array; /** joints: gone while the front is open */ shut: boolean }
interface Inside { mesh: THREE.Mesh; layer: string; variant: string | null }

const TIME = 520;                     // ms from shut to open
const ease = (t: number): number => t * t * (3 - 2 * t);

export class Fronts {
  list: Front[] = [];
  private parts: Part[] = [];
  private insides: Inside[] = [];
  /** fronts that must stay objects of their own (mirror doors: each has its reflection) */
  private pivots = new Map<number, THREE.Group>();
  private now: number[] = [];
  private goals: number[] = [];

  constructor(private variantShown: (tag: string) => boolean) {}

  clear(): void { this.list = []; this.parts = []; this.insides = []; this.pivots.clear(); this.now = []; this.goals = []; }

  /** Fronts of the plan, or of a furniture style loaded later. Returns where they start in the list. */
  add(fronts: Front[] | undefined): number { const at = this.list.length; if (fronts) this.list = this.list.concat(fronts); return at; }

  goal(i: number): number { return this.goals[i] || 0; }

  /** A mesh with moving fronts, or with things inside cabinets. */
  mesh(mesh: THREE.Mesh, chunk: Chunk, offset: number, variant: string | null): void {
    const g = mesh.geometry;
    if (chunk.leafs) {
      const pos = g.attributes.position as THREE.BufferAttribute, nor = g.attributes.normal as THREE.BufferAttribute;
      pos.setUsage(THREE.DynamicDrawUsage); nor.setUsage(THREE.DynamicDrawUsage);
      g.computeBoundingSphere(); g.boundingSphere!.radius += 900;            // room to open, for culling and for taps
      this.parts.push({ mesh, layer: chunk.layer, ranges: chunk.leafs.map(([i, a, n]) => [i + offset, a, n]), pos: (pos.array as Float32Array).slice(), nor: (nor.array as Float32Array).slice(), shut: !!chunk.shut });
      if (chunk.shut) mesh.castShadow = false;
      mesh.userData.fronts = this.parts.length - 1;
    }
    if (chunk.in) { mesh.castShadow = false; mesh.visible = false; mesh.userData.inside = true; this.insides.push({ mesh, layer: chunk.layer, variant }); }
  }

  /** Mirror doors: one group each, turning about its hinge. */
  pivot(i: number, layer: THREE.Group): THREE.Group {
    let g = this.pivots.get(i);
    if (!g) { g = new THREE.Group(); g.name = 'Front ' + i; g.matrixAutoUpdate = false; g.userData.front = i; this.pivots.set(i, g); layer.add(g); }
    return g;
  }

  /** How far a front opens before it would reach someone standing at `eye`. */
  private room(f: Front, eye: THREE.Vector3): number {
    const b = f.b, REACH = 330;
    if (f.k === 'flap' || eye.y > b[5] + 200 || eye.y < b[4] - 200) return 1;
    // its line on plan, along the longer side; doors that sit askew have a square box, whose diagonal comes close enough
    const wide = b[1] - b[0] >= b[3] - b[2], cx = (b[0] + b[1]) / 2, cy = (b[2] + b[3]) / 2, at = new THREE.Vector3();
    const ends = wide ? [[b[0], cy], [b[1], cy]] : [[cx, b[2]], [cx, b[3]]];
    if (Math.hypot(eye.x - cx, eye.z - cy) > 2200) return 1;
    for (let k = 1; k <= 20; k++) {
      this.matrix(f, k / 20, this.m4);
      const [p, q] = ends.map(([x, y]) => { at.set(x, 0, y).applyMatrix4(this.m4); return [at.x, at.z]; });
      const dx = q[0] - p[0], dy = q[1] - p[1], t = Math.min(1, Math.max(0, ((eye.x - p[0]) * dx + (eye.z - p[1]) * dy) / (dx * dx + dy * dy || 1)));
      if (Math.hypot(eye.x - p[0] - dx * t, eye.z - p[1] - dy * t) < REACH) return Math.max(0.12, (k - 1) / 20);
    }
    return 1;
  }

  /** What should be open now: keys 'k:<front>' in `open`; `shown` says which layers of the model are on, `eye` where the viewer stands. */
  setOpen(open: Set<string>, shown: (layer: string) => boolean, eye?: THREE.Vector3): void {
    const on = this.list.map((f, i) => open.has('k:' + i) && (!f.w || f.w.some((j) => open.has('k:' + (j + (f.at || 0))))));
    const stacks = new Map<number, number[]>();
    this.list.forEach((f, i) => { if (on[i] && f.st) { const k = f.st[0] + (f.at || 0) * 1000; (stacks.get(k) || stacks.set(k, []).get(k)!).push(i); } });
    this.goals = this.list.map((f, i) => {
      if (!on[i]) return 0;
      let to = 1; for (const [layer, most] of Object.entries(f.lim || {})) if (most < to && shown(layer)) to = most;
      // drawers open over each other stop short, so that you can look into the ones below
      const under = f.st ? stacks.get(f.st[0] + (f.at || 0) * 1000)!.filter((j) => this.list[j].st![1] > f.st![1]).length : 0;
      return Math.min(to, Math.max(0.3, 1 - 0.34 * under), eye ? this.room(f, eye) : 1);
    });
    this.showInsides();
  }

  /** Insides are drawn in the layers where something is open, or still closing. */
  showInsides(): void {
    const layers = new Set<string>(); this.list.forEach((f, i) => { if (this.goals[i] || this.now[i]) layers.add(f.l); });
    for (const s of this.insides) s.mesh.visible = layers.has(s.layer) && (!s.variant || this.variantShown(s.variant));
  }

  /** Move what is opening or closing. Returns true if anything moved. */
  tick(dt: number, atOnce = false): boolean {
    const moved: number[] = [], step = atOnce ? 1 : Math.min(1, dt / TIME);
    this.goals.forEach((g, i) => { const c = this.now[i] || 0, d = g - c; if (!d) return; this.now[i] = Math.abs(d) <= step ? g : c + Math.sign(d) * step; moved.push(i); });
    if (!moved.length) return false;
    const set = new Set(moved);
    for (const p of this.parts) {
      const pa = p.mesh.geometry.attributes.position as THREE.BufferAttribute, na = p.mesh.geometry.attributes.normal as THREE.BufferAttribute; let any = false;
      for (const [i, start, count] of p.ranges) {
        if (!set.has(i)) continue;
        any = true; this.move(this.list[i], this.now[i], p, pa.array as Float32Array, na.array as Float32Array, start * 3, count * 3);
        pa.addUpdateRange(start * 3, count * 3); na.addUpdateRange(start * 3, count * 3);
      }
      if (any) { pa.needsUpdate = true; na.needsUpdate = true; }
    }
    for (const i of moved) { const g = this.pivots.get(i); if (g) { this.matrix(this.list[i], this.now[i], g.matrix); g.matrixWorldNeedsUpdate = true; g.updateMatrixWorld(true); } }
    this.showInsides();
    return true;
  }

  private matrix(f: Front, t: number, m: THREE.Matrix4): void {
    if (f.s) { const e = this.amount(f, t); m.makeTranslation(f.s[0] * e, 0, f.s[1] * e); return; }
    const flap = f.k === 'flap', P = new THREE.Vector3(f.p![0], flap ? f.p![2]! : 0, f.p![1]), A = flap ? new THREE.Vector3(f.ax![0], 0, f.ax![1]) : new THREE.Vector3(0, 1, 0);
    m.makeRotationAxis(A.normalize(), f.a! * this.amount(f, t)); m.setPosition(P.clone().sub(P.clone().applyMatrix4(m)));
  }

  /** Ease in and out over the whole way it goes. */
  private amount(f: Front, t: number): number { void f; return t <= 0 ? 0 : t >= 1 ? 1 : ease(t); }

  private m4 = new THREE.Matrix4();
  private move(f: Front, t: number, p: Part, P: Float32Array, N: Float32Array, a: number, n: number): void {
    if (!t) { P.set(p.pos.subarray(a, a + n), a); N.set(p.nor.subarray(a, a + n), a); return; }
    if (p.shut) { for (let i = a; i < a + n; i += 3) { P[i] = p.pos[a]; P[i + 1] = p.pos[a + 1]; P[i + 2] = p.pos[a + 2]; } return; }
    this.matrix(f, t, this.m4); const e = this.m4.elements, S = p.pos, R = p.nor;
    for (let i = a; i < a + n; i += 3) {
      const x = S[i], y = S[i + 1], z = S[i + 2], u = R[i], v = R[i + 1], w = R[i + 2];
      P[i] = e[0] * x + e[4] * y + e[8] * z + e[12]; P[i + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; P[i + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
      N[i] = e[0] * u + e[4] * v + e[8] * w; N[i + 1] = e[1] * u + e[5] * v + e[9] * w; N[i + 2] = e[2] * u + e[6] * v + e[10] * w;
    }
  }

  /** The front under a ray, and how far away it is. */
  pick(ray: THREE.Raycaster): { i: number; d: number } | null {
    let best: { i: number; d: number } | null = null;
    const shown = (o: THREE.Object3D | null): boolean => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
    for (const p of this.parts) {
      if (!shown(p.mesh)) continue;
      const hit = ray.intersectObject(p.mesh, false)[0]; if (!hit || hit.faceIndex == null || (best && hit.distance >= best.d)) continue;
      const v = hit.faceIndex * 3; let lo = 0, hi = p.ranges.length - 1;
      while (lo < hi) { const m = (lo + hi + 1) >> 1; if (p.ranges[m][1] <= v) lo = m; else hi = m - 1; }
      best = { i: p.ranges[lo][0], d: hit.distance };
    }
    for (const [i, g] of this.pivots) { if (!shown(g)) continue; const hit = ray.intersectObject(g, true)[0]; if (hit && (!best || hit.distance < best.d)) best = { i, d: hit.distance }; }
    return best;
  }
}
