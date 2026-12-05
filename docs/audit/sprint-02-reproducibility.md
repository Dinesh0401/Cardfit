# Sprint 02: reproducibility repair

The replacement data generator is a new seeded synthetic fixture, not a recovery of the missing original data generator. Its labels are constructed from eligibility, reward match and fee preferences. They are not actual consumer preferences, approval outcomes or financial utility ground truth.

Run from repository root:
```sh
python -m unittest discover -s tests -v
python ml-service/src/ranking_model.py --customers 1000 --seed 42
```

The ranking script holds out 20% of customers, then splits the remainder into 60% train and 20% validation overall (approximately for rounded counts). Select using validation NDCG@3 only, evaluate selected model once on the held-out test and include zero-positive customers in aggregate ranking scores. Run the legacy script only for synthetic engineering validation. Default output is models/experimental, not the serving location. Do not copy artifacts into serving without independent validation and promotion. The income transformation uses a fixed INR 50,000 reference, deliberately not a fit on the full dataset. Previous models require retraining because their schema is incompatible. The existing feature semantics and ranking objective are still provisional. Historical README and metadata values remain unverified.

Remaining: full source audit, complete feature parity tests, catalog validation, artifact integrity, independent labels, calibrated model scores, production integration, and real-world validation. CI execution is not implied by workflow creation.
