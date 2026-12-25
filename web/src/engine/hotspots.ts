// Doors, windows and curtains you can click: a small marker floats at each handle within reach, and the leaf under the
// pointer answers to a click or tap. The markers are plain buttons over the canvas, so they never end up in a photo.
import * as THREE from 'three';
import type { Door } from '../types';
import type { Fronts } from './fronts';
import { openingKey } from '../types';

/** What the markers need from the viewer. */
export interface HotspotHost {
  camera: THREE.PerspectiveCamera;
  container: HTMLElement;
  doors(): Door[];
  pivot(i: number): THREE.Group | undefined;
  /** how open leaf i is heading to be (0 or 1) */
  goal(i: number): number;
  layers(): Record<string, THREE.Group>;
  solid(): THREE.Object3D[];
  /** false in plan and overview shots, photo mode, while measuring … */
  enabled(): boolean;
  toggle(i: number, single: boolean): void;
  /** cabinet doors and drawers: they have no markers, the front itself answers */
  fronts: Fronts;
  toggleFront(i: number): void;
}

const REACH = 7000;          // markers show up to 7 m away
const CELL = 50, GX = 360, GY = 340, OX = -2000, OY = -2000;      // line-of-sight grid (mm)

/** What is under the pointer: a door leaf, or (front) a cabinet door or drawer. */
interface Hit { i: number; front?: boolean }

interface Spot {
  i: number; el: HTMLElement; label: HTMLSpanElement | null; anchor: THREE.Object3D; key: string;
  /** a window's curtains: one button for the light pair and one for the dark, and how far along the window they may slide */
  tones?: { root: number; btn: HTMLButtonElement; name: string }[]; span?: [number, number];
}

export class Hotspots {
  private root: HTMLDivElement;
  private spots: Spot[] = [];
  private grid = new Uint8Array(GX * GY);
  private boxes = new WeakMap<THREE.Group, { n: number; box: THREE.Box3 }>();
  private hover: { el: HTMLDivElement; label: HTMLSpanElement };
  private ray = new THREE.Raycaster();
  private hoverAt = 0;
  private over: Hit | null = null;
  private down: { x: number; y: number; t: number } | null = null;
  private off: (() => void)[] = [];
  private sig = '';

  constructor(private h: HotspotHost, private canvas: HTMLElement) {
    this.root = document.createElement('div'); this.root.className = 'hotspots'; h.container.appendChild(this.root);
    const el = document.createElement('div'); el.className = 'hot-tip'; const label = document.createElement('span'); el.appendChild(label); this.root.appendChild(el);
    this.hover = { el, label };
    const on = <E extends Event>(t: EventTarget, n: string, f: (e: E) => void) => { t.addEventListener(n, f as EventListener); this.off.push(() => t.removeEventListener(n, f as EventListener)); };
    on<PointerEvent>(canvas, 'pointerdown', (e) => { this.down = e.isPrimary && e.button === 0 ? { x: e.clientX, y: e.clientY, t: performance.now() } : null; this.tip(null); });
    on<PointerEvent>(canvas, 'pointerup', (e) => {
      const d = this.down; this.down = null;
      if (!d || !this.h.enabled() || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 7 || performance.now() - d.t > 500) return;   // a drag, not a click
      const hit = this.pick(e.clientX, e.clientY); if (hit) { if (hit.front) this.h.toggleFront(hit.i); else this.h.toggle(hit.i, true); this.tip(null); }
    });
    on<PointerEvent>(canvas, 'pointermove', (e) => {
      if (e.pointerType !== 'mouse' || e.buttons || !this.h.enabled()) return;
      const now = performance.now();
      if (now - this.hoverAt > 70) { this.hoverAt = now; this.over = this.pick(e.clientX, e.clientY); }
      const hit = this.over; canvas.style.cursor = hit ? 'pointer' : 'grab'; this.tip(hit ? { ...hit, x: e.clientX, y: e.clientY } : null);
    });
    on(canvas, 'pointerleave', () => this.tip(null));
  }

