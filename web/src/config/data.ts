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
export const HEATERS: Record<string, { name: string; note: string; layers: string[] }> = {
  gas: { name: 'Gas heater', note: 'In the yard', layers: ['Yard_Heater', 'Yard_Heater_North'] },
  tank: { name: 'Electric tank in the common bathroom', note: '40 litres, above the toilet, on the pipes HDB left there', layers: ['Bath_Tank'] },
  yard: { name: 'Electric tank in the yard', note: '40 litres, needs new pipes to the bathrooms', layers: ['Yard_Tank', 'Yard_Tank_North'] },
  instant: { name: 'Two instant heaters', note: 'One in each shower, nothing in the yard', layers: ['Heater_Instant'] },
};

/** Where plan data and previews live, relative to the page. */
export const planUrl = (file: string): string => `data/plan_${file}.json?v=${__BUILD__}`;
export const previewUrl = (key: string): string => `prev/plan_${key}.jpg?v=${__BUILD__}`;

/** Narrow screens (phones, small tablets in portrait) get the slide-over panel. */
export const isNarrow = (): boolean => window.innerWidth <= 860;
