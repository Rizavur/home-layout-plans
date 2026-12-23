import Icon from './Icon';
import { PLANS, previewUrl } from '../config/data';
import Costs, { sgd } from './Costs';

/** Home page: one card per plan with its plan-view preview, then the cost comparison. */

interface LandingProps {
  visible: boolean;
  onOpenPlan: (key: string) => void;
  onCompare: () => void;
}

export default function Landing({ visible, onOpenPlan, onCompare }: LandingProps) {
  return (
    <div id="landing" className={visible ? '' : 'hidden'} aria-hidden={!visible}>
      <div className="lwrap">
        <header className="topline">
          <div>
            <h1 className="site">Lakeside View Plans</h1>
            <p className="lede">{PLANS.length} layouts for the 5-room flat, each in 3D with costs.</p>
          </div>
          <button className="btn ghost" onClick={onCompare}>Compare Living Rooms <span className="arr"><Icon name="arrowRight" size={16} /></span></button>
        </header>
        <div id="cards">
          {PLANS.map((p, n) => (
            <button key={p.key} className={p.tint ? `card tint-${p.tint}` : 'card'} style={{ animationDelay: `${n * 0.04}s` }} onClick={() => onOpenPlan(p.key)}
              aria-label={`Open ${p.title}`}>
              <div className="shot"><img src={previewUrl(p.key)} alt="" decoding="async" loading={n < 3 ? 'eager' : 'lazy'} width={1200} height={744} /></div>
              <div className="body">
                <div className="head">
                  <span className="letter" aria-hidden="true">{p.key.toUpperCase()}</span>
                  <h3>{p.title.replace(/^Plan [A-Z] – /, '')}</h3>
                </div>
                <ul>{p.bullets.map((b) => <li key={b}>{b}</li>)}</ul>
                {p.cost && <div className="cost"><span>Estimated total</span><b>{sgd(p.cost.total)}</b></div>}
                <span className="go">Open Plan <span className="arr"><Icon name="chevronRight" size={16} /></span></span>
              </div>
            </button>
          ))}
        </div>
        <Costs />
        <p className="fine">Browser mock-ups – furniture is simplified compared with the SketchUp files. Power points and aircon trunking are indicative only. HDB hands this flat type over with an open kitchen, so the closed-kitchen options add a new wall.</p>
      </div>
    </div>
  );
}