  /** "Open door", "Close window", … */
  private verb(i: number, group = false): string {
    const d = this.h.doors()[i], root = d.parent != null ? d.parent : i, open = this.h.goal(root) > 0.5;
    if (d.kind === 'curtain') { const blind = d.sqax === 'z'; return (open ? 'Open ' : 'Close ') + (blind ? 'blind' : 'curtains'); }     // for a curtain "open" is the squeezed state
    const name = this.h.doors()[root].name;
    return (open ? 'Close ' : 'Open ') + (d.kind === 'window' ? (group ? 'windows' : 'window') : /doorway/i.test(name) ? 'kitchen door' : /counter|folding/i.test(name) ? 'counter panels' : /glass|panels/i.test(name) ? 'panels' : /cupboard/i.test(name) ? 'cupboard' : 'door');
  }

  private tip(t: (Hit & { x: number; y: number }) | null): void {
    const { el, label } = this.hover;
    if (!t) { el.classList.remove('on'); return; }
    const r = this.h.container.getBoundingClientRect();
    label.textContent = t.front ? (this.h.fronts.goal(t.i) ? 'Close ' : 'Open ') + this.h.fronts.list[t.i].n : this.verb(t.i); el.style.transform = `translate(${t.x - r.left}px, ${t.y - r.top}px)`; el.classList.add('on');
  }

  /** The leaf under a screen point, if nothing stands in front of it. */
  private pick(cx: number, cy: number): Hit | null {
    const r = this.canvas.getBoundingClientRect();
    this.ray.setFromCamera(new THREE.Vector2(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1), this.h.camera); this.ray.near = this.h.camera.near; this.ray.far = 12000;
    let best: (Hit & { d: number }) | null = null;
    this.h.doors().forEach((_, i) => {
      const p = this.h.pivot(i); if (!p || !p.parent?.visible) return;
      const hit = this.ray.intersectObject(p, true).find((x) => x.object.visible);
      if (hit && (!best || hit.distance < best.d)) best = { i, d: hit.distance };
    });
    const f = this.h.fronts.pick(this.ray); if (f && (!best || f.d < (best as { d: number }).d)) best = { i: f.i, d: f.d, front: true };
    if (!best) return null;
    const b = best as Hit & { d: number }; this.ray.far = b.d - 12;
    const front = this.ray.intersectObjects(this.h.solid(), true).find((x) => { for (let o: THREE.Object3D | null = x.object; o; o = o.parent) if (!o.visible) return false; return true; });
    return front ? null : { i: b.i, front: b.front };
  }

