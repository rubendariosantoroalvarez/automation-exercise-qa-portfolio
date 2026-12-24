from pages.base import Page


class Auth(Page):
    LOGIN_EMAIL = "[data-qa='login-email']"
    LOGIN_PASSWORD = "[data-qa='login-password']"
    LOGIN_BUTTON = "[data-qa='login-button']"
    SIGNUP_NAME = "[data-qa='signup-name']"
    SIGNUP_EMAIL = "[data-qa='signup-email']"
    SIGNUP_BUTTON = "[data-qa='signup-button']"

    def open(self):
        return self.visit("/login")

    def login(self, email, password):
        return self.fill(self.LOGIN_EMAIL, email).fill(self.LOGIN_PASSWORD, password).click(self.LOGIN_BUTTON)

    def signup_start(self, name, email):
        return self.fill(self.SIGNUP_NAME, name).fill(self.SIGNUP_EMAIL, email).click(self.SIGNUP_BUTTON)

    def logged_name(self):
        return self.text(".shop-menu a:has(b)")

    def logout(self):
        return self.nav("/logout").wait_path("/login")

    def complete_registration(self, account):
        self.click("#id_gender1")
        self.fill("[data-qa='password']", account.password)
        self.select("[data-qa='days']", account.birth_date)
        self.select("[data-qa='months']", account.birth_month)
        self.select("[data-qa='years']", account.birth_year)
        for key in ("first_name", "last_name", "company", "address", "address2", "state", "city", "zipcode", "mobile_number"):
            field = {"first_name": "firstname", "last_name": "lastname", "address": "address1"}.get(key, key)
            # Selecting country before filling state prevents cascading fields from clearing.
            if key == "state":
                self.select("[data-qa='country']", account.country)
            self.fill(f"[data-qa='{key}']", getattr(account, field))
        return self.click("[data-qa='create-account']")
