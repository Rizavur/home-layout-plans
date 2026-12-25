// Network plan: the fibre box, the switch and the Wi-Fi units as objects, new cables, and the signal map on the floor. The labels are the power plan's (power.ts).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { BANDS, signalAt, unitsOf } from '../lib/signal';
import type { NetworkPlan, PowerPoint, WifiSet } from '../types';

const CELL = 60, W = 14700, D = 9500;
/** HDB's cabinet for the distribution board, inside the main-door cupboard, and the height of the shelf the boxes stand on */
const DB = { x0: 3490, x1: 3740, y0: 7550, y1: 8250, z0: 600, z1: 2400 }, SHELF = { x: 3600, z: 940 };

export class NetworkGear {
  private group = new THREE.Group();
  private key = '';
  private plan: NetworkPlan | null = null;
  private map: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial> | null = null;
  private mats = { white: new THREE.MeshStandardMaterial({ color: 0xf4f3ef, roughness: 0.5 }), dark: new THREE.MeshStandardMaterial({ color: 0x2b2d30, roughness: 0.55 }), wood: new THREE.MeshStandardMaterial({ color: 0xd8cbb6, roughness: 0.7 }), led: new THREE.MeshBasicMaterial({ color: 0x4cc38a }) };
  private cable = new THREE.MeshBasicMaterial({ color: 0xd9630f, toneMapped: false });

  constructor(scene: THREE.Object3D, private shadows: () => void) { scene.add(this.group); }

  refresh(net: NetworkPlan | undefined, on: boolean, set: WifiSet, map: boolean, points: PowerPoint[]): void {
    const key = on && net ? set + (map ? ':map' : '') : '';
    if (key === this.key && (net || null) === this.plan) return;
    this.key = key; this.plan = net || null; this.clear(); this.shadows();
    if (!key || !net) return;
    this.devices(points); this.cables(net.cables); if (map) this.signal(net, set);
  }

  private clear(): void {
    this.group.traverse((o) => { if ((o as THREE.Mesh).isMesh) (o as THREE.Mesh).geometry.dispose(); }); this.group.clear();
    if (this.map) { this.map.material.map?.dispose(); this.map.material.dispose(); this.map = null; }
  }

  private add(mat: THREE.Material, geos: THREE.BufferGeometry[]): void {
    if (!geos.length) return;
    const m = new THREE.Mesh(mergeGeometries(geos.map((g) => { const q = g.index ? g.toNonIndexed() : g; q.deleteAttribute('uv'); return q; })), mat); m.castShadow = m.receiveShadow = true; this.group.add(m);
  }

