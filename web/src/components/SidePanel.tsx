import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import Icon from './Icon';
import Disclosure from './Disclosure';
import PowerList from './PowerList';
import NetworkList from './NetworkList';
import Switch from './Switch';
import ViewList from './ViewList';
import { AREAS, type Choice } from '../config/choices';
import type { Front, Opening, PlanData, PowerPoint, View, ViewOptions } from '../types';
import { openingsOf } from '../types';

type Tab = 'rooms' | 'design' | 'display';
const TABS: { key: Tab; label: string }[] = [{ key: 'rooms', label: 'Rooms' }, { key: 'design', label: 'Design' }, { key: 'display', label: 'Display' }];

interface SidePanelProps {
  /** narrow screens: open (on wide screens App hides the whole panel instead) */
  open: boolean;
  /** phones: pulled up to nearly the full screen instead of half */
  tall: boolean;
  onTall: (tall: boolean) => void;
  title: string;
  plan: PlanData | null;
  choices: Choice[];
  onChoice: (choice: Choice, key: string) => void;
  /** back to the plan's own design, and back again */
  onReset: () => void;
  onUndo: (() => void) | null;
  /** cabinet doors and drawers of the open plan */
  fronts: Front[];
  opts: ViewOptions;
  onOption: (change: Partial<ViewOptions>) => void;
  hq: boolean;
  onHq: (on: boolean) => void; liveShading: boolean; onLiveShading: (on: boolean) => void;
  /** sockets of the layout shown now, and going to one */
  powerPoints: PowerPoint[]; netPoints: PowerPoint[];
  onSocket: (id: string) => void;
  viewIndex: number;
  fits: (view: View) => boolean;
  onView: (index: number) => void;
  onClose: () => void;
}

/** Is the panel a sheet at the bottom of the screen? (the same test as in styles.css) */
const isSheet = () => matchMedia('(max-width: 860px) and (min-height: 481px)').matches;

