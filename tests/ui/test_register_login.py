import allure
import pytest

from pages.auth_pages import LoginPanel, RegisterPage
from pages.banking_pages import AccountsOverviewPage
from utilities.data_factory import new_customer

pytestmark = [pytest.mark.ui, allure.feature("UI - Register and Login")]

REQUIRED_FIELDS = [
    ("first_name", "customer.firstName", "First name is required."),
    ("last_name", "customer.lastName", "Last name is required."),
    ("username", "customer.username", "Username is required."),
]


@pytest.mark.smoke
@allure.title("New customer can register and is logged in")
def test_register_new_customer(driver):
    customer = new_customer()
    page = RegisterPage(driver).load()
    page.register(customer)
    assert page.title() == f"Welcome {customer['username']}"
    assert page.message() == "Your account was created successfully. You are now logged in."


@allure.title("Registration fails when passwords do not match")
def test_register_password_mismatch(driver):
    page = RegisterPage(driver).load()
    page.register(new_customer(), confirm_password="Different123!")
    assert page.error_for("repeatedPassword") == "Passwords did not match."


@pytest.mark.parametrize("key, field_id, message", REQUIRED_FIELDS, ids=[f[0] for f in REQUIRED_FIELDS])
@allure.title("Registration shows '{message}' when the field is empty")
def test_register_required_fields(driver, key, field_id, message):
    customer = new_customer()
    customer[key] = ""
    page = RegisterPage(driver).load()
    page.register(customer)
    assert page.error_for(field_id) == message


@allure.title("Registration rejects a username that already exists")
def test_register_duplicate_username(driver, customer):
    duplicate = new_customer()
    duplicate["username"] = customer["username"]
    page = RegisterPage(driver).load()
    page.register(duplicate)
    assert page.error_for("customer.username") == "This username already exists."


@pytest.mark.smoke
@allure.title("Valid login opens Accounts Overview with at least one account")
def test_valid_login(logged_in):
    overview = AccountsOverviewPage(logged_in)
    assert overview.is_loaded()
    assert len(overview.balances()) >= 1


@allure.title("Invalid login shows an error")
def test_invalid_login(driver):
    panel = LoginPanel(driver).load()
    panel.login("no_such_user_x9", "wrong_pass")
    assert panel.error_message() == "The username and password could not be verified."


@allure.title("Logout returns the user to the login form")
def test_logout(logged_in):
    panel = LoginPanel(logged_in)
    panel.logout()
    assert panel.is_logged_out()
