import React,{useState} from 'react';
import {reasonLabels} from './comparisonContract';

const themes={
  'amazon-pay-icici':'midnight',
  'cashback-sbi':'cobalt',
  'axis-ace':'copper',
  'axis-flipkart':'violet',
  'axis-cashback':'emerald'
};
const money=v=>Number.isSafeInteger(v)?new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR'}).format(v/100):'—';
function Art({card,small=false}){
  return <div className={'cf-spatial-card cf-tone-'+(themes[card.card_id]||'midnight')+(small?' cf-spatial-mini':'')} aria-hidden="true">
    <svg className="cf-card-pattern" viewBox="0 0 360 230" preserveAspectRatio="xMidYMid slice" fill="none">
      {Array.from({length:12},(_,i)=><ellipse key={i} cx={305-i*6} cy={185-i*2} rx={100+i*13} ry={75+i*9} transform="rotate(-34 305 185)" stroke="currentColor" strokeWidth=".65"/>)}
    </svg>
    <div className="cf-art-top"><span>CARDFIT / PREVIEW</span><span>✦</span></div>
    <svg className="cf-art-chip" viewBox="0 0 44 34" fill="none"><rect x="1" y="1" width="42" height="32" rx="6" fill="#d5c7a0" stroke="#f2e5bc"/><path d="M15 1v11H1m28-11v11h14M1 22h14v11m28-11H29v11M15 12h14v10H15z" stroke="#776a50"/></svg>
    <div className="cf-art-name">{card.name}</div>
    <div className="cf-art-bottom"><span>•••• &nbsp; ••••</span><span>CONCEPT</span></div>
  </div>;
}

export default function CardGallery({cards,shortlist}){
  const ordered=[...cards].sort((a,b)=>b.worst_incremental_paise-a.worst_incremental_paise||a.card_id.localeCompare(b.card_id));
  const [selected,setSelected]=useState(shortlist?.[0]||ordered[0]?.card_id);
  if(!ordered.length)return null;
  const index=Math.max(0,ordered.findIndex(c=>c.card_id===selected));
  const card=ordered[index], base=card.scenarios.find(s=>s.scenario==='base'), low=card.scenarios.find(s=>s.scenario==='lower_spend');
  const rank=shortlist.indexOf(card.card_id);
  const move=delta=>setSelected(ordered[(index+delta+ordered.length)%ordered.length].card_id);
  const eligibility={
    NOT_MATCH:'Does not match listed requirements',
    CHECK_AGE_RESIDENCY:'Age and residency need checking',
    CHECK_INVITATION:'Invitation needed',
    PUBLISHED_CRITERIA_MATCH:'Published age and residency criteria match',
    CHECK_BANK:'Check eligibility with the bank'
  }[card.eligibility_status]||'Check eligibility with the bank';
  return <section className="cf-gallery" aria-label="Interactive card explorer">
    <div className="cf-gallery-header"><div><span className="cf-gallery-kicker">THE CARD STUDIO</span><h3>Explore your calculated cards.</h3><p>Choose a card to see its modeled value. All amounts come from your comparison.</p></div><span className="cf-gallery-counter">{String(index+1).padStart(2,'0')} / {String(ordered.length).padStart(2,'0')}</span></div>
    <div className="cf-gallery-layout">
      <div className="cf-gallery-visual">
        <div className="cf-gallery-scene" aria-hidden="true">
          <div className="cf-gallery-halo"/>
          {ordered.length>1&&<div className="cf-gallery-layer cf-gallery-left" key={'left-'+ordered[(index-1+ordered.length)%ordered.length].card_id}><Art card={ordered[(index-1+ordered.length)%ordered.length]}/></div>}
          {ordered.length>2&&<div className="cf-gallery-layer cf-gallery-right" key={'right-'+ordered[(index+1)%ordered.length].card_id}><Art card={ordered[(index+1)%ordered.length]}/></div>}
          <div className="cf-gallery-layer cf-gallery-front" key={'front-'+card.card_id}><Art card={card}/></div>
        </div>
        <div className="cf-gallery-controls"><button type="button" aria-label="Previous card preview" onClick={()=>move(-1)}>←</button><span>Concept artwork · Not official card images</span><button type="button" aria-label="Next card preview" onClick={()=>move(1)}>→</button></div>
      </div>
      <div className="cf-gallery-data" aria-live="polite" aria-atomic="true" data-card-id={card.card_id}>
        <div className="cf-gallery-state">{rank>=0?'Shortlist #'+(rank+1):'Comparison only'}</div>
        <h4>{card.name}</h4>
        <span className="cf-gallery-label">Estimated first-year savings</span>
        <strong className="cf-gallery-value">{money(base.net_paise)}</strong>
        <dl><div><dt>If you spend less</dt><dd>{money(low.net_paise)}</dd></div><div><dt>First-year fee incl. tax</dt><dd>{money(base.fees_paise+base.tax_paise)}</dd></div><div><dt>Conservative extra vs current card</dt><dd>{money(card.worst_incremental_paise)}</dd></div></dl>
        <p>{eligibility}. {card.within_fee_budget===false?'Above your fee budget. ':''}Bank approval is separate.</p>
        {card.shortlist_exclusion_reasons?.length>0&&<ul className="cf-reason-list" aria-label="Why not shortlisted">{card.shortlist_exclusion_reasons.map(reason=><li key={reason}>{reasonLabels[reason]}</li>)}</ul>}
        {rank>=0&&<p className="cf-gallery-explanation">Ranked by extra value in the less favorable of the two spending scenarios, after the modeled eligibility and fee checks.</p>}
        {card.sources?.[0]&&<a href={card.sources[0]} target="_blank" rel="noopener noreferrer">Check official bank terms ↗</a>}
      </div>
    </div>
    <div className="cf-gallery-rail" role="group" aria-label="Select card preview">
      {ordered.map(c=><button key={c.card_id} type="button" aria-pressed={c.card_id===card.card_id} aria-label={'Preview '+c.name} onClick={()=>setSelected(c.card_id)}><Art card={c} small/><span>{c.name}</span></button>)}
    </div>
  </section>;
}
