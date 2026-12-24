import { useRef, useState } from 'react';
import Icon from './Icon';
import ViewList from './ViewList';
import { THEMES, CEILINGS, HEATERS, KITCHEN_DOORS, CORRIDORS, SHOWERS } from '../config/data';
import type { PlanData, ViewOptions } from '../types';
import { openingsOf } from '../types';
import { withOption } from '../lib/viewOptions';

/** Display switches, grouped by what they affect. */
const SHOW: { title: string; items: [keyof ViewOptions, string, string?][] }[] = [
  { title: 'Room', items: [['night', 'Night', 'Evening light with lamps on'], ['cur', 'Curtains', 'Show or hide them all']] },
  { title: 'Ceiling', items: [['fc', 'False ceiling and lights']] },
  { title: 'Planning overlays', items: [['lab', 'Room names and sizes'], ['pwr', 'Power points'], ['ac', 'Aircon trunking']] },
];
type Tab = 'views' | 'design' | 'show';
const TABS: { key: Tab; label: string }[] = [{ key: 'views', label: 'Views' }, { key: 'design', label: 'Design' }, { key: 'show', label: 'Show' }];

interface SidePanelProps {
  /** narrow screens: slide-over open (on wide screens App hides the whole panel instead) */
  open: boolean;
  title: string;
  plan: PlanData | null;
  theme: string;
  onTheme: (key: string) => void;
  ceiling: string;
  heater: string;
  /** finish of the kitchen's folding front */
  kitchenDoor: string;
  onKitchenDoor: (key: string) => void;
  /** ceiling of the bedroom corridor */
  corridor: string;
  onCorridor: (key: string) => void;
  /** screen of the master shower */
  shower: string;
  onShower: (key: string) => void;
  onHeater: (k: string) => void;
  onCeiling: (key: string) => void;
  opts: ViewOptions;
  onOption: (change: Partial<ViewOptions>) => void;
  hq: boolean;
  onHq: (on: boolean) => void;
  viewIndex: number;
  onView: (index: number) => void;
  onClose: () => void;
}

