import { useMemo, useState } from 'react';
import Disclosure from './Disclosure';
import Icon from './Icon';
import Switch from './Switch';
import { PointRooms } from './PowerList';
import { BANDS, coverage } from '../lib/signal';
import type { NetworkPlan, PowerPoint, ViewOptions, WifiSet } from '../types';

const SETS: [WifiSet, string][] = [['shelf', '2 on shelves'], ['shelf3', '3 on shelves'], ['wall', '2 in the wall']];
const pct = (v: number) => `${Math.round(v * 100)}%`;
interface NetworkListProps { net: NetworkPlan; points: PowerPoint[]; set: WifiSet; map: boolean; onOption: (o: Partial<ViewOptions>) => void; onGo: (id: string) => void }

/** The network plan: which Wi-Fi units, how far they reach, and every point and box by room. */
export default function NetworkList({ net, points, set, map, onOption, onGo }: NetworkListProps) {
  const [room, setRoom] = useState<string | null>(null);
  const reach = useMemo(() => coverage(net, set), [net, set]), weak = reach.rooms.filter(([, v]) => v < 0.8).sort((a, b) => a[1] - b[1]);
  const buy = points.filter((p) => p.cost && p.dev !== 'plate'), cost = buy.reduce((s, p) => s + p.cost!, 0), add = points.filter((p) => p.cost && p.dev === 'plate').reduce((s, p) => s + p.cost!, 0);
  return (
    <section id="networkList"><h2 className="sec">Network and Wi-Fi</h2>
      <div className="seg wide" role="group" aria-label="Wi-Fi units">
        {SETS.map(([k, label]) => <button key={k} className={k === set ? 'on' : ''} aria-pressed={k === set} onClick={() => onOption({ wifi: k })}>{label}</button>)}
      </div>
      <p className="reach">Good signal in about {pct(reach.all)} of the flat.{weak.length > 0 && ` Weaker: ${weak.map(([r, v]) => `${r.toLowerCase()} (${pct(v)})`).join(', ')}.`}</p>
      <div className="grp"><Switch label="Signal map" note="An estimate, drawn on the floor" on={map} onChange={(on) => onOption({ sig: on })} /></div>
      {map && <p className="key bands">{BANDS.map(([, c, name]) => <span key={name}><i style={{ background: c }} />{name}</span>)}</p>}
      <p className="key"><span className="have"><Icon name="check" size={14} />Already there</span><span className="add"><Icon name="plus" size={14} />To add</span></p>
      <div className="grp">
        <PointRooms id="network" points={points} room={room} onRoom={setRoom} onGo={onGo} />
        <Disclosure id="network-buy" label="What to buy" value={`About S$${cost.toLocaleString('en-SG')}`} open={room === 'buy'} onToggle={() => setRoom(room === 'buy' ? null : 'buy')}>
          <div className="info">
            {buy.map((p) => <p key={p.id} className="line"><span>{p.short === 'Wi-Fi unit 1' && p.dev === 'unit' ? 'Wi-Fi units 1 and 2, router included' : p.what}</span><span>S${p.cost}</span></p>)}
            {set === 'wall' && <p>Add about S$100 if your broadband provider gives no router.</p>}
            <p>{set === 'shelf' ? 'This equipment is in the plan’s total cost, under Appliances.' : 'The plan’s total cost has the 2 units on shelves and a plain switch, about S$319.'}{add ? ` The network points to add or move, about S$${add}, are in it too, under Renovation.` : ''}</p>
            <p>Positions were read from HDB’s virtual tour. Check them, and look for a socket inside the main-door cupboard, at key collection.</p>
          </div>
        </Disclosure>
      </div>
    </section>
  );
}
