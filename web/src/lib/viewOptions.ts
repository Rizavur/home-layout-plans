// What a scene switches on or off when you open it.
//   night scenes   -> night mood on (other scenes keep what was asked for in the panel)
//   services view -> aircon trunking on; the power view -> sockets on; the network view -> network points on
//   some scenes    -> a particular layout option (e.g. open kitchen, wall bed down)
import { fitsLayout } from '../config/choices';
import { roomOf } from '../config/rooms';
import type { Mode, ModeGroup, View, ViewOptions } from '../types';

/** The mode key for a choice in every group. */
export function modeKey(groups: ModeGroup[], sel: number[]): string {
  return groups.map((g, i) => g.options[sel[i]]?.part ?? '').join('');
}

/** The mode with one group's option changed (the others kept). */
export function withOption(groups: ModeGroup[], modes: Record<string, Mode>, current: string, group: number, option: number): string {
  const sel = [...(modes[current]?.sel || groups.map(() => 0))];
  sel[group] = option;
  const k = modeKey(groups, sel);
  return modes[k] ? k : current;
}

export function optionsForView(view: View, current: ViewOptions, modes: Record<string, Mode>, groups?: ModeGroup[] | null): ViewOptions {
  const next: ViewOptions = { ...current, night: current.night || view.tag === 'night' };
  if (view.sel && groups && modes[current.mode]?.sel) {
    // only the groups this scene is about change: an open kitchen view keeps the sofa bed you picked
    const sel = [...modes[current.mode].sel!];
    for (const [g, o] of Object.entries(view.sel)) sel[+g] = o;
    const k = modeKey(groups, sel);
    if (modes[k]) next.mode = k;
  } else if (view.mode && modes[view.mode]) next.mode = view.mode;
  if (view.tag === 'network') { next.net = true; next.pwr = false; }
  if (view.tag === 'power') { next.pwr = true; next.net = false; }
  if (view.tag === 'services') next.ac = true;
  if (view.openings) {
    const open = new Set(next.open || []);
    for (const [k, on] of Object.entries(view.openings)) { if (on) open.add(k); else open.delete(k); }
    next.open = [...open];
  }
  return next;
}

/** Index of the scene to open first: a scene number, a named scene (or the same room, if the plan has no such scene), or the plan view. */
export interface StartAt { viewName?: string; viewIndex?: number | null }

export function startView(views: View[], { viewName, viewIndex }: StartAt = {}, sel?: number[]): number {
  if (viewIndex != null && views[viewIndex]) return viewIndex;
  if (viewName) {
    const j = views.findIndex((v) => v.name === viewName); if (j >= 0) return j;
    const room = roomOf(viewName), k = views.findIndex((v) => roomOf(v.name) === room && fitsLayout(v, sel)); if (k >= 0) return k;
  }
  return Math.max(0, views.findIndex((v) => v.tag === 'plan'));
}
