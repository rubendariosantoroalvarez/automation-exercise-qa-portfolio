from urllib.parse import urlparse
from pages.base import Page
from selenium.common.exceptions import StaleElementReferenceException


class Home(Page):
    def open(self):
        return self.visit("/")

    def featured_names(self):
        # A visible card container does not establish that its product name
        # is displayed. Wait for actual rendered, nonempty element text.
        def displayed_names(driver):
            names=[]
            for element in driver.find_elements(*self.css(".features_items .productinfo p")):
                try:
                    if element.is_displayed():
                        text=element.text.strip()
                        if text:
                            names.append(text)
                except StaleElementReferenceException:
                    continue
            return names or False
        return self.wait.until(self.guarded(displayed_names))

    def first_featured_details(self):
        name = self.text(".features_items .productinfo p")
        price = self.text(".features_items .productinfo h2")
        href = self.visible(".features_items .choose a").get_attribute("href")
        self.click(".features_items .choose a").wait_path(urlparse(href).path)
        return name, price
