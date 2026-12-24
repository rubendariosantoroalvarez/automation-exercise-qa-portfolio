"""Small reusable Page Object utilities; selectors describe observable behavior."""
from urllib.parse import urlparse, unquote

from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchFrameException, StaleElementReferenceException, WebDriverException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait, Select

from support.settings import BASE_URL, pace
from pages.consent import require_clear_consent, QAConsentApproval, ConsentBlocked


class Page:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 12)

    def visit(self, path="/"):
        owner=getattr(self.driver,"qa_owned_ui_session",None)
        if owner is not None:owner.guard_navigation(path)
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        if guest is not None:guest.guard_target(path)
        if not path.startswith("/") or path.startswith("//") or "://" in path:
            raise ValueError("Only practice-site paths are allowed")
        pace()
        try:
            self.driver.get(BASE_URL + path)
            self.wait.until(lambda d: d.execute_script("return document.readyState") in {"interactive", "complete"})
        except WebDriverException:
            self.driver.qa_navigation_halted = True
            raise
        # A browser transport error, explicit throttle or service-unavailable page
        # is not evidence that the planned product assertion failed.
        title = self.driver.title.casefold()
        if any(s in title for s in ("too many requests", "service unavailable", "bad gateway", "gateway timeout")):
            self.driver.qa_navigation_halted = True
            raise RuntimeError("Availability limit reached: remaining UI tests withheld")
        self.assert_origin()
        self.require_clear_consent()
        return self

    def assert_origin(self):
        approval=getattr(self.driver,"qa_consent_approval",None)
        if isinstance(approval,QAConsentApproval) and not approval.exact_practice_origin(self.driver):
            self.driver.qa_navigation_halted=True
            self.driver.qa_consent_blocked=True
            raise ConsentBlocked("CONSENT_BLOCKED: dedicated QA profile or exact practice origin changed")
        actual = urlparse(self.driver.current_url)
        assert actual.scheme == "https" and actual.hostname in {"automationexercise.com", "www.automationexercise.com"} and actual.port in {None,443} and not actual.username and not actual.password, (
            "Navigation left the authorized HTTPS practice origin"
        )

        owner=getattr(self.driver,"qa_owned_ui_session",None)
        if owner is not None:owner.guard_actual(self.driver.current_url)
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        if guest is not None:guest.guard_actual(self.driver.current_url)

    def require_clear_consent(self):
        self.assert_origin()
        require_clear_consent(self.driver)

    def guarded(self, condition):
        def ready(driver):
            self.require_clear_consent()
            return condition(driver)
        return ready

    @staticmethod
    def css(selector):
        return (By.CSS_SELECTOR, selector)

    def visible(self, selector):
        return self.wait.until(self.guarded(EC.visibility_of_element_located(self.css(selector))))

    def present(self, selector):
        return self.wait.until(self.guarded(EC.presence_of_element_located(self.css(selector))))

    def text(self, selector):
        return self.visible(selector).text.strip()

    def click(self, selector):
        owner=getattr(self.driver,"qa_owned_ui_session",None)
        if owner is not None:owner.guard_click(selector)
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        if guest is not None:guest.guard_click(selector)
        self.require_clear_consent()
        element = self.wait.until(self.guarded(EC.element_to_be_clickable(self.css(selector))))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center', inline:'nearest'})", element)
        pace()
        self.require_clear_consent()
        if guest is not None:
            guest.before_click(self,selector,element)
        if owner is not None:
            owner.before_click(self,selector,element)
        try:
            element.click()
        except WebDriverException as error:
            if guest is not None or owner is not None:
                if guest is not None:guest.blocked=True
                if owner is not None:owner.blocked=True
                self.driver.qa_navigation_halted=True
                raise
            if "net::ERR_" in str(error) or "disconnected" in str(error).casefold():
                self.driver.qa_navigation_halted = True
                raise
            self.require_clear_consent()
            raise
        return self

    def fill(self, selector, text):
        owner=getattr(self.driver,"qa_owned_ui_session",None)
        if owner is not None:owner.guard_fill(selector,text)
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        if guest is not None:guest.guard_fill(selector,text)
        self.require_clear_consent()
        element = self.visible(selector)
        element.clear()
        if text:
            element.send_keys(text)
        return self

    def select(self, selector, value):
        owner=getattr(self.driver,"qa_owned_ui_session",None)
        if owner is not None:owner.guard_select(selector,value)
        self.require_clear_consent()
        Select(self.visible(selector)).select_by_value(value)
        return self

    def invalid(self, selector):
        self.require_clear_consent()
        return not self.driver.execute_script("return arguments[0].checkValidity()", self.visible(selector))

    def exists(self, selector):
        self.require_clear_consent()
        return bool(self.driver.find_elements(*self.css(selector)))

    def nav(self, path):
        return self.click(f".shop-menu a[href='{path}']")

    def refresh(self):
        self.require_clear_consent()
        pace()
        try:
            self.driver.refresh()
        except WebDriverException:
            self.driver.qa_navigation_halted = True
            raise
        self.assert_origin()
        return self

    def dismiss_vignette(self):
        """Dismiss only an actually visible, explicitly labelled ad-close control.
        No interception, ad blocking, or JavaScript clicks are used.
        """
        self.require_clear_consent()
        if "google_vignette" not in urlparse(self.driver.current_url).fragment:
            return False
        frames = self.driver.find_elements(By.CSS_SELECTOR, "iframe")
        for frame in [None, *frames]:
            self.driver.switch_to.default_content()
            try:
                if frame is not None:
                    if not frame.is_displayed():
                        continue
                    self.driver.switch_to.frame(frame)
                controls = self.driver.find_elements(By.XPATH,
                    "//button[@aria-label='Close ad' or normalize-space(.)='Close ad']"
                    " | //*[@role='button' and @aria-label='Close ad']")
                for control in controls:
                    if control.is_displayed() and control.is_enabled():
                        pace()
                        control.click()
                        return True
            except (NoSuchFrameException, StaleElementReferenceException):
                continue
            finally:
                self.driver.switch_to.default_content()
        return False

    def wait_path(self, path):
        dismissed = False
        def arrived(driver):
            nonlocal dismissed
            self.require_clear_consent()
            url = urlparse(driver.current_url)
            if "google_vignette" in url.fragment and not dismissed:
                dismissed = self.dismiss_vignette()
                return False
            return unquote(url.path) == unquote(path) and "google_vignette" not in url.fragment
        self.wait.until(arrived)
        self.assert_origin()
        return self

    def wait_text(self, selector, text):
        self.wait.until(self.guarded(EC.text_to_be_present_in_element(self.css(selector), text)))
        return self
