# 06 · Interview walkthrough

## 60-second explanation
"I built CardFit AI, a credit-card comparison and applied ML research platform. The problem is that advertised cashback is not the same as actual savings. I started with a two-stage ML recommender, then separated eligibility and financial utility from preference learning. The deployed application uses user-entered shopping amounts, card-specific rewards, fees and a lower-spending scenario to estimate net first-year value. It provides a conditional shortlist, lets users compare any two modeled cards, and browses a larger directory from public issuer websites. I evaluated a bounded learned challenger on synthetic preference data and found mixed results, so I intentionally kept it offline instead of overstating model reliability. The app runs React and FastAPI in Docker on Render, with automated ML, API, browser and container tests."

## Five-minute demo sequence
1. **Problem (30 sec):** explain a 5% capped card versus an uncapped 2% card. Fees and redemption can reverse rankings.
2. **Data (45 sec):** open Browse cards; show bank filter and distinguish 51 initial URLs from five supported models. Explain allowlisted fetch, cache, hash and saved fallback; raw source observations never become approved terms.
3. **Runtime (75 sec):** enter a *fictional* monthly profile: Amazon ₹1,000, other online ₹10,000, shops ₹10,000, other merchant categories zero; non-Prime, no invitation, unknown age/residency, no current card, full payment, 70% lower spend, full Amazon balance use, any fee. Confirm eligible purchases. With the currently encoded terms the gross SBI reward is ₹7,800 and net ₹6,621.18; lower-case net ₹4,281.18. Check formula and source links. Select a different card in the comparison widget. Results depend on terms and date.
4. **Failure case (30 sec):** change repayment to Not sure; show the calculation stops. Explain why no-card is a valid outcome.
5. **ML research (60 sec):** show grouped splits, validation Brier selection, bounded reordering, mixed seeds, ₹100 regret limit, no serving promotion. Cite the actual evaluation.
6. **Engineering (45 sec):** show main repo, diagram, test workflows, Render and limitations.

## Common interview questions

**What is two-stage recommendation?** A candidate filtering stage removes known conflicts, then ranking orders the remaining candidates by a score. Our stricter offline research domain uses three-state public-policy screening then robust utility. The deployed calculator computes conditional numbers for all supported cards, and filters/ranks the shortlist by partial known requirements, fee budget and positive worst-case value. It does not claim a verified PASS.

**Why use ML?** To study latent customer preference where explicit financial utility alone cannot capture differences. The live app uses rules. ML is a separate controlled challenger, not a decorative LLM feature.

**How did you prevent data leakage?** Keep all candidate rows for one simulated participant in a single split. Fit scaler and model on training, calibrate on separate groups, select using validation, then evaluate selected candidate on locked test. No identifiers, utility or hidden label probability in preference features.

**Why logistic regression?** Interpretable probabilistic baseline, inexpensive training, compare with nonlinear histogram GBDT. Selection criterion is validation calibrated Brier, not test performance.

**Explain NDCG@3.** Discounted cumulative gain rewards relevant items near the top; normalize by ideal ranking. 0.6087 on the synthetic baseline is not 60.87% classification accuracy.

**Explain Brier.** Mean squared probability error: average (predicted probability − binary label)^2. Lower is better; calibration can make it worse, as observed.

**What is regret?** Champion's utility minus the utility of the challenger's selection. The experiment only reorders within a ₹100 tolerance, and never overrides abstention.

**How did you model uncertainty?** Two user-supplied spending scenarios for the live calculator; select positive minimum incremental value. Not a confidence interval or statistical risk forecast. Offline reference cases include unknown and stale information.

**What data is real?** Public HTML page observations and directory links, plus manually transcribed card rules. ML training and reference cases are synthetic; no genuine preference/approval labels. The deployed output was supplied by the user.

**Why not calculate all discovered cards?** A URL lacks structured terms. Reward caps, tiers, taxes, redemptions, waivers and eligibility must be represented and verified before computing value. A guessed score is worse than an honest browse-only listing.

**Why integer paise?** Avoid binary floating-point currency accumulation errors; floor fractional paise by explicit rule. Actual bank transaction rounding may differ.

**How is the data refreshed?** Live directory and issuer monitor cache on demand for one hour; daily CI workflows create observation artifacts on the default branch. Saved links are bundled for outages. Structured calculation terms are manually reviewed and expire; discovery is not real-time validated pricing.

**Why Docker?** Reproducible Node frontend build and Python runtime in one image; non-root execution and healthcheck. Single same-origin app avoids needless cross-origin deployment. Java and SQL are legacy research components preserved and tested, not serving dependencies.

**How do you handle privacy and security?** No card numbers, credentials, identifiers or bank login. Strict input validation, no raw validation echo, no stored visitor profiles, no-store responses, fixed source URLs, bounded downloads, same-origin runtime. Hosting metadata may exist; no independent security certification.

**What would you improve?** Independently validate issuer rules, per-card freshness, expand catalog modeling, measure latency, and gather consented preference labels before promoting ML. Customer studies are excluded from the current portfolio release. 

## Demonstration and evidence
[Live application](https://cardfit-ai.onrender.com) · [Architecture](02-system-architecture.md) · [Evaluation](04-ml-and-validation.md) · [Review](05-engineering-review.md)

Do not claim that five real engineers reviewed the project, that all cards in India are covered, that actual approval is predicted, that the deployed calculator uses trained ML, or that synthetic metrics represent real user outcomes. Be clear about your own contributions and use of AI-assisted development. Explain implementation and tradeoffs with the actual files rather than memorizing claims.