  /** New plan: put a marker on every door, every room's windows and every curtain. */
  rebuild(): void {
    for (const s of this.spots) { s.el.remove(); s.anchor.removeFromParent(); }
    this.spots = []; this.tip(null);
    const doors = this.h.doors(), seen = new Map<string, number[]>();
    doors.forEach((_, i) => { const c = doors[i].kind === 'curtain', k = (c ? 'curtains' : openingKey(doors, i)) + '|' + (c || doors[i].kind !== 'window' ? this.h.pivot(i)?.parent?.name : ''); if (!seen.has(k)) seen.set(k, []); seen.get(k)!.push(i); });
    for (const [k, list] of seen) {
      const box = new THREE.Box3(), boxes = list.map((i) => { const p = this.h.pivot(i); return p ? this.leafBox(p) : new THREE.Box3(); });
      boxes.forEach((b) => box.union(b)); if (box.isEmpty()) continue;
      // the leaf that carries the handle: the pane nearest the middle of a window, the last leaf of a folding set, else the door itself
      const kind = doors[list[0]].kind, mid = box.getCenter(new THREE.Vector3());
      let at = 0;
      if (kind === 'window') { let bd = Infinity; list.forEach((i, j) => { if (boxes[j].isEmpty()) return; const c = boxes[j].getCenter(new THREE.Vector3()), d = Math.abs(c.x - mid.x) + Math.abs(c.z - mid.z) + (doors[i].ax === 'x' ? 5000 : 0); if (d < bd) { bd = d; at = j; } }); }
      else if (kind !== 'curtain' && list.length > 1 && doors[list[1]].link !== -1 && !doors[list[0]].slide) at = list.length - 1;
      const i = list[at], b = boxes[at], p = this.h.pivot(i); if (!p || b.isEmpty()) continue;
      const d = doors[i], c = b.getCenter(new THREE.Vector3()), y = Math.min(b.max.y - 100, Math.max(b.min.y + 100, kind === 'door' ? 1050 : kind === 'curtain' ? 880 : c.y));
      const pos = new THREE.Vector3(c.x, y, c.z);
      if (kind === 'curtain') pos.set(mid.x, y, mid.z);
      else if (kind === 'door' && b.min.y > 500 && d.ax !== 'x') pos.y = b.min.y + 560;                     // panels over a counter: the middle of the leading one
      else if (d.slide) pos.x += (d.slide[0] >= 0 ? -1 : 1) * ((b.max.x - b.min.x) / 2 - 70);
      else if (d.ax !== 'x') {                                // free edge, away from the hinge
        if (b.max.x - b.min.x > b.max.z - b.min.z) pos.x = Math.abs(b.min.x - d.p[0]) > Math.abs(b.max.x - d.p[0]) ? b.min.x + 60 : b.max.x - 60;
        else pos.z = Math.abs(b.min.z - d.p[1]) > Math.abs(b.max.z - d.p[1]) ? b.min.z + 60 : b.max.z - 60;
      }
      const anchor = new THREE.Object3D();
      if (kind === 'curtain') { anchor.position.copy(pos); p.parent!.add(anchor); }
      else { anchor.position.set(pos.x - (d.ax === 'x' ? 0 : d.p[0]), pos.y - (d.ax === 'x' ? d.h || 0 : 0), pos.z - d.p[1]); if (d.slide) anchor.position.copy(pos); p.add(anchor); }
      if (kind === 'curtain') { this.spots.push(this.curtainSpot(list, i, anchor, k, [box.min.x, box.max.x])); continue; }
      const el = document.createElement('button'); el.className = 'hot'; el.type = 'button'; el.innerHTML = '<i></i>'; const label = document.createElement('span'); el.appendChild(label);
      const root = d.parent ?? i;
      el.onclick = (e) => { e.stopPropagation(); this.h.toggle(root, false); };
      el.dataset.name = doors[root].room || doors[root].name;
      this.root.appendChild(el); this.spots.push({ i, el, label, anchor, key: k });
    }
    this.buildGrid();
  }

  /** The light and the dark curtain (or blind) of one window, each with its own button; filled = drawn closed. */
  private curtainSpot(list: number[], i: number, anchor: THREE.Object3D, key: string, x: [number, number]): Spot {
    const doors = this.h.doors(), el = document.createElement('div'); el.className = 'hot-pair'; el.setAttribute('role', 'group'); el.setAttribute('aria-label', doors[doors[i].parent ?? i].name.split(' – ')[0] + ' curtains');
    const tones = list.filter((j) => doors[j].parent == null).map((root) => {
      const btn = document.createElement('button'), dark = /dark/i.test(doors[root].name); btn.type = 'button'; btn.textContent = dark ? 'Dark' : 'Light';
      btn.onclick = (e) => { e.stopPropagation(); this.h.toggle(root, false); };
      el.appendChild(btn); return { root, btn, name: doors[root].name };
    });
    this.root.appendChild(el);
    const pad = Math.min(500, (x[1] - x[0]) / 3);
    return { i, el, label: null, anchor, key, tones, span: [x[0] + pad, x[1] - pad] };
  }

  /** Bounds of a leaf as drawn shut, in plan millimetres. */
  private leafBox(p: THREE.Group): THREE.Box3 {
    const had = this.boxes.get(p); if (had && had.n === p.children.length) return had.box;
    const out = new THREE.Box3(); this.boxes.set(p, { n: p.children.length, box: out });
    p.children.forEach((c) => { const m = c as THREE.Mesh; if (!m.isMesh) return; m.geometry.computeBoundingBox(); out.union(m.geometry.boundingBox!); });
    return out;
  }

