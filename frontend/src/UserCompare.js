import React, {useState} from 'react';
import CardGallery from './CardGallery';
import {validateComparison, reasonLabels} from './comparisonContract';

const money = v => Number.isSafeInteger(v)
  ? new Intl.NumberFormat('en-IN', {style:'currency',currency:'INR'}).format(v/100)
  : '—';
const initial = {
  amazon_monthly_inr:'', other_online_monthly_inr:'', offline_monthly_inr:'',
  flipkart_monthly_inr:'0', myntra_monthly_inr:'0', food_delivery_monthly_inr:'0',
  age:'', resident_india:'unknown', max_first_year_fee_inr:'',
  low_spend_percent:'70', prime:'unknown', amazon_invite:'unknown',
  amazon_balance_use_percent:'100', repayment:'unknown',
  current_card_base_inr:'', current_card_low_inr:'', qualifying_spend_confirmed:false
};
const spendKeys = ['amazon_monthly_inr','other_online_monthly_inr','offline_monthly_inr','flipkart_monthly_inr','myntra_monthly_inr','food_delivery_monthly_inr'];
const spendLabels = ['Amazon','Other online','In stores','Flipkart','Myntra','Food delivery'];
const formatRupees = v => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(v);
function SpendingSummary({form}) {
  const values=spendKeys.map(k=>{const n=Number(form[k]);return Number.isSafeInteger(n)&&n>=0&&n<=1000000?n:0;});
  const total=values.reduce((a,b)=>a+b,0);
  return <aside className="cf-spend-summary" aria-label="Spending summary">
    <span className="cf-summary-label">YOUR SPENDING SNAPSHOT</span>
    <p className="cf-summary-total">{formatRupees(total)}</p>
    <p className="cf-muted">Monthly shopping entered</p>
    <div className="cf-spend-bar" aria-hidden="true">{values.map((v,i)=>v>0&&<span key={spendKeys[i]} className={'cf-segment cf-segment-'+i} style={{width:(v/total*100)+'%'}}/>)}</div>
    <dl>{values.map((v,i)=><div key={spendKeys[i]}><dt><span className={'cf-dot cf-segment-'+i}/>{spendLabels[i]}</dt><dd>{formatRupees(v)}</dd></div>)}</dl>
    {total>1000000&&<p className="cf-note">Total exceeds ₹10 lakh. Reduce the entered amounts.</p>}
    <div className="cf-summary-foot">This is your spending total, not a savings estimate. Your results will account for fees and reward limits.</div>
  </aside>;
}
const messages = {
  REPAYMENT_UNCERTAIN:'Rewards may not cover interest. Compare cards only if you can pay your bill in full.',
  QUALIFYING_SPEND_UNKNOWN:'Please check which purchases to leave out.',
  TERMS_REVIEW_REQUIRED:'Card terms need updating. Please check the bank websites.'
};
const numeric = ['amazon_monthly_inr','other_online_monthly_inr','offline_monthly_inr','flipkart_monthly_inr','myntra_monthly_inr','food_delivery_monthly_inr',
  'low_spend_percent','amazon_balance_use_percent','current_card_base_inr','current_card_low_inr'];

