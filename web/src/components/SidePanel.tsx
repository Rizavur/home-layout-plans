import { useRef } from 'react';
import Icon from './Icon';
import ViewList from './ViewList';
import { THEMES, CEILINGS } from '../config/data';
import type { PlanData, ViewOptions } from '../types';

const TOGGLES: [keyof ViewOptions, string][] = [
  ['fc', 'False ceiling & lights'],
  ['wood', 'Wood slats in ceiling recess'],
  ['lab', 'Room names & dimensions'],
  ['pwr', 'Power points'],
  ['ac', 'Aircon trunking'],
  ['cur', 'Curtains'],
  ['night', 'Night mood'],
];

interface SidePanelProps {
  /** narrow screens: slide-over open (on wide screens App hides the whole panel instead) */
  open: boolean;
  title: string;
  plan: PlanData | null;
  theme: string;
  onTheme: (key: string) => void;
  ceiling: string;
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
export default function SidePanel({ open, title, plan, theme, onTheme, ceiling, onCeiling, opts, onOption, hq, onHq, viewIndex, onView, onClose }: SidePanelProps) {
  const ceilings = Object.entries(CEILINGS).filter(([k]) => k === 'wave' || plan?.ceils?.includes(k));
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
  return (
    <aside id="panel" ref={sheet} className={open ? '' : 'closed'} aria-label="Layout options">
      <button className="grabber" aria-label="Close Options" onClick={onClose} onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} />
      <header onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp}>
        <div><div className="sub">Layout</div><h1 id="panelTitle">{title}</h1></div>
        <button id="panelClose" title="Close" aria-label="Close" onClick={onClose}><Icon name="close" /></button>
      </header>
      <div id="scroll">
        <div className="sec">Theme</div>
        <div id="themes">
          {Object.entries(THEMES).map(([k, t]) => (
            <button key={k} className={k === theme ? 'on' : ''} onClick={() => onTheme(k)}>
              <span className="sw">{t.sw.map((c) => <i key={c} style={{ background: c }} />)}</span>{t.name}
            </button>
          ))}
        </div>

        <div className="sec">False ceiling</div>
        <div id="ceils">
          {ceilings.map(([k, name]) => <button key={k} className={k === ceiling ? 'on' : ''} onClick={() => onCeiling(k)}>{name}</button>)}
        </div>

        <div className="sec">{plan?.modeLabel || 'Layout option'}</div>
        <select id="mode" value={opts.mode} onChange={(e) => onOption({ mode: e.target.value })}>
          {plan && Object.entries(plan.modes).map(([k, m]) => <option key={k} value={k}>{m.label}</option>)}
        </select>

        <div className="sec">Show</div>
        <div className="switches">
          {TOGGLES.map(([k, label]) => (
            <label key={k} className="tg">{label}<input type="checkbox" checked={!!opts[k]} onChange={(e) => onOption({ [k]: e.target.checked })} /></label>
          ))}
          <label className="tg">Realistic rendering (turn off on older devices)<input type="checkbox" checked={hq} onChange={(e) => onHq(e.target.checked)} /></label>
        </div>

        <div className="sec">Views by room</div>
        {plan && <ViewList views={plan.views} current={viewIndex} onSelect={onView} />}

        <div className="sec">About this plan</div>
        <div className="info" id="info">{plan?.info}</div>
      </div>
    </aside>
  );
}