/** Right-hand panel: theme, false-ceiling design, layout option, what to show, scenes by room, notes. */
export default function SidePanel({ open, title, plan, theme, onTheme, ceiling, onCeiling, heater, onHeater, kitchenDoor, onKitchenDoor, corridor, onCorridor, shower, onShower, opts, onOption, hq, onHq, viewIndex, onView, onClose }: SidePanelProps) {
  const openings = openingsOf(plan?.doors, plan?.modes[opts.mode]?.hide);
  const ceilings = Object.entries(CEILINGS).filter(([k]) => k === 'wave' || plan?.ceils?.includes(k));
  const [tab, setTab] = useState<Tab>(() => { try { return (sessionStorage.getItem('lvp.tab') as Tab) || 'views'; } catch { return 'views'; } });
  const pickTab = (t: Tab) => { setTab(t); try { sessionStorage.setItem('lvp.tab', t); } catch { /* ignore */ } };
  // phones: the panel is a bottom sheet; drag its grabber or header down to dismiss it
  const sheet = useRef<HTMLElement>(null);
  const drag = useRef<{ y: number; dy: number; t: number } | null>(null);
  const onDown = (e: React.PointerEvent) => {
    if (!matchMedia('(max-width: 860px)').matches || (e.target as HTMLElement).closest('#panelClose')) return;
    (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
    drag.current = { y: e.clientY, dy: 0, t: performance.now() }; sheet.current?.classList.add('dragging');
  };
  const onMove = (e: React.PointerEvent) => {
    const d = drag.current; if (!d || !sheet.current) return;
    d.dy = Math.max(0, e.clientY - d.y); sheet.current.style.transform = `translateY(${d.dy}px)`;
  };
  const onUp = () => {
    const d = drag.current; drag.current = null; const el = sheet.current; if (!d || !el) return;
    el.classList.remove('dragging'); el.style.transform = '';
    const speed = d.dy / Math.max(1, performance.now() - d.t);
    if (d.dy > el.clientHeight * 0.3 || speed > 0.6) onClose();
  };
  /** A text button beside a section's title: opens the scene that shows this choice. */
  const see = (name?: string): React.ReactNode => {
    const i = name && plan ? plan.views.findIndex((v) => v.name === name) : -1;
    return i < 0 ? null : <button className="see" onClick={() => onView(i)}>See it</button>;
  };
  return (
    <aside id="panel" ref={sheet} className={open ? '' : 'closed'} aria-label="Layout options">
      <button className="grabber" aria-label="Close Options" onClick={onClose} onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} />
      <header onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp}>
        <div><h1 id="panelTitle">{title}</h1></div>
        <button id="panelClose" title="Close" aria-label="Close" onClick={onClose}><Icon name="close" /></button>
      </header>
      <div className="ptabs"><div className="seg" role="tablist" aria-label="Panel sections">
        {TABS.map((t) => <button key={t.key} role="tab" aria-selected={tab === t.key} className={tab === t.key ? 'on' : ''} onClick={() => pickTab(t.key)}>{t.label}</button>)}
      </div></div>
      <div id="scroll" role="tabpanel">
        {tab === 'views' && (
          <>
            {plan && <ViewList views={plan.views} current={viewIndex} onSelect={onView} />}
            <p className="foot">Tip: Prev and Next at the bottom step through these in order.</p>
          </>
        )}

        {tab === 'design' && (
          <>
            {plan && plan.groups && plan.groups.map((g, gi) => g.options.length > 1 && (
              <div key={g.label} className="optgroup">
                <div className="sec">{g.label}</div>
                <div className="rows" role="radiogroup" aria-label={g.label}>
                  {g.options.map((o, oi) => {
                    const on = (plan.modes[opts.mode]?.sel || [])[gi] === oi;
                    return (
                      <button key={o.label} role="radio" aria-checked={on} className={on ? 'on' : ''}
                        onClick={() => onOption({ mode: withOption(plan.groups!, plan.modes, opts.mode, gi, oi) })}>
                        <span>{o.label}</span>{on && <Icon name="check" size={18} />}
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}
            {plan && !plan.groups && Object.keys(plan.modes).length > 1 && (
              <>
                <div className="sec">{plan.modeLabel || 'Layout'}</div>
                <div className="rows" role="radiogroup" aria-label={plan.modeLabel || 'Layout'}>
                  {Object.entries(plan.modes).map(([k, m]) => (
                    <button key={k} role="radio" aria-checked={opts.mode === k} className={opts.mode === k ? 'on' : ''} onClick={() => onOption({ mode: k })}>
                      <span>{m.label}</span>{opts.mode === k && <Icon name="check" size={18} />}
                    </button>
                  ))}
                </div>
              </>
            )}

            {!!plan?.kdoors?.length && (
              <>
                <div className="sec">Kitchen doors</div>
                <div className="rows two" role="radiogroup" aria-label="Kitchen doors">
                  {plan.kdoors.map((k) => { const on = k === kitchenDoor && !plan.modes[opts.mode]?.hide.includes('Kitchen_Open'); return (
                    <button key={k} role="radio" aria-checked={on} className={on ? 'on' : ''} onClick={() => onKitchenDoor(k)}>
                      <span>{KITCHEN_DOORS[k].name}<small>{KITCHEN_DOORS[k].note}</small></span>{on && <Icon name="check" size={18} />}
                    </button>
                  ); })}
                </div>
              </>
            )}

            {plan?.chunks.some((c) => c.layer === 'Yard_Heater') && (
              <>
                <div className="sec">Water heater{see(HEATERS[heater]?.view)}</div>
                <div className="rows two" role="radiogroup" aria-label="Water heater">
                  {Object.entries(HEATERS).map(([k, h]) => (
                    <button key={k} role="radio" aria-checked={k === heater} className={k === heater ? 'on' : ''} onClick={() => onHeater(k)}>
                      <span>{h.name}<small>{h.note}</small></span>{k === heater && <Icon name="check" size={18} />}
                    </button>
                  ))}
                </div>
              </>
            )}

            <div className="sec">Theme</div>
            <div id="themes" role="radiogroup" aria-label="Theme">
              {Object.entries(THEMES).map(([k, t]) => (
                <button key={k} role="radio" aria-checked={k === theme} className={k === theme ? 'on' : ''} onClick={() => onTheme(k)}>
                  <span className="sw" aria-hidden="true">{t.sw.map((c) => <i key={c} style={{ background: c }} />)}</span>{t.name}
                </button>
              ))}
            </div>

            {plan?.chunks.some((c) => c.layer === 'Shower_Screen_Reeded') && (
              <>
                <div className="sec">Master shower screen{see('Ensuite')}</div>
                <div className="rows two" role="radiogroup" aria-label="Master shower screen">
                  {Object.entries(SHOWERS).map(([k, h]) => (
                    <button key={k} role="radio" aria-checked={k === shower} className={k === shower ? 'on' : ''} onClick={() => onShower(k)}>
                      <span>{h.name}<small>{h.note}</small></span>{k === shower && <Icon name="check" size={18} />}
                    </button>
                  ))}
                </div>
              </>
            )}

            {plan?.chunks.some((c) => c.layer === 'Corridor_Star_Panel') && (
              <>
                <div className="sec">Bedroom corridor ceiling{see('Hall – bedroom corridor')}</div>
                <div className="rows two" role="radiogroup" aria-label="Bedroom corridor ceiling">
                  {Object.entries(CORRIDORS).map(([k, h]) => (
                    <button key={k} role="radio" aria-checked={k === corridor} className={k === corridor ? 'on' : ''} onClick={() => onCorridor(k)}>
                      <span>{h.name}<small>{h.note}</small></span>{k === corridor && <Icon name="check" size={18} />}
                    </button>
                  ))}
                </div>
              </>
            )}

            {ceilings.length > 1 && (
              <>
                <div className="sec">Living room ceiling</div>
                <div id="ceils" role="radiogroup" aria-label="Living room ceiling">
                  {ceilings.map(([k, name]) => <button key={k} role="radio" aria-checked={k === ceiling} className={k === ceiling ? 'on' : ''} onClick={() => onCeiling(k)}>{name}</button>)}
                </div>
              </>
            )}

            <div className="sec">About this plan</div>
            <div className="info" id="info">{plan?.info}</div>
          </>
        )}

        {tab === 'show' && (
          <>
            {SHOW.slice(0, 1).map((g) => (
              <div key={g.title}>
                <div className="sec">{g.title}</div>
                <div className="switches">
                  {g.items.map(([k, label, note]) => (
                    <label key={k} className="tg"><span>{label}{note && <small>{note}</small>}</span><input type="checkbox" role="switch" checked={!!opts[k]} onChange={(e) => onOption({ [k]: e.target.checked })} /></label>
                  ))}
                </div>
              </div>
            ))}
            {(() => {
              // each window has a light and a dark curtain (or blind) of its own; a key in opts.open means drawn closed
              const list = openings.filter((o) => o.kind === 'curtain'); if (!list.length) return null;
              const shut = (keys: string[], on: boolean) => onOption({ open: on ? [...new Set([...opts.open, ...keys])] : opts.open.filter((k) => !keys.includes(k)) });
              const rooms = [...new Set(list.map((o) => o.label.split(' – ')[0]))];
              const row = (name: string, mine: typeof list) => (
                <div key={name} className="crow" role="group" aria-label={name + ' curtains'}><span>{name}</span><div className="chips">
                  {(['light', 'dark'] as const).map((tone) => {
                    const keys = mine.filter((o) => o.label.includes(tone)).map((o) => o.key), on = keys.length > 0 && keys.every((k) => opts.open.includes(k));
                    return <button key={tone} aria-pressed={on} className={on ? 'on' : ''} disabled={!keys.length} onClick={() => shut(keys, !on)}>{tone === 'light' ? 'Light' : 'Dark'}</button>;
                  })}
                </div></div>
              );
              return (
                <div>
                  <div className="sec">Close curtains</div>
                  <div className="switches">
                    {rooms.length > 1 && row('All rooms', list)}
                    {rooms.map((r) => row(r, list.filter((o) => o.label.startsWith(r + ' – '))))}
                  </div>
                </div>
              );
            })()}
            {(['door', 'window'] as const).map((kind) => {
              const list = openings.filter((o) => o.kind === kind); if (!list.length) return null;
              const all = list.every((o) => opts.open.includes(o.key));
              const set = (keys: string[], on: boolean) => onOption({ open: on ? [...new Set([...opts.open, ...keys])] : opts.open.filter((k) => !keys.includes(k)) });
              return (
                <div key={kind}>
                  <div className="sec">{kind === 'door' ? 'Open doors' : 'Open windows'}</div>
                  <div className="switches">
                    <label className="tg"><span>{kind === 'door' ? 'All doors' : 'All windows'}<small>{kind === 'door' ? 'Bedroom doors swing in, bathroom bi-folds fold in' : 'Casements swing out, bathroom windows tilt out'}</small></span>
                      <input type="checkbox" role="switch" checked={all} onChange={(e) => set(list.map((o) => o.key), e.target.checked)} /></label>
                    {list.map((o) => (
                      <label key={o.key} className="tg sub"><span>{o.label}</span><input type="checkbox" role="switch" checked={opts.open.includes(o.key)} onChange={(e) => set([o.key], e.target.checked)} /></label>
                    ))}
                  </div>
                </div>
              );
            })}
            {SHOW.slice(1).map((g) => (
              <div key={g.title}>
                <div className="sec">{g.title}</div>
                <div className="switches">
                  {g.items.map(([k, label, note]) => (
                    <label key={k} className="tg"><span>{label}{note && <small>{note}</small>}</span><input type="checkbox" role="switch" checked={!!opts[k]} onChange={(e) => onOption({ [k]: e.target.checked })} /></label>
                  ))}
                </div>
              </div>
            ))}
            <div className="sec">Graphics</div>
            <div className="switches">
              <label className="tg"><span>Realistic rendering<small>Textures, soft shadows and shading. Turn off if this device is slow.</small></span><input type="checkbox" role="switch" checked={hq} onChange={(e) => onHq(e.target.checked)} /></label>
            </div>
          </>
        )}
      </div>
    </aside>
  );
}
