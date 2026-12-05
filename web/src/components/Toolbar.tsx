import { useEffect, useRef, useState } from 'react';
import Icon from './Icon';
import type { Tool } from '../types';

const TOOLS: { id: Tool; icon: string; label: string; key: string; title: string }[] = [
  { id: 'orbit', icon: 'orbit', label: 'Orbit', key: 'O', title: 'Orbit (O)' },
  { id: 'pan', icon: 'pan', label: 'Pan', key: 'H', title: 'Pan (H)' },
  { id: 'zoom', icon: 'zoom', label: 'Zoom', key: 'Z', title: 'Zoom (Z)' },
  { id: 'look', icon: 'eye', label: 'Look', key: 'L', title: 'Look around (L)' },
  { id: 'tape', icon: 'tape', label: 'Tape', key: 'T', title: 'Tape measure (T)' },
];

const HINTS: Record<Tool, string> = {
  look: 'Look around (L): drag the view – it follows your pointer · scroll to zoom · W A S D or arrow keys to walk',
  orbit: 'Orbit (O): drag to rotate · scroll to zoom · right-drag or Shift-drag to pan',
  pan: 'Pan (H): drag to slide the view · scroll to zoom · right-drag to orbit',
  zoom: 'Zoom (Z): drag up/down to zoom · scroll also zooms towards the cursor',
  tape: 'Tape measure (T): click two points to measure · Esc clears · right-drag to orbit · scroll to zoom',
};

/** Navigation tools (like SketchUp) plus the photo and AI render buttons, bottom right. */
interface ToolbarProps {
  tool: Tool;
  onTool: (tool: Tool) => void;
  onFit: () => void;
  onAiRender: () => void;
  onZip: () => void;
  onPhoto: () => void;
  onWalk: () => void;
  /** Street view: called while the person is dragged (null = left the view) and once when dropped */
  onPersonMove: (x: number, y: number) => void;
  onPersonDrop: (x: number, y: number) => boolean;
  onPersonCancel: () => void;
}

/** The person you drag onto the plan to stand there (like Street View). Also works by tapping it, then the floor. */
function PersonButton({ onMove, onDrop, onCancel }: { onMove: (x: number, y: number) => void; onDrop: (x: number, y: number) => boolean; onCancel: () => void }) {
  const [drag, setDrag] = useState<{ x: number; y: number } | null>(null);
  const [armed, setArmed] = useState(false);
  const start = useRef<{ x: number; y: number } | null>(null);
  const down = (e: React.PointerEvent) => {
    e.preventDefault(); (e.target as Element).setPointerCapture?.(e.pointerId);
    start.current = { x: e.clientX, y: e.clientY };
  };
  const move = (e: React.PointerEvent) => {
    if (!start.current) return;
    if (!drag && Math.hypot(e.clientX - start.current.x, e.clientY - start.current.y) < 6) return;
    setDrag({ x: e.clientX, y: e.clientY }); onMove(e.clientX, e.clientY);
  };
  const up = (e: React.PointerEvent) => {
    const s = start.current; start.current = null;
    if (!s) return;
    if (drag) { setDrag(null); if (!onDrop(e.clientX, e.clientY)) onCancel(); return; }
    setArmed((a) => !a);       // a tap: the next tap on the floor puts you there
  };
  useEffect(() => {
    if (!armed) return;
    const tap = (e: PointerEvent) => {
      if ((e.target as HTMLElement).closest('#tools, #panel, header, nav, .stepper')) return;
      if ((e.target as HTMLElement).tagName !== 'CANVAS') return;
      e.preventDefault(); e.stopPropagation();
      setArmed(false); if (!onDrop(e.clientX, e.clientY)) onCancel();
    };
    const hover = (e: PointerEvent) => { if ((e.target as HTMLElement).tagName === 'CANVAS') onMove(e.clientX, e.clientY); };
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') { setArmed(false); onCancel(); } };
    window.addEventListener('pointerdown', tap, true); window.addEventListener('pointermove', hover); window.addEventListener('keydown', esc);
    return () => { window.removeEventListener('pointerdown', tap, true); window.removeEventListener('pointermove', hover); window.removeEventListener('keydown', esc); };
  }, [armed, onDrop, onMove, onCancel]);
  return (
    <>
      <button className={'person' + (armed ? ' on' : '')} title="Street view: drag the person onto the plan (or tap it, then tap the floor) to stand there"
        aria-label="Street view" aria-pressed={armed} onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={() => { start.current = null; setDrag(null); onCancel(); }}>
        <Icon name="person" size={18} /> <span className="t">Stand here</span>
      </button>
      {drag && <div id="personGhost" style={{ left: drag.x, top: drag.y }} aria-hidden="true"><Icon name="person" size={26} /></div>}
      {armed && <div id="personTip" className="glass" role="status">Tap the floor where you want to stand · Esc to cancel</div>}
    </>
  );
}

