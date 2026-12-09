import React, {useEffect, useRef} from 'react';

export function Reveal({children}) {
  const ref=useRef(null);
  useEffect(()=>{
    const el=ref.current;
    if(!el||!('IntersectionObserver' in window)||window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
    const observer=new IntersectionObserver(entries=>{
      if(entries.some(e=>e.isIntersecting)){
        el.classList.add('cf-revealed');
        observer.disconnect();
      }
    },{threshold:0.12});
    observer.observe(el);
    return ()=>observer.disconnect();
  },[]);
  return <div ref={ref} className="cf-reveal">{children}</div>;
}

function Chip(){
  return <svg className="cf-metal-chip" viewBox="0 0 46 36" fill="none"><rect x="1" y="1" width="44" height="34" rx="7" fill="#cbbf9c" stroke="#eee2bf"/><path d="M16 1v12H1m29-12v12h15M1 23h15v12m29-12H30v12M16 13h14v10H16z" stroke="#766b51" strokeWidth="1.1"/></svg>;
}

function CardFace({back=false}){
  return <div className={'cf-metal-card '+(back?'cf-metal-back':'cf-metal-front')}>
    <div className="cf-metal-edge"/>
    <div className="cf-metal-top"><span>CARDFIT<span className="cf-metal-ai"> / AI</span></span><svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" strokeWidth="1.6"><path d="M6 9a5 5 0 0 1 0 6m4-9a9 9 0 0 1 0 12m4-15a13 13 0 0 1 0 18" strokeLinecap="round"/></svg></div>
    <Chip/>
    <div className="cf-metal-number">•••• &nbsp; •••• &nbsp; ••••</div>
    <div className="cf-metal-bottom"><span>CONCEPT EDITION</span><span className="cf-metal-mark">CF.</span></div>
  </div>;
}

export default function ImmersiveHero({onBrowse}){
  const scene=useRef(null);
  const reset=()=>{
    scene.current?.style.setProperty('--rx','0deg');
    scene.current?.style.setProperty('--ry','0deg');
  };
  const tilt=e=>{
    if(e.pointerType!=='mouse'||!window.matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)').matches)return;
    const el=scene.current;
    if(!el)return;
    const b=el.getBoundingClientRect();
    if(!b.width||!b.height)return;
    const x=Math.max(-.5,Math.min(.5,(e.clientX-b.left)/b.width-.5));
    const y=Math.max(-.5,Math.min(.5,(e.clientY-b.top)/b.height-.5));
    el.style.setProperty('--rx',(-y*18).toFixed(2)+'deg');
    el.style.setProperty('--ry',(x*22).toFixed(2)+'deg');
  };
  const start=(field)=>{
    const target=document.getElementById('compare-title');
    if(!target)return;
    const input=typeof field==='string'?document.querySelector('[name="'+field+'"]'):null;
    const focus=input&&!input.disabled?input:target;
    focus.focus({preventScroll:true});
    focus.scrollIntoView({block:'start',behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
  };
  return <header className="cf-hero cf-product-hero cf-immersive">
    <div className="cf-hero-copy">
      <span className="cf-kicker cf-hero-eyebrow"><span/> THE SMARTER WAY TO COMPARE</span>
      <h1>Find a card that<br className="cf-desktop-break"/> <em>fits your life.</em></h1>
      <p>Explore the value behind every card. Compare your everyday spending, rewards and recorded fees in one place.</p>
      <div className="cf-quick-start" aria-label="Quick start by spending category"><span>Start with your spending</span><div><button type="button" onClick={()=>start("amazon_monthly_inr")}>Amazon shopping</button><button type="button" onClick={()=>start("other_online_monthly_inr")}>Online shopping</button><button type="button" onClick={()=>start("offline_monthly_inr")}>In-store shopping</button></div></div>
      <div className="cf-hero-actions">
        <button type="button" className="cf-start" onClick={start}>Start comparison <span aria-hidden="true">↗</span></button>
        <button type="button" className="cf-catalog-cta" onClick={onBrowse}>Browse all credit cards <span aria-hidden="true">→</span></button>
      </div>
      <div className="cf-trust-line"><span>✓ No bank login</span><span>✓ No card number</span></div>
    </div>
    <div className="cf-scene" ref={scene} onPointerMove={tilt} onPointerLeave={reset} onPointerCancel={reset} aria-hidden="true">
      <div className="cf-scene-grid"/>
      <div className="cf-scene-ring cf-ring-one"/><div className="cf-scene-ring cf-ring-two"/>
      <div className="cf-scene-stage">
        <div className="cf-card-position cf-position-back"><CardFace back/></div>
        <div className="cf-card-position cf-position-front"><CardFace/></div>
      </div>
      <div className="cf-scene-tag"><span>✦</span><div><b>Find your fit</b><small>Rewards − fees</small></div></div>
      <div className="cf-scene-caption"><span/> CONCEPT CARD ART · NOT A BANK OFFER</div>
    </div>
  </header>;
}

export function ExperienceSteps(){
  return <section className="cf-experience-steps" aria-label="How it works">
    <header className="cf-flow-intro"><span className="cf-editorial-label">THE EXPERIENCE</span><h2>From everyday spending<br className="cf-desktop-break"/> to informed choices.</h2></header>
    {[
      ['01','Tell us how you spend','Add your usual monthly shopping.'],
      ['02','Compare the real costs','See rewards after fees and limits.'],
      ['03','Explore your matches','Check savings and bank requirements.']
    ].map(([n,title,description])=><div key={n}><span className="cf-experience-number">{n}</span><div><h2>{title}</h2><p>{description}</p></div></div>)}
  </section>;
}
