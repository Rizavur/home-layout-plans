// Shapes of the data the Python pipeline writes (data/plan_<key>.json, plans.json, themes.json).

/** [x, y, z] in millimetres, plan coordinates (x east, y south, z up). */
export type Vec3 = [number, number, number];
/** [x, y] in millimetres, plan coordinates. */
export type Vec2 = [number, number];

export type ViewTag = '' | 'top' | 'plan' | 'services' | 'night';

/** A saved camera position ("scene"). */
export interface View {
  name: string;
  eye: Vec3;
  target: Vec3;
  fov: number;
  tag: ViewTag;
  /** layout option the scene switches to, e.g. 'open' kitchen */
  mode: string | null;
  /** the option groups the scene sets (group index -> option index); the others stay as they are */
  sel?: Record<string, number>;
  /** openings the scene opens (true) or shuts (false), e.g. the kitchen glass shut for cooking */
  openings?: Record<string, boolean>;
}

/** A layout option (e.g. "Open kitchen – glass folded away"): which model layers it hides. */
export interface Mode { label: string; hide: string[]; /** option index in each group */ sel?: number[] }

/** Layout options that mix and match: one choice per group; the chosen parts joined make the mode key. */
export interface ModeGroup { label: string; options: { part: string; label: string }[] }

/** Material: colour [r, g, b] 0–255, opacity a 0–1, e = glows. */
export interface Material { c: Vec3; a: number; e?: boolean | number }

/** A batch of triangles of one material on one layer. */
export interface Chunk {
  layer: string;
  mat: string;
  /** base64 of little-endian int16 positions (x, z, y per vertex) */
  b64: string;
  n?: number;
  /** 0 = always shown, 1 = default furniture (swapped per style), 2 = default false ceiling (swapped per design) */
  v?: 0 | 1 | 2;
  /** door leaf: index into PlanData.doors (the piece turns about that door's hinge) */
  door?: number;
}

/** An openable door leaf: hinge point (plan mm) and the angle it turns to when open (radians about the vertical). */
export interface Door {
  name: string; p: Vec2; a: number;
  /** bi-fold second leaf: carried by this leaf's free end */ parent?: number;
  /** 'window' (casement or top-hung), 'door', or 'curtain' (a curtain half or a roller blind) */ kind?: 'door' | 'window' | 'curtain';
  /** curtain / blind: squeezed to this scale when open (gathered to its pivot end, or rolled up); sqax 'z' = a blind */ squash?: number; sqax?: 'z';
  /** room a window belongs to (its panes open together) */ room?: string;
  /** 'x': turns about a level hinge along x at height h (top-hung window); default: about a vertical hinge */ ax?: 'x'; h?: number;
  /** sliding door: how far it travels (plan mm) when fully open */ slide?: Vec2;
  /** the leaf this one hangs from, in a folding chain (-1: its own fixed hinge); default: the parent */ link?: number;
  /** layer the leaf is drawn on: the switch is hidden when the layout hides it */ layer?: string;
}

/** What the page offers to open: one switch per door, one per room's windows. */
export interface Opening { key: string; label: string; kind: 'door' | 'window' | 'curtain' }

/** Doors and windows of a plan, grouped into switches (a bi-fold's leaves, a room's window panes together). */
export function openingsOf(doors: Door[] | undefined, hidden?: string[]): Opening[] {
  const out: Opening[] = []; const seen = new Set<string>();
  for (const d of doors || []) {
    if (d.parent != null || (d.layer && hidden?.includes(d.layer))) continue;
    const kind = d.kind === 'window' ? 'window' : d.kind === 'curtain' ? 'curtain' : 'door';
    const key = (kind === 'window' ? 'w:' : kind === 'curtain' ? 'c:' : 'd:') + (kind === 'window' ? d.room || d.name : d.name);
    if (seen.has(key)) continue; seen.add(key);
    out.push({ key, kind, label: kind === 'window' ? d.room || d.name : d.name });
  }
  return out;
}

