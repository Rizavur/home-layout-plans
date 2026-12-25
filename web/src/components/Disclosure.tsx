import type { ReactNode } from 'react';
import Icon from './Icon';

/** A row that opens in place: what it is, what is chosen now, and the details under it. */
interface DisclosureProps { id: string; label: string; value?: ReactNode; open: boolean; current?: boolean; onToggle: () => void; children: ReactNode }

export default function Disclosure({ id, label, value, open, current, onToggle, children }: DisclosureProps) {
  const body = 'body-' + id.replace(/\W+/g, '-');
  return (
    <div className={'dis' + (open ? ' open' : '')} data-row={id}>
      <button className={'dhead' + (current ? ' cur' : '')} aria-expanded={open} aria-controls={open ? body : undefined} onClick={onToggle}>
        <span>{label}{value && <small>{value}</small>}</span><Icon name="chevronRight" size={16} className="hi chev" />
      </button>
      {open && <div className="dbody" id={body} role="group" aria-label={label}>{children}</div>}
    </div>
  );
}
