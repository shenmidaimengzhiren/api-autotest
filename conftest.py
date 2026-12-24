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
