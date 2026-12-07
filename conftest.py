"""Fixtures and hooks: browser, a registered customer, API client, MySQL results store."""
import re
from datetime import datetime
from pathlib import Path

import allure
import pytest
from selenium import webdriver

from api.parabank_api import ParaBankAPI
from pages.auth_pages import LoginPanel, RegisterPage
from utilities.config_reader import ConfigReader
from utilities.data_factory import new_customer
from utilities.logger import get_logger

SCREENSHOT_DIR = Path(__file__).parent / "reports" / "screenshots"
log = get_logger("conftest")


def pytest_addoption(parser):
    parser.addoption("--browser", default=ConfigReader.browser(), choices=["chrome", "firefox", "edge"])
    parser.addoption("--headless", action="store_true", default=ConfigReader.headless())


def create_driver(browser: str, headless: bool):
    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        driver = webdriver.Firefox(options=options)
    elif browser == "edge":
        options = webdriver.EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        driver = webdriver.Edge(options=options)
    else:
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        for arg in ("--window-size=1920,1080", "--no-sandbox", "--disable-dev-shm-usage"):
            options.add_argument(arg)
        driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(ConfigReader.page_load_timeout())
    return driver


@pytest.fixture
def driver(request):
    drv = create_driver(request.config.getoption("--browser"), request.config.getoption("--headless"))
    yield drv
    drv.quit()


@pytest.fixture(scope="session")
def api():
    return ParaBankAPI()


@pytest.fixture(scope="session")
def customer(request, api):
    """Register one customer through the UI for the whole run (ParaBank has no sign-up API)."""
    data = new_customer()
    drv = create_driver(request.config.getoption("--browser"), True)
    try:
        page = RegisterPage(drv).load()
        page.register(data)
        assert page.title() == f"Welcome {data['username']}", "Customer registration failed"
    finally:
        drv.quit()
    response = api.login(data["username"], data["password"])
    assert response.status_code == 200, response.text
    data["id"] = response.json()["id"]
    data["default_account"] = api.get_accounts(data["id"]).json()[0]["id"]
    # Top up the account so new accounts, transfers and loan down payments never run out of funds
    assert api.deposit(data["default_account"], 5000).status_code == 200
    log.info("Registered customer %s (id %s)", data["username"], data["id"])
    return data


@pytest.fixture
def logged_in(driver, customer):
    LoginPanel(driver).load().login(customer["username"], customer["password"])
    return driver


# ---------------- MySQL results store (optional) ----------------
_store = {"client": None, "run_id": None}


def pytest_sessionstart(session):
    if not ConfigReader.db_enabled():
        return
    try:
        from db.results_store import ResultsStore
        _store["client"] = ResultsStore()
        _store["run_id"] = _store["client"].start_run(ConfigReader.base_url(),
                                                     session.config.getoption("--browser"))
    except Exception as error:
        log.warning("Results will not be stored in MySQL: %s", error)


@pytest.fixture(scope="session")
def results_store():
    """The MySQL store and current run id, or (None, None) when the database is off."""
    return _store["client"], _store["run_id"]


def pytest_runtest_logreport(report):
    store = _store["client"]
    if store is None:
        return
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        parts = Path(report.nodeid.split("::")[0]).parts
        suite = parts[1] if len(parts) > 2 else "other"
        error = str(report.longrepr)[:2000] if report.failed else None
        store.add_result(_store["run_id"], report.nodeid, suite, report.outcome, report.duration, error)


def pytest_sessionfinish(session):
    if _store["client"] is not None:
        _store["client"].finish_run(_store["run_id"])
        _store["client"].close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver") or item.funcargs.get("logged_in")
        if drv is not None:
            SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = re.sub(r"[^\w.-]", "_", item.name)
            path = SCREENSHOT_DIR / f"{safe_name}_{datetime.now():%H%M%S}.png"
            drv.save_screenshot(str(path))
            allure.attach.file(str(path), name=item.name, attachment_type=allure.attachment_type.PNG)
