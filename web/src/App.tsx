// The whole app: home page + 3D viewer. State lives here; the 3D engine (engine/Viewer.js) does the drawing.
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Viewer } from './engine/Viewer';
import { PLANS, THEMES, CEILINGS, HEATERS, KITCHEN_DOORS, CORRIDORS, SHOWERS, isNarrow } from './config/data';
import { groupViews, roomOf, shortName } from './config/rooms';
import { OWN_FINISHES, designChoices, fitsLayout, saveLayout, savedLayout } from './config/choices';
import type { Choice, Finishes } from './config/choices';
import { buildPrompt } from './config/prompts';
import { modeKey, optionsForView, startView, withOption } from './lib/viewOptions';
import { exportAllScenes } from './lib/exportScenes';
import { slug } from './lib/zip';
import { useStoredState } from './lib/useStoredState';
import Landing from './components/Landing';
import TopBar from './components/TopBar';
import Stepper from './components/Stepper';
import Toolbar, { ToolHint } from './components/Toolbar';
import PhotoBar from './components/PhotoBar';
import WalkBar from './components/WalkBar';
import { saveFile } from './lib/save';
import PowerCard from './components/PowerCard';
import SidePanel from './components/SidePanel';
import AiRenderDialog from './components/AiRenderDialog';
import Icon from './components/Icon';
import type { Screenshot } from './components/AiRenderDialog';
import type { Lighting, PlanData, Tool, View, ViewOptions } from './types';
import { settleLeaves, toggleFront, toggleLeaf } from './types';
import type { StartAt } from './lib/viewOptions';

const DEFAULT_OPTIONS: ViewOptions = { mode: 'open', fc: true, lab: false, pwr: false, net: false, wifi: 'shelf', sig: false, ac: false, cur: true, night: false, wood: false, open: ['d:Kitchen glass', 'd:Kitchen glass – doorway', 'd:Kitchen glass – counter', 'c:Living room – light curtain'] };   // sheers drawn: soft daylight, window frames softened
/** The layout a plan comes with: its key, and the option in each group. */
const ownMode = (p: PlanData): string => (p.modes.open ? 'open' : Object.keys(p.modes)[0]);
const ownSel = (p: PlanData): number[] => p.modes[ownMode(p)]?.sel || (p.groups || []).map(() => 0);
const PLAN_HASH = /^#([a-z0-9])(?:-(\d+))?$/;   // #c or #c-12 (plan C, scene 12)

