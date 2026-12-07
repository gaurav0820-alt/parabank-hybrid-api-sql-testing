"""Stores test data, run results and balance snapshots in MySQL (schema in db/schema.sql)."""
from datetime import datetime

import pymysql
from pymysql.cursors import DictCursor

from utilities.config_reader import ConfigReader


class ResultsStore:
    def __init__(self):
        self.connection = pymysql.connect(**ConfigReader.db_settings(), cursorclass=DictCursor,
                                          autocommit=True, connect_timeout=10)

    def _execute(self, sql: str, params: tuple = ()):
        with self.connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor

    # ---------- test data ----------
    def fetch_transfer_cases(self) -> list[dict]:
        with self.connection.cursor() as cursor:
            cursor.execute("SELECT case_id, amount, description FROM test_data_transfers "
                           "WHERE active = 1 ORDER BY case_id")
            return [{**row, "amount": float(row["amount"])} for row in cursor.fetchall()]

    # ---------- run results ----------
    def start_run(self, environment: str, browser: str) -> int:
        cursor = self._execute("INSERT INTO test_runs (started_at, environment, browser) VALUES (%s, %s, %s)",
                               (datetime.now(), environment, browser))
        return cursor.lastrowid

    def add_result(self, run_id: int, test_name: str, suite: str, outcome: str,
                   duration: float, error: str | None):
        self._execute("INSERT INTO test_results (run_id, test_name, suite, outcome, duration_sec, error_message) "
                      "VALUES (%s, %s, %s, %s, %s, %s)",
                      (run_id, test_name[:255], suite, outcome, round(duration, 3), error))

    def finish_run(self, run_id: int):
        self._execute("""
            UPDATE test_runs r
            JOIN (SELECT run_id,
                         COUNT(*) AS total,
                         SUM(outcome = 'passed') AS passed,
                         SUM(outcome = 'failed') AS failed,
                         SUM(outcome = 'skipped') AS skipped
                  FROM test_results WHERE run_id = %s GROUP BY run_id) s ON s.run_id = r.run_id
            SET r.finished_at = %s, r.total = s.total, r.passed = s.passed,
                r.failed = s.failed, r.skipped = s.skipped
        """, (run_id, datetime.now()))

    # ---------- balance cross-checks ----------
    def save_balance(self, run_id: int | None, account_id: int, source: str, balance: float):
        self._execute("INSERT INTO balance_snapshots (run_id, account_id, source, balance) VALUES (%s, %s, %s, %s)",
                      (run_id, account_id, source, balance))

    def close(self):
        self.connection.close()
