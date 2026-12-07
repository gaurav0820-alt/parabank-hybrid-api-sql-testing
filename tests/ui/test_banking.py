import allure
import pytest

from api.parabank_api import ACCOUNT_TYPES
from pages.banking_pages import BillPayPage, OpenAccountPage, RequestLoanPage, TransferPage
from utilities.data_factory import new_payee
from utilities.test_data import loan_cases, transfer_cases

pytestmark = [pytest.mark.ui, allure.feature("UI - Banking")]
TRANSFERS = transfer_cases()
LOANS = loan_cases()


@pytest.mark.parametrize("account_type", list(ACCOUNT_TYPES))
@allure.title("Open a new {account_type} account")
def test_open_new_account(logged_in, account_type):
    new_id = OpenAccountPage(logged_in).load().open_account(ACCOUNT_TYPES[account_type])
    assert new_id > 0


@pytest.mark.smoke
@pytest.mark.parametrize("case", TRANSFERS, ids=[c["case_id"] for c in TRANSFERS])
@allure.title("Transfer funds (data-driven)")
def test_transfer_funds(logged_in, case):
    page = TransferPage(logged_in).load()
    page.transfer(case["amount"])
    assert page.result()["amount"] == pytest.approx(case["amount"])


@allure.title("Bill payment completes and shows payee and amount")
def test_bill_pay(logged_in, customer):
    payee = new_payee(account_number=customer["default_account"])
    page = BillPayPage(logged_in).load()
    page.pay(payee, 20.00)
    assert page.is_complete()
    assert page.get_text(page.RESULT_PAYEE) == payee["name"]


@allure.title("Bill payment blocks mismatched account numbers")
def test_bill_pay_account_mismatch(logged_in):
    page = BillPayPage(logged_in).load()
    page.pay(new_payee(account_number=12345), 10.00, verify_account="54321")
    assert page.mismatch_error() == "The account numbers do not match."


@pytest.mark.parametrize("case", LOANS, ids=[c["case_id"] for c in LOANS])
@allure.title("Loan request decision shown in the UI")
def test_request_loan(logged_in, case):
    status = RequestLoanPage(logged_in).load().apply(case["amount"], case["down_payment"])
    assert status == ("Approved" if case["expected_approved"] else "Denied")
