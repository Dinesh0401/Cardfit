import React, {useState} from 'react';
const money = v => Number.isSafeInteger(v) ? new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR'}).format(v/100) : 'Not calculated';
const start = {amazon_monthly_inr:'',other_online_monthly_inr:'',offline_monthly_inr:'',low_spend_percent:'70',
  prime:'unknown',amazon_invite:'unknown',amazon_balance_use_percent:'100',repayment:'unknown',
  current_card_base_inr:'0',current_card_low_inr:'0',qualifying_spend_confirmed:false};
const numberKeys = ['amazon_monthly_inr','other_online_monthly_inr','offline_monthly_inr','low_spend_percent',
  'amazon_balance_use_percent','current_card_base_inr','current_card_low_inr'];
const statuses = {REPAYMENT_UNCERTAIN:'Comparison paused: repayment is uncertain. Interest can exceed rewards.',
  QUALIFYING_SPEND_UNKNOWN:'Confirm that the amounts cover only qualifying purchases before calculating.',
  TERMS_REVIEW_REQUIRED:'The transcribed issuer terms need a fresh review before comparisons resume.'};
export default function UserCompare({online}) {
  const [form,setForm] = useState(start);
  const [result,setResult] = useState(null);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState('');
  const change = (key,val) => {setForm(f=>({...f,[key]:val}));setResult(null);setError('');};
  const number = (key,label,min=0,max=1000000) => <label className="cf-field" key={key}>{label}
    <input name={key} type="number" min={min} max={max} step="1" required value={form[key]} onChange={e=>change(key,e.target.value)}/></label>;
  const choice = (key,label,options) => <label className="cf-field">{label}<select name={key} value={form[key]}
    onChange={e=>change(key,e.target.value)}>{options.map(([v,l])=><option key={v} value={v}>{l}</option>)}</select></label>;
  const submit = async e => {
    e.preventDefault(); setBusy(true); setError(''); setResult(null);
    try {
      const body={...form};
      for (const k of numberKeys) {
        if (String(body[k]).trim()==='' || !Number.isSafeInteger(Number(body[k]))) throw new Error('Enter whole rupee amounts and valid percentages.');
        body[k]=Number(body[k]);
      }
      const r=await fetch('/api/v2/compare',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),cache:'no-store'});
      if(!r.ok) throw new Error(r.status===422?'Check the amounts and assumptions. Total monthly spending must be at most ₹10 lakh.':'The comparison service is unavailable.');
      const data=await r.json();
      if(data.schema!=='conditional-product-comparison-v1'||data.real_card_recommendations!==false||!Array.isArray(data.cards))throw new Error('Unexpected comparison response.');
      setResult(data);
    } catch(e) {setError(e.message||'Unable to compare.');}
    finally {setBusy(false);}
  };
  return <section className="cf-workspace" aria-labelledby="compare-title">
    <h2 id="compare-title">Compare your spending</h2>
    <p>Compare two actual card products for the same shopping budget. Enter approximate amounts only. No name, PAN, card number, credit score or account credentials needed.</p>
    <p className="cf-note">Your amounts are sent to the Python API for this calculation. The application does not save submitted profiles. The hosting provider may retain request metadata.</p>
    {!online && <p role="status">Personal comparison requires the runtime API. Research examples below work offline.</p>}
    <form onSubmit={submit}>
      <fieldset disabled={!online||busy} className="cf-form">
        <legend>Monthly qualifying purchases (₹)</legend>
        <p className="cf-muted">Use non-overlapping amounts for ordinary domestic retail purchases only. Do not include fuel, rent, utility bills, insurance, taxes, government payments, education, jewellery, gaming, tolls, railway bookings, wallets, gift cards, digital products, EMI or uncertain merchant categories. Confirm issuer exclusions before entering an amount.</p>
        <div className="cf-fields">
          {number('amazon_monthly_inr','Amazon physical goods')}
          {number('other_online_monthly_inr','Other online retail')}
          {number('offline_monthly_inr','Offline retail')}
          {number('low_spend_percent','Lower-spend scenario (% of normal)',0,100)}
        </div>
        <label className="cf-check"><input type="checkbox" checked={form.qualifying_spend_confirmed} onChange={e=>change('qualifying_spend_confirmed',e.target.checked)}/> I have excluded nonqualifying and uncertain purchases.</label>
        <h3>Repayment and reward assumptions</h3>
        <div className="cf-fields">
          {choice('repayment','Can you pay the full statement on time?', [['unknown','Unsure'],['full','Yes'],['not_full','No']])}
          {choice('prime','Already an Amazon Prime member?', [['unknown','Unknown (uses 3%)'],['yes','Yes'],['no','No']])}
          {choice('amazon_invite','Amazon card invitation available?', [['unknown','Unknown'],['yes','Yes'],['no','No']])}
          {number('amazon_balance_use_percent','Amazon Pay balance you can actually use (%)',0,100)}
          {number('current_card_base_inr','Existing card: annual net value (normal ₹)',-1000000)}
          {number('current_card_low_inr','Existing card: annual net value (lower spend ₹)',-1000000)}
        </div>
        <p className="cf-muted">Enter zero for both existing-card fields if you have no current card. If you have one, enter your own estimate after its fees; zero is not an estimate of unknown benefit. No extra spending is assumed.</p>
        <button className="cf-primary" type="submit">{busy?'Calculating…':'Compare my spending'}</button>
      </fieldset>
    </form>
    {error&&<p role="alert" className="cf-note">{error}</p>}
    {result&&<section aria-live="polite" className="cf-result">
      <h3>Conditional first-year comparison</h3>
      <p className="cf-muted">Terms transcribed: {result.terms_reviewed_on} · Review due: {result.review_by}</p>
      {result.status!=='CONDITIONAL_COMPARISON'?<p className="cf-note">{statuses[result.status]||'Comparison unavailable.'}</p>:<>
        <p className="cf-note">{result.highest_modeled_value_card_id?
          'Highest modeled positive value among comparable products: '+result.cards.find(c=>c.card_id===result.highest_modeled_value_card_id)?.name+'. Eligibility and approval are not established.':
          'No positive comparable result under the supplied assumptions. An invitation may be missing; consider keeping the existing alternative.'}</p>
        <div className="cf-grid">{result.cards.map(c=><article className="cf-card" key={c.card_id}>
          <h3>{c.name}</h3><p>{c.eligibility}</p>
          <dl className="cf-metrics"><div><dt>Conservative incremental value</dt><dd>{money(c.worst_incremental_paise)}</dd></div><div><dt>Best supplied scenario</dt><dd>{money(c.best_incremental_paise)}</dd></div></dl>
          {c.scenarios.map(s=><details key={s.scenario} open><summary>{s.scenario==='base'?'Normal spending':'Lower spending'}</summary>
            <dl className="cf-breakdown">{[['Gross rewards',s.gross_rewards_paise],['Usable rewards',s.usable_rewards_paise],['Fee',s.fees_paise],['Assumed tax',s.tax_paise],['Annual net',s.net_paise],['Current alternative',s.alternative_net_paise],['Incremental value',s.incremental_paise]].map(([k,v])=><div key={k}><dt>{k}</dt><dd>{money(v)}</dd></div>)}</dl></details>)}
          {c.sources.map((url,i)=><p key={url}><a href={url} target="_blank" rel="noopener noreferrer">Official terms {i+1}</a></p>)}
        </article>)}</div>
      </>}
      <details><summary>Calculation assumptions and limitations</summary><ul>{result.assumptions.map(a=><li key={a}>{a}</li>)}</ul></details>
      <p className="cf-muted">{result.notice}</p>
    </section>}
  </section>;
}
