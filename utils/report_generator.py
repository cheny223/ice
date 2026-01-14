import pytest
import logging
from datetime import datetime

def pytest_html_report_title(report):
    report.title = "Android自动化测试报告"

def pytest_configure(config):
    # 创建时间戳报告目录
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    config.option.htmlpath = f"reports/html/report_{timestamp}.html"

def attach_screenshot_on_failure(request, driver):
    if request.node.rep_call.failed:
        test_name = request.node.name
        screenshot_path = driver.get_screenshot_as_file(
            f"reports/screenshots/failure_{test_name}_{datetime.now().strftime('%H%M%S')}.png"
        )
        logging.error(f"Test failed! Screenshot saved: {screenshot_path}")