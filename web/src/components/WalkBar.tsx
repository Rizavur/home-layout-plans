import { useRef, useState } from 'react';
import Icon from './Icon';
import type { Viewer } from '../engine/Viewer';
import { saveFile } from '../lib/save';
import { checkToken, deletePanoramas, getToken, savePanorama, setToken, REPO } from '../lib/github';
import { PLANS } from '../config/data';

interface WalkBarProps {
  viewer: Viewer | null;
  /** bumps whenever the walk changes, so this bar redraws */
  version: number;
  planShort: string;
  /** open another plan (for rendering every plan in one go) */
  onOpenPlan: (key: string) => Promise<void>;
}

const QUALITY = {
  draft: { label: 'Draft · 2K, 96 passes', width: 2048, samples: 96 },
  standard: { label: 'Standard · 4K, 256 passes', width: 4096, samples: 256 },
  high: { label: 'High · 6K, 512 passes', width: 6144, samples: 512 },
  best: { label: 'Best · 6K, 1,024 passes', width: 6144, samples: 1024 },
} as const;
type Scope = 'point' | 'plan' | 'all';
const SCOPES: { key: Scope; label: string }[] = [{ key: 'point', label: 'This Point' }, { key: 'plan', label: 'This Plan' }, { key: 'all', label: 'All Plans' }];
type Quality = keyof typeof QUALITY;

/**
 * 360° walk controls: the room points, and rendering path-traced 360° photos once (on a strong machine) and saving
 * them to the site's repository, after which every device just shows the saved photo.
 */
