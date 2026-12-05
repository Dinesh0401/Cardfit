import React, {useEffect, useState} from 'react';
import './CustomerDemo.css';
import UserCompare from './UserCompare';

const labels = {
  first_card: ['First card', 'Unknown credit score'],
  cashback_caps: ['Cashback comparison', 'Compare actual rewards after caps and fees'],
  repayment_risk: ['Repayment uncertainty', 'Rewards are not a reason to take on debt'],
  existing_card: ['Existing card', 'Check whether another card adds value'],
  variable_spend: ['Variable spending', 'Compare normal and lower-spend scenarios'],
};
const names = {'DEMO-2PCT': 'Fictional 2% cashback card', 'DEMO-5PCT': 'Fictional capped 5% cashback card'};
const money = value => Number.isSafeInteger(value)
  ? new Intl.NumberFormat('en-IN', {style: 'currency', currency: 'INR', maximumFractionDigits: 2}).format(value / 100)
  : 'Not calculated';

export function validateReport(report) {
  if (report?.schema !== 'fictional-customer-journeys-v1' ||
      report.actual_human_participants !== 0 ||
      !Array.isArray(report.journeys) || report.journeys.length !== 5 ||
      new Set(report.journeys.map(j => j.journey)).size !== 5 ||
      !report.journeys.every(j => Object.hasOwn(labels, j.journey) &&
        j.view?.fixture_mode === true && ['RECOMMEND', 'ABSTAIN'].includes(j.view.status) &&
        Array.isArray(j.view.cards) && j.view.cards.every(c => Object.hasOwn(names,c.card_id)) &&
        Array.isArray(j.view.alternatives) && Array.isArray(j.view.fictional_inputs?.spending_scenarios))) throw new Error('Unexpected demo report');
  return report;
}

function validateSources(snapshot) {
  const hosts = new Set(['www.hdfc.bank.in', 'www.icici.bank.in', 'www.axis.bank.in', 'www.sbicard.com']);
  if (snapshot?.schema !== 'issuer-source-monitor-v1' || snapshot.approved_policy_count !== 0 ||
      !Number.isFinite(Date.parse(snapshot.captured_at)) || !Array.isArray(snapshot.sources) ||
      !snapshot.sources.every(s => {
        try {
          const u = new URL(s.source_url);
          return u.protocol === 'https:' && hosts.has(u.hostname) && !u.username && !u.password &&
            s.eligible_for_recommendation === false && s.policy_status === 'UNVERIFIED' &&
            ['FETCHED_UNREVIEWED','PRODUCT_NOT_CONFIRMED','UNAVAILABLE'].includes(s.status) &&
            Array.isArray(s.annual_fee_observations_inr) &&
            s.annual_fee_observations_inr.every(v => Number.isSafeInteger(v) && v >= 0);
        } catch {return false;}
      })) throw new Error('Unexpected source report');
  return snapshot;
}

function Card({card}) {
  return <article className="cf-card">
    <div className="cf-card-head"><h3>{names[card.card_id]}</h3>
      <span className="cf-tag">{card.rank ? 'Demo rank ' + card.rank : 'Not ranked'} · {card.eligibility}</span></div>
    <p><strong>{card.heading}</strong></p>
    <p>{card.next_step}</p>
    <ul>{card.details.map(d => <li key={d}>{d}</li>)}</ul>
    <dl className="cf-metrics">
      <div><dt>Conservative incremental value</dt><dd>{money(card.worst_incremental_paise)}</dd></div>
      <div><dt>Best supplied scenario</dt><dd>{money(card.best_incremental_paise)}</dd></div>
    </dl>
    {card.breakdowns.map(b => <details key={b.scenario} open>
      <summary>{b.scenario.replaceAll('_',' ')} — {money(b.net_paise)} annual net</summary>
      <dl className="cf-breakdown">
        {[[ 'Rewards', b.rewards_paise], ['Fees', b.fees_paise], ['Taxes', b.tax_paise],
          ['Interest', b.interest_paise], ['Other costs', b.other_cost_paise],
          ['Existing alternative', b.alternative_net_paise], ['Incremental value', b.incremental_paise]]
          .map(([label,value]) => <div key={label}><dt>{label}</dt><dd>{money(value)}</dd></div>)}
      </dl>
    </details>)}
    {card.not_calculated_scenarios.length > 0 &&
      <p className="cf-note">Not calculated: {card.not_calculated_scenarios.join(', ')}. Missing information is not zero cost.</p>}
    <small>Policy {card.policy_version} · Fictional evidence date {card.evidence.verified_on}</small>
  </article>;
}

