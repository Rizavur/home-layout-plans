// Power and network plans: a plate on the wall for every point, and over it a label that says what it is for. Blue is already in the flat, orange has to be added.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { PATHS } from '../components/Icon';
import type { PowerPoint } from '../types';

export interface PowerHost {
  camera: THREE.PerspectiveCamera;
  container: HTMLElement;
  scene: THREE.Object3D;
  points(): PowerPoint[];
  /** is this model layer shown now? */
  shown(layer: string): boolean;
  /** nothing tall between two points (the last `slack` mm do not count) */
  sees(from: THREE.Vector3, to: THREE.Vector3, slack: number): boolean;
  above(): boolean;
  enabled(): boolean;
  pick(ids: string[]): void;
}

/** The icon of a point: equipment has its own, a plate says whether it is there. */
export const powerIcon = (p: PowerPoint): string => (p.dev === 'unit' || p.dev === 'wall' ? 'wifi' : p.dev === 'switch' ? 'swap' : p.dev === 'box' || p.dev === 'router' ? 'globe' : p.kind === 'have' ? 'check' : p.kind === 'own' ? 'bolt' : 'plus');

const REACH = 6500, BLUE = 0x1f6fd6, ORANGE = 0xd9630f;

/** The first thing on the socket, for the label. With sockets shown too (`both`), a network plate says that it is one. */
export const powerShort = (p: PowerPoint, both = false): string => { const s = p.short || p.what.split(/[,:]/)[0]; return both && p.dev === 'plate' && s !== 'Network point' ? 'Network: ' + (s === 'TV' ? s : s.toLowerCase()) : s; };
const pos = (p: PowerPoint, out = 0): THREE.Vector3 => { const [ax, pl, s, a, z] = p.p, w = pl + s * out; return ax === 'x' ? new THREE.Vector3(w, z, a) : new THREE.Vector3(a, z, w); };
const facing = (p: PowerPoint): THREE.Vector3 => (p.p[0] === 'x' ? new THREE.Vector3(p.p[2], 0, 0) : new THREE.Vector3(0, 0, p.p[2]));

interface Pin { p: PowerPoint; at: THREE.Vector3; n: THREE.Vector3; el: HTMLButtonElement; text: HTMLSpanElement; w: number }

