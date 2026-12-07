"""Client for the ParaBank REST API (JSON)."""
import requests

from utilities.config_reader import ConfigReader
from utilities.logger import get_logger

CHECKING, SAVINGS = 0, 1
ACCOUNT_TYPES = {"CHECKING": CHECKING, "SAVINGS": SAVINGS}


class ParaBankAPI:
    def __init__(self):
        self.base_url = ConfigReader.api_base_url()
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})
        self.log = get_logger("API")

    def _call(self, method: str, path: str, **kwargs) -> requests.Response:
        response = self.session.request(method, f"{self.base_url}/{path}", timeout=30, **kwargs)
        self.log.info("%s /%s -> %s in %.2fs", method, path, response.status_code,
                      response.elapsed.total_seconds())
        return response

    # ---------- customers and accounts ----------
    def login(self, username: str, password: str) -> requests.Response:
        return self._call("GET", f"login/{username}/{password}")

    def get_customer(self, customer_id: int) -> requests.Response:
        return self._call("GET", f"customers/{customer_id}")

    def get_accounts(self, customer_id: int) -> requests.Response:
        return self._call("GET", f"customers/{customer_id}/accounts")

    def get_account(self, account_id: int) -> requests.Response:
        return self._call("GET", f"accounts/{account_id}")

    def balance(self, account_id: int) -> float:
        return round(float(self.get_account(account_id).json()["balance"]), 2)

    def create_account(self, customer_id: int, account_type: int, from_account_id: int) -> requests.Response:
        return self._call("POST", "createAccount", params={
            "customerId": customer_id, "newAccountType": account_type, "fromAccountId": from_account_id})

    # ---------- money movement ----------
    def deposit(self, account_id: int, amount: float) -> requests.Response:
        return self._call("POST", "deposit", params={"accountId": account_id, "amount": amount})

    def transfer(self, from_account_id: int, to_account_id: int, amount: float) -> requests.Response:
        return self._call("POST", "transfer", params={
            "fromAccountId": from_account_id, "toAccountId": to_account_id, "amount": amount})

    def bill_pay(self, account_id: int, amount: float, payee: dict) -> requests.Response:
        body = {
            "name": payee["name"],
            "address": {"street": payee["street"], "city": payee["city"],
                        "state": payee["state"], "zipCode": payee["zip_code"]},
            "phoneNumber": payee["phone"],
            "accountNumber": int(payee["account"]),
        }
        return self._call("POST", "billpay", params={"accountId": account_id, "amount": amount}, json=body)

    def request_loan(self, customer_id: int, amount: float, down_payment: float,
                     from_account_id: int) -> requests.Response:
        return self._call("POST", "requestLoan", params={
            "customerId": customer_id, "amount": amount,
            "downPayment": down_payment, "fromAccountId": from_account_id})

    def get_transactions(self, account_id: int) -> requests.Response:
        return self._call("GET", f"accounts/{account_id}/transactions")
