import React, {useState} from 'react';

const money = v => Number.isSafeInteger(v)
  ? new Intl.NumberFormat('en-IN', {style:'currency',currency:'INR'}).format(v/100)
  : '—';
const initial = {
  amazon_monthly_inr:'', other_online_monthly_inr:'', offline_monthly_inr:'',
  low_spend_percent:'70', prime:'unknown', amazon_invite:'unknown',
  amazon_balance_use_percent:'100', repayment:'unknown',
  current_card_base_inr:'', current_card_low_inr:'', qualifying_spend_confirmed:false
};
const messages = {
  REPAYMENT_UNCERTAIN:'Rewards may not cover interest. Compare cards only if you can pay your bill in full.',
  QUALIFYING_SPEND_UNKNOWN:'Please check which purchases to leave out.',
  TERMS_REVIEW_REQUIRED:'Card terms need updating. Please check the bank websites.'
};
const numeric = ['amazon_monthly_inr','other_online_monthly_inr','offline_monthly_inr',
  'low_spend_percent','amazon_balance_use_percent','current_card_base_inr','current_card_low_inr'];

function ResultCard({card, existing, invited}) {
  const base=card.scenarios.find(s=>s.scenario==='base');
  const lower=card.scenarios.find(s=>s.scenario==='lower_spend');
  const amazon=card.card_id==='amazon-pay-icici';
  const note=amazon && invited!=='yes' ? 'Invitation needed to apply.' : 'Check eligibility with the bank.';
  return <article className="cf-product">
    <div className={'cf-card-art '+(amazon?'cf-amazon':'cf-sbi')} aria-hidden="true"><span>{amazon?'amazon pay':'SBI Card'}</span><span className="cf-chip">▦</span><strong>{amazon?'ICICI BANK':'CASHBACK'}</strong><span>••••</span></div>
    <h3>{card.name}</h3>
    <span className="cf-muted">Estimated first-year savings</span>
    <div className="cf-savings">{money(base.net_paise)}</div>
    <dl className="cf-breakdown cf-simple-breakdown">
      <div><dt>Rewards you can use</dt><dd>{money(base.usable_rewards_paise)}</dd></div>
      <div><dt>First-year fee incl. tax</dt><dd>{money(base.fees_paise+base.tax_paise)}</dd></div>
      <div><dt>If you spend less</dt><dd>{money(lower.net_paise)}</dd></div>
      {existing && <div><dt>Extra vs your card (normal)</dt><dd>{money(base.incremental_paise)}</dd></div>}
      {existing && <div><dt>Extra vs your card (less)</dt><dd>{money(lower.incremental_paise)}</dd></div>}
    </dl>
    <p className="cf-muted">{note}</p>
    <details><summary>Bank terms &amp; breakdown</summary>
      {card.scenarios.map(s=><div key={s.scenario} className="cf-detail-row">
        <strong>{s.scenario==='base'?'Normal month spending':'Lower month spending'}</strong>
        <dl className="cf-breakdown">
          { [['Total rewards',s.gross_rewards_paise],['Usable rewards',s.usable_rewards_paise],['Fee',s.fees_paise],['Estimated tax',s.tax_paise],['Savings after fees',s.net_paise],['Current card savings',s.alternative_net_paise],['Extra savings',s.incremental_paise]].map(([k,v])=><div key={k}><dt>{k}</dt><dd>{money(v)}</dd></div>) }
        </dl>
      </div>)}
      {card.sources.map((url,i)=><p key={url}><a href={url} target="_blank" rel="noopener noreferrer">Official bank terms {i+1}</a></p>)}
    </details>
  </article>;
}

