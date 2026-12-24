"""Recognize a known CMP; default is always no decision."""
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
from selenium.webdriver.common.by import By
from selenium.common.exceptions import StaleElementReferenceException, WebDriverException
from selenium.webdriver.support.ui import WebDriverWait
from support.settings import pace

CMP_CONTROLS = (
    "button.fc-cta-consent",
    "button.fc-cta-manage-options",
    ".fc-data-preferences-accept-all",
    ".fc-confirm-choices",
)
CMP_ROOT = ".fc-consent-root"
EXACT_CONSENT = "button.fc-button.fc-cta-consent.fc-primary-button"
EXACT_MANAGE = "button.fc-button.fc-cta-manage-options.fc-secondary-button"


class ConsentBlocked(RuntimeError):
    """The test cannot continue without a verified privacy decision."""


def _blocked(driver, message):
    driver.qa_consent_blocked = True
    raise ConsentBlocked(message)


def _visible(driver, selector):
    return [element for element in driver.find_elements(By.CSS_SELECTOR,selector)
            if element.is_displayed()]


def _profile_matches(driver,profile):
    try:
        reported=driver.capabilities.get("chrome",{}).get("userDataDir")
        return (isinstance(reported,str) and profile.is_dir()
                and profile.name.startswith("ae-qa-consent-")
                and Path(reported).samefile(profile))
    except (OSError,ValueError,TypeError,AttributeError,WebDriverException):
        return False


def normalize_qa_profile(driver,profile):
    """Establish local about:blank only inside the same verified dedicated profile.

    No remote navigation, no cookie/storage access, no acceptance. Never infer
    an unknown Chrome startup URL or widen the later exact blank/origin checks.
    """
    if not _profile_matches(driver,profile):
        return False
    try:
        startup = driver.current_url
        if startup in {"data:,","about:blank"}:
            print("QA_PROFILE_STARTUP: already-local-blank")
            return _profile_matches(driver,profile)
        if startup not in {"chrome://newtab/","chrome://new-tab-page/"}:
            category = "unknown-chrome-local" if startup.startswith("chrome://") else "external-or-unknown"
            print("QA_PROFILE_STARTUP: HOLD " + category)
            return False
        print("QA_PROFILE_STARTUP: allowlisted-local-new-tab")
        driver.get("about:blank")
        return driver.current_url == "about:blank" and _profile_matches(driver,profile)
    except WebDriverException:
        return False


