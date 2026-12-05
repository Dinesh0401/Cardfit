-- Run only in disposable CI database after schema and seed.
DO $$
BEGIN
    IF (SELECT COUNT(*) FROM customers) <> 5 OR (SELECT COUNT(*) FROM credit_cards) <> 5 THEN
        RAISE EXCEPTION 'Unexpected fixture counts';
    END IF;
    IF EXISTS (SELECT 1 FROM credit_cards WHERE card_id NOT LIKE 'FIXTURE_%') THEN
        RAISE EXCEPTION 'Non-fixture card ID in synthetic seed';
    END IF;
    BEGIN
        INSERT INTO customer_card_interactions(customer_id, card_id, interaction, preference_score)
        VALUES ('MISSING', 'FIXTURE_001', 1, 0.5);
        RAISE EXCEPTION 'Foreign key failed open';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;
    BEGIN
        UPDATE credit_cards SET annual_fee = -1 WHERE card_id = 'FIXTURE_001';
        RAISE EXCEPTION 'Negative fee accepted';
    EXCEPTION WHEN check_violation THEN NULL;
    END;
END $$;