  private devices(points: PowerPoint[]): void {
    const white: THREE.BufferGeometry[] = [], dark: THREE.BufferGeometry[] = [], wood: THREE.BufferGeometry[] = [], led: THREE.BufferGeometry[] = [];
    let cupboard = false;
    for (const p of points) {
      const [ax, pl, s, a, z] = p.p;
      // w along the wall, h up, d out from the wall; u, v, t = offsets of the middle, along, up and out
      const box = (to: THREE.BufferGeometry[], w: number, h: number, d: number, u: number, v: number, t: number, r = 0) => {
        const g = r ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d); g.rotateY(ax === 'x' ? Math.PI / 2 : 0);
        to.push(ax === 'x' ? g.translate(pl + s * t, z + v, a + u) : g.translate(a + u, z + v, pl + s * t));
      };
      if (p.cup) {
        cupboard = true; const t = pl - SHELF.x, up = SHELF.z - z;                                  // on the shelf, whatever its label's height
        if (p.dev === 'box') { box(white, 150, 34, 110, 0, up + 17, t, 8); for (const u of [-50, -38, -26]) box(led, 5, 4, 1, u, up + 24, t + 55.5); }
        if (p.dev === 'router') { box(white, 160, 40, 120, 0, up + 20, t, 10); box(led, 5, 4, 1, 0, up + 28, t + 60.5); }
        if (p.dev === 'switch') { box(dark, 158, 26, 100, 0, up + 13, t, 3); for (let i = 0; i < 8; i++) { box(white, 12, 10, 1, -60 + i * 17, up + 12, t + 50.5); if (i < 5) box(led, 4, 2, 1, -60 + i * 17, up + 21, t + 50.5); } }
      } else if (p.dev === 'unit' && p.xy) {
        const c = new THREE.LatheGeometry([[0, 0], [46, 0], [52, 5], [54, 14], [54, 112], [51, 121], [44, 126], [0, 126]].map(([r, y]) => new THREE.Vector2(r, y)), 40); c.translate(p.xy[0], z, p.xy[1]); white.push(c);
        if (p.shelf) box(wood, 300, 18, 150, 0, -9, 75);
      } else if (p.dev === 'wall') { box(white, 143, 89, 24, 0, 0, 12, 8); box(led, 6, 2, 1, 0, -34, 24.3); }
    }
    if (cupboard) this.cabinet(white, dark);
    this.add(this.mats.white, white); this.add(this.mats.dark, dark); this.add(this.mats.wood, wood); this.add(this.mats.led, led);
  }

  /** HDB's cabinet without its doors: the distribution board at the top, the boxes on a shelf under it. */
  private cabinet(white: THREE.BufferGeometry[], dark: THREE.BufferGeometry[]): void {
    const put = (to: THREE.BufferGeometry[], x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => to.push(new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0).translate((x0 + x1) / 2, (z0 + z1) / 2, (y0 + y1) / 2)), t = 16, { x0, x1, y0, y1, z0, z1 } = DB;
    put(white, x0, x1, y0, y0 + t, z0, z1); put(white, x0, x1, y1 - t, y1, z0, z1); put(white, x0, x1, y0, y1, z0, z0 + t); put(white, x0, x1, y0, y1, z1 - t, z1); put(white, x1 - 6, x1, y0, y1, z0, z1);
    put(white, x0 + 10, x1, y0 + t, y1 - t, SHELF.z - t, SHELF.z);
    put(white, x1 - 90, x1 - 6, 7690, 8110, 1500, 1780); for (let i = 0; i < 12; i++) put(dark, x1 - 98, x1 - 88, 7738 + i * 28, 7752 + i * 28, 1625, 1665);
  }

  private cables(lines: number[][][]): void {
    const g: THREE.BufferGeometry[] = [];
    for (const line of lines) for (let i = 1; i < line.length; i++) {
      const a = new THREE.Vector3(line[i - 1][0], line[i - 1][2], line[i - 1][1]), b = new THREE.Vector3(line[i][0], line[i][2], line[i][1]), L = a.distanceTo(b); if (L < 1) continue;
      g.push(new THREE.CylinderGeometry(9, 9, L + 18, 8).applyMatrix4(new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize())).setPosition(a.clone().add(b).multiplyScalar(0.5))));
    }
    if (!g.length) return;
    const m = new THREE.Mesh(mergeGeometries(g), this.cable); this.group.add(m);
  }

  private signal(net: NetworkPlan, set: WifiSet): void {
    const w = Math.ceil(W / CELL), h = Math.ceil(D / CELL), px = new Uint8Array(w * h * 4), units = unitsOf(net, set), rooms = Object.values(net.rooms), rgb = BANDS.map(([, c]) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)));
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const x = (i + 0.5) * CELL, y = (j + 0.5) * CELL; if (!rooms.some(([a, b, c, d]) => x > a && x < b && y > c && y < d)) continue;
      const s = signalAt(net, units, x, y), k = BANDS.findIndex(([from]) => s > from), at = (j * w + i) * 4; px.set(rgb[k < 0 ? BANDS.length - 1 : k], at); px[at + 3] = 255;
    }
    const tex = new THREE.DataTexture(px, w, h); tex.colorSpace = THREE.SRGBColorSpace; tex.magFilter = THREE.NearestFilter; tex.needsUpdate = true;
    const g = new THREE.PlaneGeometry(w * CELL, h * CELL); g.rotateX(Math.PI / 2); g.translate(w * CELL / 2, 14, h * CELL / 2);   // row 0 of the picture is y = 0
    this.map = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0.8, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })); this.map.renderOrder = 5; this.group.add(this.map);
  }

  dispose(): void { this.clear(); Object.values(this.mats).forEach((m) => m.dispose()); this.cable.dispose(); }
}
