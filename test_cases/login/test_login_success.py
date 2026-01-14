import pytest
from pages.login_page import LoginPage
from utils.data_loader import load_test_data


@pytest.mark.smoke
class TestLoginSuccess:
    @pytest.fixture(autouse=True)
    def setup(self, app_driver):
        self.driver = app_driver
        self.login_page = LoginPage(self.driver)

    @pytest.mark.parametrize("credentials", load_test_data("login_success"))
    def test_valid_login(self, credentials):
        # 测试数据驱动
        username = credentials["username"]
        password = credentials["password"]

        # 执行登录操作
        self.login_page.enter_credentials(username, password)
        self.login_page.click_login()

        # 断言 - 实际项目中应验证登录后的页面元素
        assert self.login_page.is_login_button_visible() is False

    # 示例测试用例
    def test_login_performance(login_page, perf_monitor):
        # 执行登录操作
        login_page.enter_credentials("testuser", "password")
        login_page.click_login()

        # 断言
        assert login_page.is_logged_in()

        # 获取性能摘要并记录
        perf_summary = perf_monitor.get_summary()
        logging.info(f"Performance summary: {perf_summary}")

        # 可以添加性能断言
        assert perf_summary['cpu_avg'] < 30, "CPU usage too high"
        assert perf_summary['memory_max'] < 200, "Memory usage too high"




