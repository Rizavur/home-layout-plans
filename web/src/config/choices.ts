// Everything that can be chosen for a plan's design, as one list for the panel: the plan's own layout options
// (kitchen, laundry, beds ...) and the finishes shared by all plans (theme, water heater, shower screen ...).
import { THEMES, CEILINGS, HEATERS, KITCHEN_DOORS, CORRIDORS, SHOWERS } from './data';
import type { PlanData, View } from '../types';

/** The finishes shared by every plan: choice -> chosen key. */
export interface Finishes { theme: string; ceiling: string; heater: string; corridor: string; shower: string; kdoor: string }
export const OWN_FINISHES: Finishes = { theme: 'lux', ceiling: 'wave', heater: 'gas', corridor: 'plain', shower: 'reeded', kdoor: '' };

export const AREAS = ['Whole flat', 'Kitchen and yard', 'Living and dining', 'Bedrooms', 'Bathrooms'] as const;
export type Area = (typeof AREAS)[number];

export interface ChoiceOption {
  key: string;
  name: string;
  note?: string;
  /** three swatch colours */
  sw?: [string, string, string];
  /** scene that shows this option (-1: none) */
  scene: number;
}
export interface Choice {
  id: string;
  label: string;
  area: Area;
  options: ChoiceOption[];
  /** chosen option; null when the choice has no effect right now ('idle' says why) */
  value: string | null;
  idle?: string;
  /** the plan's own option */
  own: string;
  /** layout option: which of the plan's groups */
  group?: number;
  /** can be seen from above, so choosing it leaves the overview and the plan view alone */
  above?: boolean;
}

/** Layout groups: where they sit in the panel, a clearer name, and the scene for options without a scene of their own. */
const GROUPS: Record<string, { area: Area; label?: string; scene?: RegExp; eyeLevel?: boolean }> = {
  'HDB optional items': { area: 'Whole flat', eyeLevel: true },
  'Kitchen': { area: 'Kitchen and yard' },
  'Kitchen front': { area: 'Kitchen and yard', scene: /^Dining – kitchen front$/, eyeLevel: true },
  'Washer & dryer': { area: 'Kitchen and yard', label: 'Washer and dryer', eyeLevel: true },
  'Service yard': { area: 'Kitchen and yard', label: 'Helper’s mattress' },
  'Study room and bedroom 3': { area: 'Living and dining' },
  'Dining': { area: 'Living and dining', label: 'Dining table', scene: /^Dining – .*table/ },
  'Bedroom 2': { area: 'Bedrooms', scene: /^Bedroom 2 – kids bed/ },
  'Bedroom 3': { area: 'Bedrooms', scene: /^Bedroom 3 – queen bed/ },
  'Master bedroom corner': { area: 'Bedrooms' },
  'Bedroom windows': { area: 'Bedrooms', scene: /^Master – from the bedside/, eyeLevel: true },
};

/** Order within an area; the rest follow as they come. */
const ORDER = ['theme', 'g:Kitchen', 'g:Kitchen front', 'kdoor', 'g:Washer & dryer', 'heater', 'g:Service yard'];

/** Short name and note for the longer option labels in the plan files. */
const SHORT: Record<string, [string, string?]> = {
  'Not taken – cement floors, no room doors, basins or showers (this flat)': ['Not taken (this flat)', 'Cement floors, no room doors, basins or showers'],
  'Taken – as in the HDB tour flat': ['Taken', 'As in the HDB tour flat'],
  'Closed kitchen': ['Closed kitchen', 'Needs a new wall'],
  'Arched white frames, as in the reference': ['Arched white frames'],
  'Plain laminate, no arches': ['Plain laminate', 'No arches'],
  'Stacked by the yard door, away from the pipes': ['Stacked by the yard door', 'Away from the pipes'],
  'Dryer under the counter, washer by the pipes': ['Apart', 'Dryer under the counter, washer by the pipes'],
  'Day – helper mattress folded under the counter': ['Folded away', 'Under the counter by day'],
  'Night – helper mattress laid out': ['Laid out for the night'],
  'Study room with 2 desks · bedroom 3 queen bed': ['Study with 2 desks', 'Queen bed in bedroom 3'],
  'Study as a single bedroom · bedroom 3 as study': ['Study as a single bedroom', 'Desks in bedroom 3'],
  'Haven 3-seater sofa bed': ['Sofa bed', 'Haven 3-seater'],
  'Sofa bed pulled out for a guest': ['Sofa bed, pulled out', 'For a guest'],
  'Curtains to the floor, under the beam': ['Curtains to the floor', 'Hung under the beam'],
  'Ledge cabinets, curtains from the ceiling over them': ['Ledge cabinets, long curtains', 'From the ceiling, over the cabinets'],
  'Ledge cabinets, short curtains under the beam': ['Ledge cabinets, short curtains', 'Hung under the beam'],
  'Ledge cabinets, roller blinds under the beam': ['Ledge cabinets, roller blinds', 'Fixed under the beam'],
};

