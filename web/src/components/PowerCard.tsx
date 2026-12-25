import Icon from './Icon';
import { powerIcon } from '../engine/power';
import type { PowerPoint } from '../types';

const cm = (z: number) => `${Math.round(z / 10)} cm from the floor`;
export const powerKind = (p: PowerPoint): string => p.tag || (p.kind === 'have' ? 'Already there' : p.kind === 'move' ? 'To move here' : p.kind === 'own' ? 'To add, on its own circuit' : 'To add');
export const outlets = (p: PowerPoint): string => (p.dev ? (p.dev === 'plate' ? 'network outlet' : '') : p.n ? `${p.n} outlet${p.n > 1 ? 's' : ''}` : p.p[4] > 1500 ? 'plate' : 'switch');

/** What a tapped socket is for: one entry for each plate at that spot. */
export default function PowerCard({ points, onGo, onClose }: { points: PowerPoint[]; onGo: ((id: string) => void) | null; onClose: () => void }) {
  if (!points.length) return null;
  return (
    <div id="powerCard" className="glass" role="dialog" aria-label={points[0].dev ? 'Network' : 'Socket'}>
      <button className="iconbtn" aria-label="Close" onClick={onClose}><Icon name="close" size={18} /></button>
      {points.map((p) => (
        <div key={p.id} className="pw">
          <b>{p.what}</b>
          <span className={p.kind === 'have' ? 'have' : 'add'}><Icon name={powerIcon(p)} size={15} />{powerKind(p)}</span>
          <small>{[outlets(p), p.cup ? 'inside the main-door cupboard' : cm(p.p[4]), p.w ? `up to ${p.w.toLocaleString('en-SG')} W` : '', p.cost ? `about S$${p.cost}` : ''].filter(Boolean).join(' · ')}</small>
          {p.note && <p>{p.note}</p>}
          {onGo && <button className="go" onClick={() => onGo(p.id)}>Show it</button>}
        </div>
      ))}
    </div>
  );
}