@dataclass
class QAConsentApproval:
    """Single visible UI action, confined by the fixture to its own fresh profile."""
    profile: Path
    attempted: bool = False
    verified: bool = False
    batch: bool = False
    admissions: int = 0
    limit: int = 6

    def __post_init__(self):
        if self.batch and (type(self.limit) is not int or not 1 <= self.limit <= 8):
            raise ValueError("Read-only profile admission budget must be 1..8")

    def exact_practice_origin(self,driver):
        try:
            actual=urlparse(driver.current_url)
            return (actual.scheme=="https" and actual.hostname=="automationexercise.com"
                    and actual.port in {None,443} and not actual.username and not actual.password
                    and _profile_matches(driver,self.profile))
        except (OSError,ValueError,TypeError,AttributeError,WebDriverException):
            return False

    def admit_navigation(self,driver):
        """One first blank admission; subsequent cases remain in a bounded audited group."""
        if (getattr(driver,"qa_consent_blocked",False)
                or getattr(driver,"qa_navigation_halted",False)
                or not _profile_matches(driver,self.profile)
                or self.admissions >= (self.limit if self.batch else 1)):
            _blocked(driver,"CONSENT_BLOCKED: dedicated navigation profile/admission withheld")
        if self.admissions==0:
            if driver.current_url not in {"data:,","about:blank"}:
                _blocked(driver,"CONSENT_BLOCKED: first dedicated navigation not blank")
        elif not self.exact_practice_origin(driver):
            _blocked(driver,"CONSENT_BLOCKED: shared read-only profile left exact practice origin")
        self.admissions+=1

    def _boundary(self, driver):
        try:
            actual = urlparse(driver.current_url)
            return (actual.scheme == "https" and actual.hostname == "automationexercise.com"
                    and actual.port in {None,443} and not actual.username and not actual.password
                    and actual.path in {"", "/"} and not actual.query and not actual.fragment
                    and _profile_matches(driver,self.profile))
        except (OSError,ValueError,TypeError,AttributeError,WebDriverException):
            return False

    def _resolve(self,driver):
        roots = _visible(driver,CMP_ROOT)
        main = _visible(driver,CMP_CONTROLS[0])
        manage = _visible(driver,CMP_CONTROLS[1])
        consent_exact = _visible(driver,EXACT_CONSENT)
        manage_exact = _visible(driver,EXACT_MANAGE)
        if (len(roots) == len(main) == len(manage) == len(consent_exact) == len(manage_exact) == 1
                and consent_exact[0] == main[0] and manage_exact[0] == manage[0]
                and not _visible(driver,CMP_CONTROLS[2]) and not _visible(driver,CMP_CONTROLS[3])
                and main[0].tag_name == "button" and main[0].is_enabled()
                and main[0].get_dom_attribute("aria-label") == "Consentir"
                and manage[0].tag_name == "button" and manage[0].is_enabled()
                and manage[0].get_dom_attribute("aria-label") == "Gestionar opciones"):
            return main[0]
        return None

    def _cleared(self,driver):
        return self._boundary(driver) and not _visible(driver,CMP_ROOT) and not any(
            _visible(driver,sel) for sel in CMP_CONTROLS)

    def act_once(self,driver):
        if self.attempted or not self._boundary(driver):
            _blocked(driver,"CONSENT_BLOCKED: issued action or temporary-profile/origin mismatch")
        try:
            candidate = self._resolve(driver)
            if candidate is None:
                _blocked(driver,"CONSENT_BLOCKED: exact authorized prompt not uniquely verified")
            pace()
            if not self._boundary(driver) or candidate != self._resolve(driver):
                _blocked(driver,"CONSENT_BLOCKED: prompt or profile changed before action")
            self.attempted = True  # Never repeat even if click outcome is uncertain.
            candidate.click()
            WebDriverWait(driver,12).until(self._cleared)
            self.verified = True
            print("QA_CONSENT: single explicit temporary-profile decision; prompt no longer visible")
        except WebDriverException:
            _blocked(driver,"CONSENT_BLOCKED: authorized action outcome uncertain; no retry")


def require_clear_consent(driver):
    """Only explicit QA approval can permit one ordinary click; otherwise block."""
    approval = getattr(driver,"qa_consent_approval",None)
    if getattr(driver, "qa_consent_blocked", False):
        if isinstance(approval,QAConsentApproval) and approval.attempted:
            raise ConsentBlocked("CONSENT_BLOCKED: prior authorized action held; no further consent action")
        raise ConsentBlocked("CONSENT_BLOCKED: known privacy prompt; no consent action taken")
    try:
        # Keep the established default detection; on explicit approval also catch
        # a visible root whose controls do not match the previously observed prompt.
        visible=any(_visible(driver,sel) for sel in CMP_CONTROLS)
        if isinstance(approval,QAConsentApproval):
            visible=visible or bool(_visible(driver,CMP_ROOT))
        if visible:
            if isinstance(approval,QAConsentApproval):
                approval.act_once(driver)
            else:
                _blocked(driver,"CONSENT_BLOCKED: known privacy prompt; no consent action taken")
    except StaleElementReferenceException:
        if isinstance(approval,QAConsentApproval):
            _blocked(driver,"CONSENT_BLOCKED: ambiguous transient prompt; no retry")
        # A following default wait poll will inspect current DOM.
        return
