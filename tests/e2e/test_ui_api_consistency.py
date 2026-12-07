"""Hybrid checks: act in one layer (UI or API) and verify in the other."""
import allure
import pytest

from api.parabank_api import SAVINGS
from pages.banking_pages import AccountsOverviewPage, BillPayPage, TransferPage
from utilities.data_factory import new_payee, random_amount

pytestmark = [pytest.mark.e2e, allure.feature("E2E - UI and API consistency")]


@pytest.mark.smoke
@allure.title("Transfer done in the UI is reflected in API balances")
def test_ui_transfer_reflected_in_api(logged_in, api, customer):
    target = api.create_account(customer["id"], SAVINGS, customer["default_account"]).json()["id"]
    source = customer["default_account"]
    amount = random_amount()
    source_before, target_before = api.balance(source), api.balance(target)

    TransferPage(logged_in).load().transfer(amount, from_account=source, to_account=target)

    assert api.balance(source) == pytest.approx(source_before - amount, abs=0.01)
    assert api.balance(target) == pytest.approx(target_before + amount, abs=0.01)


@allure.title("Every account balance in the UI matches the API (stored in MySQL when enabled)")
def test_overview_balances_match_api(logged_in, api, customer, results_store):
    api.create_account(customer["id"], SAVINGS, customer["default_account"])
    ui_balances = AccountsOverviewPage(logged_in).load().balances()
    store, run_id = results_store

    for account_id, ui_balance in ui_balances.items():
        api_balance = api.balance(account_id)
        if store is not None:
            store.save_balance(run_id, account_id, "UI", ui_balance)
            store.save_balance(run_id, account_id, "API", api_balance)
        assert ui_balance == pytest.approx(api_balance, abs=0.01), f"Account {account_id} differs"


@allure.title("Bill payment made in the UI appears as a Debit transaction in the API")
def test_ui_bill_pay_creates_api_transaction(logged_in, api, customer):
    account = customer["default_account"]
    amount = random_amount()
    page = BillPayPage(logged_in).load()
    page.pay(new_payee(account_number=account), amount, from_account=account)
    assert page.is_complete()

    transactions = api.get_transactions(account).json()
    assert any(t["type"] == "Debit" and t["amount"] == pytest.approx(amount) for t in transactions)
