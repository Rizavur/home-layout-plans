import Icon from './Icon';
import { PLANS } from '../config/data';

/** Top of the viewer: home, plan letters, current scene, full view, and the button that shows / hides the side panel. */
interface TopBarProps {
  planKey: string | null;
  /** room group of the current scene */
  room: string;
  /** short scene name */
  title: string;
  onHome: () => void;
  onPlan: (key: string) => void;
  onFullView: () => void;
  onTogglePanel: () => void;
  panelShown: boolean;
}

export default function TopBar({ planKey, room, title, onHome, onPlan, onFullView, onTogglePanel, panelShown }: TopBarProps) {
  return (
    <div id="topbar">
      <button id="homeBtn" className="glass" title="All plans" aria-label="All Plans" onClick={onHome}><Icon name="home" size={19} /></button>
      <div id="planPills" className="glass" role="group" aria-label="Plan">
        {PLANS.map((p) => (
          <button key={p.key} title={p.title} aria-label={p.title} aria-pressed={p.key === planKey} className={p.key === planKey ? 'on' : ''} onClick={() => onPlan(p.key)}>{p.key.toUpperCase()}</button>
        ))}
      </div>
      <div id="titleWrap" className="glass">
        <div id="viewRoom">{room}</div>
        {/* key restarts the little swap animation whenever the scene changes */}
        <div id="title" key={title} className="swap">{title}</div>
      </div>
      <button id="fullBtn" className="glass" title="Full view (F)" aria-label="Full View" onClick={onFullView}><Icon name="fullView" /></button>
      <button id="toggle" className={'glass' + (panelShown ? ' on' : '')} aria-expanded={panelShown} onClick={onTogglePanel}><Icon name="options" /> Options</button>
    </div>
  );
}
