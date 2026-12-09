// Fail closed on malformed or inconsistent comparison output. No client-side ranking.
const ids=new Set(['amazon-pay-icici','cashback-sbi','axis-ace','axis-flipkart','axis-cashback']);
const states=new Set(['CONDITIONAL_COMPARISON','REPAYMENT_UNCERTAIN','QUALIFYING_SPEND_UNKNOWN','TERMS_REVIEW_REQUIRED']);
const gates=new Set(['CHECK_BANK','PUBLISHED_CRITERIA_MATCH','CHECK_INVITATION','CHECK_AGE_RESIDENCY','NOT_MATCH']);
const reasons=new Set(['RESIDENCY_MISMATCH','INVITATION_UNCONFIRMED','AGE_OUTSIDE_LISTED_RANGE','AGE_OR_RESIDENCY_UNCONFIRMED','FEE_BUDGET_EXCEEDED','NO_POSITIVE_CONSERVATIVE_VALUE']);
const hosts=new Set(['www.icici.bank.in','www.axis.bank.in','www.sbicard.com']);
const fields=['gross_rewards_paise','usable_rewards_paise','fees_paise','tax_paise','net_paise','alternative_net_paise','incremental_paise'];
function bankLink(s){try{const u=new URL(s);return typeof s==='string'&&u.protocol==='https:'&&hosts.has(u.hostname)&&!u.username&&!u.password&&(!u.port||u.port==='443')}catch{return false}}
export function validateComparison(data){
  const fail=()=>{throw Error('Comparison data could not be verified. Please try again.');};
  if(data?.schema!=='conditional-product-comparison-v1'||data.real_card_recommendations!==false||data.currency!=='INR'||data.money_unit!=='paise'||!states.has(data.status)||!Array.isArray(data.cards)||!Array.isArray(data.shortlist)||!Array.isArray(data.assumptions)||!data.assumptions.every(a=>typeof a==='string')||!/^\d{4}-\d{2}-\d{2}$/.test(data.terms_reviewed_on)||!/^\d{4}-\d{2}-\d{2}$/.test(data.review_by))fail();
  if(data.status!=='CONDITIONAL_COMPARISON'){
    if(data.cards.length||data.shortlist.length||data.highest_modeled_value_card_id!==null)fail();
    return data;
  }
  if(data.cards.length!==ids.size||new Set(data.cards.map(c=>c?.card_id)).size!==ids.size)fail();
  for(const c of data.cards){
    if(!ids.has(c.card_id)||typeof c.name!=='string'||!c.name.trim()||!gates.has(c.eligibility_status)||typeof c.within_fee_budget!=='boolean'||!Array.isArray(c.sources)||!c.sources.length||!c.sources.every(bankLink)||!Array.isArray(c.scenarios)||c.scenarios.length!==2||c.scenarios[0]?.scenario!=='base'||c.scenarios[1]?.scenario!=='lower_spend')fail();
    for(const s of c.scenarios){
      if(!fields.every(k=>Number.isSafeInteger(s[k]))||s.gross_rewards_paise<0||s.usable_rewards_paise<0||s.usable_rewards_paise>s.gross_rewards_paise||s.fees_paise<0||s.tax_paise<0||s.net_paise!==s.usable_rewards_paise-s.fees_paise-s.tax_paise||s.incremental_paise!==s.net_paise-s.alternative_net_paise)fail();
    }
    const vals=c.scenarios.map(s=>s.incremental_paise);
    if(c.worst_incremental_paise!==Math.min(...vals)||c.best_incremental_paise!==Math.max(...vals))fail();
  }
  const eligible=data.cards.filter(c=>c.worst_incremental_paise>0&&c.within_fee_budget&&['CHECK_BANK','PUBLISHED_CRITERIA_MATCH'].includes(c.eligibility_status)).sort((a,b)=>b.worst_incremental_paise-a.worst_incremental_paise||a.card_id.localeCompare(b.card_id)).map(c=>c.card_id);
  if(data.shortlist.length!==eligible.length||!eligible.every((id,i)=>data.shortlist[i]===id)||data.highest_modeled_value_card_id!==(eligible[0]||null))fail();
  // These fields are additive: older API versions remain usable, but malformed new explanations fail closed.
  for(const c of data.cards){
    if('shortlist_rank' in c||'shortlist_exclusion_reasons' in c){
      const rank=eligible.indexOf(c.card_id)+1||null;
      if(c.shortlist_rank!==rank||!Array.isArray(c.shortlist_exclusion_reasons)||!c.shortlist_exclusion_reasons.every(x=>reasons.has(x))||new Set(c.shortlist_exclusion_reasons).size!==c.shortlist_exclusion_reasons.length||Boolean(c.shortlist_exclusion_reasons.length)!==(rank===null))fail();
    }
  }
  return data;
}
export const reasonLabels={
  RESIDENCY_MISMATCH:'Indian residency requirement not met',
  INVITATION_UNCONFIRMED:'Amazon invitation not confirmed',
  AGE_OUTSIDE_LISTED_RANGE:'Outside listed age range',
  AGE_OR_RESIDENCY_UNCONFIRMED:'Age or residency needs confirmation',
  FEE_BUDGET_EXCEEDED:'First-year fee exceeds your budget',
  NO_POSITIVE_CONSERVATIVE_VALUE:'No positive extra value in every modeled scenario'
};
