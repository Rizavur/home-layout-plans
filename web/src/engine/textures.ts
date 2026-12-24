// Material textures for realistic mode: tileable detail maps (assets/tex/*.jpg, made by pipeline/textures_gen.py).
// The colour still comes from the theme; a texture only adds pattern on top of it, so every theme keeps working.
// `gain` brightens the material colour to make up for the texture's average darkness (1 / mean brightness).
import * as THREE from 'three';
import MEANS from '../../../assets/tex/means.json';

interface Rule {
  re: RegExp;
  /** file stem in assets/tex */
  file: string;
  /** size of one texture repeat, mm */
  mm: number;
  /** mean brightness of the map (assets/tex/means.json, written by the generator) */
  mean: number;
  /** strength of the matching normal map (_n.jpg), 0 = none */
  normal: number;
  /** surface roughness for this kind of material */
  rough: number;
}

const RULES: Rule[] = [
  { re: /^Floor_Homogeneous_Latte/, file: 'tilemarble', mm: 2400, mean: MEANS.tilemarble, normal: 0, rough: 0.34 },
  { re: /Cream_Stone/, file: 'creamstone', mm: 1800, mean: MEANS.creamstone, normal: 0, rough: 0.35 },
  { re: /^Floor_Homogeneous|^Floor_Kitchen/, file: 'tile600', mm: 1200, mean: MEANS.tile600, normal: 0.6, rough: 0.22 },
  { re: /^Floor_Cement/, file: 'cement', mm: 3000, mean: MEANS.cement, normal: 0, rough: 0.9 },
  { re: /^Floor_Vinyl_Plank/, file: 'vinylplank', mm: 2400, mean: MEANS.vinylplank, normal: 0, rough: 0.5 },
  { re: /^Floor_Vinyl/, file: 'paint', mm: 2400, mean: MEANS.paint, normal: 0.05, rough: 0.42 },
  { re: /^Floor_Toilet|^Wall_Toilet|^Wall_Kitchen/, file: 'tile300x600', mm: 1200, mean: MEANS.tile300x600, normal: 0.12, rough: 0.34 },
  { re: /^Floor_Yard/, file: 'tile300', mm: 1200, mean: MEANS.tile300, normal: 0.6, rough: 0.5 },
  { re: /Onyx/, file: 'onyx', mm: 1300, mean: MEANS.onyx, normal: 0, rough: 0.12 },
  { re: /Marble/, file: 'marble', mm: 1600, mean: MEANS.marble, normal: 0, rough: 0.14 },
  { re: /Sintered/, file: 'sintered', mm: 1400, mean: MEANS.sintered, normal: 0, rough: 0.2 },
  { re: /Quartz/, file: 'quartz', mm: 1200, mean: MEANS.quartz, normal: 0, rough: 0.22 },
  { re: /Walnut/, file: 'walnut', mm: 900, mean: MEANS.walnut, normal: 0.25, rough: 0.55 },
  { re: /Oak/, file: 'oak', mm: 900, mean: MEANS.oak, normal: 0.25, rough: 0.6 },
  { re: /Travertine/, file: 'travertine', mm: 1200, mean: MEANS.travertine, normal: 0.5, rough: 0.7 },
  { re: /Limewash/, file: 'limewash', mm: 2400, mean: MEANS.limewash, normal: 0, rough: 0.95 },
  { re: /Rug|Throw/, file: 'rug', mm: 420, mean: MEANS.rug, normal: 0.8, rough: 1 },
  { re: /Boucle/, file: 'boucle', mm: 300, mean: MEANS.boucle, normal: 0.8, rough: 1 },
  { re: /Boxup_Access_Grille/, file: 'grille', mm: 130, mean: 0.82, normal: 0, rough: 0.6 },                       // white egg-crate grilles under the pipe boxes, as in HDB's tour
  { re: /Chair_Mesh/, file: 'mesh', mm: 90, mean: MEANS.mesh, normal: 0.7, rough: 0.85 },
  { re: /Leather/, file: 'leather', mm: 400, mean: MEANS.leather, normal: 0.4, rough: 0.55 },
  { re: /Sofa|Cushion|Headboard|Duvet|Linen|Pillow|Velvet|Curtain|Felt|Fabric|Bedding|Towel|Chair_Lumbar/, file: 'fabric', mm: 260, mean: MEANS.fabric, normal: 0.6, rough: 1 },
  { re: /^Wall_Paint|^Ceiling_Paint|^False_Ceiling|Boxup_Board/, file: 'paint', mm: 2400, mean: MEANS.paint, normal: 0.06, rough: 0.92 },
];