export default function CustomerDemo() {
  const [report, setReport] = useState(null);
  const [error, setError] = useState(false);
  const [selected, setSelected] = useState('cashback_caps');
  const [mode, setMode] = useState('loading');
  const [sources, setSources] = useState(null);
  const [sourceError, setSourceError] = useState(false);
  const [showExamples, setShowExamples] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    const load = async () => {
      try {
        if (process.env.REACT_APP_STATIC_ONLY === 'true') throw new Error('Static release');
        const r = await fetch('/api/v2/journeys', {signal: controller.signal});
        if (!r.ok) throw new Error('API unavailable');
        const data = validateReport(await r.json());
        setReport(data);
        setMode('api');

      } catch (e) {
        if (e.name === 'AbortError') return;
        try {
          const r = await fetch(process.env.PUBLIC_URL + '/customer-journeys.json', {signal: controller.signal});
          if (!r.ok) throw new Error('Demo unavailable');
          setReport(validateReport(await r.json()));
          setMode('static');

        } catch (fallback) {if (fallback.name !== 'AbortError') setError(true);}
      }
    };
    load();
    return () => controller.abort();
  }, []);
  useEffect(() => {
    if (!showExamples || mode === 'loading') return;
    const controller = new AbortController();
    setSourceError(false);
    setSources(null);
    const url = mode === 'api' ? '/api/v2/sources' : process.env.PUBLIC_URL + '/issuer-sources.json';
    fetch(url,{signal:controller.signal}).then(r=>{
      if(!r.ok)throw new Error('Source unavailable');
      return r.json();
    }).then(data=>setSources(validateSources(data))).catch(e=>{if(e.name!=='AbortError')setSourceError(true);});
    return ()=>controller.abort();
  },[showExamples,mode]);
  const view = report?.journeys.find(j => j.journey === selected)?.view;
  return <main className="cf-shell">
    <nav className="cf-topbar" aria-label="Main navigation"><span className="cf-brand"><span className="cf-brand-icon" aria-hidden="true">▰</span> CardFit<span className="cf-brand-ai"> AI</span></span><button type="button" className="cf-link-btn" onClick={()=>setShowExamples(v=>!v)}>{showExamples?'Back to compare':'Examples & sources'}</button></nav>
    <div hidden={showExamples}>
      <header className="cf-hero"><span className="cf-kicker">CREDIT CARD COMPARISON</span>
        <h1>Make your spending count.</h1>
        <p>Compare two cards and see how much you could save.</p>
      </header>
      <UserCompare online={mode === "api"} loading={mode === "loading"}/>
      <footer className="cf-footer"><span>No card numbers or bank login needed.</span><details><summary>Privacy &amp; important information</summary><p>Spending amounts are sent to calculate your results and aren't saved by this application. Hosting may retain request metadata. Estimates only; check bank terms before applying.</p></details></footer>
    </div>
    {showExamples && <section aria-label="Examples and sources">
    <h1>Examples &amp; sources</h1>
    <p>Sample comparisons and issuer page checks. These examples use fictional cards.</p>
    <p className="cf-muted">Decision data: {mode === 'api' ? 'Runtime Python API' : mode === 'static' ? 'Offline build snapshot' : 'Connecting…'}</p>
    <section className="cf-sources" aria-label="Issuer source monitor">
      <h2>Public issuer source monitor</h2>
      <p>{mode === 'api' ? 'Official public pages, refreshed on server requests at most once per hour.' : 'Saved source observations, not a live feed. Check the capture timestamp.'} Fetch results are not approved product terms.</p>
      {sourceError ? <p role="alert">Source monitor unavailable. No real cards will be ranked.</p> :
        !sources ? <p role="status">Checking source availability…</p> :
        <>
          <p className="cf-muted">Checked: {sources.captured_at} · Approved real policies: {sources.approved_policy_count}</p>
          <div className="cf-grid">{sources.sources.map(s => <article className="cf-card" key={s.id}>
            <h3>{s.name}</h3>
            <p><strong>{s.status.replaceAll('_', ' ')}</strong>{s.failure_reason ? ' · ' + s.failure_reason.replaceAll('_', ' ') : ''}</p>
            <p>Annual fee text observations: {s.annual_fee_observations_inr.length ? s.annual_fee_observations_inr.map(v => money(v * 100)).join(', ') : 'Not extracted'}</p>
            <p className="cf-muted">Unverified — not used for ranking. {s.document_sha256 ? 'Source hash: ' + s.document_sha256.slice(0, 12) + '…' : 'No source hash.'}</p>
            <a href={s.source_url} target="_blank" rel="noopener noreferrer">Official issuer page</a>
          </article>)}</div>
        </>}
    </section>
    <nav className="cf-tabs" aria-label="Fictional customer journey">
      {Object.entries(labels).map(([key, [title, detail]]) => <button key={key}
        aria-pressed={key === selected} onClick={() => setSelected(key)}>
        <strong>{title}</strong><span>{detail}</span></button>)}
    </nav>
    {error ? <p role="alert">The demo report could not be loaded. Regenerate it and rebuild.</p> :
      !view ? <p role="status">Loading validated demo scenarios…</p> :
        <section aria-live="polite">
          <h2>{labels[selected][0]}</h2>
          <p className="cf-decision">{view.status === 'RECOMMEND' ? 'Positive value in fictional comparison' : 'No new card recommendation'}</p>
          <p>{view.summary}</p>
          <article className="cf-card"><h3>Fictional assumptions</h3>
            <p>Monthly income: {money(view.fictional_inputs.income_paise)} · Credit score: {view.fictional_inputs.credit_score ?? "Unknown"} · Age: {view.fictional_inputs.age} · Employment: {view.fictional_inputs.employment}</p>
            <p>Full repayment assumption: {view.fictional_inputs.repayment_safe ? "Yes" : "Not established"}</p>
            {view.fictional_inputs.spending_scenarios.map(s => <p key={s.name}>{s.name}: {money(s.annual_qualifying_spend_paise)} annual qualifying spending</p>)}
          </article>
          <article className="cf-card"><h3>Keep the current alternative</h3>
            {view.alternatives.map(a => <p key={a.scenario}>{a.scenario}: {money(a.net_paise)} annual net</p>)}
          </article>
          <div className="cf-grid">{view.cards.map(card => <Card key={card.card_id} card={card}/>)}</div>
          <p className="cf-muted">As of {view.as_of} · {view.first_year ? 'First year' : 'Recurring year'} · All values are scenario estimates, not probabilities.</p>
        </section>}
    </section>}
  </main>;
}
