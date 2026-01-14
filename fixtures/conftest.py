import pytest
from utils.driver_manager import DriverManager
from utils.report_generator import attach_screenshot_on_failure
import pytest
from utils.performance_monitor import PerformanceMonitor


@pytest.fixture(scope="session")
def app_config():
    from utils.data_loader import load_yaml_config
    return load_yaml_config("configs/app_config.yaml")


@pytest.fixture(scope="function")
def app_driver(request):
    # 获取测试设备名称 (可通过标记指定)
    device_name = "A920Pro"
    marker = request.node.get_closest_marker("device")
    if marker:
        device_name = marker.args[0]

    # 创建driver
    driver = DriverManager.get_driver(device_name)

    # 失败时截图
    request.addfinalizer(lambda: attach_screenshot_on_failure(request, driver))

    # 重置应用状态
    if app_config["app"]["no_reset"]:
        driver.reset()

    yield driver

    # 测试清理逻辑...


@pytest.fixture(scope="module")
def login_page(app_driver):
    from pages.login_page import LoginPage
    return LoginPage(app_driver)


@pytest.fixture(scope="function")
def perf_monitor(app_driver):
    """性能监控fixture"""
    from utils.data_loader import load_yaml_config
    app_config = load_yaml_config("configs/app_config.yaml")
    package_name = app_config["app"]["package"]

    monitor = PerformanceMonitor(app_driver, package_name)
    monitor.start()
    yield monitor
    monitor.stop()