function ResultCard({card, existing, invited}) {
  const base=card.scenarios.find(s=>s.scenario==='base');
  const lower=card.scenarios.find(s=>s.scenario==='lower_spend');
  const amazon=card.card_id==='amazon-pay-icici';
  const axis=card.card_id.startsWith('axis-');
  const note=card.eligibility_status==='NOT_MATCH'?'Does not match the listed requirements.':
    card.eligibility_status==='CHECK_AGE_RESIDENCY'?'Enter your age and residency to check requirements.':
    amazon && invited!=='yes'?'Invitation needed to apply.':
    card.eligibility_status==='PUBLISHED_CRITERIA_MATCH'?'Age and residency match published requirements. Bank approval is separate.':'Check eligibility with the bank.';
  return <article className="cf-product">
    <div className={'cf-card-art '+(amazon?'cf-amazon':axis?'cf-axis':'cf-sbi')} aria-hidden="true"><span>{amazon?'amazon pay':axis?'AXIS BANK':'SBI Card'}</span><span className="cf-chip">▦</span><strong>{card.name}</strong><span>••••</span></div>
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
    <p className="cf-muted">{note}{card.within_fee_budget===false?" Above your fee budget.":""}</p>
    {card.shortlist_exclusion_reasons?.length>0&&<ul className="cf-reason-list" aria-label="Why not shortlisted">{card.shortlist_exclusion_reasons.map(reason=><li key={reason}>{reasonLabels[reason]}</li>)}</ul>}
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

function PairComparison({cards}) {
  const [first,setFirst]=useState(cards[0]?.card_id||'');
  const [second,setSecond]=useState(cards[1]?.card_id||'');
  const chosen=[cards.find(c=>c.card_id===first),cards.find(c=>c.card_id===second)];
  const rows=[
    ['Yearly savings',c=>c.scenarios[0].net_paise],
    ['If you spend less',c=>c.scenarios[1].net_paise],
    ['First-year fee incl. tax',c=>c.scenarios[0].fees_paise+c.scenarios[0].tax_paise],
    ['Extra vs current card',c=>c.scenarios[0].incremental_paise]
  ];
  return <section className="cf-pair"><h3>Compare any two cards</h3>
    <div className="cf-fields">
      <label className="cf-field">Card 1<select aria-label="Card 1" value={first} onChange={e=>{setFirst(e.target.value);if(e.target.value===second)setSecond(cards.find(c=>c.card_id!==e.target.value).card_id);}}>{cards.map(c=><option key={c.card_id} value={c.card_id}>{c.name}</option>)}</select></label>
      <label className="cf-field">Card 2<select aria-label="Card 2" value={second} onChange={e=>setSecond(e.target.value)}>{cards.filter(c=>c.card_id!==first).map(c=><option key={c.card_id} value={c.card_id}>{c.name}</option>)}</select></label>
    </div>
    <div className="cf-pair-grid"><strong>Estimated value</strong>{chosen.map(c=><strong key={c.card_id}>{c.name}</strong>)}
      {rows.map(([label,fn])=><React.Fragment key={label}><span>{label}</span>{chosen.map(c=><strong key={c.card_id}>{money(fn(c))}</strong>)}</React.Fragment>)}
    </div>
  </section>;
}

export default function UserCompare({online,loading=false,onBrowse}) {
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
    if(busy||!online)return;
    if(!existing||existing==='unknown'){setError('Choose whether you have a card and enter its savings if you know them.');return;}
    setBusy(true);setError('');setResult(null);
    const controller=new AbortController();
    const timeout=window.setTimeout(()=>controller.abort(),20000);
    try{
      const body={...form};
      if(existing==='none'){body.current_card_base_inr='0';body.current_card_low_inr='0';}
      for(const k of numeric){
        if(String(body[k]).trim()===''||!Number.isSafeInteger(Number(body[k])))throw new Error('Enter whole rupee amounts and valid percentages.');
        body[k]=Number(body[k]);
      }
      for(const k of ['age','max_first_year_fee_inr']) {
        body[k]=String(body[k]).trim()===''?null:Number(body[k]);
        if(body[k]!==null&&!Number.isSafeInteger(body[k]))throw new Error('Check your age and fee budget.');
      }
      const r=await fetch('/api/v2/compare',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),cache:'no-store',signal:controller.signal});
      if(!r.ok)throw new Error(r.status===422?'Check your amounts. Total monthly spending must be ₹10 lakh or less.':'Could not connect. Try again.');
      setResult(validateComparison(await r.json()));
    }catch(e){setError(e.name==='AbortError'?'Comparison timed out. Please try again.':e.message||'Try again.');}finally{window.clearTimeout(timeout);setBusy(false);}
  };
  return <section className="cf-workspace" aria-labelledby="compare-title">
    <div className="cf-journey-strip" aria-label="Comparison steps"><span className={!result?'cf-journey-active':''}>01 <b>Spending</b></span><span>02 <b>About you</b></span><span className={result?'cf-journey-active':''}>03 <b>Results</b></span></div>
    <div className="cf-form-layout"><div className="cf-form-main">
    <div className="cf-section-heading"><span className="cf-step">1</span><h2 id="compare-title" tabIndex={-1}>Your monthly spending</h2></div>
    <p className="cf-muted">Enter your usual shopping amounts in ₹. Use 0 for anything you don't spend on.</p>
    {!online&&<p role="status" className="cf-note">{loading?'Connecting…':'Comparison unavailable offline. You can still explore examples.'}</p>}
    <form onSubmit={submit}>
      <fieldset disabled={!online||busy} className="cf-form">
        <legend className="cf-sr-only">Spending and card details</legend>
        <div className="cf-spending-chapter">
        <div className="cf-fields cf-spending">
          {number('amazon_monthly_inr','Amazon shopping')}
          {number('other_online_monthly_inr','Other online shopping (exclude stores below)')}
          {number('offline_monthly_inr','Shopping in stores')}
        </div>
        <details className="cf-inline-help"><summary>Shopping on specific apps?</summary><p>Enter these separately, without counting them in other online shopping.</p>
          <div className="cf-fields">{number('flipkart_monthly_inr','Flipkart')}{number('myntra_monthly_inr','Myntra')}{number('food_delivery_monthly_inr','Swiggy / Zomato food delivery')}</div>
        </details>
        <p className="cf-muted cf-mini-assumptions">Leave out bills, fuel, rent, EMI and other excluded purchases.</p>
        <details className="cf-inline-help"><summary>See all exclusions</summary>
          <p>Only count regular eligible shopping in India. Leave out fuel, rent, bills, insurance, taxes, government payments, education, jewellery, gaming, tolls, railway bookings, wallets, gift cards, digital products, EMI and purchases you're unsure about. Check the banks' exclusions.</p>
        </details>
        <label className="cf-check"><input type="checkbox" checked={form.qualifying_spend_confirmed} onChange={e=>change('qualifying_spend_confirmed',e.target.checked)}/> I've left out excluded purchases.</label>
        </div>
        <section className="cf-profile-chapter" aria-labelledby="cf-profile-title"><div className="cf-section-heading"><span className="cf-step">2</span><h2 id="cf-profile-title">About you</h2></div><p className="cf-muted">A few details to make the comparison more relevant.</p>
        <div className="cf-fields">
          {choice('repayment','Can you pay your bill in full each month?',[['unknown','Not sure'],['full','Yes'],['not_full','No']])}
          {choice('prime','Amazon Prime member?',[['unknown','Not sure'],['yes','Yes'],['no','No']])}
          {choice('amazon_invite','Amazon Pay ICICI invitation?',[['unknown','Not sure'],['yes','Yes'],['no','No']])}
          <label className="cf-field">Age (optional)<input name="age" type="number" min="18" max="100" step="1" value={form.age} onChange={e=>change('age',e.target.value)}/></label>
          {choice('resident_india','Live in India?',[['unknown','Prefer not to say'],['yes','Yes'],['no','No']])}
          <label className="cf-field">Maximum first-year fee<select name="max_first_year_fee_inr" value={form.max_first_year_fee_inr} onChange={e=>change('max_first_year_fee_inr',e.target.value)}><option value="">Any fee</option><option value="0">₹0 only</option><option value="600">Up to ₹600</option><option value="1200">Up to ₹1,200</option></select></label>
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
        <button type="button" className="cf-link-btn cf-reset-comparison" onClick={()=>{setForm({...initial});setExisting('');setResult(null);setError('');}}>Reset comparison</button>
        </section>
      </fieldset>
    </form>
    {error&&<p role="alert" className="cf-note">{error}</p>}
    </div><SpendingSummary form={form}/></div>
    {result&&<section aria-live="polite" className="cf-result">
      <div className="cf-section-heading"><span className="cf-step">3</span><h2>Estimated yearly savings</h2></div>
      {result.status!=='CONDITIONAL_COMPARISON'?<p className="cf-note">{messages[result.status]||'Comparison unavailable.'}</p>:<>
        <p className="cf-muted">After first-year fees and estimated tax. Compare both normal and lower spending.</p>
        <p className="cf-muted">{result.cards.length} cards calculated for your spending. <button className="cf-link-btn" type="button" onClick={onBrowse}>Browse all card listings →</button></p>
        <div className="cf-editorial-label">THE DECISION</div>
        <h3 className="cf-result-heading">Your shortlist</h3>
        {result.shortlist?.length?<div className="cf-shortlist">{result.shortlist.slice(0,3).map((id,i)=>{
          const c=result.cards.find(x=>x.card_id===id);
          return <div key={id}><span>{i+1}. {c.name}</span><strong>{money(c.worst_incremental_paise)}</strong><small>Estimated extra savings even if you spend less · Check bank eligibility</small></div>;
        })}</div>:<p className="cf-note">No clear positive match for the supplied details. Check your fee budget and eligibility.</p>}
        <CardGallery cards={result.cards} shortlist={result.shortlist||[]}/>
        <PairComparison cards={result.cards}/>
        <div className="cf-editorial-label">THE DETAILS</div>
        <h3 className="cf-result-heading">All calculated cards</h3>
        <div className="cf-grid cf-product-grid">{[...result.cards].sort((a,b)=>b.worst_incremental_paise-a.worst_incremental_paise||a.card_id.localeCompare(b.card_id)).map(c=><ResultCard key={c.card_id} card={c} existing={existing==='yes'} invited={form.amazon_invite}/>)}</div>
        <p className="cf-muted">Estimates only. Bank terms apply. Terms recorded {result.terms_reviewed_on}; review required after {result.review_by}.</p>
      </>}
      <details className="cf-inline-help"><summary>How savings are estimated</summary><ul>{result.assumptions.map(a=><li key={a}>{a}</li>)}</ul></details>
    </section>}
  </section>;
}