  /** Walls and tall furniture cut at chest-to-eye height: a cheap test for what is in sight. */
  private buildGrid(): void {
    const g = this.grid; g.fill(0);
    const Z0 = 1150, Z1 = 1500, a = new THREE.Vector3(), b = new THREE.Vector3(), q = [a, b, new THREE.Vector3()];
    for (const [name, grp] of Object.entries(this.h.layers())) {
      if (!/^(Walls_and_Beams|Partitions|Kitchen|Furniture)/.test(name)) continue;
      for (const o of grp.children) {
        const m = o as THREE.Mesh; if (!m.isMesh || !m.visible || !grp.visible || (m.material as THREE.Material).transparent) continue;
        const pos = m.geometry.attributes.position; if (!pos) continue;
        const ix = m.geometry.index, n = ix ? ix.count : pos.count;
        for (let t = 0; t < n; t += 3) {
          let lo = Infinity, hi = -Infinity;
          for (let k = 0; k < 3; k++) { const v = ix ? ix.getX(t + k) : t + k; q[k].fromBufferAttribute(pos as THREE.BufferAttribute, v); lo = Math.min(lo, q[k].y); hi = Math.max(hi, q[k].y); }
          if (hi < Z0 || lo > Z1 || hi - lo < 200) continue;
          for (let k = 0; k < 3; k++) {
            const u = q[k], v = q[(k + 1) % 3], L = Math.hypot(v.x - u.x, v.z - u.z), s = Math.max(1, Math.ceil(L / (CELL * 0.6)));
            for (let j = 0; j <= s; j++) { const cx = Math.floor((u.x + (v.x - u.x) * j / s - OX) / CELL), cy = Math.floor((u.z + (v.z - u.z) * j / s - OY) / CELL); if (cx >= 0 && cy >= 0 && cx < GX && cy < GY) g[cy * GX + cx] = 1; }
          }
        }
      }
    }
  }

  /** Nothing tall stands between two points; the last `slack` mm do not count. */
  sees(from: THREE.Vector3, to: THREE.Vector3, slack: number): boolean {
    const dx = to.x - from.x, dz = to.z - from.z, L = Math.hypot(dx, dz), n = Math.ceil(L / (CELL * 0.8));
    for (let j = 1; j < n; j++) {
      const t = j / n; if (L * (1 - t) < slack) break;
      const cx = Math.floor((from.x + dx * t - OX) / CELL), cy = Math.floor((from.z + dz * t - OY) / CELL);
      if (cx >= 0 && cy >= 0 && cx < GX && cy < GY && this.grid[cy * GX + cx]) return false;
    }
    return !this.shutBetween(from, to, -1);
  }

  private inSight(from: THREE.Vector3, to: THREE.Vector3, skip: number): boolean {
    const dx = to.x - from.x, dz = to.z - from.z, L = Math.hypot(dx, dz), n = Math.ceil(L / (CELL * 0.8));
    for (let j = 1; j < n; j++) {
      const t = j / n; if (L * (1 - t) < 260) break;                      // the last bit is the frame and the leaf itself
      const cx = Math.floor((from.x + dx * t - OX) / CELL), cy = Math.floor((from.z + dz * t - OY) / CELL);
      if (cx >= 0 && cy >= 0 && cx < GX && cy < GY && this.grid[cy * GX + cx]) return false;
    }
    return !this.shutBetween(from, to, skip);
  }

