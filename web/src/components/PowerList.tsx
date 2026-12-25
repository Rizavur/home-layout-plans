import { useState } from 'react';
import Disclosure from './Disclosure';
import Icon from './Icon';
import { powerKind, outlets } from './PowerCard';
import { powerIcon } from '../engine/power';
import type { PowerPoint } from '../types';

const ORDER = ['Kitchen', 'Service yard', 'Living room', 'Dining', 'Study', 'Master bedroom', 'Bedroom 2', 'Bedroom 3', 'Maid room', 'Main door', 'Bathrooms'];
const count = (l: PowerPoint[]) => { const add = l.filter((p) => p.kind !== 'have').length, have = l.length - add; return [have && `${have} there`, add && `${add} to add`].filter(Boolean).join(', '); };

/** The points of each room; a tap stands you in front of one. */
export function PointRooms({ id, points, room, onRoom, onGo }: { id: string; points: PowerPoint[]; room: string | null; onRoom: (r: string | null) => void; onGo: (id: string) => void }) {
  const rooms = ORDER.map((r) => [r, points.filter((p) => p.room === r)] as const).filter(([, l]) => l.length);
  return <>
    {rooms.map(([r, l]) => (
      <Disclosure key={r} id={id + '-' + r} label={r} value={count(l)} open={room === r} onToggle={() => onRoom(room === r ? null : r)}>
        {[...l].sort((a, b) => +(a.kind === 'have') - +(b.kind === 'have')).map((p) => (
          <button key={p.id} className="prow" onClick={() => onGo(p.id)}>
            <i className={p.kind === 'have' ? 'have' : 'add'}><Icon name={powerIcon(p)} size={14} /></i>
            <span>{p.what}<small>{[powerKind(p), outlets(p), p.cost && `S$${p.cost}`].filter(Boolean).join(' · ')}</small></span>
          </button>
        ))}
      </Disclosure>
    ))}
  </>;
}

/** The power plan as a list: a room, its sockets and what goes on them; a tap stands you in front of one. */
export default function PowerList({ points, allowance, onGo }: { points: PowerPoint[]; allowance: number; onGo: (id: string) => void }) {
  const [room, setRoom] = useState<string | null>(null);
  const cost = points.reduce((s, p) => s + (p.cost || 0), 0);
  return (
    <section id="powerList"><h2 className="sec">Power and appliances</h2>
      <p className="key"><span className="have"><Icon name="check" size={14} />Already there</span><span className="add"><Icon name="plus" size={14} />To add</span><span className="add"><Icon name="bolt" size={14} />Own circuit</span></p>
      <div className="grp">
        <PointRooms id="power" points={points} room={room} onRoom={setRoom} onGo={onGo} />
        <Disclosure id="power-limits" label="Limits and cost" value={`To add: about S$${cost.toLocaleString('en-SG')}`} open={room === 'limits'} onToggle={() => setRoom(room === 'limits' ? null : 'limits')}>
          <div className="info">
            <p>The points to add come to about S${cost.toLocaleString('en-SG')}, an estimate. {cost <= allowance ? `The costs already allow S$${allowance.toLocaleString('en-SG')} for electrical work.` : `That is over the S$${allowance.toLocaleString('en-SG')} the costs allow for electrical work.`}</p>
            <p>A 40 A main switch gives about 9,200 W at once. The hob, the oven and the kettle together take about 8,500 W, so leave the electric heater, the washer and the dishwasher for later.</p>
            <p>No appliance may be rated above 15 A. A licensed electrical worker does the wiring.</p>
            <p>Positions were read from HDB’s virtual tour. Check at key collection: the exact spots, the aircon points, and the sockets inside the main-door cupboard and the shelter, which the tour does not show.</p>
          </div>
        </Disclosure>
      </div>
    </section>
  );
}
