import allure
import pytest

from api.parabank_api import SAVINGS
from utilities.data_factory import new_payee
from utilities.test_data import loan_cases, transfer_cases

pytestmark = [pytest.mark.api, allure.feature("API - Transactions")]
TRANSFERS = transfer_cases()
LOANS = loan_cases()


@pytest.fixture
def savings_account(api, customer) -> int:
    """A fresh SAVINGS account funded from the default account."""
    return api.create_account(customer["id"], SAVINGS, customer["default_account"]).json()["id"]


@pytest.mark.smoke
@pytest.mark.parametrize("case", TRANSFERS, ids=[c["case_id"] for c in TRANSFERS])
@allure.title("POST /transfer moves the amount between accounts (data from MySQL/Excel)")
def test_transfer_updates_balances(api, customer, savings_account, case):
    source = customer["default_account"]
    source_before, target_before = api.balance(source), api.balance(savings_account)

    response = api.transfer(source, savings_account, case["amount"])
    assert response.status_code == 200
    assert "Successfully transferred" in response.text

    assert api.balance(source) == pytest.approx(source_before - case["amount"], abs=0.01)
    assert api.balance(savings_account) == pytest.approx(target_before + case["amount"], abs=0.01)


@allure.title("Transfer creates a Credit transaction on the target account")
def test_transfer_creates_transaction(api, customer, savings_account):
    api.transfer(customer["default_account"], savings_account, 12.34)
    transactions = api.get_transactions(savings_account).json()
    assert any(t["type"] == "Credit" and t["amount"] == pytest.approx(12.34) for t in transactions)


@allure.title("POST /billpay returns payee and amount and debits the account")
def test_bill_pay(api, customer):
    account = customer["default_account"]
    before = api.balance(account)
    payee = new_payee(account_number=customer["default_account"])

    response = api.bill_pay(account, 15.75, payee)
    assert response.status_code == 200
    body = response.json()
    assert body["payeeName"] == payee["name"]
    assert body["amount"] == pytest.approx(15.75)
    assert api.balance(account) == pytest.approx(before - 15.75, abs=0.01)


@pytest.mark.parametrize("case", LOANS, ids=[c["case_id"] for c in LOANS])
@allure.title("POST /requestLoan decision matches the expected outcome")
def test_request_loan(api, customer, case):
    response = api.request_loan(customer["id"], case["amount"], case["down_payment"],
                                customer["default_account"])
    assert response.status_code == 200
    body = response.json()
    assert body["approved"] is case["expected_approved"]
    if case["expected_approved"]:
        assert body["accountId"] in [a["id"] for a in api.get_accounts(customer["id"]).json()]
