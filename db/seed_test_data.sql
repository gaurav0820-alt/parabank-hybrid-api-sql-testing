USE parabank_qa;

INSERT INTO test_data_transfers (case_id, amount, description, active) VALUES
    ('TR_01', 1.00,  'Smallest whole amount',            1),
    ('TR_02', 25.50, 'Amount with decimals',             1),
    ('TR_03', 50.00, 'Typical transfer',                 1),
    ('TR_04', 0.01,  'One cent (boundary) - kept off',   0)
ON DUPLICATE KEY UPDATE amount = VALUES(amount), description = VALUES(description), active = VALUES(active);
