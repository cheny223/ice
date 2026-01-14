# ice
app自动化测试通用版
android_auto_framework/
├── configs/
│   ├── devices.yaml
│   ├── app_config.yaml
│   ├── pytest_config.ini
│   └── visual_baselines/       # 新增：视觉测试基线图片目录
├── test_cases/
│   ├── __init__.py
│   ├── login/
│   │   ├── test_login_success.py
│   │   └── test_login_fail.py
│   └── home/
│       └── test_home_navigation.py
├── pages/
│   ├── base_page.py
│   ├── login_page.py
│   └── home_page.py
├── utils/
│   ├── driver_manager.py
│   ├── element_finder.py
│   ├── report_generator.py
│   ├── data_loader.py
│   ├── performance_monitor.py  # 新增：性能监控工具
│   └── visual_comparator.py    # 新增：视觉测试工具
├── fixtures/
│   └── conftest.py
├── reports/
│   ├── html/
│   ├── logs/
│   ├── performance/            # 新增：性能报告目录
│   └── visual_diffs/           # 新增：视觉差异图片目录
├── test_data/
│   ├── login_data.json
│   └── global_data.yaml
├── requirements.txt
└── run_tests.py