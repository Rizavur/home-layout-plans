// The 3D engine: owns the three.js scene, loads plan models, applies themes / visibility options,
// moves the camera between scenes and takes screenshots. React talks to it through the public methods below.
//
// Units: millimetres. Plan coordinates (x east, y south, z up) map to three.js as (x, z, y).
import * as THREE from 'three';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { N8AOPass } from 'n8ao';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { PhotoRenderer } from './photo';
import { Navigator } from './navigation';
import { textureFor, addBoxUVs, addPictureUVs, artTexture, setTextureLoadCallback } from './textures';
import { TapeMeasure } from './tape';
import { Outdoors } from './context';
import { Walk, EYE_HEIGHT } from './walk';
import { HEATERS, KITCHEN_DOORS, SHOWERS, THEMES, planUrl } from '../config/data';
import type { Chunk, PlanData, PowerPoint, Tool, VariantData, View, ViewOptions, ViewTag } from '../types';
import { leafOpen } from '../types';
import { Fronts } from './fronts';
import { Hotspots } from './hotspots';
import { Power } from './power';
import { NetworkGear } from './network';

const DAY_BG = 0xeae6df, NIGHT_BG = 0x14120f;
const CEILING_HEIGHT = 2600;     // camera above this = looking from above (plan views)
/** This phone once ran out of graphics memory: keep the pictures at the lighter size. */
const lowGraphics = (): boolean => { try { return localStorage.getItem('low-graphics') === '1'; } catch { return false; } };
const MOBILE = Math.min(window.innerWidth, window.innerHeight) < 700 || /Mobi|Android|iPhone|iPad/.test(navigator.userAgent);
// warm point lights switched on for the night mood: [x, y(plan), z]
const NIGHT_LIGHT_SPOTS: [number, number, number][] = [[3000, 2900, 1900], [1500, 5100, 1900], [4300, 5000, 1900], [6900, 5700, 1900], [12900, 2400, 1900], [10000, 1900, 1900],
  [7100, 1900, 1900], [5900, 8100, 1900], [2800, 7300, 1900], [9700, 5950, 1900], [12000, 5950, 1900], [9200, 4450, 1900], [8600, 8100, 1900]];
/** Night room light: the scene is in millimetres, so with decay 1 the light on a surface d mm away is intensity / d. */
const NIGHT_ROOM = 1150, NIGHT_SOFT = 0.5;
// the night room lights stand in for many downlights, so they give soft light only: no glint of a bulb on tiles, glass or the TV
{
  const c = THREE.ShaderChunk as unknown as Record<string, string>, k = 'lights_fragment_begin', at = 'PointLight pointLight;', end = '#if ( NUM_SPOT_LIGHTS > 0 )';
  if (c[k].includes(at) && c[k].includes(end)) c[k] = c[k].replace(at, at + '\n\tvec3 noGlint = reflectedLight.directSpecular;')
    .replace(end, '#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )\n\treflectedLight.directSpecular = noGlint;\n#endif\n' + end);
}

/**
 * Soft light of a bright room, as an equirectangular map: warm white above, brighter band at window height,
 * and a light floor below - so ceilings and the undersides of things get bounce light like in a real room.
 */
function interiorEnvironment(): THREE.DataTexture {
  const w = 128, h = 64, d = new Float32Array(w * h * 4);
  for (let j = 0; j < h; j++) {
    const s = Math.sin((0.5 - (j + 0.5) / h) * Math.PI);                 // +1 straight up, -1 straight down
    const window = Math.exp(-Math.pow((s - 0.15) / 0.28, 2)) * 0.35;       // daylight from the windows
    const up = [0.56, 0.545, 0.525], down = [0.47, 0.445, 0.41];
    for (let i = 0; i < w; i++) {
      const side = 0.85 + 0.15 * Math.cos((i / w) * Math.PI * 2);          // one side of the room a bit brighter
      const o = (j * w + i) * 4, base = s >= 0 ? up : down;
      d[o] = (base[0] + window * 1.0) * side; d[o + 1] = (base[1] + window * 1.0) * side; d[o + 2] = (base[2] + window * 1.05) * side; d[o + 3] = 1;
    }
  }
  const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat, THREE.FloatType);
  t.mapping = THREE.EquirectangularReflectionMapping; t.needsUpdate = true;
  return t;
}

/** Decode a base64 string of little-endian int16 vertex coordinates. */
function decodePositions(b64: string): Float32Array {
  const bin = atob(b64); const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const q = new Int16Array(bytes.buffer); const pos = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) pos[i] = q[i];
  return pos;
}

/** Baked daylight for a plan (pipeline/bake.py): lightmap UVs per baked chunk and the lightmap image. */
interface Probes { x0: number; y0: number; step: number; nx: number; ny: number; z: number[]; emax: number; b64: string; tex?: THREE.Data3DTexture[] }
interface Lightmap { v: number; size: number; emax: number; img?: string; uv: Record<string, string>; chk?: Record<string, string>; tex: THREE.Texture; probes?: Probes }
async function fetchLightmap(key: string): Promise<Lightmap | null> {
  try {
    const r = await fetch(`data/lm/plan_${key}.json?v=${__BUILD__}`, { cache: 'no-cache' });
    if (!r.ok) return null;
    const lm = await r.json() as Lightmap;
    lm.tex = await new THREE.TextureLoader().loadAsync(`data/lm/${lm.img ?? `plan_${key}.jpg`}?v=${__BUILD__}`);   // lossless PNG (older bakes: JPEG)
    lm.tex.colorSpace = THREE.NoColorSpace; lm.tex.channel = 1;
    lm.tex.generateMipmaps = false; lm.tex.minFilter = THREE.LinearFilter; lm.tex.magFilter = THREE.LinearFilter;   // no mipmaps: they would bleed between UV islands
    const P = lm.probes;
    if (P) {
      // one 3D texture per side (+x, -x, +plan y, -plan y, up, down); source order [z][y][x][side][rgb]
      const bin = atob(P.b64), n = P.nx * P.ny * P.z.length;
      P.tex = [0, 1, 2, 3, 4, 5].map((f) => {
        const d = new Uint8Array(n * 4);
        for (let c = 0; c < n; c++) for (let k = 0; k < 3; k++) d[c * 4 + k] = bin.charCodeAt((c * 6 + f) * 3 + k);
        for (let c = 0; c < n; c++) d[c * 4 + 3] = 255;
        const t = new THREE.Data3DTexture(d, P.nx, P.ny, P.z.length);
        t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter;
        t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping; t.unpackAlignment = 1; t.needsUpdate = true;
        return t;
      });
    }
    return lm;
  } catch { return null; }
}
function decodeUVs(b64: string): Float32Array {
  const bin = atob(b64); const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const q = new Uint16Array(bytes.buffer); const uv = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) uv[i] = q[i] / 65535;
  return uv;
}

/** Exposure for the baked light: the bake is physical (sun 3, sky about a quarter of that); rooms are lit far less
 *  than the outdoors, so the camera opens up, as a photographer's would. */
const LM_GAIN = 14;

const planCache: Record<string, unknown> = {};
async function fetchJson<T>(file: string): Promise<T> {
  if (!planCache[file]) {
    const r = await fetch(planUrl(file), { cache: 'no-cache' });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    planCache[file] = await r.json();
  }
  return planCache[file] as T;
}

export interface ViewerEvents {
  /** the active navigation tool changed */
  onTool: (tool: Tool) => void;
  /** show a loading message, or null to hide it */
  onLoading: (text: string | null) => void;
  /** photo (path tracing) progress: samples so far, or null when it stopped */
  onPhoto: (samples: number | null, target: number) => void;
  /** the 360° walk changed (started, ended, moved to another point, panorama shown) */
  onWalk: () => void;
  /** a door leaf, window pane or curtain was clicked (single: just that window pane) */
  onLeaf: (i: number, single: boolean) => void;
  /** a cabinet door or a drawer was clicked */
  onFront: (i: number) => void;
  /** sockets of the power plan were tapped */
  onPower: (ids: string[]) => void;
  /** something failed that the user should know about */
  onError?: (msg: string) => void;
}

/** Sliver triangles (zero area) leave zero-length normals. Desktop GPUs turn those into NaN when lighting them, and the
 *  window-glow blur then spreads each NaN pixel into a flickering black block. Give them their face's normal, or straight up. */
function fixNormals(g: THREE.BufferGeometry): void {
  const n = g.attributes.normal as THREE.BufferAttribute | undefined, p = g.attributes.position as THREE.BufferAttribute;
  if (!n) return;
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), f = new THREE.Vector3();
  const idx = g.index;
  const tri = (i: number) => (idx ? [idx.getX(i), idx.getX(i + 1), idx.getX(i + 2)] : [i, i + 1, i + 2]);
  const count = idx ? idx.count : p.count;
  for (let t = 0; t + 2 < count; t += 3) {
    const v = tri(t);
    let bad = false;
    for (const k of v) { const x = n.getX(k), y = n.getY(k), z = n.getZ(k), l = x * x + y * y + z * z; if (!(l > 1e-8) || !isFinite(l)) { bad = true; break; } }
    if (!bad) continue;
    a.fromBufferAttribute(p, v[0]); b.fromBufferAttribute(p, v[1]); c.fromBufferAttribute(p, v[2]);
    f.subVectors(c, b).cross(b.clone().sub(a).negate());
    if (!(f.lengthSq() > 1e-12)) f.set(0, 1, 0); else f.normalize();
    for (const k of v) { const x = n.getX(k), y = n.getY(k), z = n.getZ(k), l = x * x + y * y + z * z; if (!(l > 1e-8) || !isFinite(l)) n.setXYZ(k, f.x, f.y, f.z); }
  }
  n.needsUpdate = true;
}

/** The ceiling lamps of the rooms no window lights well (bathrooms, kitchen, bedroom corridor, foyer, shelter) are on by day too.
 *  The bakes hold daylight only, so those rooms came out flat and muddy: each lamp adds its own pool of light, as an opal disc facing
 *  down would, plus the light the room bounces back (the ceiling gets only that). Each lamp stays inside its room's walls. */
const ROOM_LAMPS = `
uniform vec4 uStudyB, uStudyL;
vec3 roomLamp( vec3 p, vec3 n, vec3 lp, vec4 box, float k ) {
	if ( p.x < box.x || p.x > box.y || p.z < box.z || p.z > box.w || p.y > 2660.0 ) return vec3( 0.0 );
	vec3 d = ( lp - p ) / 1000.0; float d2 = dot( d, d ); vec3 l = d / sqrt( d2 );
	float direct = max( dot( n, l ), 0.0 ) * max( l.y, 0.0 ) / ( d2 + 0.35 );
	float bounce = 0.20 + 0.16 * max( -n.y, 0.0 ) + 0.05 * ( 1.0 - abs( n.y ) );
	return k * vec3( 1.0, 0.945, 0.87 ) * ( 3.3 * direct + bounce );
}
vec3 roomLamps( vec3 p, vec3 n ) {
	vec3 e = vec3( 0.0 );
	e += roomLamp( p, n, vec3( 9300.0, 2615.0, 5800.0 ), vec4( 8780.0, 10840.0, 5058.0, 6890.0 ), 1.25 );
	e += roomLamp( p, n, vec3( 12000.0, 2615.0, 5800.0 ), vec4( 10900.0, 13180.0, 5058.0, 6890.0 ), 1.25 );
	e += roomLamp( p, n, vec3( 5600.0, 2615.0, 8050.0 ), vec4( 3980.0, 7860.0, 6786.0, 9310.0 ), 0.9 );
	e += roomLamp( p, n, vec3( 7000.0, 2615.0, 8050.0 ), vec4( 3980.0, 7860.0, 6786.0, 9310.0 ), 0.9 );
	e += roomLamp( p, n, vec3( 9300.0, 2615.0, 4450.0 ), vec4( 8410.0, 10170.0, 3860.0, 5040.0 ), 0.8 );
	e += roomLamp( p, n, vec3( 925.0, 2615.0, 7600.0 ), vec4( 140.0, 1700.0, 6440.0, 8760.0 ), 0.8 );
	e += roomLamp( p, n, uStudyL.xyz, uStudyB, uStudyL.w );                 // the plan's enclosed study, if it has one
	return e;
}
`;

/** Enclosed studies with no window of their own: floor area [x0, x1, y0, y1] and the ceiling light [x, height, y, strength]. */
const STUDY_LAMPS: Record<string, [number[], number[]]> = {
  c: [[230, 2095, 4225, 6310], [1130, 2540, 5300, 1.05]], g: [[230, 2095, 4350, 6310], [1130, 2540, 5350, 1.15]],
  a: [[5560, 7860, 5040, 6716], [6975, 2615, 5900, 0.55]], h: [[5560, 7860, 5040, 6716], [6975, 2615, 5900, 0.55]],
};

/** Last line of defence before the glow blur: any NaN or infinite pixel becomes black and very bright pixels are capped,
 *  so one bad pixel can never bloom into a block. */
