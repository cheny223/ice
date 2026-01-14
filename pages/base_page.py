from appium.webdriver.common.touch_action import TouchAction
from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils.element_finder import ElementFinder
import logging


class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.finder = ElementFinder(driver)
        self.config = self.load_config()

    def load_config(self):
        # 从配置文件加载等待策略
        from utils.data_loader import load_yaml_config
        return load_yaml_config("configs/app_config.yaml")["waits"]

    def wait_for_element(self, locator, timeout=None):
        timeout = timeout or self.config["explicit_wait"]
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(locator)
        )

    def tap_element(self, locator):
        element = self.wait_for_element(locator)
        TouchAction(self.driver).tap(element).perform()

    def swipe(self, start_x, start_y, end_x, end_y, duration=800):
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)

    def take_screenshot(self, filename):
        path = f"reports/screenshots/{filename}.png"
        self.driver.save_screenshot(path)
        logging.info(f"Screenshot saved: {path}")
        return path

    #视觉测试功能
    def visual_compare(self, baseline_name, threshold=0.95, element_locator=None):
        """视觉比较方法"""
        from utils.visual_comparator import VisualComparator
        comparator = VisualComparator(self.driver)

        if element_locator:
            match, score, _ = comparator.compare_element_with_baseline(element_locator, baseline_name, threshold)
        else:
            match, score, _ = comparator.compare_with_baseline(baseline_name, threshold=threshold)

        return match, score

    def assert_visual_match(self, baseline_name, threshold=0.95, element_locator=None):
        """视觉比较断言"""
        match, score = self.visual_compare(baseline_name, threshold, element_locator)
        assert match, (
            f"Visual mismatch for {baseline_name}. Similarity score: {score:.4f} "
            f"(threshold: {threshold})"
        )
        return True