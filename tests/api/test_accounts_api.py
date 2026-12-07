import allure
import pytest

from api.parabank_api import ACCOUNT_TYPES
from utilities.config_reader import ConfigReader

pytestmark = [pytest.mark.api, allure.feature("API - Customers and Accounts")]
ACCOUNT_FIELDS = {"id", "customerId", "type", "balance"}


@pytest.mark.smoke
@allure.title("GET /login returns the registered customer")
def test_login_returns_customer(api, customer):
    response = api.login(customer["username"], customer["password"])
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == customer["id"]
    assert body["firstName"] == customer["first_name"]
    assert body["lastName"] == customer["last_name"]


@allure.title("GET /login with wrong credentials returns 400")
def test_login_invalid_credentials(api):
    response = api.login("no_such_user_x9", "wrong_pass")
    assert response.status_code == 400
    assert "Invalid username and/or password" in response.text


@allure.title("GET /customers/{id} returns the address entered at registration")
def test_customer_details(api, customer):
    body = api.get_customer(customer["id"]).json()
    assert body["address"]["street"] == customer["street"]
    assert body["address"]["city"] == customer["city"]
    assert body["address"]["zipCode"] == customer["zip_code"]


@pytest.mark.smoke
@allure.title("New customer has a default CHECKING account")
def test_customer_has_default_account(api, customer):
    accounts = api.get_accounts(customer["id"]).json()
    assert len(accounts) >= 1
    assert accounts[0]["type"] == "CHECKING"
    assert accounts[0]["customerId"] == customer["id"]


@allure.title("GET /accounts/{id} response has the expected fields and types")
def test_account_schema(api, customer):
    body = api.get_account(customer["default_account"]).json()
    assert ACCOUNT_FIELDS <= body.keys()
    assert isinstance(body["id"], int)
    assert isinstance(body["balance"], (int, float))


@pytest.mark.parametrize("account_type", list(ACCOUNT_TYPES))
@allure.title("POST /createAccount opens a {account_type} account")
def test_create_account(api, customer, account_type):
    response = api.create_account(customer["id"], ACCOUNT_TYPES[account_type], customer["default_account"])
    assert response.status_code == 200
    body = response.json()
    assert body["type"] == account_type
    assert body["customerId"] == customer["id"]
    assert body["id"] in [a["id"] for a in api.get_accounts(customer["id"]).json()]


@pytest.mark.parametrize("endpoint", ["customer", "accounts", "account"])
@allure.title("GET {endpoint} responds within the allowed time")
def test_response_time(api, customer, endpoint):
    calls = {
        "customer": lambda: api.get_customer(customer["id"]),
        "accounts": lambda: api.get_accounts(customer["id"]),
        "account": lambda: api.get_account(customer["default_account"]),
    }
    response = calls[endpoint]()
    assert response.status_code == 200
    assert response.elapsed.total_seconds() < ConfigReader.max_response_time()
