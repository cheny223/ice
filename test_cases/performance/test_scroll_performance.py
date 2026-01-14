
def test_list_scroll_performance(home_page, perf_monitor):
    # 执行滚动操作
    for _ in range(10):
        home_page.scroll_list()

    # 获取性能摘要
    perf_summary = perf_monitor.get_summary()

    # 性能断言
    assert perf_summary['fps_avg'] > 50, "Scroll performance too low"
    assert perf_summary['cpu_max'] < 40, "CPU usage too high during scroll"