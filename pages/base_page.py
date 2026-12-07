"""Shared Selenium helpers for ParaBank page objects."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utilities.config_reader import ConfigReader
from utilities.logger import get_logger


def money(text: str) -> float:
    """'$1,515.50' -> 1515.5 ; '-$20.00' -> -20.0"""
    negative = text.strip().startswith("-")
    value = float(text.replace("$", "").replace(",", "").replace("-", "").strip())
    return -value if negative else value


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.timeout = ConfigReader.explicit_wait()
        self.wait = WebDriverWait(driver, self.timeout)
        self.log = get_logger(self.__class__.__name__)

    def open(self, page: str):
        url = f"{ConfigReader.base_url()}/{page}"
        self.log.info("Open %s", url)
        self.driver.get(url)
        return self

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(str(text))

    def get_text(self, locator) -> str:
        return self.find(locator).text.strip()

    def is_visible(self, locator, timeout: int | None = None) -> bool:
        try:
            WebDriverWait(self.driver, timeout or self.timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def wait_for_text(self, locator, text: str) -> bool:
        return self.wait.until(EC.text_to_be_present_in_element(locator, text))

    def select_value(self, locator, value):
        """Select by option value; waits until JavaScript has filled the dropdown."""
        self.wait.until(lambda d: len(Select(d.find_element(*locator)).options) > 0)
        Select(self.find(locator)).select_by_value(str(value))

    def first_option_value(self, locator) -> str:
        self.wait.until(lambda d: len(Select(d.find_element(*locator)).options) > 0)
        return Select(self.find(locator)).options[0].get_attribute("value")
