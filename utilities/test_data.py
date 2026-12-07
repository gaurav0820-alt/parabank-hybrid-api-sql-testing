"""Loads data-driven test cases from MySQL when the database is enabled, else from Excel/JSON."""
from utilities.config_reader import ConfigReader
from utilities.data_readers import read_excel, read_json
from utilities.logger import get_logger

log = get_logger("TestData")


def transfer_cases() -> list[dict]:
    if ConfigReader.db_enabled():
        try:
            from db.results_store import ResultsStore
            rows = ResultsStore().fetch_transfer_cases()
            if rows:
                log.info("Loaded %d transfer cases from MySQL", len(rows))
                return rows
        except Exception as error:  # fall back to Excel if MySQL is not reachable
            log.warning("MySQL test data unavailable (%s); using Excel", error)
    return [{"case_id": r["case_id"], "amount": float(r["amount"]), "description": r["description"]}
            for r in read_excel("transfer_data.xlsx", "transfers")]


def loan_cases() -> list[dict]:
    return read_json("loan_data.json")
