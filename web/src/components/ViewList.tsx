import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import Disclosure from './Disclosure';
import { ROOMS, groupViews, roomOf, shortName } from '../config/rooms';
import type { View } from '../types';

interface ViewListProps {
  views: View[];
  current: number;
  /** does this scene show the layout chosen now? */
  fits: (view: View) => boolean;
  onSelect: (index: number) => void;
}

const WHOLE = ROOMS[0][0];
/** Rooms: a tap goes there and lists its other views. The open room follows the scene on screen; looking at the whole flat,
 *  all rooms stay shut so that the list of rooms shows. */
export default function ViewList({ views, current, fits, onSelect }: ViewListProps) {
  const here = views[current] ? roomOf(views[current].name) : null;
  const [open, setOpen] = useState<string | null>(here === WHOLE ? null : here);
  const list = useRef<HTMLDivElement>(null);
  useEffect(() => { setOpen((o) => (here === WHOLE && o !== WHOLE ? null : here)); }, [here]);
  // a tapped room stays under the finger while the one above it shuts; then the scene on screen is brought into sight
  const held = useRef<{ el: HTMLElement; top: number } | null>(null);
  const hold = (room: string) => { const el = list.current?.querySelector<HTMLElement>(`[data-row="room-${CSS.escape(room)}"]`); if (el) held.current = { el, top: el.getBoundingClientRect().top }; };
  useLayoutEffect(() => {
    const box = list.current?.closest<HTMLElement>('#scroll'), h = held.current; held.current = null; if (!box) return;
    if (h) box.scrollTop += h.el.getBoundingClientRect().top - h.top;
    const row = list.current!.querySelector<HTMLElement>('.dis.open'), on = row?.querySelector<HTMLElement>('.on') || row; if (!row || !on) return;
    const b = box.getBoundingClientRect(), r = row.getBoundingClientRect(), a = on.getBoundingClientRect();
    if (a.top >= b.top && Math.min(r.bottom, a.top + 180) <= b.bottom) return;
    box.scrollTop += (a.bottom - r.top < b.height - 24 ? r.top : a.top - 56) - b.top - 8;      // the room's name at the top, or the scene just below it
  }, [current, open]);
  const item = (i: number, full: boolean) => (
    <button key={i} className={i === current ? 'on' : ''} aria-current={i === current ? 'true' : undefined} onClick={() => onSelect(i)}>
      <span>{full && /^(Open|Closed) kitchen/.test(views[i].name) ? views[i].name : shortName(views[i].name)}</span>
    </button>
  );
  return (
    <div className="grp" id="views" ref={list}>
      {groupViews(views).map(([room, all]) => {
        const mine = all.filter((i) => fits(views[i])), other = all.filter((i) => !fits(views[i])), first = mine[0] ?? all[0];
        if (all.length === 1) return (
          <div key={room} className="dis"><button className={'dhead' + (first === current ? ' cur' : '')} aria-current={first === current ? 'true' : undefined} onClick={() => onSelect(first)}><span>{room}</span></button></div>
        );
        return (
          <Disclosure key={room} id={'room-' + room} label={room} open={open === room} current={room === here}
            onToggle={() => { hold(room); if (open === room) { setOpen(null); return; } setOpen(room); if (room !== here) onSelect(first); }}>
            {mine.map((i) => item(i, false))}
            {!!other.length && <><p className="dsub">With another layout</p>{other.map((i) => item(i, true))}</>}
          </Disclosure>
        );
      })}
    </div>
  );
}