/** The switch a door leaf or window pane answers to. */
export function openingKey(doors: Door[], i: number): string {
  const d = doors[i]; const top = d.parent != null ? doors[d.parent] : d;
  return top.kind === 'window' ? 'w:' + (top.room || top.name) : top.kind === 'curtain' ? 'c:' + top.name : 'd:' + top.name;
}

/** Is leaf i open? Its switch says so, unless this one leaf was clicked the other way ('p:<i>'). */
export function leafOpen(doors: Door[], open: Set<string>, i: number): boolean {
  return open.has(openingKey(doors, i)) !== open.has('p:' + (doors[i].kind === 'window' ? i : doors[i].parent ?? i));
}

/** Click on leaf i: a window pane opens by itself (single), anything else works its whole switch. */
export function toggleLeaf(doors: Door[], open: string[], i: number, single: boolean): string[] {
  const now = new Set(open), key = openingKey(doors, i), was = leafOpen(doors, now, i);
  if (single && doors[i].kind === 'window') { const k = 'p:' + i; if (now.has(k)) now.delete(k); else now.add(k); return [...now]; }
  doors.forEach((_, j) => { if (openingKey(doors, j) === key) now.delete('p:' + j); });
  if (was) now.delete(key); else now.add(key);
  return [...now];
}

/** Drop single-pane clicks whose switch was worked in the panel. */
export function settleLeaves(doors: Door[] | undefined, before: string[], after: string[]): string[] {
  const a = new Set(before), b = new Set(after);
  return after.filter((k) => !k.startsWith('p:') || !doors?.[+k.slice(2)] || a.has(openingKey(doors, +k.slice(2))) === b.has(openingKey(doors, +k.slice(2))));
}

export interface PlanData {
  chunks: Chunk[];
  mats: Record<string, Material>;
  views: View[];
  modes: Record<string, Mode>;
  groups?: ModeGroup[] | null;
  modeLabel?: string;
  /** finishes of the kitchen's folding front (KITCHEN_DOORS keys), the plan's own first */
  kdoors?: string[] | null;
  /** room names: [text, x, y] */
  labels: [string, number, number][];
  /** dimension lines: [start, end, text] */
  dims: [Vec2, Vec2, string][];
  info: string;
  /** furniture styles available for this plan, besides the default */
  families?: string[];
  /** false-ceiling designs available for this plan, besides the default */
  ceils?: string[];
  /** 360° walk points: [name, x, y] */
  pano?: [string, number, number][];
  /** openable doors (leaves are chunks with a door index) */
  doors?: Door[];
}

/** Variant file (furniture style or ceiling design): only the swapped pieces. */
export interface VariantData { chunks: Chunk[]; mats: Record<string, Material> }

export interface PlanSummary { key: string; short: string; title: string; bullets: string[]; /** optional card background tint on the home page */ tint?: 'red' | 'green';
  /** estimated cost in S$ (renovation, furniture & appliances, total, optional extras) */
  cost?: { reno: number; items: number; furniture: number; appliances: number; total: number; optional: number } }

export interface Theme {
  name: string;
  /** three swatch colours shown on the button */
  sw: [string, string, string];
  /** furniture style this theme uses */
  fam: string;
  /** material name -> colour override */
  m: Record<string, Vec3>;
}

/** What the viewer shows. */
export interface ViewOptions {
  mode: string;
  /** false ceiling and lights */
  fc: boolean;
  /** room names and dimensions */
  lab: boolean;
  /** power points */
  pwr: boolean;
  /** aircon trunking */
  ac: boolean;
  /** curtains */
  cur: boolean;
  /** night mood */
  night: boolean;
  /** timber slats lining the false-ceiling recesses */
  wood: boolean;
  /** doors and windows that are open: Opening keys ('d:Bedroom 3', 'w:Master bedroom', ...) */
  open: string[];
}

export type Tool = 'look' | 'orbit' | 'pan' | 'zoom' | 'tape';
export type Lighting = 'day' | 'golden' | 'night';
