from selenium.webdriver.common.by import By
from enum import Enum
import logging


class Locator(Enum):
    ID = By.ID
    XPATH = By.XPATH
    CLASS = By.CLASS_NAME
    ACCESSIBILITY_ID = By.ACCESSIBILITY_ID
    UIAUTOMATOR = "-android uiautomator"


class ElementFinder:
    def __init__(self, driver):
        self.driver = driver

    def find(self, locator):
        locator_type, locator_value = locator
        return self.driver.find_element(locator_type.value, locator_value)

    def tap(self, locator):
        element = self.find(locator)
        element.click()

    def send_keys(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        return self.find(locator).text

    def is_visible(self, locator, timeout=5):
        try:
            from pages.base_page import BasePage
            BasePage(self.driver).wait_for_element(locator, timeout)
            return True
        except:
            return False

    def scroll_to_element(self, locator):
        # 使用UIAutomator滚动到元素
        locator_type, locator_value = locator
        scroll_command = f'new UiScrollable(new UiSelector().scrollable(true))' \
                         f'.scrollIntoView(new UiSelector().resourceId("{locator_value}"))'
        self.driver.find_element(Locator.UIAUTOMATOR.value, scroll_command)