const SANITIZE = {
  uniforms: { tDiffuse: { value: null } },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv;
    void main() { vec4 c = texture2D(tDiffuse, vUv);
      bvec4 bad = bvec4(c.r != c.r || abs(c.r) > 6e4, c.g != c.g || abs(c.g) > 6e4, c.b != c.b || abs(c.b) > 6e4, c.a != c.a);
      if (any(bad)) c = vec4(0.0, 0.0, 0.0, 1.0);
      gl_FragColor = vec4(clamp(c.rgb, 0.0, 64.0), c.a); }`,
};

export class Viewer {
  container: HTMLElement;
  labelsEl: HTMLElement;
  events: ViewerEvents;
  /** the open plan (views, modes, labels, dims, info, ...) */
  plan: PlanData | null = null;
  planKey: string | null = null;
  /** realistic rendering: textures, soft shadows, ambient occlusion, reflections (off = light mode for older devices) */
  hq = true;
  /** the finished picture on every frame, soft shading included, also while the camera moves: for fast devices */
  liveShading = false;
  /** the running photo (path tracing), if any */
  photo: PhotoRenderer | null = null;
  private composer: EffectComposer | null = null;
  /** frames while moving (desktop): the scene + the same window glow as the settled frame, so nothing pops when it settles */
  private moveComposer: EffectComposer | null = null;
  /** floor reflections: the scene mirrored in the floor plane, rendered each frame on desktops in realistic mode */
  private refl = { rt: null as THREE.WebGLRenderTarget | null, cam: new THREE.PerspectiveCamera(), floors: [] as THREE.Mesh[] };
  private reflU = { uRefl: { value: null as THREE.Texture | null }, uReflMat: { value: new THREE.Matrix4() }, uReflOn: { value: 0 } };
  /** time of the last camera movement; ambient occlusion is added once the view has been still for a moment */
  private lastMove = 0;
  private aoDone = false;
  opts: ViewOptions = { mode: 'open', fc: true, lab: false, pwr: false, net: false, wifi: 'shelf', sig: false, ac: false, cur: true, night: false, wood: false, open: ['d:Kitchen glass', 'd:Kitchen glass – doorway', 'd:Kitchen glass – counter'] };
  viewTag: ViewTag = '';
  currentView: View | null = null;
  theme = 'lux';
  ceiling = 'wave';
  heater = 'gas';
  dirty = true;
  // three.js objects (created in _setupRenderer / _setupScene)
  renderer!: THREE.WebGLRenderer;
  scene!: THREE.Scene;
  camera!: THREE.PerspectiveCamera;
  envTex: THREE.Texture | null = null;
  hemi!: THREE.HemisphereLight;
  sun!: THREE.DirectionalLight;
  fill!: THREE.DirectionalLight;
  amb!: THREE.AmbientLight;
  nightLights: THREE.PointLight[] = [];
  root!: THREE.Group;
  dimGroup!: THREE.Group;
  lineMat!: THREE.LineBasicMaterial;
  layers: Record<string, THREE.Group> = {};
  /** door leaves: one pivot group per leaf, at its hinge */
  /** cabinet doors and drawers */
  fronts = new Fronts((tag) => this._variantVisible(tag));
  private doorPivots: THREE.Group[] = [];
  /** how far the doors are open now (0..1), and where they are heading */
  private doorOpen: number[] = []; private doorGoal: number[] = [];
  materials: Record<string, THREE.MeshStandardMaterial> = {};
  emissive: THREE.MeshStandardMaterial[] = [];
  /** mirror meshes (realistic mode) and the reflective faces split out of them, each with its own captured reflection */
  private mirrorMeshes: THREE.Mesh[] = [];
  private _glassStandIn: THREE.MeshStandardMaterial | null = null;
  private mirrorFaces: { mesh: THREE.Mesh; rt: THREE.WebGLCubeRenderTarget; cam: THREE.CubeCamera; centre: THREE.Vector3; normal: THREE.Vector3; sig: string; U: Record<string, THREE.IUniform>; radius: number; cubeMat?: THREE.Material; plMat?: THREE.MeshBasicMaterial; plRt?: THREE.WebGLRenderTarget; plU?: { uMir: THREE.IUniform; uMirMat: THREE.IUniform } }[] = [];
  private mirrorCam = new THREE.PerspectiveCamera();
  private texEpoch = 0;                                     // goes up each time a batch of images has finished loading
  loadedVariants = new Set<string>();
  activeFamily = 'lux';
  activeCeiling = 'wave';
  labelEls: [HTMLElement, THREE.Vector3][] = [];
  nav: Navigator;
  /** neighbouring blocks, courtyard, trees and sky seen through the windows */
  outdoors!: Outdoors;
  /** 360° walk between fixed points */
  walk!: Walk;
  /** a 360° panorama is being rendered: the normal render loop stands still */
  private baking = false;
  /** baked daylight of the current plan, and the shader switches shared by every baked material */
  private lm: Lightmap | null = null;
  private bakeU = {
    uStudyB: { value: new THREE.Vector4(1, 0, 1, 0) }, uStudyL: { value: new THREE.Vector4() },
    uBake: { value: 1 }, uLmGain: { value: LM_GAIN }, uLmEmax: { value: 1 },
    uPrbO: { value: new THREE.Vector3() }, uPrbStep: { value: new THREE.Vector3(1, 1, 1) }, uPrbN: { value: new THREE.Vector3(1, 1, 1) }, uPrbEmax: { value: 1 },
    uPrb0: { value: null as THREE.Texture | null }, uPrb1: { value: null as THREE.Texture | null }, uPrb2: { value: null as THREE.Texture | null },
    uPrb3: { value: null as THREE.Texture | null }, uPrb4: { value: null as THREE.Texture | null }, uPrb5: { value: null as THREE.Texture | null },
  };
  tape: TapeMeasure;
  /** clickable doors, windows and curtains */
  hot!: Hotspots;
  /** sockets and what plugs into them */
  power!: Power;
  /** network plan: its boxes, cables and signal map */
  gear!: NetworkGear;
  private hotFor: PlanData | null = null;
  tapeLayer: HTMLElement;
  private _onVisible = (): void => this.invalidate();

  /**
   * @param container  element the canvas is added to (the stage)
   * @param labelsEl   element that holds the room-name / dimension labels
   */
  constructor(container: HTMLElement, labelsEl: HTMLElement, events: Partial<ViewerEvents> = {}) {
    this.container = container; this.labelsEl = labelsEl;
    this.events = { onTool: () => {}, onLoading: () => {}, onPhoto: () => {}, onWalk: () => {}, onLeaf: () => {}, onFront: () => {}, onPower: () => {}, ...events };
    setTextureLoadCallback(() => { this.aoDone = false; this.invalidate(); });
    this._setupRenderer(); this._setupScene();
    this.nav = new Navigator(this.camera, this.renderer.domElement, () => this.invalidate(), (t) => { this.tape?.setActive(t === 'tape'); this.events.onTool(t); });
    this.tapeLayer = document.createElement('div'); this.tapeLayer.className = 'tape-labels'; this.container.appendChild(this.tapeLayer);
    this.tape = new TapeMeasure(this.scene, this.camera, this.renderer.domElement, this.root, this.tapeLayer, () => this.invalidate());
    this.hot = new Hotspots({
      camera: this.camera, container: this.container, layers: () => this.layers,
      doors: () => this.plan?.doors || [], pivot: (i) => this.doorPivots[i], goal: (i) => this.doorGoal[i] || 0, solid: () => this._solid(),
      enabled: () => !!this.plan && !this.photo && !this.baking && this.nav.tool !== 'tape' && this.viewTag !== 'plan' && !this.isAboveCeiling() && !(this.walk?.active && !!this.walk.panoTex && this.walk.atPoint()),
      toggle: (i, single) => this.events.onLeaf(i, single), fronts: this.fronts, toggleFront: (i) => this.events.onFront(i),
    }, this.renderer.domElement);
    this.power = new Power({
      camera: this.camera, container: this.container, scene: this.scene, points: () => [...(this.opts.pwr ? this.plan?.power?.points || [] : []), ...(this.opts.net ? this.networkPoints() : [])], shown: (l) => !!this.layers[l]?.visible,
      sees: (a, b, slack) => this.hot.sees(a, b, slack), above: () => this.isAboveCeiling(), enabled: () => !!this.plan && !this.photo && !this.baking && this.nav.tool !== 'tape', pick: (ids) => this.events.onPower(ids),
    });
    this.gear = new NetworkGear(this.scene, () => { this.renderer.shadowMap.needsUpdate = true; });
    this.walk = new Walk(this, { onChange: () => this.events.onWalk() });
    // phones drop the graphics context when photo mode needs more memory than they have: say so and reload cleanly
    this.renderer.domElement.addEventListener('webglcontextlost', (e) => {
      e.preventDefault();
      const wasPhoto = !!this.photo; this.photo = null; if (!wasPhoto) try { localStorage.setItem('low-graphics', '1'); } catch { /* private window */ }
      this.events.onPhoto(null, 0);
      this.events.onLoading(wasPhoto ? 'This device ran out of graphics memory for the photo – reloading…' : 'Graphics reset – reloading…');
      setTimeout(() => location.reload(), 1800);
    });
    this._startLoop();
  }

  invalidate(): void { this.dirty = true; }

  // ---------------------------------------------------------------- setup
  private _setupRenderer(): void {
    // preserveDrawingBuffer keeps the last frame so screenshots work in every browser (Safari clears it otherwise)
    const r = this.renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    this.stillRatio = Math.min(window.devicePixelRatio, MOBILE ? (lowGraphics() ? 1.25 : 2) : 1.5); this.moveRatio = MOBILE ? Math.min(this.stillRatio, 1.25) : this.stillRatio;
    r.setPixelRatio(this.stillRatio);
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
    r.shadowMap.autoUpdate = false;     // the model is static: recompute shadows only when something changes
    r.domElement.id = 'gl';
    this.container.prepend(r.domElement);
  }

  private _setupScene(): void {
    const scene = this.scene = new THREE.Scene();
    // mirrors keep the picture they captured: take it again when the walls', stones' and fabrics' images have arrived (without them they are black)
    THREE.DefaultLoadingManager.onLoad = () => { this.texEpoch++; this.invalidate(); };
    try { const pm = new THREE.PMREMGenerator(this.renderer); const eq = interiorEnvironment(); this.envTex = pm.fromEquirectangular(eq).texture; eq.dispose(); pm.dispose(); }
    catch { this.envTex = null; }
    this.camera = new THREE.PerspectiveCamera(60, 1, 30, 400000);
    this.hemi = new THREE.HemisphereLight(0xfff6ea, 0xa89a86, 0.55); scene.add(this.hemi);
    const sun = this.sun = new THREE.DirectionalLight(0xffe9cc, 2.6);
    sun.position.set(7300 - 3500, 13000, 4800 - 4950); sun.target.position.set(7300, 0, 4800);   // late-morning sun, high in the south-east sky (as in Singapore), clearing the block opposite
    scene.add(sun, sun.target);
    sun.castShadow = true; sun.shadow.mapSize.set(MOBILE ? 2048 : 4096, MOBILE ? 2048 : 4096);
    Object.assign(sun.shadow.camera, { left: -11000, right: 11000, top: 11000, bottom: -11000, near: 100, far: 40000 });
    Object.assign(sun.shadow, { bias: -0.0003, normalBias: 10, radius: 3 });
    this.fill = new THREE.DirectionalLight(0xdfe8ff, 0.25); this.fill.position.set(9000, 6000, 12000); scene.add(this.fill);
    this.amb = new THREE.AmbientLight(0xffffff, 0.12); scene.add(this.amb);
    this.nightLights = NIGHT_LIGHT_SPOTS.map(([x, z, y]) => {
      const L = new THREE.PointLight(0xffe6cc, 0, 4600, 1); L.position.set(x, y, z); L.visible = false; scene.add(L); return L;
    });
    this.outdoors = new Outdoors(); scene.add(this.outdoors.group);
    this.outdoors.loadRealSky().then((ok) => { if (ok && this.outdoors.group.visible && !this.opts.night) { this.scene.background = this.outdoors.sky(false); this.dirty = true; } });
    this.root = new THREE.Group(); scene.add(this.root);           // the model, one group per layer
    this.dimGroup = new THREE.Group(); scene.add(this.dimGroup);   // dimension lines
    this.lineMat = new THREE.LineBasicMaterial({ color: 0xc0631a });
    this.layers = {}; this.materials = {}; this.emissive = []; this.doorPivots = []; this.doorOpen = []; this.doorGoal = [];
    this.loadedVariants = new Set(); this.activeFamily = 'lux'; this.activeCeiling = 'wave';
    this.labelEls = [];
  }

  /** Pixels per point: sharp once the view is still, fewer while it moves, fewer still if this device can't keep up. */
  private stillRatio = 1;
  private moveRatio = 1;
  private pace: 'still' | 'move' | 'slow' = 'still';
  private frameMs: number[] = [];
  private lastFrame = 0;
  /** path-tracer passes per frame (more on fast GPUs) */
  private ticksPerFrame = 1;

  private _setPace(p: 'still' | 'move' | 'slow'): void {
    if (p === this.pace) return;
    this.pace = p;
    const move = this._live() ? this.stillRatio : this.moveRatio;
    const r = this.renderer, k = p === 'still' ? this.stillRatio : p === 'move' ? move : Math.max(0.75, move * 0.7);
    if (Math.abs(k - r.getPixelRatio()) < 0.01) return;
    r.setPixelRatio(k); r.setSize(this.container.clientWidth, this.container.clientHeight, false);
  }

  private _live(): boolean { return this.liveShading && this.hq; }

  private _startLoop(): void {
    let lastAbove: boolean | null = null;
    this.renderer.setAnimationLoop((now) => {
      if (!this.plan || this.baking) return;
      const dt = this.lastFrame ? now - this.lastFrame : 16; this.lastFrame = now;
      const moved = this.nav.update(now);
      if (this.photo) {                               // photo mode: every frame goes to the path tracer
        if (moved) { this.stopPhoto(); return; }
        // as many passes per frame as the GPU keeps up with (frame time near 30 ms)
        if (dt < 24 && this.ticksPerFrame < 6) this.ticksPerFrame++; else if (dt > 45 && this.ticksPerFrame > 1) this.ticksPerFrame--;
        let going = false;
        for (let k = 0; k < this.ticksPerFrame; k++) { going = this.photo.tick(); if (!going) break; }
        if (going) { this.events.onPhoto(this.photo.samples, this.photo.target); this._checkPhoto(); }
        else if (this.photo.samples >= this.photo.target) this.events.onPhoto(this.photo.target, this.photo.target);
        return;
      }
      if (this.doorGoal.some((g, i) => (this.doorOpen[i] || 0) !== g)) {      // doors and windows swinging (about 0.7 s)
        const step = Math.min(1, dt / 700);
        this.doorGoal.forEach((g, i) => { const c = this.doorOpen[i] || 0, d = g - c; this.doorOpen[i] = Math.abs(d) <= step ? g : c + Math.sign(d) * step; });
        this._poseDoors(); this.renderer.shadowMap.needsUpdate = true; this.dirty = true; this.aoDone = false;
      }
      if (this.fronts.tick(dt)) { this.renderer.shadowMap.needsUpdate = true; this.dirty = true; this.aoDone = false; }
      let resized = false;
      if (moved) {
        this.dirty = true; this.lastMove = now; this.aoDone = false;
        // adaptive resolution: if moving frames take long (slow GPU, big Retina screen), draw fewer pixels until it stops
        this.frameMs.push(dt); if (this.frameMs.length > 12) this.frameMs.shift();
        const slow = this.frameMs.length >= 6 && this.frameMs.slice().sort((a, b) => a - b)[this.frameMs.length >> 1] > (this._live() ? 40 : 28);
        if (slow) this._setPace('slow'); else if (this.pace === 'still') this._setPace('move');
      } else if (this.pace !== 'still' && now - this.lastMove > 120) { this._setPace('still'); this.frameMs = []; resized = true; this.dirty = true; }
      else if (!moved && now - this.lastMove > 400) this.frameMs = [];
      // realistic mode: once the camera has been still for a moment, redraw once with ambient occlusion
      const wantAO = !this.aoDone && now - this.lastMove > 120 && this.pace === 'still';
      if (!this.dirty && !wantAO) return;             // nothing changed: skip the frame (saves battery)
      this.dirty = false;
      const above = this.isAboveCeiling();
      if (above !== lastAbove) { lastAbove = above; this.applyVisibility(); }
      this._updateClipping();
      if (this.walk.active) this.walk.place();
      if (this.walk.render()) { this.aoDone = true; }       // standing at a point with a saved 360° photo
      else if (wantAO) { if (this._captureMirror()) { if (resized) this._renderMoving(); this.dirty = true; return; } this._renderFinal(); this.aoDone = true; }
      else if (this._live()) this._renderFinal();
      else this._renderMoving();
      if (this.opts.lab) this._placeLabels();
      this.hot.place(); this.power.place();
      this.tape.place(this.container.clientWidth, this.container.clientHeight);
    });
    document.addEventListener('visibilitychange', this._onVisible);
  }

  /** Near/far planes that follow the camera height: tight indoors (sharp depth for ambient occlusion), wide for overviews. */
  private _updateClipping(): void {
    const y = Math.abs(this.camera.position.y);
    const near = y < 4000 ? 20 : Math.min(2000, y * 0.01), far = this.outdoors.group.visible ? 2500000 : y < 4000 ? 60000 : Math.max(60000, y * 5);
    if (near !== this.camera.near || far !== this.camera.far) { this.camera.near = near; this.camera.far = far; this.camera.updateProjectionMatrix(); }
  }

  /** Soft glow around what is brighter than white (windows, lamps): the way a camera lens and sensor see them. */
  private _bloom(w: number, h: number): UnrealBloomPass {
    return new UnrealBloomPass(new THREE.Vector2(w / 2, h / 2), 0.22, 0.45, 1.6);
  }

  /** A frame without ambient occlusion: while the camera moves, and always when realistic rendering is off. The scene is
   *  drawn in linear light and tone-mapped at the end, like the finished frame: drawn straight to the screen, light that
   *  is added on top (the glow of a hidden strip) would add up in display values and burn out to white. */
  private _renderMoving(): void {
    if (this.isAboveCeiling()) { this.renderer.render(this.scene, this.camera); return; }
    if (this.hq) this._renderReflection();
    const w = this.container.clientWidth || 800, h = this.container.clientHeight || 600;
    if (!this.moveComposer) {
      const c = this.moveComposer = new EffectComposer(this.renderer, new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: MOBILE ? 2 : 4 }));
      c.setPixelRatio(this.renderer.getPixelRatio()); c.setSize(w, h);
      c.addPass(new RenderPass(this.scene, this.camera)); c.addPass(new ShaderPass(SANITIZE)); if (this.hq && !MOBILE) c.addPass(this._bloom(w, h)); c.addPass(new OutputPass());
    }
    if (this.hq) this._renderMirrors();
    this.moveComposer.setPixelRatio(this.renderer.getPixelRatio());
    this.moveComposer.render();
  }

  /** The finished frame: ambient occlusion in realistic mode when looking at rooms, a plain render otherwise. */
  private _renderFinal(): void {
    if (!this.hq || this.isAboveCeiling()) { this._renderMoving(); return; }
    this._renderReflection();
    this._renderMirrors();
    if (!this.composer) {
      const w = this.container.clientWidth || 800, h = this.container.clientHeight || 600;
      const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: MOBILE ? 2 : 4 });
      const c = this.composer = new EffectComposer(this.renderer, rt);
      c.setPixelRatio(this.stillRatio); c.setSize(w, h);
      // contact shading only (the bake already carries the large-scale occlusion). N8AO renders the scene itself;
      // unless `liveShading` is on it runs once, when the view settles, so it can afford many samples and a wide, depth-aware denoise:
      // GTAO's fixed noise left a visible grain on flat walls.
      const ao = new N8AOPass(this.scene, this.camera, w, h);
      const beauty = (ao as unknown as { beautyRenderTarget: THREE.WebGLRenderTarget }).beautyRenderTarget;
      beauty.samples = MOBILE ? 2 : 4; beauty.dispose();          // N8AO renders the scene itself, without MSAA by default: edges would go jagged
      // phones: half resolution and fewer samples (it still runs only once, when the view settles)
      Object.assign(ao.configuration, { aoRadius: 320, distanceFalloff: 0.6, intensity: 2.0, aoSamples: MOBILE ? 16 : 32, denoiseSamples: MOBILE ? 8 : 16, denoiseRadius: 10, halfRes: MOBILE, gammaCorrection: false, screenSpaceRadius: false });
      c.addPass(ao); c.addPass(new ShaderPass(SANITIZE)); if (!MOBILE) c.addPass(this._bloom(w, h)); c.addPass(new OutputPass());
    }
    const ratio = this.renderer.getPixelRatio(); if (ratio !== this.finalRatio) { this.finalRatio = ratio; this.composer.setPixelRatio(ratio); }      // fewer pixels while a device can't keep up
    this.composer.render();
  }
  private finalRatio = 0;

  // ---------------------------------------------------------------- photo (path tracing)
  /** Start path tracing the current view. Progress is reported through events.onPhoto. */
  async startPhoto(): Promise<void> {
    if (this.photo || !this.plan) return;
    this.settleDoors();
    this.nav.flyTo(this.camera.position.clone(), this.nav.controls.target.clone(), this.camera.fov, 0, () => {});   // stop any glide
    const p = new PhotoRenderer(this.renderer, this.scene, this.camera, { hemi: this.hemi, amb: this.amb, fill: this.fill }, this.opts.night, MOBILE);
    this.events.onLoading('Preparing the photo…');
    await new Promise((r) => setTimeout(r, 60));          // let the message paint before the heavy setup
    try { await p.start(); }
    catch (e) { p.stop(); this.events.onLoading(null); this.events.onPhoto(null, 0); this.invalidate(); throw e; }
    this.events.onLoading(null);
    this.photo = p; this.photoChecked = false; this.events.onPhoto(0, p.target);
  }

  /** After a few passes, make sure the photo is actually drawing (some phone GPUs leave a blank white/black screen). */
  private photoChecked = false;
  private _checkPhoto(): void {
    const p = this.photo; if (!p || this.photoChecked || p.samples < 4) return;
    this.photoChecked = true;
    const c = document.createElement('canvas'); c.width = c.height = 24;
    const g = c.getContext('2d', { willReadFrequently: true }); if (!g) return;
    g.drawImage(this.renderer.domElement, 0, 0, 24, 24);
    const d = g.getImageData(0, 0, 24, 24).data;
    let lo = 255, hi = 0;
    for (let i = 0; i < d.length; i += 4) { const v = (d[i] + d[i + 1] + d[i + 2]) / 3; lo = Math.min(lo, v); hi = Math.max(hi, v); }
    if (hi - lo < 6) {
      this.stopPhoto();
      this.events.onError?.('Photo mode could not draw on this device\'s graphics. Use the 360° walk or the AI render instead.');
    }
  }

  /** Camera flight that stays at eye height (no arc over the walls), for stepping between walk points. */
  flyToFlat(eye: THREE.Vector3, target: THREE.Vector3, fov: number, ms: number, done: () => void): void {
    this.stopPhoto();
    this.nav.flyTo(eye, target, fov, ms, done);
    if (this.nav.tween) this.nav.tween.lift = 0;
  }

  /**
   * Path-trace a 360° (equirectangular) photo standing at plan point (x, y), at eye height.
   * The page's canvas is borrowed for the render and given back afterwards. Resolves with a JPEG.
   */
  async bakePanorama(x: number, y: number, width: number, samples: number, onProgress: (done: number, total: number) => void, cancelled: () => boolean): Promise<Blob | null> {
    if (!this.plan) return null;
    this.stopPhoto();
    this.settleDoors();
    this._setPace('still');
    const r = this.renderer, size = r.getSize(new THREE.Vector2()), ratio = r.getPixelRatio();
    const p = new PhotoRenderer(r, this.scene, this.camera, { hemi: this.hemi, amb: this.amb, fill: this.fill }, this.opts.night, MOBILE,
      { equirectAt: new THREE.Vector3(x, EYE_HEIGHT, y), samples });
    this.baking = true;
    // the model as seen from inside the flat: ceilings and the world outside on
    const tag = this.viewTag; this.viewTag = '';
    const cam = this.camera.position.clone(); this.camera.position.set(x, EYE_HEIGHT, y); this.applyVisibility();
    let blob: Blob | null = null;
    try {
      if (MOBILE) width = Math.min(width, 2048);          // phones: a 6K float buffer does not fit in their graphics memory
      r.setPixelRatio(1); r.setSize(width, width / 2, false);
      await p.start();
      // As many passes between screen updates as the GPU finishes in ~40 ms. The time is taken after a 1-pixel read,
      // which waits for the GPU: timing only the CPU side queued far more work than the GPU could do, and the
      // browser then reset the graphics ("Graphics reset") with a black screen.
      const gl = r.getContext(), px = new Uint8Array(4);
      let per = 1, going = true;
      while (going) {
        if (cancelled()) break;
        const t0 = performance.now();
        for (let k = 0; k < per && going; k++) going = p.tick();
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        const ms = performance.now() - t0;
        onProgress(p.samples, p.target);
        if (ms < 25 && per < 8) per++; else if (ms > 50 && per > 1) per--;
        await new Promise((res) => requestAnimationFrame(() => res(null)));
      }
      if (!cancelled()) blob = await new Promise<Blob | null>((res) => r.domElement.toBlob(res, 'image/jpeg', 0.9));
    } finally {
      p.stop();
      r.setPixelRatio(ratio); r.setSize(size.x, size.y, false);
      this.camera.position.copy(cam); this.viewTag = tag;
      this.baking = false; this.aoDone = false; r.shadowMap.needsUpdate = true; this.applyVisibility();
    }
    return blob;
  }

  /** Stop path tracing and go back to the normal view. */
  stopPhoto(): void {
    if (!this.photo) return;
    this.photo.stop(); this.photo = null; this.aoDone = false;
    this.renderer.shadowMap.needsUpdate = true; this.events.onPhoto(null, 0); this.invalidate();
  }

  // ---------------------------------------------------------------- plans and models
  /** Load a plan ('a'..'f') and build its model. Resolves with the plan data. */
  async loadPlan(key: string): Promise<PlanData> {
    this.events.onLoading(`Loading ${key.toUpperCase()}…`);
    let data: PlanData;
    try { data = await fetchJson<PlanData>(key); }
    catch (e) { this.events.onLoading(`Could not load this plan (${(e as Error).message}). Please reload the page.`); throw e; }
    if (this.walk?.active) this.walk.exit();
    this.lm?.tex.dispose(); this.lm = await fetchLightmap(key);
    if (this.lm) {
      const U = this.bakeU, P = this.lm.probes; U.uLmEmax.value = this.lm.emax;
      const st = STUDY_LAMPS[key.replace('plan_', '')]; U.uStudyB.value.fromArray(st ? st[0] : [1, 0, 1, 0]); U.uStudyL.value.fromArray(st ? st[1] : [0, 0, 0, 0]);
      if (P?.tex) {
        const zs = P.z.length > 1 ? P.z[1] - P.z[0] : 1000;
        U.uPrbO.value.set(P.x0, P.z[0], P.y0); U.uPrbStep.value.set(P.step, zs, P.step); U.uPrbN.value.set(P.nx, P.ny, P.z.length); U.uPrbEmax.value = P.emax;
        [U.uPrb0, U.uPrb1, U.uPrb2, U.uPrb3, U.uPrb4, U.uPrb5].forEach((u, i) => { u.value = P.tex![i]; });
      }
    }
    this.plan = data; this.planKey = key; this.tape?.clear();
    this.opts.mode = data.modes.open ? 'open' : Object.keys(data.modes)[0];
    this._rebuild();
    await this._ensureVariants();
    this.events.onLoading(null);
    return data;
  }

  private _rebuild(): void {
    const plan = this.plan!;
    this._clearModel();
    // v = 1: default furniture (swapped by other furniture families); v = 2: default false ceiling (swapped by other designs)
    const tagOf = (ch: Chunk): string | null => (ch.v === 1 ? 'lux' : ch.v === 2 ? 'c:wave' : null);
    this.fronts.clear(); this.fronts.add(plan.leaves);
    plan.chunks.forEach((ch, i) => this._addChunk(ch, tagOf(ch), i)); this._addGlow(plan.chunks, tagOf);
    for (const [a, b] of plan.dims) {
      const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(a[0], 60, a[1]), new THREE.Vector3(b[0], 60, b[1])]);
      this.dimGroup.add(new THREE.Line(g, this.lineMat));
    }
    this.applyVisibility();
  }

  /** Split every mirror mesh into its flat faces and keep the ones that look into a room (not the back against the wall). */
  private _splitMirrors(): void {
    const meshes = this.mirrorMeshes; this.mirrorMeshes = [];
    const ray = new THREE.Raycaster();
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(), m = new THREE.Vector3();
    for (const mesh of meshes) {
      mesh.updateMatrixWorld(true);
      const pos = mesh.geometry.attributes.position as THREE.BufferAttribute;
      const groups = new Map<string, number[]>();
      for (let t = 0; t + 2 < pos.count; t += 3) {
        a.fromBufferAttribute(pos, t); b.fromBufferAttribute(pos, t + 1); c.fromBufferAttribute(pos, t + 2);
        n.subVectors(c, b).cross(m.subVectors(a, b)); const area = n.length() / 2; if (area < 1) continue;
        n.normalize(); const d = n.dot(a);
        const key = [n.x, n.y, n.z].map((x) => Math.round(x * 20)).join(',') + '|' + Math.round(d / 15);
        (groups.get(key) || groups.set(key, []).get(key)!).push(t);
      }
      for (const tris of groups.values()) {
        // within one plane, separate mirrors that sit apart (two basins' cabinets on the same wall)
        const boxes = tris.map((t) => new THREE.Box3().setFromPoints([a.fromBufferAttribute(pos, t).clone(), b.fromBufferAttribute(pos, t + 1).clone(), c.fromBufferAttribute(pos, t + 2).clone()]).expandByScalar(30));
        const label = tris.map((_, i) => i);
        const find = (i: number): number => (label[i] === i ? i : (label[i] = find(label[i])));
        for (let i = 0; i < tris.length; i++) for (let j = i + 1; j < tris.length; j++) if (boxes[i].intersectsBox(boxes[j])) label[find(i)] = find(j);
        const clusters = new Map<number, number[]>();
        tris.forEach((t, i) => { const r = find(i); (clusters.get(r) || clusters.set(r, []).get(r)!).push(t); });
        for (const ts of clusters.values()) {
          const g = new THREE.BufferGeometry(), arr = new Float32Array(ts.length * 9); let area = 0;
          const box = new THREE.Box3();
          ts.forEach((t, i) => { for (let k = 0; k < 3; k++) { a.fromBufferAttribute(pos, t + k); arr.set([a.x, a.y, a.z], i * 9 + k * 3); box.expandByPoint(a); } });
          a.fromBufferAttribute(pos, ts[0]); b.fromBufferAttribute(pos, ts[0] + 1); c.fromBufferAttribute(pos, ts[0] + 2);
          const nl = new THREE.Vector3().subVectors(c, b).cross(m.subVectors(a, b)).normalize();
          ts.forEach((t) => { a.fromBufferAttribute(pos, t); b.fromBufferAttribute(pos, t + 1); c.fromBufferAttribute(pos, t + 2); area += n.subVectors(c, b).cross(m.subVectors(a, b)).length() / 2; });
          if (area < 60000) continue;                                              // edges and small trims stay as they are
          const centre = box.getCenter(new THREE.Vector3());
          const wc = centre.clone().applyMatrix4(mesh.matrixWorld), wn = nl.clone().transformDirection(mesh.matrixWorld);
          // this side faces a wall or the cabinet it hangs on: the mirror's back
          ray.set(wc.clone().addScaledVector(wn, 3), wn); ray.far = 400;
          const blocked = ray.intersectObject(this.root, true).some((h) => {
            if (h.object === mesh || h.object.name === 'Mirror face') return false;
            for (let o: THREE.Object3D | null = h.object; o; o = o.parent) if (!o.visible && !(o as THREE.Mesh).userData?.variant) return false;
            return true;
          });
          if (blocked) continue;
          g.setAttribute('position', new THREE.BufferAttribute(arr, 3));
          const nrm = new Float32Array(ts.length * 9); for (let i = 0; i < ts.length * 3; i++) nrm.set([nl.x, nl.y, nl.z], i * 3);
          g.setAttribute('normal', new THREE.BufferAttribute(nrm, 3));
          const rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: false });
          const cam = new THREE.CubeCamera(20, 60000, rt);
          const U = { bpMin: { value: new THREE.Vector3() }, bpMax: { value: new THREE.Vector3() }, bpPos: { value: new THREE.Vector3() } };
          const mat = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.93, 0.95, 0.94), metalness: 1, roughness: 0.03, envMapIntensity: 1, polygonOffset: true, polygonOffsetFactor: -0.04, polygonOffsetUnits: -30 });
          mat.name = 'Mirror_Face'; this._boxProjected(mat, U);
          const face = new THREE.Mesh(g, mat); face.name = 'Mirror face'; face.visible = false; face.castShadow = false; face.receiveShadow = false;
          mesh.add(face);
          this.mirrorFaces.push({ mesh: face, rt, cam, centre, normal: nl, sig: '', U, radius: box.getSize(new THREE.Vector3()).length() / 2 });
        }
      }
    }
  }

  /** Reflections that line up with the room: the reflected ray is traced to the room's box before the captured
   *  reflection is looked up, so near walls and furniture sit where they should as the viewer moves. */
  private _boxProjected(mat: THREE.MeshStandardMaterial, U: Record<string, THREE.IUniform>): void {
    mat.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U);
      sh.vertexShader = 'varying vec3 vBpW;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n\tvBpW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      const pars = THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
        'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );',
        'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );\n\t\treflectVec = bpCorrect( reflectVec );');
      sh.fragmentShader = `uniform vec3 bpMin; uniform vec3 bpMax; uniform vec3 bpPos; varying vec3 vBpW;
        vec3 bpCorrect(vec3 v) {
          vec3 d = normalize(v); d = sign(d) * max(abs(d), vec3(1e-4)) + vec3(d.x == 0.0 ? 1e-4 : 0.0, d.y == 0.0 ? 1e-4 : 0.0, d.z == 0.0 ? 1e-4 : 0.0);
          vec3 t1 = (bpMax - vBpW) / d, t2 = (bpMin - vBpW) / d;
          vec3 tf = max(t1, t2); float t = max(0.0, min(min(tf.x, tf.y), tf.z));
          return vBpW + d * t - bpPos;
        }\n` + sh.fragmentShader.replace('#include <envmap_physical_pars_fragment>', pars);
    };
  }

  /** Capture the reflection of one mirror that is out of date and near the camera. Returns true if it did one. */
  private _captureMirror(): boolean {
    if (!this.hq || this.isAboveCeiling() || this.photo) return false;
    if (this.mirrorMeshes.length) this._splitMirrors();
    if (!this.mirrorFaces.length) return false;
    const sig = [this.texEpoch, this.theme, this.activeFamily, this.activeCeiling, this.bakeU.uBake.value, JSON.stringify(this.opts)].join('|');
    const camPos = this.camera.position;
    let best: (typeof this.mirrorFaces)[number] | null = null, bestD = 9000;
    const w = new THREE.Vector3();
    for (const f of this.mirrorFaces) {
      if (f.sig === sig) continue;
      let vis = true; for (let o: THREE.Object3D | null = f.mesh.parent; o; o = o.parent) if (!o.visible) { vis = false; break; }
      if (!vis) continue;
      const d = f.mesh.localToWorld(w.copy(f.centre)).distanceTo(camPos);
      if (d < bestD) { bestD = d; best = f; }
    }
    if (!best) return false;
    const f = best;
    // neighbours in the same plane (a row of mirror cabinets) share one picture
    const at = f.mesh.localToWorld(f.centre.clone()), up = f.normal.clone().transformDirection(f.mesh.matrixWorld);
    const row = (g: typeof f): boolean => g !== f && up.dot(g.normal.clone().transformDirection(g.mesh.matrixWorld)) > 0.9999 && Math.abs(g.mesh.localToWorld(g.centre.clone()).sub(at).dot(up)) < 4 && g.mesh.localToWorld(g.centre.clone()).distanceTo(at) < 2500;
    const share = (from: typeof f, to: typeof f): void => {
      to.U.bpMin.value.copy(from.U.bpMin.value); to.U.bpMax.value.copy(from.U.bpMax.value); to.U.bpPos.value.copy(from.U.bpPos.value);
      const m = (to.cubeMat || to.mesh.material) as THREE.MeshStandardMaterial, had = !!m.envMap;
      m.envMap = ((from.cubeMat || from.mesh.material) as THREE.MeshStandardMaterial).envMap; if (!had) m.needsUpdate = true;      // the picture it shows, which may be a neighbour's too
      to.mesh.visible = true; to.sig = sig;
    };
    const twin = this.mirrorFaces.find((g) => g.sig === sig && row(g));
    if (twin) { share(twin, f); return true; }
    const wc = f.mesh.localToWorld(f.centre.clone());
    const wn = f.normal.clone().transformDirection(f.mesh.matrixWorld);
    // the room's box, found by looking out from just in front of the mirror along the six axes
    const p = wc.clone().addScaledVector(wn, 250); p.y = Math.min(Math.max(p.y, 900), 1900);
    const shell: THREE.Object3D[] = ['Walls_and_Beams', 'Floor', 'Ceiling', 'False_Ceiling', 'Windows', 'Doors'].map((k) => this.layers[k]).filter(Boolean);
    const ray = new THREE.Raycaster(); ray.far = 9000;
    const ext = [0, 0, 0, 0, 0, 0];
    const dirs = [new THREE.Vector3(1, 0, 0), new THREE.Vector3(-1, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, -1, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(0, 0, -1)];
    dirs.forEach((d, i) => {
      ray.set(p, d);
      const hit = ray.intersectObjects(shell, true).find((h) => { for (let o: THREE.Object3D | null = h.object; o; o = o.parent) if (!o.visible) return false; return true; });
      ext[i] = hit ? hit.distance : 4000;
    });
    f.U.bpMin.value.set(p.x - ext[1], p.y - ext[3], p.z - ext[5]);
    f.U.bpMax.value.set(p.x + ext[0], p.y + ext[2], p.z + ext[4]);
    f.U.bpPos.value.copy(p);
    const hidden = this.mirrorFaces.map((m) => m.mesh.visible);
    this.mirrorFaces.forEach((m) => { m.mesh.visible = false; });
    // see-through frosted glass needs the screen-sized pass behind it, which a reflection capture doesn't have (it comes out black)
    const glass: [THREE.Mesh, THREE.Material][] = [];
    const stand = this._glassStandIn || (this._glassStandIn = new THREE.MeshStandardMaterial({ color: 0xe4e6e4, roughness: 0.4, transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, emissive: 0xe4e6e4, emissiveIntensity: 0.2 }));
    this.root.traverse((o) => { const mm = o as THREE.Mesh; if (mm.isMesh && (mm.material as THREE.MeshPhysicalMaterial).transmission) { glass.push([mm, mm.material as THREE.Material]); mm.material = stand; } });
    const r = this.renderer, tm = r.toneMapping; r.toneMapping = THREE.NoToneMapping;
    f.cam.position.copy(p); f.cam.update(r, this.scene);
    r.toneMapping = tm;
    this.mirrorFaces.forEach((m, i) => { m.mesh.visible = hidden[i]; }); glass.forEach(([g, m]) => { g.material = m; });
    f.rt.texture.needsPMREMUpdate = true;
    const mat = (f.cubeMat || f.mesh.material) as THREE.MeshStandardMaterial;      // never the planar one: a basic material would multiply its picture by this map
    if (mat.envMap !== f.rt.texture) { const had = !!mat.envMap; mat.envMap = f.rt.texture; if (!had) mat.needsUpdate = true; }
    f.mesh.visible = true; f.sig = sig;
    for (const g of this.mirrorFaces) if (g.sig !== sig && row(g)) share(f, g);
    return true;
  }

  /** True planar reflections for the (at most two) nearest mirrors on screen: the room drawn from the camera reflected in
   *  the mirror's plane, as three's Reflector does. The rest keep their captured (box-projected) reflection. Desktops only. */
  private _renderMirrors(): void {
    if (MOBILE || !this.hq || this.isAboveCeiling() || this.photo) return;
    if (this.mirrorMeshes.length) this._splitMirrors();
    if (!this.mirrorFaces.length) return;
    const cam = this.camera; cam.updateMatrixWorld();
    const frustum = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const camPos = new THREE.Vector3().setFromMatrixPosition(cam.matrixWorld);
    const cands: [number, (typeof this.mirrorFaces)[number], THREE.Vector3, THREE.Vector3][] = [];
    for (const f of this.mirrorFaces) {
      let vis = true; for (let o: THREE.Object3D | null = f.mesh.parent; o; o = o.parent) if (!o.visible) { vis = false; break; }
      const wc = f.mesh.localToWorld(f.centre.clone()), wn = f.normal.clone().transformDirection(f.mesh.matrixWorld);
      const front = camPos.clone().sub(wc).dot(wn) > 20;
      const d = wc.distanceTo(camPos);
      if (vis && front && d < 7000 && frustum.intersectsSphere(new THREE.Sphere(wc, f.radius))) cands.push([d, f, wc, wn]);
      else if (f.cubeMat && f.mesh.material !== f.cubeMat) f.mesh.material = f.cubeMat;
    }
    cands.sort((a, b) => a[0] - b[0]);
    // mirrors in one plane (a row of mirror cabinets) share one picture; the two nearest planes get one
    const act: typeof cands = [], same: [(typeof this.mirrorFaces)[number], (typeof this.mirrorFaces)[number]][] = [];
    for (const q of cands) {
      const lead = act.find((a) => a[3].dot(q[3]) > 0.9999 && Math.abs(a[2].clone().sub(q[2]).dot(q[3])) < 4);
      if (lead) same.push([q[1], lead[1]]); else if (act.length < 2) act.push(q); else if (q[1].cubeMat) q[1].mesh.material = q[1].cubeMat;
    }
    if (!act.length) return;
    const r = this.renderer;
    const w = Math.max(2, Math.round(this.container.clientWidth * r.getPixelRatio() * 0.75)), h = Math.max(2, Math.round(this.container.clientHeight * r.getPixelRatio() * 0.75));
    // during the mirror renders: no floor reflection (its texture is for the main camera), no mirror faces, and frosted glass as a plain stand-in
    const floorOn = this.reflU.uReflOn.value; this.reflU.uReflOn.value = 0;
    const shown = this.mirrorFaces.map((m) => m.mesh.visible); this.mirrorFaces.forEach((m) => { m.mesh.visible = false; });
    const glass: [THREE.Mesh, THREE.Material][] = [];
    const stand = this._glassStandIn || (this._glassStandIn = new THREE.MeshStandardMaterial({ color: 0xe4e6e4, roughness: 0.4, transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, emissive: 0xe4e6e4, emissiveIntensity: 0.2 }));
    this.root.traverse((o) => { const mm = o as THREE.Mesh; if (mm.isMesh && (mm.material as THREE.MeshPhysicalMaterial).transmission) { glass.push([mm, mm.material as THREE.Material]); mm.material = stand; } });
    const rc = this.mirrorCam, prev = r.getRenderTarget(), clip = r.clippingPlanes;
    const p = camPos, rot = new THREE.Matrix4().extractRotation(cam.matrixWorld);
    const look = new THREE.Vector3(0, 0, -1).applyMatrix4(rot).add(p), up = new THREE.Vector3(0, 1, 0).applyMatrix4(rot);
    const refl = (v: THREE.Vector3, n: THREE.Vector3, c: THREE.Vector3) => v.clone().sub(n.clone().multiplyScalar(2 * v.clone().sub(c).dot(n)));
    for (const [, f, wc, wn] of act) {
      if (!f.plMat) {
        f.cubeMat = f.mesh.material as THREE.Material;
        f.plRt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, samples: 2 });
        const U = f.plU = { uMir: { value: f.plRt.texture }, uMirMat: { value: new THREE.Matrix4() } };
        const m = f.plMat = new THREE.MeshBasicMaterial({ color: 0xffffff, polygonOffset: true, polygonOffsetFactor: -0.04, polygonOffsetUnits: -30 });
        m.name = 'Mirror_Planar';
        m.onBeforeCompile = (sh) => {
          Object.assign(sh.uniforms, U);
          sh.vertexShader = 'uniform mat4 uMirMat;\nvarying vec4 vMirUv;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n\tvMirUv = uMirMat * modelMatrix * vec4(transformed, 1.0);');
          // silvered glass: a touch of green-grey and a slightly lower reflectance than the room itself
          sh.fragmentShader = 'uniform sampler2D uMir;\nvarying vec4 vMirUv;\n' + sh.fragmentShader.replace('vec4 diffuseColor = vec4( diffuse, opacity );',
            'vec4 diffuseColor = vec4( textureLod( uMir, vMirUv.xy / vMirUv.w, 0.0 ).rgb * vec3( 0.90, 0.93, 0.92 ), opacity );');
        };
        m.customProgramCacheKey = () => 'mirpl';
      } else if (f.plRt!.width !== w || f.plRt!.height !== h) f.plRt!.setSize(w, h);
      const rp = refl(p, wn, wc), rl = refl(look, wn, wc), ru = up.clone().sub(wn.clone().multiplyScalar(2 * up.dot(wn)));
      rc.position.copy(rp); rc.up.copy(ru); rc.lookAt(rl);
      rc.near = cam.near; rc.far = cam.far; rc.updateMatrixWorld();
      rc.projectionMatrix.copy(cam.projectionMatrix); rc.projectionMatrixInverse.copy(cam.projectionMatrixInverse);
      f.plU!.uMirMat.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(rc.projectionMatrix).multiply(rc.matrixWorldInverse);
      // keep only what is in front of the glass (not the wall it hangs on)
      r.clippingPlanes = [new THREE.Plane(wn.clone(), -wn.dot(wc) - 2)];
      r.setRenderTarget(f.plRt!); r.clear(); r.render(this.scene, rc);
      f.mesh.material = f.plMat;
    }
    for (const [f, lead] of same) { if (!f.cubeMat) f.cubeMat = f.mesh.material as THREE.Material; f.mesh.material = lead.plMat!; }
    r.setRenderTarget(prev); r.clippingPlanes = clip;
    this.mirrorFaces.forEach((m, i) => { m.mesh.visible = shown[i]; }); glass.forEach(([g, m]) => { g.material = m; });
    // a planar face shows straight away, even before its cube capture
    for (const [, f] of act) f.mesh.visible = true;
    for (const [f] of same) f.mesh.visible = true;
    this.reflU.uReflOn.value = floorOn;
  }

  private _clearModel(): void {
    this.refl.floors = [];
    this.mirrorFaces.forEach((f) => { f.rt.dispose(); (f.cubeMat || f.mesh.material as THREE.Material).dispose(); f.plMat?.dispose(); f.plRt?.dispose(); }); this.mirrorFaces = []; this.mirrorMeshes = [];
    this.root.traverse((o) => { if ((o as THREE.Mesh).geometry) (o as THREE.Mesh).geometry.dispose(); });
    Object.values(this.materials).forEach((m) => m.dispose());
    this.root.clear(); this.dimGroup.clear();
    this.layers = {}; this.materials = {}; this.emissive = []; this.doorPivots = []; this.doorOpen = []; this.doorGoal = [];
    this.loadedVariants = new Set(); this.activeFamily = 'lux'; this.activeCeiling = 'wave';
  }

  private _themeColour(name: string): [number, number, number] { if (/^Art_Print_/.test(name)) return [255, 255, 255]; return THEMES[this.theme]?.m[name] || this.plan!.mats[name].c; }

  /** Set a material's colour from the theme, brightened by its texture's gain so patterns don't darken the colour. */
  private _applyColour(mat: THREE.MeshStandardMaterial, name: string): void {
    const c = this._themeColour(name), g = (mat.userData.gain as number) || 1;
    mat.color.setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace).multiplyScalar(g);
  }

  /** Floor tiles reflect the room: where a fragment lies on the floor plane and faces up, its environment reflection
   *  is replaced by the planar reflection render, blurred by the tile's roughness. */
  private _floorReflect(sh: THREE.WebGLProgramParametersWithUniforms): void {
    Object.assign(sh.uniforms, this.reflU);
    sh.vertexShader = 'uniform mat4 uReflMat;\nvarying vec4 vReflUv;\nvarying float vReflY;\n' + sh.vertexShader.replace('#include <project_vertex>',
      '#include <project_vertex>\n\t{ vec4 rw = modelMatrix * vec4(transformed, 1.0); vReflUv = uReflMat * rw; vReflY = rw.y; }');
    sh.fragmentShader = 'uniform sampler2D uRefl;\nuniform float uReflOn;\nvarying vec4 vReflUv;\nvarying float vReflY;\n' + sh.fragmentShader.replace(
      'radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );',
      `radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
		if ( uReflOn > 0.5 && abs( vReflY ) < 1.5 && inverseTransformDirection( geometryNormal, viewMatrix ).y > 0.9 ) {
			vec2 ruv = vReflUv.xy / vReflUv.w;
			// a small disc blur sized by the tile's roughness (no mipmaps: half-float mips are unreliable on some GPUs)
			float br = 0.002 + material.roughness * 0.014; vec3 acc = textureLod( uRefl, ruv, 0.0 ).rgb;
			for ( int k = 0; k < 8; k ++ ) { float a = float( k ) * 0.785398; acc += textureLod( uRefl, ruv + br * vec2( cos( a ), sin( a ) * 1.6 ), 0.0 ).rgb + textureLod( uRefl, ruv + 0.5 * br * vec2( cos( a + 0.39 ), sin( a + 0.39 ) * 1.6 ), 0.0 ).rgb; }
			radiance = acc / 17.0;
		}`);
  }

  /** Render the room mirrored in the floor (y = 0) into the reflection target. Off on phones and from above. */
  private _renderReflection(): void {
    const on = this.hq && !MOBILE && !this.isAboveCeiling() && this.refl.floors.length > 0 && this.camera.position.y > 50;
    this.reflU.uReflOn.value = on ? 1 : 0;
    if (!on) return;
    const r = this.renderer, cam = this.camera, rc = this.refl.cam;
    const w = Math.max(2, Math.round(this.container.clientWidth * r.getPixelRatio() / 2)), h = Math.max(2, Math.round(this.container.clientHeight * r.getPixelRatio() / 2));
    if (!this.refl.rt) {
      this.refl.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
      this.reflU.uRefl.value = this.refl.rt.texture;
    } else if (this.refl.rt.width !== w || this.refl.rt.height !== h) this.refl.rt.setSize(w, h);
    // mirror camera (as three's Reflector): position, view direction and up reflected in the plane y = 0
    cam.updateMatrixWorld();
    const p = new THREE.Vector3().setFromMatrixPosition(cam.matrixWorld), rot = new THREE.Matrix4().extractRotation(cam.matrixWorld);
    const look = new THREE.Vector3(0, 0, -1).applyMatrix4(rot).add(p), up = new THREE.Vector3(0, 1, 0).applyMatrix4(rot);
    rc.position.set(p.x, -p.y, p.z); rc.up.set(up.x, -up.y, up.z); rc.lookAt(look.x, -look.y, look.z);
    rc.near = cam.near; rc.far = cam.far; rc.updateMatrixWorld(); rc.projectionMatrix.copy(cam.projectionMatrix); rc.projectionMatrixInverse.copy(cam.projectionMatrixInverse);
    this.reflU.uReflMat.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(rc.projectionMatrix).multiply(rc.matrixWorldInverse);
    // draw everything above the floor, without the floors themselves
    for (const m of this.refl.floors) m.visible = false;
    const clip = r.clippingPlanes; r.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, 1, 0), -1)];
    const prev = r.getRenderTarget(); r.setRenderTarget(this.refl.rt); r.clear(); r.render(this.scene, rc); r.setRenderTarget(prev);
    r.clippingPlanes = clip;
    for (const m of this.refl.floors) m.visible = true;
  }

  /** Parts that are not lightmapped (furniture, doors, curtains, anything an option switches) take their soft light
   *  from the baked light probes around them: an 'ambient cube' (light from each of six sides) blended between grid points. */
  private _probeLit(mat: THREE.MeshStandardMaterial): void {
    if (!this.hq || !this.lm?.probes?.tex) return;
    const U = this.bakeU;
    mat.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U);
      sh.vertexShader = 'varying vec3 vPrbW;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n\tvPrbW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      const maps = THREE.ShaderChunk.lights_fragment_maps.replace('#if defined( RE_IndirectDiffuse )', `#if defined( RE_IndirectDiffuse )
		{
			vec3 wn = inverseTransformDirection(geometryNormal, viewMatrix);
			vec3 g = (vPrbW + vec3( wn.x, 0.0, wn.z ) * 260.0 - uPrbO) / uPrbStep;          // read a little way into the room: what lies behind the wall doesn't count
			vec3 tc = vec3((g.x + 0.5) / uPrbN.x, (g.z + 0.5) / uPrbN.y, (g.y + 0.5) / uPrbN.z);
			vec3 a = wn.x > 0.0 ? texture(uPrb0, tc).rgb : texture(uPrb1, tc).rgb;
			vec3 b = wn.z > 0.0 ? texture(uPrb2, tc).rgb : texture(uPrb3, tc).rgb;
			vec3 c = wn.y > 0.0 ? texture(uPrb4, tc).rgb : texture(uPrb5, tc).rgb;
			vec3 prb = (wn.x * wn.x * a * a + wn.z * wn.z * b * b + wn.y * wn.y * c * c) * uPrbEmax;
			vec3 prbI = prb * uLmGain;
			// probes beside a window see the sky straight on and over-light the wall next to it: roll the highlights off
			float prbL = dot( prbI, vec3( 0.2126, 0.7152, 0.0722 ) );
			if ( prbL > 3.0 ) { float prbC = 3.0 + ( prbL - 3.0 ) / ( 1.0 + ( prbL - 3.0 ) / 2.0 ); prbI *= prbC / prbL; }
			// a corner no daylight reaches (an enclosed study) has its lamps on: shadows settle at a dim room light, not black
			float prbD = dot( prbI, vec3( 0.2126, 0.7152, 0.0722 ) ); prbI += vec3( 1.0, 0.97, 0.93 ) * ( sqrt( prbD * prbD + 0.45 ) - prbD );
			// outer face of the kitchen wall: the nearest probes sit inside its cabinets and would paint it black
			if ( wn.z > 0.7 && vPrbW.z > 9320.0 ) prbI = max( prbI, vec3( 2.4 ) );
			// outside of the main door wall and the side of the kitchen beside it: daylight (the probes there carry the foyer's light)
			if ( ( wn.z > 0.7 && vPrbW.z > 8300.0 && vPrbW.x < 3800.0 && ( vPrbW.x > 1840.0 || vPrbW.z > 8800.0 ) ) || ( wn.x < -0.7 && vPrbW.z > 8600.0 && vPrbW.x > 3000.0 && vPrbW.x < 4000.0 ) ) prbI = max( prbI, vec3( 2.4 ) );
			// outside of the bathrooms, the yard's parapet and the ensuite end
			if ( ( wn.z > 0.7 && ( ( vPrbW.x > 9500.0 && vPrbW.z > 6880.0 ) || ( vPrbW.x > 13450.0 && vPrbW.z > 5080.0 ) ) ) || ( wn.x > 0.7 && ( ( vPrbW.x > 9380.0 && vPrbW.x < 10400.0 && vPrbW.z > 6880.0 ) || ( vPrbW.x > 13450.0 && vPrbW.z > 5000.0 ) ) ) ) prbI = max( prbI, vec3( 2.4 ) );
			// white ceilings: the probes hold too little of the light a pale floor throws back up, and white plaster came out mid grey
			if ( wn.y < -0.85 && vPrbW.y > 2420.0 ) prbI *= 1.32;
			prbI += roomLamps( vPrbW, wn );
			irradiance = irradiance * (1.0 - uBake) + prbI * uBake;
		}`).replace('iblIrradiance += getIBLIrradiance( geometryNormal );', 'iblIrradiance += getIBLIrradiance( geometryNormal ) * ( 1.0 - uBake );');
      sh.fragmentShader = 'uniform float uBake;\nuniform float uLmGain;\nuniform vec3 uPrbO, uPrbStep, uPrbN;\nuniform float uPrbEmax;\n'
        + 'uniform highp sampler3D uPrb0, uPrb1, uPrb2, uPrb3, uPrb4, uPrb5;\nvarying vec3 vPrbW;\n' + ROOM_LAMPS
        + sh.fragmentShader.replace('#include <lights_fragment_maps>', maps);
    };
    mat.customProgramCacheKey = () => 'prb';
  }

  /** A material that takes its soft light (sky through the windows and every bounce) from the plan's lightmap
   *  instead of the flat ambient / environment light; the sun stays live. uBake 0 (night) restores the usual light. */
  private _bakedMaterial(name: string, rank: number, floor = false): THREE.MeshStandardMaterial {
    const key = name + '@' + rank + 'lm' + (floor ? 'fl' : '');
    if (this.materials[key]) return this.materials[key];
    const mat = this._material(name, rank).clone(); mat.name = name;
    mat.lightMap = this.lm!.tex;
    const U = this.bakeU;
    mat.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U);
      const maps = THREE.ShaderChunk.lights_fragment_maps
        .replace('vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;',
          'irradiance *= 1.0 - uBake;\n\t\tvec3 lightMapIrradiance = lightMapTexel.rgb * lightMapTexel.rgb * uLmEmax * uLmGain * uBake;'
            // walls right beside a window bake far brighter than the room around them and burn out to flat white:
            // above a knee the baked light is rolled off softly (hue kept), the way a camera's highlights shoulder
            + '\n\t\t{ float lmL = dot( lightMapIrradiance, vec3( 0.2126, 0.7152, 0.0722 ) ); if ( lmL > 3.5 ) { float lmC = 3.5 + ( lmL - 3.5 ) / ( 1.0 + ( lmL - 3.5 ) / 2.5 ); lightMapIrradiance *= lmC / lmL; } '
            + 'float lmD = dot( lightMapIrradiance, vec3( 0.2126, 0.7152, 0.0722 ) ); lightMapIrradiance += uBake * vec3( 1.0, 0.97, 0.93 ) * ( sqrt( lmD * lmD + 0.45 ) - lmD ); lightMapIrradiance += uBake * roomLamps( vPrbW, inverseTransformDirection( geometryNormal, viewMatrix ) ); }')
        .replace('iblIrradiance += getIBLIrradiance( geometryNormal );', 'iblIrradiance += getIBLIrradiance( geometryNormal ) * ( 1.0 - uBake );');
      sh.vertexShader = 'varying vec3 vPrbW;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n\tvPrbW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = 'uniform float uBake;\nuniform float uLmGain;\nuniform float uLmEmax;\nvarying vec3 vPrbW;\n' + ROOM_LAMPS + sh.fragmentShader.replace('#include <lights_fragment_maps>', maps);
      if (floor) this._floorReflect(sh);
    };
    mat.customProgramCacheKey = () => floor ? 'lmfl' : 'lm';
    this.materials[key] = mat; return mat;
  }

  private _material(name: string, rank = 2): THREE.MeshStandardMaterial {
    if (rank !== 2) {
      // same material, nudged in depth so faces lying exactly on top of each other (a frame flush with a wall,
      // a trim on a panel) always resolve the same way instead of flickering
      const key = name + '@' + rank;
      if (this.materials[key]) return this.materials[key];
      const mat = this._material(name, 2).clone(); mat.name = name;
      // Depth steps only, hardly any slope: with a slope term a face seen edge-on is pushed forward by centimetres, and light strips showed
      // through the cabinet fronts in front of them as bright dashes.
      mat.polygonOffset = true; mat.polygonOffsetFactor = (2 - rank) * 0.02; mat.polygonOffsetUnits = (2 - rank) * 14;
      if (this.plan!.mats[name]?.e) this.emissive.push(mat); else this._probeLit(mat);
      this.materials[key] = mat; return mat;
    }
    if (this.materials[name]) return this.materials[name];
    const m = this.plan!.mats[name]; const rgb = this._themeColour(name);
    const colour = new THREE.Color().setRGB(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, THREE.SRGBColorSpace);
    const glassy = m.a < 0.99;
    const shiny = /Mirror|Chrome|Glass|Screen|Hob_Black/.test(name);
    const metal = /Chrome|Steel|Gold|Brass|Silver|Metal_Black|Frame_Alum/.test(name);
    const polished = /Marble|Sintered|Quartz|Ceramic|Lacquer/.test(name);
    const lacquer = /Lacquer|Joinery|Lux_Charcoal|Lux_Greige|Door_Matt|Appliance|Fridge/.test(name);
    let roughness = shiny ? 0.06 : metal ? 0.3 : polished ? 0.25 : lacquer ? 0.55 : /Walnut|Oak|Travertine/.test(name) ? 0.6 : 0.9;
    const frosted = /Fluted|Frosted|Opal/.test(name);
    // realistic mode: frosted and fluted glass lets a soft blur of what is behind it through, like the real thing
    const blurGlass = this.hq && !MOBILE && glassy && frosted && /Glass/.test(name) && !/Opal|Fluted_Shower/.test(name);
    const params = {
      color: colour, roughness, metalness: metal ? 0.8 : 0, side: THREE.DoubleSide, envMapIntensity: 0.9,
      transparent: glassy, opacity: glassy ? (frosted ? 0.82 : /Tinted/.test(name) ? 0.72 : Math.max(0.12, m.a * 0.55)) : 1, depthWrite: !glassy,
    };
    const mat: THREE.MeshStandardMaterial = blurGlass
      ? new THREE.MeshPhysicalMaterial({ ...params, transparent: false, opacity: 1, depthWrite: true, transmission: 1, thickness: 8, ior: 1.5,
          roughness: /Fluted/.test(name) ? 0.42 : 0.32, color: colour.clone().lerp(new THREE.Color(1, 1, 1), 0.4), attenuationColor: colour.clone(), attenuationDistance: 60 })
      : new THREE.MeshStandardMaterial(params);
    mat.name = name;
    if (frosted && !blurGlass) { mat.roughness = 0.4; mat.emissive = colour.clone(); mat.emissiveIntensity = 0.22; }   // frosted glass glows with the light passing through it
    if (/Fluted_Shower/.test(name)) { mat.opacity = 0.36; mat.emissive.set(0); mat.metalness = 0.6; mat.roughness = 0.12; mat.side = THREE.FrontSide; }          // reeded shower glass: its flutes are modelled, each catches the light and lets the shower show through
    if (blurGlass) { mat.emissive = colour.clone(); mat.emissiveIntensity = 0.05; }
    // sheer curtains and screen blinds: a milky veil that glows with the daylight behind it, not near-invisible glass
    if (/Curtain_Sheer|Blind_Light/.test(name)) { mat.opacity = 0.62; mat.emissive = colour.clone(); mat.emissiveIntensity = 0.16; }
    if (this.hq) {
      const tx = textureFor(name);
      if (tx) {
        mat.map = tx.map; mat.userData.gain = tx.gain; roughness = tx.rough; mat.roughness = roughness;
        if (tx.normalMap) { mat.normalMap = tx.normalMap; mat.normalScale.set(tx.normalScale, tx.normalScale); }
        this._applyColour(mat, name);
      }
    }
    if (m.e) { mat.emissive = colour.clone(); mat.emissiveIntensity = 0.35; this.emissive.push(mat); } else this._probeLit(mat);
    if (m.e && mat.map && /Onyx/.test(name)) mat.emissiveMap = mat.map;   // backlit stone: the veins show in the glow too
    this.materials[name] = mat;
    return mat;
  }

  /** @param variant  tag of a swappable group ('lux', 'japandi', 'c:wave', ...) or null */
  /** The light of hidden strips on ceilings and walls. The model has it as narrow bands, each a little fainter than the last;
   *  a corner that two bands share gets the mean of both, so that together they shade smoothly. Pure added light. */
  private glow = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -0.05, polygonOffsetUnits: -48 });
  private _addGlow(chunks: Chunk[], tagOf: (ch: Chunk) => string | null): void {
    const sets = new Map<string, Chunk[]>();
    for (const ch of chunks) if (/^Cove_Glow/.test(ch.mat)) { const k = ch.layer + '|' + (tagOf(ch) || ''); (sets.get(k) || sets.set(k, []).get(k)!).push(ch); }
    for (const [k, list] of sets) {
      const [layer, tag] = k.split('|'), parts = list.map((ch) => ({ pos: decodePositions(ch.b64), a: this.plan!.mats[ch.mat].a }));
      const at = new Map<string, Set<number>>(), id = (p: Float32Array, i: number): string => p[i] + ',' + p[i + 1] + ',' + p[i + 2];
      for (const { pos, a } of parts) for (let i = 0; i < pos.length; i += 3) { const q = id(pos, i); (at.get(q) || at.set(q, new Set()).get(q)!).add(a); }
      const n = parts.reduce((s, p) => s + p.pos.length, 0), P = new Float32Array(n), C = new Float32Array(n); let o = 0;
      for (const { pos } of parts) {
        P.set(pos, o);
        for (let i = 0; i < pos.length; i += 3) { const v = [...at.get(id(pos, i))!], m = v.reduce((s, x) => s + x, 0) / v.length; C[o + i] = C[o + i + 1] = C[o + i + 2] = m; }
        o += pos.length;
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3));
      const mesh = new THREE.Mesh(g, this.glow); mesh.renderOrder = 2; mesh.userData.glow = true; mesh.userData.treatAsOpaque = true;     // light on a wall: the corner shading under it stays
      if (tag) { mesh.userData.variant = tag; mesh.visible = this._variantVisible(tag); }
      if (!this.layers[layer]) { const grp = new THREE.Group(); grp.name = layer; this.layers[layer] = grp; this.root.add(grp); }
      this.layers[layer].add(mesh);
    }
  }

  private _addChunk(chunk: Chunk, variant: string | null, index?: number, frontsAt = 0): void {
    if (/^Cove_Glow/.test(chunk.mat)) return;                 // see _addGlow
    let g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(decodePositions(chunk.b64), 3));
    let lmUV = this.hq && this.lm && index != null ? this.lm.uv[String(index)] : undefined;
    const chk = lmUV ? this.lm!.chk?.[String(index)] : undefined;
    if (chk && chk !== chunk.b64.slice(0, 16) + chunk.b64.slice(-16)) lmUV = undefined;     // the model changed since the bake
    if (/Mirror|Chrome|Screen/.test(chunk.mat)) lmUV = undefined;          // mirrors and screens: smoother from the probes
    // the structural ceiling: inside the false-ceiling recesses its bake is lit only by cove LEDs that the bake leaves out, so it came
    // out black there; the probes light it evenly instead
    if (chunk.layer === 'Ceiling') lmUV = undefined;
    if (lmUV) g.setAttribute('uv1', new THREE.BufferAttribute(decodeUVs(lmUV), 2));
    try { g = toCreasedNormals(g, Math.PI / 5); } catch { g.computeVertexNormals(); }
    fixNormals(g);
    const tx = this.hq ? textureFor(chunk.mat) : null; if (tx) addBoxUVs(g, tx.mm);
    const info = this.plan!.mats[chunk.mat];
    const rank = depthRank(chunk.layer, chunk.mat);
    const floor = lmUV != null && chunk.layer === 'Floor' && /^Floor_/.test(chunk.mat);
    if (/^Art_Print_/.test(chunk.mat)) { const aspect = addPictureUVs(g), m = this._material(chunk.mat, rank); if (!m.map) { m.map = artTexture(chunk.mat, aspect); m.roughness = 0.85; m.needsUpdate = true; } }
    const mesh = new THREE.Mesh(g, lmUV && !/^Art_Print_/.test(chunk.mat) ? this._bakedMaterial(chunk.mat, rank, floor) : this._material(chunk.mat, rank));
    if (floor) this.refl.floors.push(mesh);
    if (chunk.leafs && /Mirror/.test(chunk.mat)) { this._mirrorDoors(mesh, chunk, variant, frontsAt); return; }
    if (this.hq && /Mirror/.test(chunk.mat)) this.mirrorMeshes.push(mesh);
    if (info.a < 0.99) { mesh.renderOrder = (mesh.material as THREE.MeshPhysicalMaterial).transmission ? 0 : 2; mesh.castShadow = false; } else mesh.castShadow = this.hq;
    mesh.receiveShadow = this.hq && !info.e;
    if (variant) { mesh.userData.variant = variant; mesh.visible = this._variantVisible(variant); }
    if (!this.layers[chunk.layer]) { const grp = new THREE.Group(); grp.name = chunk.layer; this.layers[chunk.layer] = grp; this.root.add(grp); }
    if (chunk.leafs || chunk.in) this.fronts.mesh(mesh, chunk, frontsAt, variant);
    const door = chunk.door != null ? this.plan!.doors?.[chunk.door] : undefined;
    if (door) {                                   // door leaf: hang it on a pivot at the hinge so it can swing
      let pivot = this.doorPivots[chunk.door!];
      if (!pivot) { pivot = new THREE.Group(); pivot.name = 'Door: ' + door.name; this.doorPivots[chunk.door!] = pivot; this.layers[chunk.layer].add(pivot); }
      mesh.position.set(door.ax === 'x' ? 0 : -door.p[0], door.ax === 'x' || door.sqax === 'z' ? -(door.h || 0) : 0, -door.p[1]); pivot.add(mesh);
      this._poseDoors();
    } else this.layers[chunk.layer].add(mesh);
  }

  /** Mirror cabinet doors: a mesh each, since each one shows its own reflection. */
  private _mirrorDoors(all: THREE.Mesh, chunk: Chunk, variant: string | null, at: number): void {
    if (!this.layers[chunk.layer]) { const grp = new THREE.Group(); grp.name = chunk.layer; this.layers[chunk.layer] = grp; this.root.add(grp); }
    for (const [i, start, count] of chunk.leafs!) {
      const g = new THREE.BufferGeometry();
      for (const [name, a] of Object.entries(all.geometry.attributes)) { const n = a.itemSize; g.setAttribute(name, new THREE.BufferAttribute((a.array as Float32Array).slice(start * n, (start + count) * n), n)); }
      const m = new THREE.Mesh(g, all.material); m.castShadow = all.castShadow; m.receiveShadow = all.receiveShadow;
      if (variant) { m.userData.variant = variant; m.visible = this._variantVisible(variant); }
      this.fronts.pivot(i + at, this.layers[chunk.layer]).add(m); if (this.hq) this.mirrorMeshes.push(m);
    }
    all.geometry.dispose();
  }

  /** Put every door leaf where the current opening (0..1) puts it; a bi-fold's second leaf rides on the first one's free end. */
  private _poseDoors(): void {
    const doors = this.plan?.doors; if (!doors) return;
    doors.forEach((d, i) => {
      const g = this.doorPivots[i]; if (!g) return;
      const f = this.doorOpen[d.parent ?? i] || 0;
      if (d.slide) { g.position.set(d.slide[0] * f, 0, d.slide[1] * f); return; }   // sliding (pocket) door
      if (d.squash != null) {                      // curtain half gathered to its end (f 0) or drawn (f 1); blind rolled up or down
        const s = d.squash + (1 - d.squash) * f;
        g.position.set(d.p[0], d.sqax === 'z' ? d.h || 0 : 0, d.p[1]); g.scale.set(d.sqax === 'z' ? 1 : s, d.sqax === 'z' ? s : 1, 1); return;
      }
      if (d.ax === 'x') { g.rotation.x = d.a * f; g.position.set(0, d.h || 0, d.p[1]); return; }   // top-hung window
      g.rotation.y = d.a * f;
      // a chained leaf hangs from the end of the leaf before it (bi-folds); link -1 = its own fixed hinge
      const L = d.link ?? d.parent;
      if (L == null || L < 0 || !this.doorPivots[L]) { g.position.set(d.p[0], 0, d.p[1]); return; }
      const P = doors[L], at = this.doorPivots[L].position, phi = P.a * f, dx = d.p[0] - P.p[0], dz = d.p[1] - P.p[1];
      g.position.set(at.x + dx * Math.cos(phi) + dz * Math.sin(phi), 0, at.z - dx * Math.sin(phi) + dz * Math.cos(phi));
    });
  }

  /** Finish any door swing at once (before a photo or a 360° render). */
  settleDoors(): void {
    if (this.fronts.tick(0, true)) { this.renderer.shadowMap.needsUpdate = true; this.invalidate(); }
    if (this.doorGoal.every((g, i) => (this.doorOpen[i] || 0) === g)) return;
    this.doorOpen = [...this.doorGoal]; this._poseDoors(); this.root.updateMatrixWorld(true); this.renderer.shadowMap.needsUpdate = true; this.invalidate();
  }

  // ---------------------------------------------------------------- themes, furniture families, ceilings
  /** Furniture family the current theme uses (falls back to the default if this plan lacks it). */
  family(): string { const f = THEMES[this.theme]?.fam || 'lux'; return this.plan?.families?.includes(f) ? f : 'lux'; }
  /** Ceiling design in use (falls back to the default if this plan lacks it). */
  ceilingDesign(): string { return this.plan?.ceils?.includes(this.ceiling) ? this.ceiling : 'wave'; }
  private _variantVisible(tag: string): boolean { return tag.startsWith('c:') ? tag === 'c:' + this.activeCeiling : tag === this.activeFamily; }

  setTheme(key: string): void {
    this.theme = key;
    const plan = this.plan; if (!plan) return;
    for (const [key, mat] of Object.entries(this.materials)) {
      const name = key.split('@')[0];
      if (!plan.mats[name]) continue;
      this._applyColour(mat, name);
      if (plan.mats[name].e) { const c = this._themeColour(name); mat.emissive.setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace); }
    }
    this.invalidate(); void this._ensureVariants();
  }

  /** ceiling of the bedroom corridor (CORRIDORS) */
  corridor = 'plain';
  setCorridor(key: string): void { this.corridor = key; if (this.plan) this.applyVisibility(); }
  /** screen of the master shower (SHOWERS) */
  shower = 'reeded';
  setShower(key: string): void { this.shower = key; if (this.plan) this.applyVisibility(); }
  /** finish of the kitchen's folding front; '' or one the plan lacks: the plan's own */
  private kdoor = '';
  kitchenDoor(): string { const l = this.plan?.kdoors || []; return l.includes(this.kdoor) ? this.kdoor : l[0] || ''; }
  setKitchenDoor(key: string): void { this.kdoor = key; if (this.plan) this.applyVisibility(); }
  setHeater(key: string): void { this.heater = key; if (this.plan) this.applyVisibility(); }
  setCeiling(key: string): void { this.ceiling = key; if (this.plan) void this._ensureVariants(); }

  /** Load (once) and show the furniture family and ceiling design that the current choices need. */
  private async _ensureVariants(): Promise<void> {
    const key = this.planKey, fam = this.family(), ceil = this.ceilingDesign();
    if (fam !== 'lux' && !(await this._loadVariant(fam, fam))) return;
    if (ceil !== 'wave' && !(await this._loadVariant('ceil_' + ceil, 'c:' + ceil))) return;
    if (this.planKey !== key || fam !== this.family() || ceil !== this.ceilingDesign()) return;   // changed meanwhile
    this.activeFamily = fam; this.activeCeiling = ceil;
    this.root.traverse((o) => { if (o.userData.variant && !o.userData.inside) o.visible = this._variantVisible(o.userData.variant); }); this.fronts.showInsides();
    this.renderer.shadowMap.needsUpdate = true; this.invalidate();
  }

  private async _loadVariant(file: string, tag: string): Promise<boolean> {
    if (this.loadedVariants.has(tag)) return true;
    const key = this.planKey; let data: VariantData;
    this.events.onLoading('Loading…');
    try { data = await fetchJson<VariantData>(`${key}.${file}`); } catch { this.events.onLoading(null); return false; }
    this.events.onLoading(null);
    if (this.planKey !== key || !this.plan) return false;
    if (!this.loadedVariants.has(tag)) {
      for (const k in data.mats) if (!this.plan.mats[k]) this.plan.mats[k] = data.mats[k];
      this.loadedVariants.add(tag);
      const at = this.fronts.add(data.leaves?.map((f) => ({ ...f, at: this.fronts.list.length })));
      for (const ch of data.chunks) this._addChunk(ch, tag, undefined, at);
      this._addGlow(data.chunks, () => tag);
    }
    return true;
  }

  /** High-quality rendering (textures, shadows, reflections). Rebuilds the model. */
  setHQ(on: boolean): void { this.hq = on; this.moveComposer?.dispose(); this.moveComposer = null; if (this.plan) { this._rebuild(); void this._ensureVariants(); } }

  /** Soft shading on every frame, or only once the view is still. */
  setLiveShading(on: boolean): void { this.liveShading = on; this.frameMs = []; this.aoDone = false; this.invalidate(); }

  // ---------------------------------------------------------------- visibility and lighting
  setOptions(opts: Partial<ViewOptions>): void { Object.assign(this.opts, opts); this.applyVisibility(); }

  isAboveCeiling(): boolean { return this.camera.position.y > CEILING_HEIGHT; }

  applyVisibility(): void {
    if (!this.plan) return;
    const o = this.opts, tag = this.viewTag;
    const planLike = tag === 'top' || tag === 'plan' || tag === 'services' || tag === 'network' || tag === 'power';
    const hide = new Set(['Beams_Highlight', 'Structural_Highlight', ...(this.plan.modes[o.mode]?.hide || [])]);
    if (planLike || this.isAboveCeiling()) ['Ceiling', 'Corridor_Star_Panel', 'Bath_Tank_Ceiling'].forEach((l) => hide.add(l));
    if (!o.fc || planLike) { hide.add('False_Ceiling'); hide.add('Lighting'); }
    if (!o.wood || !o.fc || planLike) hide.add('Ceiling_Wood');
    if (!o.ac) hide.add('Aircon_Trunking');
    if (!o.cur || tag === 'plan' || this.peek) { hide.add('Curtains'); hide.add('Curtains_Living'); }
    for (const [k, h] of Object.entries(HEATERS)) if (k !== this.heater) h.layers.forEach((l) => hide.add(l));
    if (this.corridor !== 'star') hide.add('Corridor_Star_Panel');
    for (const [k, h] of Object.entries(SHOWERS)) if (k !== this.shower) hide.add(h.layer);
    if (this.plan.kdoors) { const mine = this.kitchenDoor(); for (const [k, f] of Object.entries(KITCHEN_DOORS)) if (k !== mine) { hide.add('Kitchen_Glass_Closed_' + f.layer); hide.add('Kitchen_Glass_Head_' + f.layer); } }
    const doors = this.plan?.doors || [], open = new Set(o.open || []);
    const goal = doors.map((_, i) => (leafOpen(doors, open, i) ? 1 : 0));
    if (goal.length !== this.doorGoal.length || goal.some((g, i) => g !== this.doorGoal[i])) { this.doorGoal = goal; if (this.photo) this.stopPhoto(); }
    for (const [name, grp] of Object.entries(this.layers)) grp.visible = !hide.has(name);
    this.fronts.setOpen(open, (l) => !hide.has(l), this.nav.tween?.p1 || this.camera.position);      // doors stop before they reach the viewer
    this.layers.Fixtures?.traverse((m) => { if (/^DB_Cabinet/.test(((m as THREE.Mesh).material as THREE.Material)?.name || '')) m.visible = !o.net; });      // network.ts draws it open
    this.dimGroup.visible = o.lab;
    if (this.hotFor !== this.plan) { this.hotFor = this.plan; this.hot.rebuild(); } else this.hot.refresh();
    this.power.refresh(o.pwr || o.net); this.gear.refresh(this.plan.network, o.net, o.wifi, o.sig, this.networkPoints()); document.body.classList.toggle('power', o.pwr || o.net);

    const n = o.night, hq = this.hq;
    // the world outside the windows, only when standing in the flat
    const outside = !planLike && !this.isAboveCeiling();
    this.outdoors.group.visible = outside; this.outdoors.setNight(n);
    this.scene.background = outside ? this.outdoors.sky(n) : new THREE.Color(n ? NIGHT_BG : DAY_BG);
    this.scene.fog = outside ? new THREE.Fog(n ? 0x0b0c10 : 0xdfe6ee, 90000, 1800000) : null;
    this.scene.environment = hq ? this.envTex : null;
    // realistic mode lights the rooms mostly with the soft environment (like daylight bouncing around a room)
    this.hemi.intensity = n ? NIGHT_SOFT : hq ? 0.25 : 1.1;
    this.hemi.color.set(n ? 0xffecd8 : 0xfff6ea); this.hemi.groundColor.set(n ? 0xd6bfa4 : 0xa89a86);
    this.sun.intensity = n ? 0 : hq ? 3.0 : 1.4; this.sun.castShadow = hq;
    this.fill.intensity = hq ? 0 : n ? 0.02 : 0.25;            // it has no shadows: it shone through the kitchen wall as a bluish glint on floors and steel
    this.amb.intensity = n ? 0.04 : hq ? 0.0 : 0.3;
    for (const L of this.nightLights) { L.intensity = n ? NIGHT_ROOM : 0; L.visible = n; }
    for (const m of Object.values(this.materials)) m.envMapIntensity = n ? ((m as THREE.MeshStandardMaterial).metalness > 0.5 ? 0.65 : 0.3) : 1.05;     // steel is lit by what it reflects
    for (const [k, m] of Object.entries(this.materials)) if (/^Glass(@|$)/.test(k)) { m.userData.op ??= m.opacity; m.opacity = n ? 0.07 : m.userData.op; }      // window glass doesn't fog up under the room lights
    this.bakeU.uBake.value = n ? 0 : 1;          // night: the lightmap is daylight
    for (const k in this.materials) if (/Curtain_Sheer|Blind_Light/.test(k)) for (const m of [this.materials[k]].flat() as THREE.MeshStandardMaterial[]) if (m.emissive) m.emissiveIntensity = n ? 0.04 : 0.34;      // sheers glow with daylight behind them
    for (const m of this.emissive) m.emissiveIntensity = /^Light_Panel/.test(m.name) ? (n ? 2.2 : 1.5) : n ? (/Onyx|Halo|Paper/.test(m.name) ? 0.55 : /Wash/.test(m.name) ? 0.7 : /Diffuser/.test(m.name) ? 1.1 : 2.4) : /^LED/.test(m.name) ? 0.7 : /^(Light|Lamp|Downlight)/.test(m.name) ? 0.5 : 0.3;   // by day the strips read as a soft line, not a glare
    this.glow.color.set(0xffe2be).multiplyScalar(n ? 1.3 : 0.6);
    this.renderer.toneMappingExposure = n ? 1.25 : 1.0;
    this.renderer.shadowMap.needsUpdate = true;
    this._buildLabels();
    this.aoDone = false;
    this.invalidate();
  }

  // ---------------------------------------------------------------- labels
  private _buildLabels(): void {
    this.labelsEl.innerHTML = ''; this.labelEls = [];
    if (!this.opts.lab || !this.plan) return;
    const add = (text: string, cls: string, p: THREE.Vector3) => {
      const e = document.createElement('div'); e.className = cls; e.textContent = text;
      this.labelsEl.appendChild(e); this.labelEls.push([e, p]);
    };
    for (const [t, x, y] of this.plan.labels) add(t, 'lbl', new THREE.Vector3(x, 150, y));
    for (const [a, b, t] of this.plan.dims) add(t + ' mm', 'lbl dim', new THREE.Vector3((a[0] + b[0]) / 2, 80, (a[1] + b[1]) / 2));
  }
  private _placeLabels(): void {
    const w = this.container.clientWidth, h = this.container.clientHeight, p = new THREE.Vector3();
    for (const [e, pos] of this.labelEls) {
      p.copy(pos).project(this.camera);
      const vis = p.z < 1 && Math.abs(p.x) < 1.1 && Math.abs(p.y) < 1.1;
      e.style.display = vis ? '' : 'none';
      if (vis) { e.style.left = ((p.x + 1) / 2 * w) + 'px'; e.style.top = ((1 - p.y) / 2 * h) + 'px'; }
    }
  }

  // ---------------------------------------------------------------- camera
  private _fovFor(view: View): number {
    const aspect = this.container.clientWidth / Math.max(1, this.container.clientHeight);
    let vf = Math.min(view.fov * 0.78, 78);
    if (aspect < 1.2) {   // portrait screens, and the square left above a phone's half-height panel: keep the horizontal field of view
      const hf = Math.min(view.fov, 95) * Math.PI / 180;
      vf = Math.min(100, 2 * Math.atan(Math.tan(hf / 2) / aspect) * 180 / Math.PI);
    }
    return vf;
  }

  /** The network points and equipment of the set-up chosen. */
  networkPoints(): PowerPoint[] { return (this.plan?.network?.points || []).filter((p) => p.sets?.includes(this.opts.wifi)); }

  /** Stand in front of a socket of the power plan, or a point of the network plan. */
  goToPower(id: string): void {
    const p = [...(this.plan?.power?.points || []), ...this.networkPoints()].find((x) => x.id === id); if (!p) return;
    const v = this.power.viewOf(p); this.showView({ name: p.what, eye: v.eye, target: v.target, fov: 78, tag: '', mode: null }); this.peek = !!p.peek;
  }
  private peek = false;

  /** Move the camera to a scene. Plan views look straight down from high above. */
  showView(view: View, { instant = false }: { instant?: boolean } = {}): void {
    if (this.walk?.active) this.walk.exit();
    this.viewTag = view.tag || ''; this.peek = false;
    const eye = new THREE.Vector3(view.eye[0], view.eye[2], view.eye[1]);
    const target = new THREE.Vector3(view.target[0], view.target[2], view.target[1]);
    if (view.tag === 'plan') eye.set(view.target[0], 80000, view.target[1] + 1);
    this.camera.up.set(0, 1, 0);
    this.currentView = view;
    this.nav.flyTo(eye, target, this._fovFor(view), instant ? 0 : 900, () => {
      this.nav.controls.update();
      // walk-around scenes start in look mode, overviews in orbit mode
      const keepTape = this.nav.tool === 'tape';   // stay in tape-measure mode when stepping through scenes
      this.nav.setTool(keepTape ? 'tape' : view.eye[2] < 5000 && view.tag !== 'plan' ? 'look' : 'orbit', true);
      this.applyVisibility();
    });
    this.applyVisibility();
  }

  setTool(tool: Tool): void { this.nav.setTool(tool); }

  // ---------------------------------------------------------------- street view: stand where the person is dropped
  private standMarker: THREE.Mesh | null = null;
  private _ray = new THREE.Raycaster();

  /** Floor point (plan mm) under a screen point, inside the flat. */
  private _floorAt(cx: number, cy: number): THREE.Vector3 | null {
    const r = this.renderer.domElement.getBoundingClientRect();
    if (cx < r.left || cx > r.right || cy < r.top || cy > r.bottom) return null;
    const ndc = new THREE.Vector2(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1);
    this._ray.setFromCamera(ndc, this.camera);
    const p = new THREE.Vector3();
    if (!this._ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), p)) return null;
    const inFlat = p.x >= 0 && p.x <= 14600 && p.z >= 0 && p.z <= 9550, outside = (p.x > -26000 && p.x < 16000 && p.z > 9550 && p.z < 11100) || (p.x > -2950 && p.x < 0 && p.z > 1550 && p.z <= 9550);
    if (!inFlat && !(outside && this.outdoors.group.visible)) return null;      // the flat, its corridor and the lift lobby
    return p;
  }

  private _solid(): THREE.Object3D[] {
    const skip = new Set(['Ceiling', 'False_Ceiling', 'Ceiling_Wood', 'Lighting', 'Floor', 'Curtains', 'Decor', 'Power_Points', 'Aircon_Trunking', 'Beams_Highlight', 'Structural_Highlight']);
    return Object.entries(this.layers).filter(([n, g]) => g.visible && !skip.has(n)).map(([, g]) => g);
  }

  /** Clear floor near p (nothing standing there between knee and head height): the nearest spot within 900 mm. */
  private _standSpot(p: THREE.Vector3, objs: THREE.Object3D[]): THREE.Vector3 {
    const down = new THREE.Vector3(0, -1, 0);
    for (let r = 0; r <= 900; r += 150) {
      const n = r === 0 ? 1 : Math.round((2 * Math.PI * r) / 150);
      for (let k = 0; k < n; k++) {
        const a = (2 * Math.PI * k) / n, q = new THREE.Vector3(p.x + r * Math.cos(a), 1750, p.z + r * Math.sin(a));
        this._ray.set(q, down); this._ray.far = 1750;
        const hit = this._ray.intersectObjects(objs, true)[0];
        if (!hit || hit.point.y < 250) { q.y = 0; return q; }
      }
    }
    return p.clone();
  }

  /** Show where the person would stand (a ring on the floor), or hide it (null). */
  previewStand(cx: number | null, cy: number | null): void {
    const p = cx == null || cy == null ? null : this._floorAt(cx, cy);
    if (!this.standMarker) {
      this.standMarker = new THREE.Mesh(new THREE.RingGeometry(170, 230, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x0b6670, transparent: true, opacity: 0.85, depthTest: false }));
      this.standMarker.renderOrder = 10; this.scene.add(this.standMarker);
    }
    this.standMarker.visible = !!p;
    if (p) this.standMarker.position.set(p.x, 15, p.z);
    this.invalidate();
  }

  /** Street view: stand at eye height where the person was dropped, facing the longest open view. Returns false if off the flat. */
  standAt(cx: number, cy: number): boolean {
    this.previewStand(null, null);
    const p = this._floorAt(cx, cy); if (!p || !this.plan) return false;
    const objs = this._solid(), spot = this._standSpot(p, objs);
    let best = 0, dir = new THREE.Vector3(0, 0, -1);
    for (let k = 0; k < 24; k++) {
      const a = (2 * Math.PI * k) / 24, d = new THREE.Vector3(Math.cos(a), 0, Math.sin(a));
      this._ray.set(new THREE.Vector3(spot.x, 1500, spot.z), d); this._ray.far = 20000;
      const hit = this._ray.intersectObjects(objs, true)[0], dist = hit ? hit.distance : 20000;
      if (dist > best) { best = dist; dir = d; }
    }
    this._ray.far = Infinity;
    const t = spot.clone().addScaledVector(dir, Math.min(best, 3000));
    this.showView({ name: 'Street view', eye: [spot.x, spot.z, 1600], target: [t.x, t.z, 1350], fov: 80, tag: '', mode: null });
    return true;
  }
  /** Remove all tape measurements. */
  clearMeasurements(): void { this.tape.clear(); }
  zoomExtents(): void { this.nav.zoomExtents(new THREE.Box3().setFromObject(this.root)); this.applyVisibility(); }

  resize(): void {
    const w = this.container.clientWidth, h = this.container.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    if (this.currentView) this.camera.fov = this._fovFor(this.currentView);
    this.camera.updateProjectionMatrix();
    if (this.composer) { this.finalRatio = this.renderer.getPixelRatio(); this.composer.setPixelRatio(this.finalRatio); this.composer.setSize(w, h); }
    if (this.moveComposer) { this.moveComposer.setPixelRatio(this.renderer.getPixelRatio()); this.moveComposer.setSize(w, h); }
    this.aoDone = false; this.invalidate();
    // changing the size clears the picture: draw at once, so that opening the panel doesn't flash
    if (this.plan && !this.photo && !this.baking && !this.walk?.active) { this._updateClipping(); if (this._live()) this._renderFinal(); else this._renderMoving(); this.hot?.place(); }
  }

  // ---------------------------------------------------------------- screenshots
  /** Copy the canvas into a 2D canvas; reports whether the frame looks blank (all one colour). */
  private _grab(): { canvas: HTMLCanvasElement; blank: boolean } {
    const src = this.renderer.domElement;
    const cv = document.createElement('canvas'); cv.width = src.width; cv.height = src.height;
    const cx = cv.getContext('2d')!;
    cx.fillStyle = '#eae6df'; cx.fillRect(0, 0, cv.width, cv.height); cx.drawImage(src, 0, 0);
    const d = cx.getImageData(0, 0, cv.width, cv.height).data;
    const step = Math.max(4, Math.floor(d.length / 4 / 400)) * 4;
    let lo = 765, hi = 0;
    for (let i = 0; i < d.length; i += step) { const v = d[i] + d[i + 1] + d[i + 2]; lo = Math.min(lo, v); hi = Math.max(hi, v); }
    return { canvas: cv, blank: hi - lo < 12 };
  }

  /** Screenshot of the current view as a data URL ('image/png' or 'image/jpeg'). */
  /** The picture on screen right now, synchronously (for saving straight from a tap). */
  grabNow(type: 'image/png' | 'image/jpeg' = 'image/jpeg'): string {
    if (!this.photo) this._renderFinal();
    const shot = this._grab();
    return type === 'image/jpeg' ? shot.canvas.toDataURL('image/jpeg', 0.92) : shot.canvas.toDataURL('image/png');
  }

  async capture(type: 'image/png' | 'image/jpeg' = 'image/png'): Promise<string> {
    const nextFrame = (): Promise<void> => new Promise((r) => requestAnimationFrame(() => r()));
    let shot = this._grab();
    for (let attempt = 0; attempt < 4; attempt++) {
      if (!this.photo) this._renderFinal(); shot = this._grab(); if (!shot.blank) break;   // Chrome / Firefox
      this.invalidate(); await nextFrame(); await nextFrame(); shot = this._grab(); if (!shot.blank) break;   // Safari
    }
    return type === 'image/jpeg' ? shot.canvas.toDataURL('image/jpeg', 0.92) : shot.canvas.toDataURL('image/png');
  }

  dispose(): void {
    this.stopPhoto();
    this.renderer.setAnimationLoop(null);
    document.removeEventListener('visibilitychange', this._onVisible);
    this.tape.dispose(); this.nav.dispose(); this._clearModel(); this.renderer.dispose(); this.renderer.domElement.remove();
  }
}

/** Depth priority for faces that coincide exactly: 0 shell (walls, floor, ceiling) … 3 details (doors, windows, trims).
 *  Higher wins, so a door frame flush with a wall or a trim flush with a cabinet never flickers. */
function depthRank(layer: string, mat: string): number {
  if (layer === 'Walls_and_Beams' || layer === 'Ceiling' || layer === 'Structural_Highlight' || layer === 'Beams_Highlight') return 0;
  if (layer === 'Floor') return /Homogeneous|Concrete|Vinyl_Greige_Seamless$/.test(mat) ? 0 : 1;
  if (layer === 'Partitions' || layer === 'False_Ceiling' || layer === 'Ceiling_Wood' || layer === 'Toilet_Pipe_Boxups') return 1;
  if (layer === 'Doors' || layer === 'Windows' || layer === 'Lighting' || layer === 'Power_Points' || layer === 'LED_Strips') return 3;
  if (/Gold|Steel|Chrome|Brass|LED|Cove|Mirror|Art_|Handle|Shadow_Gap|Cushion|Linen|Diffuser|Grille|Trim|Reveal/.test(mat)) return 3;
  return 2;
}