  /** Shut doors and drawn curtains hide what is behind them. skip = the leaf looked at, or -1 (then only doors count). */
  private shutBetween(from: THREE.Vector3, to: THREE.Vector3, skip: number): boolean {
    const dx = to.x - from.x, dz = to.z - from.z, doors = this.h.doors(), own = skip < 0 ? '' : openingKey(doors, skip);
    for (let i = 0; i < doors.length; i++) {
      const d = doors[i]; if (d.kind === 'window' || openingKey(doors, i) === own || (skip < 0 && d.kind === 'curtain')) continue;
      const p = this.h.pivot(i); if (!p || !p.parent?.visible) continue;
      if (d.kind === 'curtain' && doors[skip]?.kind === 'curtain' && p.parent === this.h.pivot(skip)?.parent) continue;
      const root = d.parent ?? i, open = this.h.goal(root) > 0.5; if (d.kind === 'curtain' ? !open || (doors[skip]?.kind !== 'window' && /light/.test(doors[root].name)) : open) continue;
      const b = this.leafBox(p); if (b.isEmpty() || b.max.y < 1300) continue;
      const alongX = b.max.x - b.min.x > b.max.z - b.min.z, f = d.kind === 'door' ? 80 : 0;          // a door's frame hides things too
      if (alongX) { const z = (b.min.z + b.max.z) / 2, t = (z - from.z) / (dz || 1e-9), x = from.x + dx * t; if (t > 0.01 && t < 0.995 && x > b.min.x - f && x < b.max.x + f) return true; }
      else { const x = (b.min.x + b.max.x) / 2, t = (x - from.x) / (dx || 1e-9), z = from.z + dz * t; if (t > 0.01 && t < 0.995 && z > b.min.z - f && z < b.max.z + f) return true; }
    }
    return false;
  }

  /** The layout changed what stands in the rooms. */
  refresh(): void {
    const sig = Object.entries(this.h.layers()).map(([n, g]) => (g.visible ? n : '')).join('|');
    if (sig !== this.sig) { this.sig = sig; this.buildGrid(); }
  }

  /** Keep the markers on their handles. */
  place(): void {
    const on = this.h.enabled(); this.root.style.display = on ? '' : 'none'; if (!on) return;
    const cam = this.h.camera, w = this.h.container.clientWidth, hgt = this.h.container.clientHeight, p = new THREE.Vector3();
    for (const s of this.spots) {
      let show = !!s.anchor.parent && !!this.h.pivot(s.i)?.parent?.visible;
      if (show) {
        s.anchor.getWorldPosition(p);
        if (s.span) this.slide(p, s.span, cam);
        const dist = p.distanceTo(cam.position);
        show = dist < REACH && dist > 250;
        if (show) {
          const q = p.clone().project(cam); show = q.z < 1 && Math.abs(q.x) < 0.98 && Math.abs(q.y) < 0.96 && this.inSight(cam.position, p, s.i);
          if (show) {
            const k = Math.max(0.62, Math.min(1.1, 2600 / dist));
            s.el.style.transform = `translate(${(q.x * 0.5 + 0.5) * w}px, ${(-q.y * 0.5 + 0.5) * hgt}px) translate(-50%, -50%)`; s.el.style.setProperty('--k', k.toFixed(2));
            if (s.tones) for (const t of s.tones) {
              const shut = this.h.goal(t.root) > 0.5, text = (shut ? 'Open ' : 'Close ') + (t.name.split(' – ')[1] || t.name);
              if (t.btn.title !== text) { t.btn.title = text; t.btn.setAttribute('aria-label', text); t.btn.setAttribute('aria-pressed', String(shut)); }
            }
            const text = s.label ? this.verb(s.i, true) : ''; if (s.label && s.label.textContent !== text) { s.label.textContent = text; s.el.setAttribute('aria-label', `${text}: ${s.el.dataset.name}`); }
          }
        }
      }
      s.el.classList.toggle('on', show); if (s.tones) s.tones.forEach((t) => { t.btn.tabIndex = show ? 0 : -1; }); else s.el.tabIndex = show ? 0 : -1;
    }
  }

  /** A wide window can run past both sides of a phone's screen: move its buttons along it to where they can be seen. */
  private slide(p: THREE.Vector3, [a, b]: [number, number], cam: THREE.PerspectiveCamera): void {
    const q = new THREE.Vector3(), mid = p.x; let best = Infinity, at = mid;
    for (let k = 0; k <= 24; k++) {
      const x = a + (b - a) * k / 24; q.set(x, p.y, p.z).project(cam);
      if (q.z < 1 && Math.abs(q.x) < 0.62 && Math.abs(x - mid) < best) { best = Math.abs(x - mid); at = x; }
    }
    q.set(mid, p.y, p.z).project(cam); if (q.z >= 1 || Math.abs(q.x) > 0.62) p.x = at;
  }

  dispose(): void { this.off.forEach((f) => f()); this.root.remove(); }
}
