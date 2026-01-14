from appium import webdriver
from utils.data_loader import load_yaml_config
import logging
from appium.options.common import AppiumOptions
from appium import webdriver

class DriverManager:
    _instance = None

    @classmethod
    def get_driver(cls, device_name="A920Pro"):
        @classmethod
        def get_driver(cls, device_name="A920Pro"):
            if cls._instance is None:
                # 加载设备配置
                device_config = load_yaml_config("configs/devices.yaml")["devices"][device_name]
                app_config = load_yaml_config("configs/app_config.yaml")

                # 创建Appium 2.0选项
                options = AppiumOptions()

                # 添加通用能力
                for key, value in device_config.items():
                    options.set_capability(key, value)

                # 添加应用特定能力
                for key, value in app_config["app"].items():
                    options.set_capability(key, value)

                # 添加Appium 2.0特定能力
                options.set_capability("appium:automationName", "UiAutomator2")
                options.set_capability("appium:newCommandTimeout", 300)

                # 创建driver
                cls._instance = webdriver.Remote(
                    command_executor='http://localhost:4723',
                    options=options
                )

                # 设置等待策略
                cls._instance.implicitly_wait(app_config["waits"]["implicit_wait"])
                logging.info(f"Appium driver initialized for device: {device_name}")

        return cls._instance

    @classmethod
    def quit_driver(cls):
        if cls._instance:
            cls._instance.quit()
            cls._instance = None
            logging.info("Appium driver quit successfully")