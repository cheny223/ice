from utils.element_finder import Locator


def test_home_screen_visual(home_page):
    # 视觉比较整个屏幕
    home_page.assert_visual_match("home_screen_baseline")

    # 视觉比较特定元素
    home_page.assert_visual_match(
        "home_header_baseline",
        element_locator=(Locator.ID, "com.example.myapp:id/header")
    )