export default function Toolbar({ tool, onTool, onFit, onAiRender, onZip, onPhoto, onWalk, onPersonMove, onPersonDrop, onPersonCancel }: ToolbarProps) {
  // On phones only the most used tools stay in the bar; the rest move into a More menu (opt = optional in the bar).
  const [more, setMore] = useState(false);
  const menu = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!more) return;
    const close = (e: PointerEvent) => { if (!menu.current?.contains(e.target as Node) && !(e.target as HTMLElement).closest('.more')) setMore(false); };
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') setMore(false); };
    window.addEventListener('pointerdown', close); window.addEventListener('keydown', esc);
    menu.current?.querySelector('button')?.focus();
    return () => { window.removeEventListener('pointerdown', close); window.removeEventListener('keydown', esc); };
  }, [more]);
  const PRIMARY: Tool[] = ['orbit', 'pan', 'look'];
  const extra: { icon: string; label: string; run: () => void; on?: boolean }[] = [
    ...TOOLS.filter((t) => !PRIMARY.includes(t.id)).map((t) => ({ icon: t.icon, label: t.id === 'zoom' ? 'Zoom' : 'Tape Measure', run: () => onTool(t.id), on: tool === t.id })),
    { icon: 'fit', label: 'Zoom to Fit', run: onFit },
    { icon: 'camera', label: 'Photo', run: onPhoto },
    { icon: 'sparkles', label: 'AI Render', run: onAiRender },
    { icon: 'archive', label: 'Download All Scenes', run: onZip },
  ];
  return (
    <>
      <div id="tools" className="glass" role="toolbar" aria-label="View tools">
        {TOOLS.map((t) => (
          <button key={t.id} title={t.title} aria-label={t.label} aria-pressed={tool === t.id} className={(tool === t.id ? 'on' : '') + (PRIMARY.includes(t.id) ? '' : ' opt')} onClick={() => onTool(t.id)}>
            <Icon name={t.icon} size={18} /> <span className="t">{t.label}</span> <kbd>{t.key}</kbd>
          </button>
        ))}
        <button className="opt" title="Zoom extents (Shift+Z)" aria-label="Zoom to Fit" onClick={onFit}><Icon name="fit" size={18} /> <span className="t">Fit</span> <kbd>⇧Z</kbd></button>
        <span className="sep" aria-hidden="true" />
        <PersonButton onMove={onPersonMove} onDrop={onPersonDrop} onCancel={onPersonCancel} />
        <button className="ai" title="360° walk: stand in each room, look all around, tap the floor circles to move" aria-label="360° Walk" onClick={onWalk}><Icon name="globe" size={18} /> <span className="t">360° Walk</span></button>
        <button className="ai opt" title="Photo: path-trace this view in the browser (real light bounces, glass, reflections)" aria-label="Photo" onClick={onPhoto}><Icon name="camera" size={18} /> <span className="t">Photo</span></button>
        <button className="ai opt" title="Photo-real render with AI" aria-label="AI Render" onClick={onAiRender}><Icon name="sparkles" size={18} /> <span className="t">AI Render</span></button>
        <button className="ai opt" title="Download every scene of this plan with its ChatGPT prompt (ZIP)" aria-label="Download All Scenes" onClick={onZip}><Icon name="archive" size={18} /> <span className="t">All Scenes</span></button>
        <button className="more" title="More tools" aria-label="More" aria-haspopup="menu" aria-expanded={more} onClick={() => setMore((m) => !m)}><Icon name="ellipsis" size={18} /></button>
      </div>
      {more && (
        <div id="moreMenu" className="glass" role="menu" ref={menu}>
          {extra.map((x) => (
            <button key={x.label} role="menuitem" className={x.on ? 'on' : ''} onClick={() => { setMore(false); x.run(); }}><Icon name={x.icon} size={20} /> {x.label}</button>
          ))}
        </div>
      )}
    </>
  );
}

/** Short how-to for the active tool; fades out after a few seconds. */
export function ToolHint({ tool }: { tool: Tool }) {
  const [shown, setShown] = useState(false);
  useEffect(() => { setShown(true); const t = setTimeout(() => setShown(false), 6000); return () => clearTimeout(t); }, [tool]);
  return <div id="hint" className="glass" style={{ opacity: shown ? 1 : 0 }}>{HINTS[tool] || ''}</div>;
}
