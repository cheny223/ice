import os
import cv2
import numpy as np
import logging
from appium.webdriver.webdriver import WebDriver
from appium.options.common import AppiumOptions
from skimage.metrics import structural_similarity as ssim
from datetime import datetime
from .element_finder import ElementFinder


class VisualComparator:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.finder = ElementFinder(driver)
        self.results_dir = "reports/visual_diffs"
        os.makedirs(self.results_dir, exist_ok=True)

    def capture_screenshot(self, filename=None, element=None):
        """捕获屏幕或元素截图"""
        if not filename:
            timestamp = datetime.now().strftime("%H%M%S")
            filename = f"screenshot_{timestamp}.png"

        if element:
            # 元素截图
            screenshot = element.screenshot_as_png
        else:
            # 全屏截图
            screenshot = self.driver.get_screenshot_as_png()

        # 转换为OpenCV格式
        nparr = np.frombuffer(screenshot, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return img

    def save_image(self, image, path):
        """保存图像到文件"""
        cv2.imwrite(path, image)
        return path

    def compare_images(self, image1, image2, threshold=0.95):
        """
        比较两个图像
        返回: (匹配结果, 相似度分数, 差异图像)
        """
        # 转换为灰度图
        gray1 = cv2.cvtColor(image1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(image2, cv2.COLOR_BGR2GRAY)

        # 计算结构相似性
        score, diff = ssim(gray1, gray2, full=True)
        diff = (diff * 255).astype("uint8")

        # 应用阈值创建二值图像
        thresh = cv2.threshold(diff, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]

        # 查找轮廓
        contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # 在原始图像上绘制差异区域
        diff_image = image2.copy()
        for contour in contours:
            if cv2.contourArea(contour) > 100:  # 忽略小差异
                (x, y, w, h) = cv2.boundingRect(contour)
                cv2.rectangle(diff_image, (x, y), (x + w, y + h), (0, 0, 255), 2)

        return score >= threshold, score, diff_image

    def compare_with_baseline(self, baseline_name, test_image=None, threshold=0.95):
        """
        与基线图像比较
        baseline_name: 基线图像名称（不带扩展名）
        """
        # 加载基线图像
        baseline_path = os.path.join("configs", "visual_baselines", f"{baseline_name}.png")
        if not os.path.exists(baseline_path):
            logging.warning(f"Baseline image not found: {baseline_path}")
            return False, 0, None

        baseline_img = cv2.imread(baseline_path)
        if baseline_img is None:
            logging.error(f"Failed to load baseline image: {baseline_path}")
            return False, 0, None

        # 捕获测试图像
        if test_image is None:
            test_image = self.capture_screenshot()

        # 调整图像大小以匹配基线
        if test_image.shape != baseline_img.shape:
            test_image = cv2.resize(test_image, (baseline_img.shape[1], baseline_img.shape[0]))

        # 比较图像
        match, score, diff_img = self.compare_images(baseline_img, test_image, threshold)

        # 保存结果
        if not match:
            result_dir = os.path.join(self.results_dir, baseline_name)
            os.makedirs(result_dir, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.save_image(test_image, os.path.join(result_dir, f"{baseline_name}_test_{timestamp}.png"))
            self.save_image(diff_img, os.path.join(result_dir, f"{baseline_name}_diff_{timestamp}.png"))

        return match, score, diff_img

    def compare_element_with_baseline(self, element_locator, baseline_name, threshold=0.95):
        """比较特定元素与基线图像"""
        element = self.finder.find(element_locator)
        element_img = self.capture_screenshot(element=element)
        return self.compare_with_baseline(baseline_name, element_img, threshold)

    def appium_compare_screens(self, options=None):
        """使用Appium 2.0内置的图像比较功能"""
        if options is None:
            options = AppiumOptions()
            options.set_capability("comparisonScope", "screen")

        return self.driver.execute_script("mobile: compareImages", options)

    def appium_find_image_occurrence(self, full_image, partial_image, options=None):
        """使用Appium 2.0查找图像出现位置"""
        if options is None:
            options = AppiumOptions()

        options.set_capability("fullImage", full_image)
        options.set_capability("partialImage", partial_image)
        return self.driver.execute_script("mobile: findImageOccurrence", options)