export class Power {
  private root = document.createElement('div');
  private pins: Pin[] = [];
  private plates = new THREE.Group();
  private sig = '';
  private sel = new Set<string>();
  private mats = [BLUE, ORANGE, 0xfbfaf7, 0x55524c].map((c) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false }));

  constructor(private h: PowerHost) { this.root.className = 'pins'; h.container.appendChild(this.root); h.scene.add(this.plates); }

  /** The points that belong to the layout shown now. */
  current(): PowerPoint[] { return this.h.points().filter((p) => !p.on || this.h.shown(p.on)); }

  refresh(on: boolean): void {
    const list = on ? this.current() : [], sig = list.map((p) => p.id).join('|') + (this.h.points().length ? this.h.points()[0].what : '');
    this.both = list.some((p) => p.dev) && list.some((p) => !p.dev);
    this.plates.visible = this.on = on && list.length > 0;
    if (sig === this.sig) return; this.sig = sig;
    this.root.innerHTML = ''; this.pins = list.map((p) => this.pin(p)); this.build(list);
  }
  private on = false;
  private both = false;

  select(ids: string[]): void { this.sel = new Set(ids); for (const q of this.pins) q.el.classList.toggle('sel', this.sel.has(q.p.id)); this.place(); }

  private pin(p: PowerPoint): Pin {
    const el = document.createElement('button'), text = document.createElement('span');
    el.type = 'button'; el.className = `pin ${p.kind === 'have' ? 'have' : 'add'}${p.dev && p.dev !== 'plate' ? ' dev' : ''}`; el.dataset.id = p.id;
    el.innerHTML = `<i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${p.dev && p.dev !== 'plate' ? 2 : 2.6}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${PATHS[powerIcon(p)].map((d) => `<path d="${d}"/>`).join('')}</svg></i>`;
    text.textContent = powerShort(p); el.appendChild(text); this.root.appendChild(el);
    const at = p.xy ? new THREE.Vector3(p.xy[0], p.p[4] + 80, p.xy[1]) : pos(p, 14); at.y += 125;                         // just over the plate, so that the plate shows
    const pin: Pin = { p, at, n: facing(p), el, text, w: 0 };
    el.onclick = (e) => { e.stopPropagation(); this.h.pick((el.dataset.ids || p.id).split(' ')); };
    return pin;
  }

  /** Plates: a coloured rim, a white plate, and for every outlet its three slots and its switch. */
  private build(list: PowerPoint[]): void {
    for (const c of this.plates.children) (c as THREE.Mesh).geometry.dispose(); this.plates.clear();
    const parts: THREE.BufferGeometry[][] = [[], [], [], []];
    for (const p of list) {
      if (p.dev && p.dev !== 'plate') continue;                  // drawn by network.ts
      const box = (k: number, w: number, h: number, d0: number, d1: number, u = 0, v = 0) => {
        const g = new THREE.BoxGeometry(w, h, d1 - d0), m = new THREE.Matrix4().makeRotationY(Math.atan2(facing(p).x, facing(p).z)); g.translate(u, v, (d0 + d1) / 2); g.applyMatrix4(m.setPosition(pos(p))); parts[k].push(g);
      };
      const n = Math.max(1, p.n), pairs = Math.ceil(n / 2), W = pairs * 146 - (n % 2 ? 60 : 0) + (pairs - 1) * 6;
      box(p.kind === 'have' ? 0 : 1, W + 44, 130, 1, 7); box(2, W, 86, 1, 12);
      if (p.n) for (let i = 0; i < n; i++) {
        const u = -W / 2 + 43 + i * 73 + Math.floor(i / 2) * 6;
        box(3, 5, 13, 12, 13, u, 4); box(3, 11, 5, 12, 13, u - 11, -18); box(3, 11, 5, 12, 13, u + 11, -18); box(3, 11, 16, 12, 15, u, 28);
      } else box(3, 16, 26, 12, 15);
    }
    parts.forEach((g, k) => { if (g.length) { const m = new THREE.Mesh(mergeGeometries(g), this.mats[k]); g.forEach((x) => x.dispose()); this.plates.add(m); } });
  }

  /** Labels stay on their plates; where two would overlap, the plates share one label. */
  place(): void {
    const go = this.on && this.h.enabled(); this.root.style.display = go ? '' : 'none'; if (!go) return;
    const cam = this.h.camera, w = this.h.container.clientWidth, h = this.h.container.clientHeight, above = this.h.above(), q = new THREE.Vector3(), d = new THREE.Vector3();
    const rank = ({ p }: Pin) => (this.sel.has(p.id) ? 0 : p.quiet ? 6 : p.dev && p.dev !== 'plate' ? (p.sig ? 1 : p.dev === 'switch' ? 2 : 3) : p.kind === 'have' ? 5 : 4), seen: { pin: Pin; x: number; y: number; ids: string[] }[] = [];
    for (const pin of [...this.pins].sort((a, b) => rank(a) - rank(b))) {
      const dist = pin.at.distanceTo(cam.position); q.copy(pin.at).project(cam); let ok = q.z < 1 && Math.abs(q.x) < 0.99 && Math.abs(q.y) < 0.98;
      if (ok && !above) ok = dist < REACH && d.copy(cam.position).sub(pin.at).dot(pin.n) > 60 && (this.sel.has(pin.p.id) || this.h.sees(cam.position, pin.at, 900));
      pin.el.classList.toggle('on', false); if (!ok) continue;
      const x = (q.x * 0.5 + 0.5) * w, y = (-q.y * 0.5 + 0.5) * h, near = seen.find((s) => Math.hypot(s.x - x, s.y - y) < 26);
      if (near) near.ids.push(pin.p.id); else seen.push({ pin, x, y, ids: [pin.p.id] });
    }
    const taken = seen.map((s) => [s.x - 13, s.y - 13, s.x + 13, s.y + 13]);
    for (const s of seen) {
      const { el, text } = s.pin, main = s.pin.p, dev = main.dev && main.dev !== 'plate',
        more = this.pins.filter((q) => q !== s.pin && s.ids.includes(q.p.id)).map((q) => q.p), also = dev ? more.filter((p) => p.dev && p.dev !== 'plate').map((p) => powerShort(p)) : [],
        rest = dev ? also.length - (also.length ? 1 : 0) + more.filter((p) => !p.dev && !/^Main Wi-Fi/.test(p.what)).length : more.length,       // equipment: name two, count the others; what it is plugged into is on its card
        label = powerShort(main, this.both) + (also.length ? ', ' + also[0][0].toLowerCase() + also[0].slice(1) : '') + (rest > 0 ? ` +${rest}` : '');
      el.dataset.ids = s.ids.join(' '); el.setAttribute('aria-label', `${label}, ${main.tag || (main.kind === 'have' ? 'already there' : 'to add')}`);
      const free = (b: number[]) => b[0] > 2 && b[2] < w - 2 && !taken.some((t) => t[0] < b[2] && t[2] > b[0] && t[1] < b[3] && t[3] > b[1]);
      let side = 'bare';
      for (const say of new Set([label, powerShort(main, this.both) + (more.length ? ` +${more.length}` : ''), powerShort(main, this.both)])) {                       // no room for all of it: the first name, and how many more
        if (text.textContent !== say) { text.textContent = say; s.pin.w = 0; }
        if (!s.pin.w) s.pin.w = text.offsetWidth || say.length * 7 + 14;
        const l = s.pin.w, spots: Record<string, number[]> = { right: [s.x + 14, s.y - 11, s.x + 18 + l, s.y + 11], left: [s.x - 18 - l, s.y - 11, s.x - 14, s.y + 11],
          up: [s.x - l / 2, s.y - 38, s.x + l / 2, s.y - 15], down: [s.x - l / 2, s.y + 15, s.x + l / 2, s.y + 38] };
        side = Object.keys(spots).find((k) => free(spots[k])) || 'bare'; if (side !== 'bare') { taken.push(spots[side]); break; }
      }
      el.dataset.side = side; el.classList.add('on');
      el.style.transform = `translate(${s.x}px, ${s.y}px)`;
    }
  }

  /** Where to stand to look at a socket: in front of it, as far back as the room allows. */
  viewOf(p: PowerPoint): { eye: [number, number, number]; target: [number, number, number] } {
    if (p.from) return { eye: [p.from[0], p.from[1], p.from[2] || 1550], target: [pos(p).x, pos(p).z, Math.min(1700, p.p[4])] };
    const at = pos(p, 20), n = facing(p), side = new THREE.Vector3(n.z, 0, n.x); let best = at.clone().addScaledVector(n, 700), far = 0;
    for (const a of [0, 0.35, -0.35, 0.6, -0.6]) {
      const dir = n.clone().multiplyScalar(Math.cos(a)).addScaledVector(side, Math.sin(a)); let L = 700;
      for (; L < 1650; L += 100) { const e = at.clone().addScaledVector(dir, L + 350); e.y = 1500; if (!this.h.sees(e, at, 650)) break; }
      if (L > far + 250) { far = L; best = at.clone().addScaledVector(dir, L); }
    }
    return { eye: [best.x, best.z, 1500], target: [at.x, at.z, Math.min(1700, Math.max(500, at.y))] };
  }

  dispose(): void { this.root.remove(); this.mats.forEach((m) => m.dispose()); }
}
