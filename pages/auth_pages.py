from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPanel(BasePage):
    """Login box on the left of every ParaBank page."""

    USERNAME = (By.NAME, "username")
    PASSWORD = (By.NAME, "password")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "input[value='Log In']")
    ERROR = (By.CSS_SELECTOR, "#rightPanel p.error")
    LOGOUT = (By.CSS_SELECTOR, "a[href*='logout.htm']")

    def load(self):
        return self.open("index.htm")

    def login(self, username: str, password: str):
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.click(self.LOGIN_BUTTON)

    def error_message(self) -> str:
        return self.get_text(self.ERROR)

    def logout(self):
        self.click(self.LOGOUT)

    def is_logged_out(self) -> bool:
        return self.is_visible(self.LOGIN_BUTTON)


class RegisterPage(BasePage):
    FIELDS = {
        "first_name": "customer.firstName",
        "last_name": "customer.lastName",
        "street": "customer.address.street",
        "city": "customer.address.city",
        "state": "customer.address.state",
        "zip_code": "customer.address.zipCode",
        "phone": "customer.phoneNumber",
        "ssn": "customer.ssn",
        "username": "customer.username",
        "password": "customer.password",
    }
    CONFIRM_PASSWORD = (By.ID, "repeatedPassword")
    REGISTER_BUTTON = (By.CSS_SELECTOR, "input[value='Register']")
    TITLE = (By.CSS_SELECTOR, "#rightPanel h1.title")
    MESSAGE = (By.CSS_SELECTOR, "#rightPanel p")

    def load(self):
        return self.open("register.htm")

    def register(self, customer: dict, confirm_password: str | None = None):
        for key, field_id in self.FIELDS.items():
            self.type((By.ID, field_id), customer.get(key, ""))
        self.type(self.CONFIRM_PASSWORD, customer["password"] if confirm_password is None else confirm_password)
        self.click(self.REGISTER_BUTTON)

    def error_for(self, field_id: str) -> str:
        """Spring form errors render as <span id='customer.firstName.errors'>"""
        return self.get_text((By.ID, f"{field_id}.errors"))

    def title(self) -> str:
        return self.get_text(self.TITLE)

    def message(self) -> str:
        return self.get_text(self.MESSAGE)