export interface TextureInfo {
  map: THREE.Texture;
  normalMap: THREE.Texture | null;
  normalScale: number;
  /** mm per repeat */
  mm: number;
  /** colour multiplier that makes up for the texture's average darkness */
  gain: number;
  rough: number;
}

const loader = new THREE.TextureLoader();
const files: Record<string, THREE.Texture> = {};
const cache: Record<string, TextureInfo | null> = {};
let onLoad: () => void = () => {};

/** Called whenever a texture image finishes loading (so the viewer can redraw). */
export function setTextureLoadCallback(fn: () => void): void { onLoad = fn; }

function load(name: string, srgb: boolean): THREE.Texture {
  const key = name + (srgb ? '' : ':lin');
  if (files[key]) return files[key];
  const t = loader.load(`assets/tex/${name}.jpg?v=${__BUILD__}`, () => onLoad());
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  files[key] = t;
  return t;
}

/** Texture set for a material name, or null when the material has no pattern. */
export function textureFor(name: string): TextureInfo | null {
  if (name in cache) return cache[name];
  const r = RULES.find((x) => x.re.test(name));
  cache[name] = r ? {
    map: load(r.file, true), normalMap: r.normal ? load(r.file + '_n', false) : null, normalScale: r.normal,
    mm: r.mm, gain: 1 / r.mean, rough: r.rough,
  } : null;
  return cache[name];
}

/** The picture for a material 'Art_Print_<name>' (pipeline/art_gen.py), fitted to a canvas of the given width : height, cropped rather than stretched. */
export function artTexture(name: string, aspect: number): THREE.Texture | null {
  const m = /^Art_Print_(\w+)$/.exec(name); if (!m) return null;
  const key = name + ':' + aspect.toFixed(2); if (files[key]) return files[key];
  const t = loader.load(`assets/art/${m[1]}.jpg?v=${__BUILD__}`, (q) => {
    const img = q.image as HTMLImageElement, a = img.width / img.height; if (aspect > a) { q.repeat.y = a / aspect; q.offset.y = (1 - q.repeat.y) / 2; } else { q.repeat.x = aspect / a; q.offset.x = (1 - q.repeat.x) / 2; }
    onLoad();
  });
  t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace; files[key] = t; return t;
}

/** Lay a picture over a canvas: across it from left to right as one faces it, and up. Returns width : height. */
export function addPictureUVs(geometry: THREE.BufferGeometry): number {
  const p = geometry.attributes.position, uv = new Float32Array(p.count * 2); geometry.computeBoundingBox(); const b = geometry.boundingBox!, H = b.max.y - b.min.y, dx = b.max.x - b.min.x, dz = b.max.z - b.min.z, along = dz > dx;
  const n = geometry.attributes.normal;
  for (let i = 0; i < p.count; i++) {
    const u = along ? (p.getZ(i) - b.min.z) / dz : (p.getX(i) - b.min.x) / dx, leftToRight = along ? n.getX(i) < 0 : n.getZ(i) > 0;       // seen from the side it faces
    uv[i * 2] = leftToRight ? u : 1 - u; uv[i * 2 + 1] = (p.getY(i) - b.min.y) / H;
  }
  geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return Math.max(dx, dz) / H;
}

/** Box-project UVs onto a triangle soup: each triangle uses the plane its normal faces most. */
export function addBoxUVs(geometry: THREE.BufferGeometry, mm: number): void {
  const p = geometry.attributes.position.array as Float32Array;
  const uv = new Float32Array(p.length / 3 * 2);
  for (let t = 0; t < p.length; t += 9) {
    const ax = p[t + 3] - p[t], ay = p[t + 4] - p[t + 1], az = p[t + 5] - p[t + 2];
    const bx = p[t + 6] - p[t], by = p[t + 7] - p[t + 1], bz = p[t + 8] - p[t + 2];
    const nx = Math.abs(ay * bz - az * by), ny = Math.abs(az * bx - ax * bz), nz = Math.abs(ax * by - ay * bx);
    for (let k = 0; k < 3; k++) {
      const i = t + k * 3, o = (t / 3 + k) * 2;
      if (ny >= nx && ny >= nz) { uv[o] = p[i] / mm; uv[o + 1] = p[i + 2] / mm; }
      else if (nx >= nz) { uv[o] = p[i + 2] / mm; uv[o + 1] = p[i + 1] / mm; }
      else { uv[o] = p[i] / mm; uv[o + 1] = p[i + 1] / mm; }
    }
  }
  geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}
