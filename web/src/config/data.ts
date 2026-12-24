// Data produced by the Python pipeline (pipeline/build.py) and bundled into the app.
import plans from '../../../data/plans.json';
import themes from '../../../data/themes.json';
import type { PlanSummary, Theme } from '../types';

/** Plans shown on the home page: [{ key, short, title, bullets }] */
export const PLANS = plans as PlanSummary[];

/** Interior themes: { key: { name, sw: [3 swatch colours], fam: furniture family, m: { material: [r, g, b] } } } */
export const THEMES = themes as unknown as Record<string, Theme>;

/** False ceilings: each plan has its own design ('wave' is only the stored key); a plain flat one can be shown instead. */
export const CEILINGS: Record<string, string> = { wave: 'This plan’s design', plain: 'Plain and flat' };

/** Water heaters: which layers each choice shows (the _North ones belong to the layout with the washer by the yard door). */
export const HEATERS: Record<string, { name: string; note: string; layers: string[]; /** scene that shows it */ view?: string }> = {
  gas: { name: 'Gas heater', note: 'In the yard', layers: ['Yard_Heater', 'Yard_Heater_North'], view: 'Service yard – water heater' },
  tank: { name: 'Electric tank, in view', note: '40 litres, above the common toilet, on the pipes HDB left there', layers: ['Bath_Tank'], view: 'Common bathroom – toilet corner' },
  cabinet: { name: 'Electric tank in a cabinet', note: '40 litres, behind doors above the common toilet', layers: ['Bath_Tank_Cabinet'], view: 'Common bathroom – toilet corner' },
  ceiling: { name: 'Electric tank above the ceiling', note: '30 litres slim, over a flush ceiling in the common toilet', layers: ['Bath_Tank_Ceiling'], view: 'Common bathroom – toilet corner' },
  vanity: { name: 'Two small tanks in the vanities', note: '15 litres in each toilet, nothing in view', layers: [] },
  yard: { name: 'Electric tank in the yard', note: '40 litres, needs new pipes to the bathrooms', layers: ['Yard_Tank', 'Yard_Tank_North'], view: 'Service yard – water heater' },
  instant: { name: 'Two instant heaters', note: 'One in each shower, nothing in the yard', layers: ['Heater_Instant'], view: 'Common bathroom – shower' },
};

/** Screen of the master shower: the layer each choice shows. */
export const SHOWERS: Record<string, { name: string; note: string; layer: string }> = {
  reeded: { name: 'Reeded glass', note: 'Hides water spots', layer: 'Shower_Screen_Reeded' },
  low: { name: 'Low tiled wall, reeded glass above', note: 'Half the glass to wipe', layer: 'Shower_Screen_Low_Wall' },
  clear: { name: 'Clear glass', note: 'Shows every drop', layer: 'Shower_Screen_Clear' },
};

/** Ceiling of the corridor to the bedrooms. */
export const CORRIDORS: Record<string, { name: string; note: string }> = {
  plain: { name: 'Plain ceiling', note: 'One round light' },
  star: { name: 'Star screen light box', note: 'Cut-out panel, lit from above' },
};

/** Finishes of the open kitchen's folding front: layers 'Kitchen_Glass_Closed_<layer>' (the leaves) and 'Kitchen_Glass_Head_<layer>'
 *  (track and fixed parts). A plan lists the ones it has, its own default first. */
export const KITCHEN_DOORS: Record<string, { name: string; note: string; layer: string }> = {
  black: { name: 'Black glass', note: 'Opaque, slim black frames', layer: 'Black' },
  white: { name: 'White glass', note: 'Opaque, slim black frames', layer: 'White' },
  slat: { name: 'Oak slats', note: 'Shuts into one slatted wall', layer: 'Slat' },
  arch: { name: 'White arches', note: 'Clear glass, one arch per pair', layer: 'Arch' },
  brass: { name: 'Brass and reeded glass', note: 'Lets light through, hides the mess', layer: 'Brass' },
  grid: { name: 'White grid', note: 'Fixed arched window above', layer: 'Grid' },
};

/** Where plan data and previews live, relative to the page. */
export const planUrl = (file: string): string => `data/plan_${file}.json?v=${__BUILD__}`;
export const previewUrl = (key: string): string => `prev/plan_${key}.jpg?v=${__BUILD__}`;

/** Narrow screens (phones, small tablets in portrait) get the slide-over panel. */
export const isNarrow = (): boolean => window.innerWidth <= 860;