/** Does a scene belong to the layout chosen now? Scenes without options of their own always do. */
export function fitsLayout(view: View, sel: number[] | undefined): boolean {
  return !view.sel || !sel || Object.entries(view.sel).every(([g, o]) => sel[+g] === o);
}

/** Every choice of a plan, with what is chosen now. */
export function designChoices(plan: PlanData, mode: string, f: Finishes, ownSel: number[]): Choice[] {
  const out: Choice[] = [], has = (layer: string) => plan.chunks.some((c) => c.layer === layer);
  const sel = plan.modes[mode]?.sel, named = (re: RegExp | string) => plan.views.findIndex((v) => (typeof re === 'string' ? v.name === re : re.test(v.name)));
  const shared = (id: keyof Finishes, label: string, area: Area, all: Record<string, { name: string; note?: string; view?: string; sw?: [string, string, string] }>, scene?: string) => {
    out.push({ id, label, area, value: f[id], own: OWN_FINISHES[id],
      options: Object.entries(all).map(([key, o]) => ({ key, name: o.name, note: o.note, sw: o.sw, scene: o.view || scene ? named(o.view || scene!) : -1 })) });
  };

  shared('theme', 'Theme', 'Whole flat', THEMES);
  (plan.groups || []).forEach((g, gi) => {
    if (g.options.length < 2) return;
    const info = GROUPS[g.label] || { area: 'Whole flat' as Area };
    out.push({ id: 'g:' + g.label, label: info.label || g.label, area: info.area, group: gi, above: !info.eyeLevel, value: String(sel?.[gi] ?? 0), own: String(ownSel[gi] ?? 0),
      options: g.options.map((o, oi) => {
        const target = [...(sel || ownSel)]; target[gi] = oi;
        const mine = plan.views.map((v, i) => ({ v, i })).filter(({ v }) => v.sel?.[gi] === oi && fitsLayout(v, target)).sort((a, b) => Object.keys(a.v.sel!).length - Object.keys(b.v.sel!).length || a.i - b.i);
        const [name, note] = SHORT[o.label] || [o.label];
        return { key: String(oi), name, note, scene: mine[0]?.i ?? (info.scene ? plan.views.findIndex((v) => info.scene!.test(v.name) && fitsLayout(v, target)) : -1) };
      }) });
  });
  if (plan.kdoors?.length) {
    const open = !plan.modes[mode]?.hide.includes('Kitchen_Open'), mine = plan.kdoors.includes(f.kdoor) ? f.kdoor : plan.kdoors[0];
    out.push({ id: 'kdoor', label: 'Kitchen doors', area: 'Kitchen and yard', value: open ? mine : null, idle: 'With the open kitchen only', own: plan.kdoors[0],
      options: plan.kdoors.map((k) => ({ key: k, name: KITCHEN_DOORS[k].name, note: KITCHEN_DOORS[k].note, scene: named('Open kitchen – glass closed') })) });
  }
  if (has('Yard_Heater')) shared('heater', 'Water heater', 'Kitchen and yard', HEATERS);
  if (plan.ceils?.length) {
    const all = Object.fromEntries(Object.entries(CEILINGS).filter(([k]) => k === 'wave' || plan.ceils!.includes(k)).map(([k, name]) => [k, { name }]));
    shared('ceiling', 'Living room ceiling', 'Living and dining', all, plan.views.find((v) => /^(Living|Dining) – .*ceiling/.test(v.name))?.name);
  }
  if (has('Corridor_Star_Panel')) shared('corridor', 'Corridor ceiling', 'Bedrooms', CORRIDORS, 'Hall – bedroom corridor');
  if (has('Shower_Screen_Reeded')) shared('shower', 'Master shower screen', 'Bathrooms', SHOWERS, 'Ensuite');
  const rank = (c: Choice) => AREAS.indexOf(c.area) * 100 + (ORDER.indexOf(c.id) + 1 || 50);
  return out.map((c, i) => ({ c, i })).sort((a, b) => rank(a.c) - rank(b.c) || a.i - b.i).map(({ c }) => c);
}

// ---------------------------------------------------------------- layout options remembered per plan
// Kept by label and only where they differ from the plan's own, so a plan's new default still comes through.
const KEY = (plan: string) => 'layout.' + plan;

export function savedLayout(planKey: string, plan: PlanData, ownSel: number[]): number[] {
  const sel = [...ownSel];
  try {
    const kept = JSON.parse(localStorage.getItem(KEY(planKey)) || '{}') as Record<string, string>;
    plan.groups?.forEach((g, i) => { const o = g.options.findIndex((x) => x.label === kept[g.label]); if (o >= 0) sel[i] = o; });
  } catch { /* storage unavailable */ }
  return sel;
}

export function saveLayout(planKey: string, plan: PlanData, sel: number[], ownSel: number[]): void {
  const kept: Record<string, string> = {};
  plan.groups?.forEach((g, i) => { if (sel[i] !== ownSel[i]) kept[g.label] = g.options[sel[i]].label; });
  try { if (Object.keys(kept).length) localStorage.setItem(KEY(planKey), JSON.stringify(kept)); else localStorage.removeItem(KEY(planKey)); } catch { /* ignore */ }
}
