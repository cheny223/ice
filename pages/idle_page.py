
from pages.base_page import BasePage
from utils.element_finder import Locator


class LoginPage(BasePage):
    # 定位器
    USERNAME_FIELD = (Locator.ID, "com.example.myapp:id/username")
    PASSWORD_FIELD = (Locator.ID, "com.example.myapp:id/password")
    LOGIN_BUTTON = (Locator.XPATH, "//android.widget.Button[@text='Login']")
    ERROR_MESSAGE = (Locator.ID, "com.example.myapp:id/error_text")

    def enter_credentials(self, username, password):
        self.finder.send_keys(self.USERNAME_FIELD, username)
        self.finder.send_keys(self.PASSWORD_FIELD, password)

    def click_login(self):
        self.finder.tap(self.LOGIN_BUTTON)

    def get_error_message(self):
        return self.finder.get_text(self.ERROR_MESSAGE)

    def is_login_button_visible(self):
        return self.finder.is_visible(self.LOGIN_BUTTON)