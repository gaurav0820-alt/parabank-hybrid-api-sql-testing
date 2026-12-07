-- MySQL schema for ParaBank test data and results
CREATE DATABASE IF NOT EXISTS parabank_qa;
USE parabank_qa;

-- Data-driven input for transfer tests (read by utilities/test_data.py)
CREATE TABLE IF NOT EXISTS test_data_transfers (
    case_id      VARCHAR(20)   PRIMARY KEY,
    amount       DECIMAL(10,2) NOT NULL CHECK (amount > 0),
    description  VARCHAR(255),
    active       TINYINT(1)    NOT NULL DEFAULT 1
);

-- One row per pytest session
CREATE TABLE IF NOT EXISTS test_runs (
    run_id       INT AUTO_INCREMENT PRIMARY KEY,
    started_at   DATETIME     NOT NULL,
    finished_at  DATETIME,
    environment  VARCHAR(120),
    browser      VARCHAR(20),
    total        INT DEFAULT 0,
    passed       INT DEFAULT 0,
    failed       INT DEFAULT 0,
    skipped      INT DEFAULT 0
);

-- One row per test in a run
CREATE TABLE IF NOT EXISTS test_results (
    result_id     INT AUTO_INCREMENT PRIMARY KEY,
    run_id        INT          NOT NULL,
    test_name     VARCHAR(255) NOT NULL,
    suite         VARCHAR(10)  NOT NULL,          -- ui / api / e2e
    outcome       ENUM('passed', 'failed', 'skipped') NOT NULL,
    duration_sec  DECIMAL(8,3),
    error_message TEXT,
    CONSTRAINT fk_results_run FOREIGN KEY (run_id) REFERENCES test_runs (run_id),
    INDEX idx_results_outcome (outcome)
);

-- Balances captured from the UI and the API for the same account
CREATE TABLE IF NOT EXISTS balance_snapshots (
    snapshot_id  INT AUTO_INCREMENT PRIMARY KEY,
    run_id       INT,
    account_id   INT           NOT NULL,
    source       ENUM('UI', 'API') NOT NULL,
    balance      DECIMAL(12,2) NOT NULL,
    captured_at  DATETIME      DEFAULT CURRENT_TIMESTAMP
);
