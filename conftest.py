# -*- coding: utf-8 -*-
# ─────────────────────────────────────────────
# conftest.py 是 pytest 的"魔法文件"：
#   1. 名字必须是 conftest.py，放在测试文件同目录
#   2. pytest 启动时自动加载，测试文件里【不需要 import】
#   3. 里面的 @pytest.fixture 可以被所有测试用例直接用
# ─────────────────────────────────────────────
import pytest
from unittest.mock import patch

import api_github


# ─────────────────────────────────────────────
# Allure 报告分组：按文件路径自动打 feature / story 标签
# 好处：62 条用例一行都不用改，报告里自动按模块归组。
# 想单独给某条用例打更细的标签，再在用例上加 @allure.story(...) 即可。
# ─────────────────────────────────────────────
_FEATURE_MAP = {
    "test_github_api.py": ("GitHub 接口", "基础接口"),
    "test_param.py": ("GitHub 接口", "参数化数据驱动"),
    "first_api_test.py": ("GitHub 接口", "入门练习"),
    "test_mock_demo.py": ("接口 Mock", "请求参数双向校验"),
    "test_mock_multicall.py": ("接口 Mock", "多次调用 call_args_list"),
    "test_ui_login.py": ("UI 自动化", "登录页 Selenium"),
    "shop/test_shop_api.py": ("商城业务", "接口功能"),
    "shop/test_shop_flow.py": ("商城业务", "真实业务链路"),
    "shop/test_db_check.py": ("商城业务", "SQLite 落库校验"),
    "shop/test_order_failure_state.py": ("商城业务", "失败场景状态一致性"),
    "shop/test_order_qty_validation.py": ("商城业务", "下单数量校验"),
    "shop/test_username_handling.py": ("商城业务", "用户名空格规则(待确认)"),
    "shop/test_mock_shop_flow.py": ("接口 Mock", "登录-下单-查单链路"),
}


def pytest_configure(config):
    """注册自定义 marker，消除 PytestUnknownMarkWarning。"""
    config.addinivalue_line("markers", "allure_feature(name): Allure 一级分组")
    config.addinivalue_line("markers", "allure_story(name): Allure 二级分组")


def pytest_collection_modifyitems(items):
    """收集完用例后，按所在文件自动加 Allure 分组标签。"""
    for item in items:
        rel = item.path.as_posix().replace("\\", "/")
        for suffix, (feature, story) in _FEATURE_MAP.items():
            if rel.endswith(suffix):
                item.add_marker(pytest.mark.allure_feature(feature))
                item.add_marker(pytest.mark.allure_story(story))
                break
        else:
            item.add_marker(pytest.mark.allure_feature("其他"))


@pytest.fixture
def mock_requests_get():
    """提供一个已经替换好的 requests.get 替身。

    测试函数参数里写上 mock_requests_get，即可直接使用，不需要重复写 patch。
    """
    with patch("api_github.requests.get") as mock_get:
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {}
        yield mock_get


@pytest.fixture
def github():
    """提供 API 封装层。

    用法：测试函数的参数里写上 github，pytest 就自动把这个值传进来：

        def test_xxx(github):
            resp = github.get_user("octocat")

    这叫"依赖注入"：你只管声明要什么，pytest 负责把东西递给你。
    """
    return api_github
