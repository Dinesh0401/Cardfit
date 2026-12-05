# Official issuer source triage — 2026-12-05
Status: preliminary public-web review; not a verified production policy, source-byte archive or independent reviewer signoff. The original 20-row CSV remains quarantined.

| ID | Official source | Observation and blocking issue |
|---|---|---|
| CC_013 Citi Rewards | https://www.axis.bank.in/forward-together | Citi Rewards maps to Axis Bank Rewards in migration information. Treat legacy identity as migration candidate; do not recommend as a current new product. |
| CC_014 Axis Vistara Signature | https://www.axis.bank.in/cards/credit-card/axis-bank-vistara-credit-card ; https://cug.axisbank.com/cards/credit-card/axis-bank-vistara-credit-card | Related issuer pages show inconsistent discontinuation dates (31 Oct 2026 vs 15 Dec 2026). Verify exact Signature variant and operative notice; quarantine, do not infer availability. |
| CC_003 Amazon Pay ICICI | https://www.icici.bank.in/personal-banking/cards/credit-card/amazon-pay-credit-card | Public page lists zero joining/annual fee, membership-dependent Amazon rewards, other spend rewards and invitation-only application; a generic 5% rate and inferred income threshold cannot encode this. Obtain MITC and terms, handle membership/merchant/invitation and redemption. |
| CC_001 HDFC Millennia | https://www.hdfc.bank.in/credit-cards/millennia-credit-card ; https://www.hdfc.bank.in/credit-cards/millennia-credit-card/fees-and-charges | Annual membership fee plus applicable taxes and redemption limits; obtain operative terms and verify exclusions, cap periods, waiver and reward value. |
| CC_002 SBI SimplyCLICK | https://www.sbicard.com/en/personal/credit-cards/simplyclick-sbi-card.html | Points-based and conditional benefits; generic percentage not sufficient. Obtain reward conversion, fee waiver, categories and charges. |

Five prioritized source reviews, zero approved policies. Remaining 15 rows require source triage; all 20 need byte capture, field-level evidence, independent review and worked arithmetic. Do not create synthetic source document hashes or reviewer identities. Current data model supports only a restricted cashback subset and cannot represent all these products.