export default function App() {
  // ---- 3D engine
  const stageRef = useRef<HTMLDivElement>(null), labelsRef = useRef<HTMLDivElement>(null), viewerRef = useRef<Viewer | null>(null);
  // ---- what is open
  const [landing, setLanding] = useState(true);
  const [planKey, setPlanKey] = useState<string | null>(null);
  const [plan, setPlan] = useState<PlanData | null>(null);
  const [viewIndex, setViewIndex] = useState(0);
  const [opts, setOpts] = useState(DEFAULT_OPTIONS);
  const [tool, setTool] = useState<Tool>('look');
  /** street view: the camera stands where the person was dropped (no saved scene) */
  const [street, setStreet] = useState(false);
  const [loading, setLoading] = useState<string | null>(null);
  const [photo, setPhoto] = useState<{ samples: number; target: number } | null>(null);
  const [walkVersion, setWalkVersion] = useState(0);
  // ---- remembered choices
  const [theme, setTheme] = useStoredState<string>('theme', 'lux', (v) => typeof v === 'string' && !!THEMES[v]);
  const [ceiling, setCeiling] = useStoredState<string>('ceil', 'wave', (v) => typeof v === 'string' && !!CEILINGS[v]);
  const [heater, setHeater] = useStoredState<string>('heater', 'gas', (v) => typeof v === 'string' && !!HEATERS[v]);
  const [corridor, setCorridor] = useStoredState<string>('corridor', 'plain', (v) => typeof v === 'string' && !!CORRIDORS[v]);
  const [shower, setShower] = useStoredState<string>('shower', 'reeded', (v) => typeof v === 'string' && !!SHOWERS[v]);
  const [kdoor, setKdoor] = useStoredState<string>('kitchen-door', '', (v) => typeof v === 'string' && (v === '' || !!KITCHEN_DOORS[v]));
  const [live3d, setLive3d] = useStoredState<boolean>('live-shading', false, (v) => typeof v === 'boolean');      // shading while moving
  const [hq, setHq] = useStoredState<boolean>('hq', true, (v) => typeof v === 'boolean');
  /** has been told (or has found out) that cabinets open */
  const [hinted, setHinted] = useStoredState<boolean>('hint.cabinets', false, (v) => typeof v === 'boolean');
  // ---- layout
  const [panelOpen, setPanelOpen] = useState(false);       // narrow screens: the sheet (a side panel in landscape)
  const [panelTall, setPanelTall] = useState(false);       // phones: sheet pulled up to nearly the full screen
  const [panelHidden, setPanelHidden] = useState(false);   // wide screens: panel hidden for a bigger view
  const [fullView, setFullView] = useState(false);
  // ---- AI render
  const [aiImage, setAiImage] = useState<Screenshot | null>(null);
  const [lighting, setLighting] = useState<Lighting>('day');

  /** sockets of the power plan whose card is open, and whether you were taken to one */
  const [sockets, setSockets] = useState<string[]>([]);
  const [atSocket, setAtSocket] = useState(false);

  // refs give event handlers the latest values without re-binding them
  const live = useRef({ plan, planKey, viewIndex, opts, theme, lighting, street });
  live.current = { plan, planKey, viewIndex, opts, theme, lighting, street };
  /** what was asked for in the panel: a night or services scene switches more on, and gives it back when you leave */
  const asked = useRef({ night: false, pwr: false, net: false, ac: false });

  // ---------------------------------------------------------------- engine lifecycle
  useEffect(() => {
    const v = new Viewer(stageRef.current!, labelsRef.current!, { onTool: setTool, onLoading: setLoading, onPhoto: (s, t) => setPhoto(s === null ? null : { samples: s, target: t }), onPower: (ids) => setSockets(ids), onLeaf: (i, single) => { const d = live.current.plan?.doors; if (d) setOpts((o) => ({ ...o, open: toggleLeaf(d, o.open, i, single) })); }, onFront: (i) => { setHinted(true); setOpts((o) => ({ ...o, open: toggleFront(viewerRef.current!.fronts.list, o.open, i) })); }, onWalk: () => setWalkVersion((n) => n + 1), onError: (m) => alert(m) });
    v.hq = hq; v.liveShading = live3d; v.theme = theme; v.ceiling = ceiling; v.heater = heater; v.setKitchenDoor(kdoor); v.corridor = corridor; v.shower = shower;
    viewerRef.current = v;
    (window as unknown as { __viewer?: Viewer }).__viewer = v;   // handy for debugging in the browser console
    const ro = new ResizeObserver(() => v.resize()); ro.observe(stageRef.current!);
    return () => { ro.disconnect(); v.dispose(); };
  }, []);   // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => { viewerRef.current?.setTheme(theme); }, [theme]);
  useEffect(() => { viewerRef.current?.setCeiling(ceiling); }, [ceiling]);
  useEffect(() => { viewerRef.current?.setHeater(heater); }, [heater]);
  useEffect(() => { viewerRef.current?.setKitchenDoor(kdoor); }, [kdoor]);
  useEffect(() => { viewerRef.current?.setCorridor(corridor); }, [corridor]);
  useEffect(() => { viewerRef.current?.setShower(shower); }, [shower]);
  useEffect(() => { viewerRef.current?.setOptions(opts); }, [opts]);
  useEffect(() => {
    const v = viewerRef.current; if (!v || v.hq === hq) return;
    v.setHQ(hq); const { plan: p, viewIndex: i } = live.current; if (p) v.showView(p.views[i], { instant: true });
  }, [hq]);
  useEffect(() => { const v = viewerRef.current; if (v && v.liveShading !== live3d) v.setLiveShading(live3d); }, [live3d]);

  // page-level classes used by the stylesheet
  useEffect(() => {
    const b = document.body.classList;
    b.toggle('night', opts.night); b.toggle('full', fullView); b.toggle('nopanel', panelHidden); b.toggle('sheet', panelOpen);
  }, [opts.night, fullView, panelHidden, panelOpen]);

  // ---------------------------------------------------------------- scenes
  const goView = useCallback((i: number, { instant = false }: { instant?: boolean } = {}) => {
    setStreet(false); setAtSocket(false); setSockets([]);
    const { plan: p, opts: o, planKey: key } = live.current; const v = viewerRef.current; if (!p || !v) return;
    const view = p.views[i];
    const next = optionsForView(view, { ...o, ...asked.current }, p.modes, p.groups);
    live.current.opts = next; setOpts(next); v.setOptions(next);
    v.showView(view, { instant });
    setViewIndex(i);
    try { history.replaceState(null, '', `#${key}-${i}`); } catch { /* ignore */ }
    setPanelTall(false);                                   // phones: down to half, so that the scene shows
  }, []);

  /** Stand in front of a socket and say what it is for. */
  const goSocket = useCallback((id: string) => {
    const v = viewerRef.current; if (!v) return;
    const net = id.startsWith('n-'), o = live.current.opts, cup = net && live.current.plan?.network?.points.find((p) => p.id === id)?.cup;
    // equipment in the main-door cupboard: open its doors
    const open = cup ? [...new Set([...o.open, ...v.fronts.list.flatMap((f, i) => (f.n === 'cupboard' && f.p && Math.abs(f.p[0] - 3290) < 60 && f.p[1] > 7500 && f.p[1] < 8300 ? ['k:' + i] : []))])] : o.open;
    const next = { ...o, [net ? 'net' : 'pwr']: true, open }; live.current.opts = next; setOpts(next);
    asked.current[net ? 'net' : 'pwr'] = true; v.goToPower(id); v.setOptions(next); setSockets([id]); setAtSocket(true); setStreet(false); setPanelTall(false);
  }, []);
  useEffect(() => { const v = viewerRef.current; v?.power.select(opts.pwr || opts.net ? sockets : []); }, [sockets, opts.pwr, opts.net, opts.wifi]);

  const stepView = useCallback((d: number) => {
    // in the order of the Rooms list, past the scenes that belong to another layout
    const { plan: p, viewIndex: i, opts: o } = live.current; if (!p) return;
    const order = groupViews(p.views).flatMap(([, idx]) => idx), sel = p.modes[o.mode]?.sel; let at = order.indexOf(i);
    for (let n = 0; n < order.length; n++) { at = (at + d + order.length) % order.length; if (fitsLayout(p.views[order[at]], sel)) break; }
    goView(order[at]);
  }, [goView]);

  const openPlan = useCallback(async (key: string, where: StartAt = {}) => {
    setLanding(false);
    let data: PlanData;
    try { data = await viewerRef.current!.loadPlan(key); } catch { return; }
    const opts0: ViewOptions = { ...live.current.opts, open: live.current.opts.open.filter((k) => !/^[pk]:/.test(k)), mode: ownMode(data) };
    const sel = savedLayout(key, data, ownSel(data));
    if (data.groups) { const k = modeKey(data.groups, sel); if (data.modes[k]) opts0.mode = k; }
    live.current = { ...live.current, plan: data, planKey: key, opts: opts0 };
    setPlan(data); setPlanKey(key); setOpts(opts0); setUndo(null);
    if (!isNarrow()) setPanelOpen(true);
    goView(startView(data.views, where, sel), { instant: true });
  }, [goView]);

  // switching plans keeps the same scene when the other plan has it (e.g. the Compare views)
  const switchPlan = (key: string) => {
    if (key === planKey) return;
    openPlan(key, { viewName: plan?.views[viewIndex]?.name });
  };

  const goHome = () => { setLanding(true); if (isNarrow()) setPanelOpen(false); try { history.replaceState(null, '', '#plans'); } catch { /* ignore */ } };

  // ---------------------------------------------------------------- design choices
  const finishes: Finishes = { theme, ceiling, heater, corridor, shower, kdoor };
  const setFinish: Record<keyof Finishes, (k: string) => void> = { theme: setTheme, ceiling: setCeiling, heater: setHeater, corridor: setCorridor, shower: setShower, kdoor: setKdoor };
  const choices = useMemo(() => (plan ? designChoices(plan, opts.mode, finishes, ownSel(plan)) : []), [plan, opts.mode, theme, ceiling, heater, corridor, shower, kdoor]);   // eslint-disable-line react-hooks/exhaustive-deps
  /** the design before it was put back to the plan's own */
  const [undo, setUndo] = useState<{ mode: string; finishes: Finishes } | null>(null);
  const setMode = (mode: string) => {
    const p = live.current.plan!, next = { ...live.current.opts, mode };
    live.current.opts = next; setOpts(next);
    if (p.modes[mode]?.sel) saveLayout(live.current.planKey!, p, p.modes[mode].sel!, ownSel(p));
  };
  /** Choose something, and go to where it shows (from above, a layout change shows where you are). */
  const pickChoice = (c: Choice, key: string) => {
    const p = live.current.plan; if (!p) return;
    setUndo(null); setPanelTall(false);
    if (c.group != null) setMode(withOption(p.groups!, p.modes, live.current.opts.mode, c.group, +key));
    else setFinish[c.id as keyof Finishes](key);
    if (c.id === 'kdoor') {                                // the folding front: open kitchen, panels shut
      const g = p.groups?.findIndex((x) => x.options.some((q) => q.part === 'open')) ?? -1;
      if (g >= 0) setMode(withOption(p.groups!, p.modes, live.current.opts.mode, g, p.groups![g].options.findIndex((q) => q.part === 'open')));
      const next = { ...live.current.opts, open: live.current.opts.open.filter((q) => !q.startsWith('d:Kitchen glass')) };
      live.current.opts = next; setOpts(next);
    }
    const scene = c.options.find((o) => o.key === key)?.scene ?? -1;
    if (scene < 0 || (scene === live.current.viewIndex && !live.current.street) || (c.above && key !== c.value && viewerRef.current?.isAboveCeiling())) return;
    goView(scene);
  };
  const setDesign = (mode: string, f: Finishes) => { setMode(mode); for (const k of Object.keys(f) as (keyof Finishes)[]) setFinish[k](f[k]); };
  const resetDesign = () => { if (!plan) return; const before = { mode: opts.mode, finishes }; setDesign(ownMode(plan), OWN_FINISHES); setUndo(before); };
  const fits = useCallback((v: View) => fitsLayout(v, plan?.modes[opts.mode]?.sel), [plan, opts.mode]);
  /** A scene from the Rooms list; one of another layout changes the layout, and that is remembered. */
  const pickView = (i: number) => {
    goView(i); const { plan: p, planKey: key, opts: o } = live.current, sel = p?.modes[o.mode]?.sel;
    if (p && key && sel) { saveLayout(key, p, sel, ownSel(p)); if (!fits(p.views[i])) setUndo(null); }
  };
  const changeOption = (o: Partial<ViewOptions>) => {
    for (const k of ['night', 'pwr', 'net', 'ac'] as const) if (o[k] !== undefined) asked.current[k] = !!o[k];
    setOpts((cur) => ({ ...cur, ...o, ...(o.open ? { open: settleLeaves(plan?.doors, cur.open, o.open) } : {}) }));
  };

  // ---------------------------------------------------------------- URL: #c-12 opens plan C at scene 12
  useEffect(() => {
    const route = () => {
      const m = PLAN_HASH.exec(location.hash || '');
      if (m && PLANS.some((p) => p.key === m[1])) {
        if (m[1] !== live.current.planKey) void openPlan(m[1], { viewIndex: m[2] != null ? +m[2] : null });
      } else setLanding(true);
    };
    route();
    addEventListener('hashchange', route);
    return () => removeEventListener('hashchange', route);
  }, [openPlan]);

  // ---------------------------------------------------------------- panels and full view
  const togglePanel = () => (isNarrow() ? setPanelOpen((o) => !o) : setPanelHidden((h) => !h));

  // ---------------------------------------------------------------- AI render
  const promptFor = (light: Lighting): string => {
    const v = viewerRef.current!, { plan: p, viewIndex: i, theme: t } = live.current;
    if (!p) return '';
    return buildPrompt({ viewName: p.views[i].name, fromAbove: v.isAboveCeiling(), theme: t, family: v.family(), ceiling: v.ceilingDesign(), lighting: light });
  };
  const openAiRender = async () => {
    if (!plan || !planKey) return;
    const url = await viewerRef.current!.capture('image/png');
    const blob = await (await fetch(url)).blob();
    setAiImage({ url, blob, fileName: `plan-${planKey}-${slug(plan.views[viewIndex].name)}.png` });
  };
  const startPhoto = async () => {
    const v = viewerRef.current; if (!v) return;
    try { await v.startPhoto(); }
    catch (e) { console.error(e); alert('Photo mode could not start on this device (it needs WebGL 2). Try the AI render button instead.'); }
  };
  // straight from the tap (no awaits), so phones can show the share sheet
  const savePhoto = () => {
    const v = viewerRef.current; if (!v) return;
    const name = `${PLANS.find((p) => p.key === planKey)?.short || 'Plan'} – ${plan?.views[viewIndex]?.name || 'view'} (photo).jpg`;
    saveFile(v.grabNow('image/jpeg'), name);
  };

  const exportZip = async () => {
    setAiImage(null);
    const { plan: p, planKey: key, viewIndex: keep, opts: o, theme: t, lighting: l } = live.current; if (!p || !key) return;
    try { await exportAllScenes(viewerRef.current!, { planKey: key, opts: o, theme: t, lighting: l, onProgress: setLoading }); }
    finally { setLoading(null); goView(keep, { instant: true }); }
  };

  // ---------------------------------------------------------------- keyboard shortcuts
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (['SELECT', 'INPUT', 'TEXTAREA'].includes((e.target as HTMLElement).tagName) || e.metaKey || e.ctrlKey || e.altKey) return;
      const v = viewerRef.current;
      if (!live.current.plan || landing || !v) return;
      const k = e.key.toLowerCase();
      if (k === 'z' && e.shiftKey) { v.zoomExtents(); e.preventDefault(); }
      else if (k === 'o') v.setTool('orbit');
      else if (k === 'h') v.setTool('pan');
      else if (k === 'z') v.setTool('zoom');
      else if (k === 'l') v.setTool('look');
      else if (k === 't') v.setTool('tape');
      else if (k === 'f') setFullView((f) => !f);
      else if (k === 'escape') { v.clearMeasurements(); setFullView(false); }
      else if (k === ']' || k === 'pagedown') { stepView(1); e.preventDefault(); }
      else if (k === '[' || k === 'pageup') { stepView(-1); e.preventDefault(); }
    };
    addEventListener('keydown', onKey);
    return () => removeEventListener('keydown', onKey);
  }, [landing, stepView]);

  // ---------------------------------------------------------------- render
  const view = plan?.views[viewIndex];
  const power = plan?.power?.points || [], hidden = plan?.modes[opts.mode]?.hide || [], layers = viewerRef.current?.layers || {};
  const powerNow = power.filter((p) => !p.on || (!!layers[p.on] && !hidden.includes(p.on))), netNow = (plan?.network?.points || []).filter((p) => p.sets?.includes(opts.wifi)), card = [...(opts.pwr ? powerNow : []), ...(opts.net ? netNow : [])].filter((p) => sockets.includes(p.id)).sort((a, b) => +(b.dev !== 'plate') - +(a.dev !== 'plate') || +(b.dev === 'switch') - +(a.dev === 'switch') || +!!a.quiet - +!!b.quiet);
  const shown = useMemo(() => (plan ? groupViews(plan.views).flatMap(([, idx]) => idx).filter((i) => fits(plan.views[i]) || i === viewIndex) : []), [plan, fits, viewIndex]);   // what Prev and Next go through
  const planTitle = PLANS.find((p) => p.key === planKey)?.title || 'Plan';
  // once, at the first view with cabinets in it: say that they open
  const hint = !hinted && !landing && !loading && !!plan?.leaves?.length && !!view && !street && view.eye[2] < 3000 && plan.leaves.some((f) => f.b[4] < 1200 && Math.hypot((f.b[0] + f.b[1]) / 2 - view.target[0], (f.b[2] + f.b[3]) / 2 - view.target[1]) < 1800);
  useEffect(() => { if (!hint) return; const t = setTimeout(() => setHinted(true), 7000); return () => clearTimeout(t); }, [hint, setHinted]);
  return (
    <>
      <Landing visible={landing} onOpenPlan={(k) => void openPlan(k)} onCompare={() => void openPlan('a', { viewName: 'Compare 1 – living from dining' })} />
      <button id="exitFull" className="glass" title="Exit full view (F or Esc)" onClick={() => setFullView(false)}><Icon name="exitFull" /> Exit full view</button>
      <AiRenderDialog open={!!aiImage} image={aiImage} onClose={() => setAiImage(null)} makePrompt={promptFor}
        lighting={lighting} onLighting={setLighting} onZip={() => void exportZip()} />
      <div id="app">
        <div id="stage" ref={stageRef} onPointerDown={() => setPanelTall(false)}>
          <div id="loading" style={{ display: loading ? 'flex' : 'none' }}>{loading}</div>
          <TopBar planKey={planKey} room={street ? 'Street view' : atSocket && card[0] ? card[0].room : view ? roomOf(view.name) : ''} title={street ? 'Standing where you dropped the person' : atSocket && card[0] ? (card[0].dev ? 'Network' : 'Power') : view ? shortName(view.name) : ''}
            onHome={goHome} onPlan={switchPlan} onFullView={() => setFullView(true)} onTogglePanel={togglePanel}
            panelShown={isNarrow() ? panelOpen : !panelHidden} />
          <div id="labels" ref={labelsRef} />
          <Stepper index={shown.indexOf(viewIndex)} total={shown.length} onStep={stepView} />
          <Toolbar tool={tool} onTool={(t) => viewerRef.current?.setTool(t)} onFit={() => viewerRef.current?.zoomExtents()}
            onAiRender={() => void openAiRender()} onZip={() => void exportZip()} onPhoto={() => void startPhoto()} onWalk={() => viewerRef.current?.walk.enter()}
            onPersonMove={(x, y) => viewerRef.current?.previewStand(x, y)} onPersonCancel={() => viewerRef.current?.previewStand(null, null)}
            onPersonDrop={(x, y) => { const ok = !!viewerRef.current?.standAt(x, y); if (ok) setStreet(true); return ok; }} />
          <ToolHint tool={tool} />
          {hint && <div id="openHint" className="glass" role="status">Tap a cupboard or a drawer to open it</div>}
          <PowerCard points={card} onGo={atSocket ? null : goSocket} onClose={() => setSockets([])} />
          <WalkBar viewer={viewerRef.current} version={walkVersion} planShort={PLANS.find((p) => p.key === planKey)?.short || 'Plan'} onOpenPlan={(k) => openPlan(k)} />
          <PhotoBar progress={photo} onSave={savePhoto} onClose={() => viewerRef.current?.stopPhoto()} />
        </div>
        <SidePanel open={panelOpen} tall={panelTall} onTall={setPanelTall} title={planTitle} plan={plan}
          choices={choices} onChoice={pickChoice} onReset={resetDesign} onUndo={undo && (() => { setDesign(undo.mode, undo.finishes); setUndo(null); })}
          opts={opts} onOption={changeOption} fronts={viewerRef.current?.fronts.list || []} hq={hq} onHq={setHq} liveShading={live3d} onLiveShading={setLive3d}
          powerPoints={powerNow} netPoints={netNow} onSocket={goSocket} viewIndex={street || atSocket ? -1 : viewIndex} fits={fits} onView={pickView} onClose={() => { setPanelOpen(false); setPanelTall(false); }} />
      </div>
    </>
  );
}