export default function WalkBar({ viewer, version, planShort, onOpenPlan }: WalkBarProps) {
  const [quality, setQuality] = useState<Quality>('high');
  const [scope, setScope] = useState<Scope>('plan');
  const [replace, setReplace] = useState(true);
  const [busy, setBusy] = useState(false);
  const [job, setJob] = useState<{ point: string; n: number; of: number; done: number; total: number; plan?: string } | null>(null);
  const [msg, setMsg] = useState('');
  const [keyOpen, setKeyOpen] = useState(false);
  const [keyText, setKeyText] = useState(getToken());
  const cancel = useRef(false);
  const [pending, setPending] = useState<{ blob: Blob; name: string } | null>(null);
  const lastBlob = useRef<Blob | null>(null);
  void version;
  const w = viewer?.walk;
  if (!viewer || !w || !w.active) return null;
  const here = w.points[w.idx];
  const total = w.points.length, saved = w.savedCount();

  const shortOf = () => PLANS.find((p) => p.key === viewer.planKey)?.short || planShort;
  /** Render the given points of the open plan; false when stopped. */
  const renderPoints = async (which: number[], planLabel?: string): Promise<boolean> => {
    const q = QUALITY[quality];
    for (let k = 0; k < which.length; k++) {
      const i = which[k], p = w.points[i];
      if (i !== w.idx) { w.go(i, true); await new Promise((r) => setTimeout(r, 80)); }
      setJob({ point: p.name, plan: planLabel, n: k + 1, of: which.length, done: 0, total: q.samples });
      const blob = await viewer.bakePanorama(p.x, p.y, q.width, q.samples, (done, tot) => setJob((j) => (j ? { ...j, done, total: tot } : j)), () => cancel.current);
      if (!blob) { setJob(null); setMsg('Stopped.'); return false; }
      const url = URL.createObjectURL(blob); lastBlob.current = blob;
      if (getToken()) {
        try {
          setJob((j) => (j ? { ...j, done: j.total } : j)); setMsg(`Saving ${p.name}…`);
          w.manifest = await savePanorama(w.filePath(i), blob, w.setupKey(), p.name, `360° photo: ${shortOf()} – ${p.name}`);
          w.showLocal(i, url);
          setMsg(`Saved ${p.name}. Other devices show it in about a minute.`);
        } catch (e) {
          setMsg(`Could not save to GitHub (${(e as Error).message}). Use Save below to keep it.`);
          download(url, p.name); setJob(null); return false;
        }
      } else {
        download(url, p.name);
        setMsg('Ready to save. Add a GitHub key (key button) to save 360° photos for every device.');
        setJob(null); return false;
      }
    }
    return true;
  };
  const pick = () => w.points.map((_, i) => i).filter((i) => replace || !w.hasSaved(i));
  const render = async () => {
    cancel.current = false; setMsg('');
    if (scope === 'point') await renderPoints([w.idx]);
    else if (scope === 'plan') await renderPoints(pick());
    else {
      for (const pl of PLANS) {
        if (cancel.current) break;
        if (pl.key !== viewer.planKey) {
          setJob({ point: 'opening plan…', plan: pl.short, n: 0, of: 0, done: 0, total: 1 });
          await onOpenPlan(pl.key); w.enter(); await new Promise((r) => setTimeout(r, 300));
        }
        if (!(await renderPoints(pick(), pl.short))) break;
      }
      if (!cancel.current) setMsg('All plans done.');
    }
    setJob(null);
  };
  const remove = async () => {
    if (!getToken()) { setKeyOpen(true); setMsg('Deleting saved 360° photos needs the GitHub key.'); return; }
    const what = scope === 'point' ? `the saved 360° photo of ${w.points[w.idx].name} (this look)` : scope === 'plan' ? `every saved 360° photo of ${shortOf()} (all looks)` : 'every saved 360° photo of every plan';
    if (!confirm(`Delete ${what}? Other devices will show the live 3D view until you render again.`)) return;
    const key = w.setupKey(), plan = viewer.planKey + '|', name = w.points[w.idx].name;
    setBusy(true); setMsg('Deleting…');
    try {
      const r = await deletePanoramas((k, pt) => scope === 'all' || (scope === 'plan' ? k.startsWith(plan) : k === key && pt === name), `Delete 360° photos: ${scope === 'all' ? 'all plans' : shortOf()}`);
      w.manifest = r.manifest; w.forget(); viewer.invalidate();
      setMsg(r.removed ? `Deleted ${r.removed} saved 360° photo${r.removed > 1 ? 's' : ''}. Other devices update in about a minute.` : 'Nothing saved to delete.');
    } catch (e) { setMsg(`Could not delete (${(e as Error).message}).`); }
    setBusy(false);
  };

  // the render finished long after the tap, so phones need a fresh tap to save: keep it for the Save button
  const download = (url: string, name: string) => { void url; setPending({ blob: lastBlob.current!, name: `${planShort} – ${name} (360).jpg` }); };
  const toRender = scope === 'point' ? 1 : scope === 'plan' ? pick().length : null;

  const saveKey = async () => {
    setToken(keyText);
    if (!keyText) { setKeyOpen(false); setMsg('GitHub key removed from this browser.'); return; }
    try { const name = await checkToken(); setKeyOpen(false); setMsg(`Key works – 360° photos will be saved to ${name}.`); }
    catch (e) { setMsg((e as Error).message); }
  };

  return (
    <div id="walkBar" className="glass">
      <div className="wb-head">
        <div className="wb-title">
          <span className="mono tag">360° walk</span>
          <b>{here?.name}</b>
          <span className={w.panoTex ? 'wb-chip on' : 'wb-chip'}>{w.panoTex ? 'Saved 360° photo' : 'Live 3D view'}</span>
        </div>
        <button className="wb-x" title="Leave the 360° walk" aria-label="Leave 360° Walk" onClick={() => w.exit()}><Icon name="close" size={16} /></button>
      </div>
      <div className="wb-points">
        {w.points.map((p, i) => (
          <button key={p.name} className={(i === w.idx ? 'on ' : '') + (w.hasSaved(i) ? 'saved' : '')} onClick={() => w.go(i)} disabled={!!job}>{p.name}</button>
        ))}
      </div>
      {job ? (
        <div className="wb-job">
          <div className="wb-jt"><b>{job.plan ? `${job.plan} · ` : ''}{job.point}</b><span>{job.of > 1 ? `point ${job.n} of ${job.of} · ` : ''}{job.done} / {job.total} passes</span></div>
          <div className="pb-bar"><i style={{ width: Math.round(job.done / Math.max(1, job.total) * 100) + '%' }} /></div>
          <button className="wb-btn" onClick={() => { cancel.current = true; }}>Stop</button>
        </div>
      ) : (
        <>
          <div className="wb-actions">
            <div className="seg" role="group" aria-label="What to render">
              {SCOPES.map((o) => <button key={o.key} className={scope === o.key ? 'on' : ''} aria-pressed={scope === o.key} onClick={() => setScope(o.key)}>{o.label}</button>)}
            </div>
            <select value={quality} onChange={(e) => setQuality(e.target.value as Quality)} title="Size and number of passes of the 360° photo" aria-label="Quality">
              {Object.entries(QUALITY).map(([k, q]) => <option key={k} value={k}>{q.label}</option>)}
            </select>
            {scope !== 'point' && <label className="wb-check"><input type="checkbox" checked={replace} onChange={(e) => setReplace(e.target.checked)} /> Replace saved</label>}
          </div>
          <div className="wb-actions">
            <button className="wb-btn pri" disabled={busy || toRender === 0} onClick={() => void render()}>
              <Icon name="camera" size={15} /> {scope === 'point' ? 'Render This Point' : scope === 'plan' ? `Render ${toRender} Point${toRender === 1 ? '' : 's'}` : 'Render All Plans'}
            </button>
            <button className="wb-btn danger" disabled={busy} onClick={() => void remove()}><Icon name="trash" size={15} /> Delete Saved</button>
            <button className={'wb-btn icon' + (getToken() ? ' ok' : '')} onClick={() => setKeyOpen((o) => !o)} title="GitHub key for saving 360° photos" aria-label="GitHub Key"><Icon name="key" size={15} /></button>
            <span className="wb-count">{saved}/{total} saved for this look</span>
          </div>
        </>
      )}
      {keyOpen && !job && (
        <div className="wb-key">
          <p>Saving needs a GitHub fine-grained token with <b>Contents: read and write</b> on <span className="mono">{REPO}</span> only. It stays in this browser.</p>
          <div className="wb-keyrow">
            <input type="password" value={keyText} placeholder="github_pat_…" onChange={(e) => setKeyText(e.target.value)} />
            <button className="wb-btn" onClick={() => void saveKey()}><Icon name="cloudUp" size={15} /> Save Key</button>
          </div>
        </div>
      )}
      {msg && <p className="wb-msg">{msg}</p>}
      {pending && <div className="wb-actions"><button className="wb-btn" onClick={() => { saveFile(pending.blob, pending.name); setPending(null); }}><Icon name="download" size={15} /> Save {pending.name.split(' – ').pop()}</button></div>}
      <p className="wb-hint">Drag to look around · click a circle on the floor to walk there. A saved photo matches one look: plan, theme, ceiling, layout option and day/night. All Plans renders each plan at its default layout option with the current theme.</p>
    </div>
  );
}
