from selenium.webdriver.common.by import By

from pages.base_page import BasePage, money


class AccountsOverviewPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "#showOverview h1.title")
    ACCOUNT_ROWS = (By.XPATH, "//table[@id='accountTable']/tbody/tr[td/a]")

    def load(self):
        return self.open("overview.htm")

    def is_loaded(self) -> bool:
        return self.is_visible(self.TITLE) and self.get_text(self.TITLE) == "Accounts Overview"

    def balances(self) -> dict[int, float]:
        """{account_id: balance} read from the overview table."""
        self.find(self.ACCOUNT_ROWS)
        result = {}
        for row in self.driver.find_elements(*self.ACCOUNT_ROWS):
            cells = row.find_elements(By.TAG_NAME, "td")
            result[int(cells[0].text.strip())] = money(cells[1].text)
        return result


class OpenAccountPage(BasePage):
    TYPE = (By.ID, "type")
    FROM_ACCOUNT = (By.ID, "fromAccountId")
    OPEN_BUTTON = (By.CSS_SELECTOR, "input[value='Open New Account']")
    RESULT_TITLE = (By.CSS_SELECTOR, "#openAccountResult h1.title")
    NEW_ACCOUNT_ID = (By.ID, "newAccountId")

    def load(self):
        return self.open("openaccount.htm")

    def open_account(self, account_type_value: int) -> int:
        self.select_value(self.TYPE, account_type_value)
        self.first_option_value(self.FROM_ACCOUNT)
        self.click(self.OPEN_BUTTON)
        self.wait_for_text(self.RESULT_TITLE, "Account Opened!")
        return int(self.get_text(self.NEW_ACCOUNT_ID))


class TransferPage(BasePage):
    AMOUNT = (By.ID, "amount")
    FROM_ACCOUNT = (By.ID, "fromAccountId")
    TO_ACCOUNT = (By.ID, "toAccountId")
    TRANSFER_BUTTON = (By.CSS_SELECTOR, "input[value='Transfer']")
    RESULT_TITLE = (By.CSS_SELECTOR, "#showResult h1.title")
    AMOUNT_RESULT = (By.ID, "amountResult")
    FROM_RESULT = (By.ID, "fromAccountIdResult")
    TO_RESULT = (By.ID, "toAccountIdResult")

    def load(self):
        return self.open("transfer.htm")

    def transfer(self, amount: float, from_account: int | None = None, to_account: int | None = None):
        self.type(self.AMOUNT, f"{amount:.2f}")
        if from_account:
            self.select_value(self.FROM_ACCOUNT, from_account)
        if to_account:
            self.select_value(self.TO_ACCOUNT, to_account)
        self.click(self.TRANSFER_BUTTON)
        self.wait_for_text(self.RESULT_TITLE, "Transfer Complete!")

    def result(self) -> dict:
        return {"amount": money(self.get_text(self.AMOUNT_RESULT)),
                "from": int(self.get_text(self.FROM_RESULT)),
                "to": int(self.get_text(self.TO_RESULT))}


class BillPayPage(BasePage):
    PAYEE_FIELDS = {
        "name": "payee.name", "street": "payee.address.street", "city": "payee.address.city",
        "state": "payee.address.state", "zip_code": "payee.address.zipCode",
        "phone": "payee.phoneNumber", "account": "payee.accountNumber",
    }
    VERIFY_ACCOUNT = (By.NAME, "verifyAccount")
    AMOUNT = (By.NAME, "amount")
    FROM_ACCOUNT = (By.NAME, "fromAccountId")
    SEND_BUTTON = (By.CSS_SELECTOR, "input[value='Send Payment']")
    RESULT_TITLE = (By.CSS_SELECTOR, "#billpayResult h1.title")
    RESULT_PAYEE = (By.CSS_SELECTOR, "#billpayResult #payeeName")
    RESULT_AMOUNT = (By.CSS_SELECTOR, "#billpayResult #amount")
    ACCOUNT_MISMATCH = (By.ID, "validationModel-verifyAccount-mismatch")

    def load(self):
        return self.open("billpay.htm")

    def pay(self, payee: dict, amount: float, verify_account: str | None = None,
            from_account: int | None = None):
        for key, name in self.PAYEE_FIELDS.items():
            self.type((By.NAME, name), payee[key])
        self.type(self.VERIFY_ACCOUNT, payee["account"] if verify_account is None else verify_account)
        self.type(self.AMOUNT, f"{amount:.2f}")
        if from_account:
            self.select_value(self.FROM_ACCOUNT, from_account)
        else:
            self.first_option_value(self.FROM_ACCOUNT)
        self.click(self.SEND_BUTTON)

    def is_complete(self) -> bool:
        return self.wait_for_text(self.RESULT_TITLE, "Bill Payment Complete")

    def mismatch_error(self) -> str:
        return self.get_text(self.ACCOUNT_MISMATCH)


class RequestLoanPage(BasePage):
    AMOUNT = (By.ID, "amount")
    DOWN_PAYMENT = (By.ID, "downPayment")
    FROM_ACCOUNT = (By.ID, "fromAccountId")
    APPLY_BUTTON = (By.CSS_SELECTOR, "input[value='Apply Now']")
    RESULT_TITLE = (By.CSS_SELECTOR, "#requestLoanResult h1.title")
    STATUS = (By.ID, "loanStatus")
    APPROVED_BOX = (By.ID, "loanRequestApproved")
    DENIED_BOX = (By.ID, "loanRequestDenied")

    def load(self):
        return self.open("requestloan.htm")

    def apply(self, amount: float, down_payment: float) -> str:
        self.type(self.AMOUNT, amount)
        self.type(self.DOWN_PAYMENT, down_payment)
        self.first_option_value(self.FROM_ACCOUNT)
        self.click(self.APPLY_BUTTON)
        self.wait_for_text(self.RESULT_TITLE, "Loan Request Processed")
        return self.get_text(self.STATUS)