export default function UserCompare({online,loading=false}) {
  const [form,setForm]=useState(initial);
  const [existing,setExisting]=useState('');
  const [result,setResult]=useState(null);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState('');
  const change=(k,v)=>{setForm(f=>({...f,[k]:v}));setResult(null);setError('');};
  const number=(key,label,min=0,max=1000000)=><label className="cf-field" key={key}>{label}
    <input name={key} type="number" inputMode="numeric" min={min} max={max} step="1" required placeholder="0" value={form[key]} onChange={e=>change(key,e.target.value)}/></label>;
  const choice=(key,label,options)=><label className="cf-field">{label}<select name={key} value={form[key]} onChange={e=>change(key,e.target.value)}>
    {options.map(([v,l])=><option key={v} value={v}>{l}</option>)}</select></label>;
  const submit=async e=>{
    e.preventDefault();
    if(!existing||existing==='unknown'){setError('Choose whether you have a card and enter its savings if you know them.');return;}
    setBusy(true);setError('');setResult(null);
    try{
      const body={...form};
      if(existing==='none'){body.current_card_base_inr='0';body.current_card_low_inr='0';}
      for(const k of numeric){
        if(String(body[k]).trim()===''||!Number.isSafeInteger(Number(body[k])))throw new Error('Enter whole rupee amounts and valid percentages.');
        body[k]=Number(body[k]);
      }
      const r=await fetch('/api/v2/compare',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),cache:'no-store'});
      if(!r.ok)throw new Error(r.status===422?'Check your amounts. Total monthly spending must be ₹10 lakh or less.':'Could not connect. Try again.');
      const data=await r.json();
      if(data.schema!=='conditional-product-comparison-v1'||data.real_card_recommendations!==false||!Array.isArray(data.cards))throw new Error('Could not load results.');
      setResult(data);
    }catch(e){setError(e.message||'Try again.');}finally{setBusy(false);}
  };
  return <section className="cf-workspace" aria-labelledby="compare-title">
    <div className="cf-section-heading"><span className="cf-step">1</span><h2 id="compare-title">Your monthly spending</h2></div>
    <p className="cf-muted">Enter your usual shopping amounts in ₹. Use 0 for anything you don't spend on.</p>
    {!online&&<p role="status" className="cf-note">{loading?'Connecting…':'Comparison unavailable offline. You can still explore examples.'}</p>}
    <form onSubmit={submit}>
      <fieldset disabled={!online||busy} className="cf-form">
        <legend className="cf-sr-only">Spending and card details</legend>
        <div className="cf-fields cf-spending">
          {number('amazon_monthly_inr','Amazon shopping')}
          {number('other_online_monthly_inr','Other online shopping')}
          {number('offline_monthly_inr','Shopping in stores')}
        </div>
        <p className="cf-muted cf-mini-assumptions">Leave out bills, fuel, rent, EMI and other excluded purchases.</p>
        <details className="cf-inline-help"><summary>See all exclusions</summary>
          <p>Only count regular eligible shopping in India. Leave out fuel, rent, bills, insurance, taxes, government payments, education, jewellery, gaming, tolls, railway bookings, wallets, gift cards, digital products, EMI and purchases you're unsure about. Check the banks' exclusions.</p>
        </details>
        <label className="cf-check"><input type="checkbox" checked={form.qualifying_spend_confirmed} onChange={e=>change('qualifying_spend_confirmed',e.target.checked)}/> I've left out excluded purchases.</label>
        <div className="cf-section-heading"><span className="cf-step">2</span><h2>About you</h2></div>
        <div className="cf-fields">
          {choice('repayment','Can you pay your bill in full each month?',[['unknown','Not sure'],['full','Yes'],['not_full','No']])}
          {choice('prime','Amazon Prime member?',[['unknown','Not sure'],['yes','Yes'],['no','No']])}
          {choice('amazon_invite','Amazon Pay ICICI invitation?',[['unknown','Not sure'],['yes','Yes'],['no','No']])}
          <label className="cf-field">Already have a credit card?<select name="existing_card" required value={existing} onChange={e=>{setExisting(e.target.value);setResult(null);setError('');}}>
            <option value="">Choose one</option><option value="none">No</option><option value="yes">Yes, I know my savings</option><option value="unknown">Yes, not sure about savings</option>
          </select></label>
        </div>
        {existing==='yes'&&<><p className="cf-muted">Your current card's yearly rewards minus its fees.</p><div className="cf-fields">
          {number('current_card_base_inr','Current yearly savings (₹)',-1000000)}
          {number('current_card_low_inr','Savings if you spend less (₹)',-1000000)}
        </div></>}
        {existing==='unknown'&&<p className="cf-note">Check your current card's savings first. We won't assume it's zero.</p>}
        <details className="cf-inline-help"><summary>More options</summary>
          <div className="cf-fields">
            {number('low_spend_percent','Lower spending (% of usual)',0,100)}
            {number('amazon_balance_use_percent','Amazon rewards you can use (%)',0,100)}
          </div><p className="cf-muted">Default: 70% of normal spending and full use of Amazon Pay rewards. No new Prime fee included.</p>
        </details>
        <p className="cf-muted cf-mini-assumptions">Lower-spend estimate: {form.low_spend_percent}% of usual. Amazon rewards usable: {form.amazon_balance_use_percent}%.</p>
        <button className="cf-primary" type="submit">{busy?'Comparing…':'Compare cards'}</button>
      </fieldset>
    </form>
    {error&&<p role="alert" className="cf-note">{error}</p>}
    {result&&<section aria-live="polite" className="cf-result">
      <div className="cf-section-heading"><span className="cf-step">3</span><h2>Estimated yearly savings</h2></div>
      {result.status!=='CONDITIONAL_COMPARISON'?<p className="cf-note">{messages[result.status]||'Comparison unavailable.'}</p>:<>
        <p className="cf-muted">After first-year fees and estimated tax. Compare both normal and lower spending.</p>
        <div className="cf-grid cf-product-grid">{result.cards.map(c=><ResultCard key={c.card_id} card={c} existing={existing==='yes'} invited={form.amazon_invite}/>)}</div>
        <p className="cf-note">{result.highest_modeled_value_card_id?
          'Highest minimum estimated extra savings: '+result.cards.find(c=>c.card_id===result.highest_modeled_value_card_id)?.name+'. Check the bank’s terms before applying.':
          'No clear extra savings among the comparable cards. Keeping your current card or waiting may be better.'}</p>
        <p className="cf-muted">Estimates only. Bank terms apply. Terms recorded {result.terms_reviewed_on}.</p>
      </>}
      <details className="cf-inline-help"><summary>How savings are estimated</summary><ul>{result.assumptions.map(a=><li key={a}>{a}</li>)}</ul></details>
    </section>}
  </section>;
}
