import React,{useEffect,useState} from 'react';
import snapshot from './catalogSnapshot.json';
const supported=[
  ['Amazon Pay ICICI','ICICI Bank','https://www.icici.bank.in/personal-banking/cards/credit-card/amazon-pay-credit-card'],
  ['CASHBACK SBI Card','SBI Card','https://www.sbicard.com/en/personal/credit-cards/cashback-sbi-card.html'],
  ['Axis Bank ACE','Axis Bank','https://www.axis.bank.in/cards/credit-card/axis-bank-ace-credit-card'],
  ['Flipkart Axis Bank','Axis Bank','https://www.axis.bank.in/cards/credit-card/flipkart-axisbank-credit-card'],
  ['Axis Bank Cashback','Axis Bank','https://www.axis.bank.in/cards/credit-card/cashback-credit-card']
];
const issuerPages=[
  ['Axis Bank','https://www.axis.bank.in/cards/credit-card'],['HDFC Bank','https://www.hdfc.bank.in/credit-cards'],
  ['ICICI Bank','https://www.icici.bank.in/personal-banking/cards/credit-card'],['SBI Card','https://www.sbicard.com/en/personal/credit-cards.html'],
  ['HSBC','https://www.hsbc.bank.in/credit-cards/'],['YES BANK','https://www.yes.bank.in/personal-banking/yes-individual/cards/credit-cards'],
  ['American Express','https://www.americanexpress.com/in/credit-cards/all-cards/?filter=credit-cards']
];
const keyOf=url=>{const u=new URL(url);return u.origin+u.pathname.replace(/\/$/,'');};
function isProduct(p){
  try{
    const u=new URL(p.url);
    const bank=issuerPages.find(([name])=>name===p.issuer);
    return bank&&u.protocol==='https:'&&u.hostname===new URL(bank[1]).hostname&&!u.username&&!u.password&&
      (u.port===''||u.port==='443')&&typeof p.name==='string'&&p.name.trim().length>0&&p.name.length<=100&&
      !/loan|referral|against-fixed-deposit/i.test(u.pathname);
  }catch{return false;}
}
export function combine(report){
  const map=new Map();
  const live=(Array.isArray(report?.issuers)?report.issuers:[]).flatMap(i=>Array.isArray(i?.products)?i.products.filter(p=>p?.issuer===i.issuer):[]);
  for(const p of snapshot.products)if(isProduct(p))map.set(keyOf(p.url),{name:p.name,issuer:p.issuer,url:p.url,checked:'saved',calculable:false});
  for(const p of live)if(isProduct(p))map.set(keyOf(p.url),{name:p.name,issuer:p.issuer,url:p.url,checked:'live',calculable:false});
  for(const [name,issuer,url] of supported){
    const old=map.get(keyOf(url));
    map.set(keyOf(url),{name,issuer,url,checked:old?.checked||'modeled',calculable:true});
  }
  return [...map.values()].sort((a,b)=>a.issuer.localeCompare(b.issuer)||a.name.localeCompare(b.name));
}
export default function CardCatalog({online}){
  const [report,setReport]=useState(null);
  const [error,setError]=useState(false);
  const [query,setQuery]=useState('');
  const [bank,setBank]=useState('');
  const [calculableOnly,setCalculableOnly]=useState(false);
  useEffect(()=>{
    if(!online)return;
    const controller=new AbortController();
    fetch('/api/v2/catalog',{signal:controller.signal}).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json();}).then(data=>{
      if(data.schema!=='issuer-directory-v1'||!Array.isArray(data.issuers)||!Number.isFinite(Date.parse(data.captured_at)))throw Error('Invalid catalog');
      setReport(data);
    }).catch(e=>{if(e.name!=='AbortError')setError(true);});
    return ()=>controller.abort();
  },[online]);
  const all=combine(report);
  const rows=all.filter(p=>(!calculableOnly||p.calculable)&&(!bank||p.issuer===bank)&&(p.name+' '+p.issuer).toLowerCase().includes(query.trim().toLowerCase()));
  return <section className="cf-secondary"><header className="cf-hero"><h1>Browse credit cards</h1><p>Explore card listings from bank websites.</p></header>
    <div className="cf-catalog-counts"><div><strong>{all.length}</strong><span>Card listings</span></div><div><strong>{supported.length}</strong><span>With savings estimates</span></div></div>
    <p className="cf-muted">Saved listings from 5 Dec 2026{report?' · Live bank check '+new Date(report.captured_at).toLocaleString('en-IN',{timeZone:'Asia/Kolkata'})+' IST':online&&!error?' · Refreshing bank links…':''}. Saved entries may no longer be available.</p>
    {error&&<p role="status" className="cf-muted">Live refresh unavailable. Showing saved bank links.</p>}
    <div className="cf-fields"><label className="cf-field">Search cards<input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search by card or bank"/></label><label className="cf-field">Bank<select aria-label="Bank" value={bank} onChange={e=>setBank(e.target.value)}><option value="">All banks</option>{issuerPages.map(([n])=><option key={n}>{n}</option>)}</select></label></div>
    <div className="cf-catalog-toolbar"><label className="cf-check"><input type="checkbox" checked={calculableOnly} onChange={e=>setCalculableOnly(e.target.checked)}/> Only cards with savings estimates</label><button type="button" className="cf-link-btn" onClick={()=>{setQuery('');setBank('');setCalculableOnly(false);}}>Clear filters</button></div>
    <p className="cf-muted" role="status">Showing {rows.length} of {all.length} listings. Check current terms on the bank website.</p>
    <div className="cf-catalog-grid">{rows.map(p=><article className="cf-listing" key={keyOf(p.url)}>
      <div className="cf-listing-art" aria-hidden="true"><span>{p.issuer}</span><strong>▦</strong></div>
      <h3>{p.name}</h3><p className="cf-muted">{p.calculable?'Savings estimate available':p.checked==='live'?'Found in latest bank check':'Saved bank link · Check availability'}</p>
      <a href={p.url} target="_blank" rel="noopener noreferrer">View bank card ↗</a>
    </article>)}</div>
    {!rows.length&&<p>No matching card listings.</p>}
    <details className="cf-inline-help"><summary>All issuer websites</summary><div className="cf-bank-links">{issuerPages.map(([issuer,url])=><a className="cf-bank-link" key={issuer} href={url} target="_blank" rel="noopener noreferrer"><span>{issuer}</span><span>↗</span></a>)}</div></details>
  </section>;
}
