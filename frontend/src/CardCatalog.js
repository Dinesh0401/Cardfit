import React,{useEffect,useState} from 'react';
const supported=[['Amazon Pay ICICI','https://www.icici.bank.in/personal-banking/cards/credit-card/amazon-pay-credit-card/faqs'],['CASHBACK SBI Card','https://www.sbicard.com/en/personal/credit-cards/cashback-sbi-card.html'],['Axis Bank ACE','https://www.axis.bank.in/cards/credit-card/axis-bank-ace-credit-card'],['Flipkart Axis Bank','https://www.axis.bank.in/cards/credit-card/flipkart-axisbank-credit-card'],['Axis Bank Cashback','https://www.axis.bank.in/cards/credit-card/cashback-credit-card']];
const issuers=['Axis Bank','HDFC Bank','ICICI Bank','SBI Card','HSBC','YES BANK','American Express'];
export default function CardCatalog({online}){
  const [report,setReport]=useState(null);
  const [error,setError]=useState(false);
  const [query,setQuery]=useState('');
  const [bank,setBank]=useState('');
  useEffect(()=>{
    if(!online)return;
    const controller=new AbortController();
    fetch('/api/v2/catalog',{signal:controller.signal}).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json();}).then(data=>{
      if(data.schema!=='issuer-directory-v1'||!Array.isArray(data.issuers))throw Error('Invalid catalog');
      setReport(data);
    }).catch(e=>{if(e.name!=='AbortError')setError(true);});
    return ()=>controller.abort();
  },[online]);
  const rows=(report?.issuers||[]).flatMap(i=>i.products).filter(p=>(!bank||p.issuer===bank)&&p.name.toLowerCase().includes(query.toLowerCase()));
  return <section className="cf-secondary"><header className="cf-hero"><h1>Browse credit cards</h1><p>Find card pages directly from bank websites.</p></header>
    <h2>Cards with savings estimates</h2><div className="cf-bank-links">{supported.map(([name,url])=><a className="cf-bank-link" key={url} href={url} target="_blank" rel="noopener noreferrer"><span><strong>{name}</strong><small>Compare on the home page</small></span><span>↗</span></a>)}</div><h2>Explore more cards</h2><p className="cf-note">Other listings link to the bank; availability and detailed terms still need checking.</p>
    {!online?<p>Connect to the online application to browse.</p>:error?<p role="alert">Card directory unavailable. Try again later.</p>:!report?<p role="status">Checking bank websites…</p>:<>
      <p className="cf-muted">{report.discovered_link_count} product links found across {report.issuers.length} issuer pages. Not a complete market count. Checked {new Date(report.captured_at).toLocaleString('en-IN',{timeZone:'Asia/Kolkata'})} IST.</p>
      <div className="cf-fields"><label className="cf-field">Search cards<input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search by card name"/></label><label className="cf-field">Bank<select value={bank} onChange={e=>setBank(e.target.value)}><option value="">All banks</option>{issuers.map(n=><option key={n}>{n}</option>)}</select></label></div>
      <div className="cf-bank-links">{rows.map(p=><a className="cf-bank-link" href={p.url} key={p.url} target="_blank" rel="noopener noreferrer"><span><strong>{p.name}</strong><small>{p.issuer} · Check terms</small></span><span aria-hidden="true">↗</span></a>)}</div>
      {!rows.length&&<p>No matching product links found.</p>}
      <details className="cf-inline-help"><summary>All issuer websites</summary><div className="cf-bank-links">{report.issuers.map(i=><a className="cf-bank-link" key={i.issuer} href={i.url} target="_blank" rel="noopener noreferrer"><span>{i.issuer}<small>{i.products.length} links found · {i.status==='UNAVAILABLE'?'Page unavailable':'Check bank'}</small></span><span>↗</span></a>)}</div></details>
    </>}
  </section>;
}
