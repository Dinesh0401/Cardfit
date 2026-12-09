import React, {useEffect, useState} from 'react';
import './CustomerDemo.css';
import './ProductExperience.css';
import UserCompare from './UserCompare';
import CardCatalog from './CardCatalog';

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

const exampleNotes = {
  first_card: 'A missing credit score can make it hard to check eligibility. It does not mean a bank has rejected you.',
  cashback_caps: 'A lower cashback rate can save more when another card has a limit and yearly fees.',
  repayment_risk: 'If you cannot pay the bill in full, interest can outweigh rewards.',
  existing_card: 'You may save more by keeping your current card.',
  variable_spend: 'Check what happens when you spend less. Missing costs can change the answer.'
};

function ExampleCard({card}) {
  const display=card.worst_incremental_paise;
  return <article className="cf-card cf-example-card">
    <h3>{names[card.card_id]}</h3>
    <span className="cf-muted">Estimated extra savings per year</span>
    <div className="cf-savings">{money(display)}</div>
    {display===null&&<p className="cf-muted">Not enough information to calculate.</p>}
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
  const [showCatalog, setShowCatalog] = useState(false);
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
  useEffect(() => {
    window.scrollTo({top:0, behavior:'auto'});
  }, [showCatalog, showExamples]);
  const view = report?.journeys.find(j => j.journey === selected)?.view;
  return <main className="cf-shell">
    <nav className="cf-topbar" aria-label="Main navigation"><button type="button" className="cf-brand cf-brand-home" aria-label="CardFit AI home" onClick={()=>{setShowCatalog(false);setShowExamples(false);}}><span className="cf-brand-icon" aria-hidden="true"><svg viewBox="0 0 32 32" width="24" height="24" fill="none"><rect x="4" y="7" width="24" height="18" rx="4" stroke="currentColor" strokeWidth="2"/><path d="M4 13h24M9 19h7" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg></span><span>CardFit<span className="cf-brand-ai"> AI</span></span></button><div className="cf-nav-actions"><button type="button" className="cf-link-btn" aria-pressed={showCatalog} onClick={()=>{setShowCatalog(v=>!v);setShowExamples(false);}}>{showCatalog?'Back to compare':'Browse cards'}</button><button type="button" className="cf-link-btn" aria-pressed={showExamples} onClick={()=>{setShowExamples(v=>!v);setShowCatalog(false);}}>{showExamples?'Back to compare':'Examples & sources'}</button></div></nav>
    <div hidden={showExamples||showCatalog}>
      <header className="cf-hero cf-product-hero"><div className="cf-hero-copy"><span className="cf-kicker">PERSONALIZED CREDIT CARD COMPARISON</span>
        <h1>Find a card that fits<br className="cf-desktop-break"/> the way you spend.</h1>
        <p>Compare estimated rewards after fees, using your own shopping habits.</p>
        <button type="button" className="cf-catalog-cta" onClick={()=>setShowCatalog(true)}>Browse all credit cards →</button>
        <div className="cf-trust-line"><span>✓ No bank login</span><span>✓ No card number</span></div></div>
        <div className="cf-hero-art" aria-hidden="true"><div className="cf-hero-orbit"/><div className="cf-hero-card cf-hero-card-back"><span>CARDFIT</span><i>▦</i></div><div className="cf-hero-card cf-hero-card-front"><span>CARDFIT <b>AI</b></span><i>▦</i><div>•••• &nbsp; •••• &nbsp; ••••</div><small>SPEND SMARTER</small></div><div className="cf-hero-chip"><span>₹</span>Compare real costs</div></div>
      </header>
      <UserCompare online={mode === "api"} loading={mode === "loading"} onBrowse={()=>setShowCatalog(true)}/>
      <footer className="cf-footer"><span>No card numbers or bank login needed.</span><details><summary>Privacy &amp; important information</summary><p>Spending amounts are sent to calculate your results and aren't saved by this application. Hosting may retain request metadata. Estimates only; check bank terms before applying.</p></details></footer>
    </div>
    {showCatalog && <CardCatalog online={mode==="api"}/>}
    {showExamples && <section className="cf-secondary" aria-label="Examples and sources">
      <header className="cf-hero"><h1>Examples &amp; sources</h1><p>Learn how spending, fees and repayment affect savings.</p></header>
      <nav className="cf-tabs" aria-label="Example scenarios">
        {Object.entries(labels).map(([key,[title]])=><button key={key} aria-pressed={key===selected} onClick={()=>setSelected(key)}><strong>{title}</strong></button>)}
      </nav>
      {error?<p role="alert">Examples unavailable.</p>:!view?<p role="status">Loading examples…</p>:
        <section className="cf-card" aria-live="polite">
          <h2>{labels[selected][0]}</h2>
          <p className="cf-muted">Illustrative example with made-up cards.</p>
          <p>{exampleNotes[selected]}</p>
          <p className="cf-decision">{view.status==='RECOMMEND'?'Potential savings':'No new card suggested'}</p>
          <div className="cf-grid">{view.cards.map(card=><ExampleCard key={card.card_id} card={card}/>)}</div>
          <p className="cf-muted">Example amounts are not actual bank offers.</p>
        </section>}
      <section className="cf-sources" aria-label="Bank websites">
        <h2>Bank websites</h2>
        <p>Open the bank's website for current offers and rules.</p>
        {sourceError?<p role="status">Bank page checks unavailable.</p>:!sources?<p role="status">Loading bank links…</p>:
          <>
            <p className="cf-muted">{mode==='static'?'Saved page check':'Page check'}: {new Date(sources.captured_at).toLocaleString('en-IN',{dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Kolkata'})} IST. Page availability does not confirm current terms.</p>
            <div className="cf-bank-links">{sources.sources.map(s=><a className="cf-bank-link" key={s.id} href={s.source_url} target="_blank" rel="noopener noreferrer">
              <span><strong>{s.name}</strong><small>{s.status==='FETCHED_UNREVIEWED'?'Page reached':s.status==='PRODUCT_NOT_CONFIRMED'?'Page needs checking':'Page unavailable'}</small></span><span aria-hidden="true">↗</span>
            </a>)}</div>
          </>}
      </section>
    </section>}
  </main>;
}