/** Side panel (a sheet on phones): rooms to go to, what can be chosen, and what to show. */
export default function SidePanel({ open, tall, onTall, title, plan, choices, onChoice, onReset, onUndo, fronts, opts, onOption, hq, onHq, liveShading, onLiveShading, powerPoints, netPoints, onSocket, viewIndex, fits, onView, onClose }: SidePanelProps) {
  const [tab, setTab] = useState<Tab>(() => { try { const t = sessionStorage.getItem('panel.tab') as Tab; return TABS.some((x) => x.key === t) ? t : 'rooms'; } catch { return 'rooms'; } });
  const [row, setRow] = useState<string | null>(null);            // the row that is open in Design or Display
  const scroll = useRef<HTMLDivElement>(null);
  const pickTab = (t: Tab) => { setTab(t); setRow(null); if (scroll.current) scroll.current.scrollTop = 0; try { sessionStorage.setItem('panel.tab', t); } catch { /* ignore */ } };
  const onTabKey = (e: React.KeyboardEvent) => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
    const next = TABS[(TABS.findIndex((t) => t.key === tab) + d + TABS.length) % TABS.length].key;
    e.preventDefault(); pickTab(next); (e.currentTarget as HTMLElement).querySelector<HTMLElement>(`[data-tab=${next}]`)?.focus();
  };

  // opening a row shuts the one before it: the tapped row stays under the finger, then its details scroll into sight
  const held = useRef<{ id: string; top: number } | null>(null);
  const rowEl = (id: string) => scroll.current?.querySelector<HTMLElement>(`[data-row="${CSS.escape(id)}"]`) || null;
  const toggleRow = (id: string) => { held.current = { id, top: rowEl(id)?.getBoundingClientRect().top || 0 }; setRow(row === id ? null : id); };
  useLayoutEffect(() => {
    const h = held.current, box = scroll.current; held.current = null; if (!h || !box) return;
    const el = rowEl(h.id); if (!el) return;
    box.scrollTop += el.getBoundingClientRect().top - h.top;
    if (row !== h.id) return;
    const a = el.getBoundingClientRect(), b = box.getBoundingClientRect(), over = Math.min(a.bottom - b.bottom + 12, a.top - b.top - 8);
    if (over > 0) box.scrollBy({ top: over, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }, [row]);
  useEffect(() => { setRow(null); }, [plan]);

  // phones: the panel is a sheet with two heights; drag its top edge up, or down to put it away
  const sheet = useRef<HTMLElement>(null);
  const drag = useRef<{ y: number; h: number; half: number; max: number; dy: number; last: number; v: number; t: number; on: boolean } | null>(null);
  const dragged = useRef(false);
  const onDown = (e: React.PointerEvent) => {
    const el = sheet.current; dragged.current = false; if (!el || !isSheet() || e.button) return;
    const max = window.innerHeight - 60, half = Math.max(300, window.innerHeight * 0.46);   // as in styles.css
    drag.current = { y: e.clientY, h: el.clientHeight, half, max, dy: 0, last: e.clientY, v: 0, t: performance.now(), on: false };
    // on the window: a mouse leaves the narrow top edge at once
    const end = () => { removeEventListener('pointermove', onMove); removeEventListener('pointerup', end); removeEventListener('pointercancel', end); onUp(); };
    addEventListener('pointermove', onMove); addEventListener('pointerup', end); addEventListener('pointercancel', end);
  };
  const onMove = (e: PointerEvent) => {
    const d = drag.current, el = sheet.current; if (!d || !el) return;
    d.dy = e.clientY - d.y;
    if (!d.on) { if (Math.abs(d.dy) < 6) return; d.on = dragged.current = true; el.classList.add('dragging'); }
    const now = performance.now(); d.v = 0.6 * d.v + 0.4 * ((e.clientY - d.last) / Math.max(1, now - d.t)); d.last = e.clientY; d.t = now;
    const h = Math.min(d.max, d.h - d.dy);
    el.style.height = Math.max(d.half, h) + 'px'; el.style.transform = h < d.half ? `translateY(${d.half - h}px)` : '';
  };
  const onUp = () => {
    const d = drag.current, el = sheet.current; drag.current = null; if (!d?.on || !el) return;
    el.classList.remove('dragging'); el.style.height = ''; el.style.transform = '';
    const h = d.h - d.dy, v = performance.now() - d.t > 80 ? 0 : d.v;
    if (v > 0.6) { if (tall && h > d.half * 0.8) onTall(false); else onClose(); }
    else if (v < -0.6) onTall(true);
    else if (h < d.half * 0.65) onClose();
    else onTall(h > (d.half + d.max) / 2);
  };

  // ---------------------------------------------------------------- Design
  const changed = choices.filter((c) => c.value !== null && c.value !== c.own).length;
  const choiceRow = (c: Choice) => {
    const now = c.options.find((o) => o.key === c.value);
    return (
      <Disclosure key={c.id} id={c.id} label={c.label} open={row === c.id} onToggle={() => toggleRow(c.id)}
        value={<>{now?.sw && <Swatch sw={now.sw} />}{now ? now.name : c.idle}</>}>
        <div role="radiogroup" aria-label={c.label} className={c.options[0].sw ? 'opts pair' : 'opts'}>
          {c.options.map((o) => {
            const on = o.key === c.value;
            return (
              <button key={o.key} role="radio" aria-checked={on} className={on ? 'on' : ''} onClick={() => onChoice(c, o.key)}>
                {o.sw && <Swatch sw={o.sw} />}<span>{o.name}{o.note && <small>{o.note}</small>}</span>
                {on && o.scene >= 0 && o.scene !== viewIndex && <em>See it</em>}{on && <Icon name="check" size={18} />}
              </button>
            );
          })}
        </div>
      </Disclosure>
    );
  };

  // ---------------------------------------------------------------- Display
  const openings = openingsOf(plan?.doors, plan?.modes[opts.mode]?.hide);
  const setOpen = (keys: string[], on: boolean) => onOption({ open: on ? [...new Set([...opts.open, ...keys])] : opts.open.filter((k) => !keys.includes(k)) });
  const isOpen = (o: Opening) => opts.open.includes(o.key);
  const toggle = (key: keyof ViewOptions, label: string, note?: string) => <Switch label={label} note={note} on={!!opts[key]} onChange={(on) => onOption({ [key]: on })} />;
  const curtains = () => {
    // each window has a light and a dark curtain (or blind) of its own; a key in opts.open means drawn closed
    const list = openings.filter((o) => o.kind === 'curtain'); if (!list.length) return toggle('cur', 'Curtains');
    const rooms = [...new Set(list.map((o) => o.label.split(' – ')[0]))], shut = list.filter(isOpen);
    const line = (name: string, mine: Opening[]) => (
      <div key={name} className="crow" role="group" aria-label={name + ' curtains'}><span>{name}</span><div className="chips">
        {(['light', 'dark'] as const).map((tone) => {
          const keys = mine.filter((o) => o.label.includes(tone)).map((o) => o.key), on = keys.length > 0 && keys.every((k) => opts.open.includes(k));
          return <button key={tone} aria-pressed={on} className={on ? 'on' : ''} disabled={!keys.length || !opts.cur} onClick={() => setOpen(keys, !on)}>{tone === 'light' ? 'Light' : 'Dark'}</button>;
        })}
      </div></div>
    );
    return (
      <Disclosure id="curtains" label="Curtains" open={row === 'curtains'} onToggle={() => toggleRow('curtains')}
        value={!opts.cur ? 'Hidden' : !shut.length ? 'All open' : shut.length === list.length ? 'All closed' : shut.length === 1 ? shut[0].label + ' closed' : `${shut.length} of ${list.length} closed`}>
        {toggle('cur', 'Show curtains')}
        <p className="dsub">Tap to close</p>
        {rooms.length > 1 && line('All rooms', list)}
        {rooms.map((r) => line(r, list.filter((o) => o.label.startsWith(r + ' – '))))}
      </Disclosure>
    );
  };
  /** Cabinets by room. The drawers inside a wardrobe open one by one, by tapping them. */
  const cabinets = () => {
    const hide = plan?.modes[opts.mode]?.hide || [], list = fronts.map((f, i) => ({ f, key: 'k:' + i })).filter(({ f }) => !f.w && !f.at && !hide.includes(f.l) && !/^Bath_Tank/.test(f.l));
    if (!list.length) return null;
    const every = fronts.map((_, i) => 'k:' + i), count = every.filter((k) => opts.open.includes(k)).length, rooms = [...new Set(list.map(({ f }) => f.r))];
    const row1 = (label: string, keys: string[]) => {
      const on = keys.some((k) => opts.open.includes(k));
      return <Switch key={label} label={label} on={on} onChange={(v) => { const shut = new Set(v ? [] : keys); setOpen(v ? keys : [...shut, ...fronts.flatMap((f, i) => (f.w?.some((w) => shut.has('k:' + (w + (f.at || 0)))) ? ['k:' + i] : []))], v); }} />;
    };
    return (
      <Disclosure id="cabinets" label="Cupboards and drawers" open={row === 'cabinets'} onToggle={() => toggleRow('cabinets')} value={!count ? 'All closed' : count === 1 ? '1 open' : `${count} open`}>
        <p className="dsub">Tap one in the picture to open it, or a whole room here</p>
        {rooms.map((r) => row1(r, list.filter(({ f }) => f.r === r).map(({ key }) => key)))}
      </Disclosure>
    );
  };
  const leaves = (kind: 'door' | 'window', label: string, all: string) => {
    const list = openings.filter((o) => o.kind === kind); if (!list.length) return null;
    const now = list.filter(isOpen), id = kind + 's';
    return (
      <Disclosure id={id} label={label} open={row === id} onToggle={() => toggleRow(id)}
        value={!now.length ? 'All closed' : now.length === list.length ? 'All open' : now.length === 1 ? now[0].label + ' open' : `${now.length} of ${list.length} open`}>
        <Switch label={all} on={now.length === list.length} onChange={(on) => setOpen(list.map((o) => o.key), on)} />
        {list.map((o) => <Switch key={o.key} label={o.label} on={isOpen(o)} onChange={(on) => setOpen([o.key], on)} />)}
      </Disclosure>
    );
  };

  return (
    <aside id="panel" ref={sheet} className={(open ? '' : 'closed') + (tall ? ' tall' : '')} aria-label="Options">
      <div className="phead" onPointerDown={onDown}>
        <button className="grabber" aria-label={tall ? 'Make the Panel Shorter' : 'Make the Panel Taller'} onClick={() => { if (!dragged.current) onTall(!tall); }} />
        <h1 id="panelTitle">{title}</h1>
        <div className="ptabs">
          <div className="seg" role="tablist" aria-label="Options" onKeyDown={onTabKey}>
            {TABS.map((t) => <button key={t.key} role="tab" data-tab={t.key} id={'tab-' + t.key} aria-controls="scroll" aria-selected={tab === t.key} tabIndex={tab === t.key ? 0 : -1} className={tab === t.key ? 'on' : ''} onClick={() => pickTab(t.key)}>{t.label}</button>)}
          </div>
          <button id="panelClose" title="Close" aria-label="Close" onClick={onClose}><Icon name="close" /></button>
        </div>
      </div>
      <div id="scroll" ref={scroll} role="tabpanel" aria-labelledby={'tab-' + tab}>
        {tab === 'rooms' && plan && <ViewList views={plan.views} current={viewIndex} fits={fits} onSelect={onView} />}

        {tab === 'design' && plan && (
          <>
            {AREAS.map((area) => {
              const list = choices.filter((c) => c.area === area);
              return !!list.length && <section key={area}><h2 className="sec">{area}</h2><div className="grp">{list.map(choiceRow)}</div></section>;
            })}
            {(changed > 0 || onUndo) && (
              <div className="grp reset"><button onClick={changed > 0 ? onReset : onUndo!}>
                <Icon name="undo" size={18} /><span>{changed > 0 ? 'Back to the plan’s own design' : 'Undo'}{changed > 0 && <small>{changed === 1 ? '1 choice changed' : `${changed} choices changed`}</small>}</span>
              </button></div>
            )}
            <div className="grp about"><Disclosure id="about" label="About this plan" open={row === 'about'} onToggle={() => toggleRow('about')}><p className="info" id="info">{plan.info}</p></Disclosure></div>
          </>
        )}

        {tab === 'display' && (
          <>
            <section><h2 className="sec">In the rooms</h2><div className="grp">
              {toggle('night', 'Night', 'Dark outside, lamps on')}
              {curtains()}
              {leaves('door', 'Doors', 'All doors')}
              {cabinets()}
              {leaves('window', 'Windows', 'All windows')}
              {toggle('fc', 'False ceiling and lights')}
            </div></section>
            <section><h2 className="sec">Planning</h2><div className="grp">
              {toggle('lab', 'Room names and sizes')}
              {!!plan?.power && toggle('pwr', 'Power and appliances', 'Every socket, and what plugs in there')}
              {!!plan?.network && toggle('net', 'Network and Wi-Fi', 'Switch, Wi-Fi units and signal')}
              {toggle('ac', 'Aircon trunking')}
            </div></section>
            {opts.pwr && !!plan?.power && <PowerList points={powerPoints} allowance={plan.power.allowance} onGo={onSocket} />}
            {opts.net && !!plan?.network && <NetworkList net={plan.network} points={netPoints} set={opts.wifi} map={opts.sig} onOption={onOption} onGo={onSocket} />}
            <section><h2 className="sec">Graphics</h2><div className="grp">
              <Switch label="Realistic rendering" note="Turn off if this device is slow" on={hq} onChange={onHq} />
              {hq && <Switch label="Full shading while moving" note="Needs a fast device" on={liveShading} onChange={onLiveShading} />}
            </div></section>
          </>
        )}
      </div>
    </aside>
  );
}

function Swatch({ sw }: { sw: [string, string, string] }) {
  return <i className="sw" aria-hidden="true">{sw.map((c, i) => <b key={i} style={{ background: c }} />)}</i>;
}
