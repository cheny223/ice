import pytest
import os
from utils.driver_manager import DriverManager

if __name__ == "__main__":
    # 清理旧报告
    if os.path.exists("reports/screenshots"):
        for file in os.listdir("reports/screenshots"):
            os.remove(os.path.join("reports/screenshots", file))

    # 执行测试
    pytest.main([
        "-v",
        "--tb=short",
        "--alluredir=reports/allure",
        "--device=pixel_6"  # 可覆盖默认设备
    ])

    # 退出驱动
    DriverManager.quit_driver()

    # 生成Allure报告 (需要安装Allure)
    # os.system("allure generate reports/allure -o reports/allure-report --clean")