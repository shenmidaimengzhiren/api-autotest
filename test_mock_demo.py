# -*- coding: utf-8 -*-
# ─────────────────────────────────────────────────────────────
# 文件作用：用 Mock 替身测试 GitHub 接口封装函数（api_github.get_user）
#
# 本版新增的重点：请求参数「双向校验」
#   方向一（去）：代码到底把什么参数发出去了 —— URL 对不对、timeout 对不对、
#                用户名有没有真的拼进 URL（而不是写死成 octocat）
#   方向二（回）：假响应的内容，代码处理后得到的结果对不对
#
# 关键知识点：mock 对象会偷偷记录每一次被调用的参数，存在这几个地方
#   mock_requests_get.call_count        → 被调用了几次
#   mock_requests_get.call_args         → 最后一次调用的参数（一个 call 对象）
#   mock_requests_get.call_args.args    → 位置参数，如 ("url",)，args[0] 就是 URL
#   mock_requests_get.call_args.kwargs  → 关键字参数，如 {"timeout": 10}
# ─────────────────────────────────────────────────────────────

import pytest
import requests

import api_github


# ═════════════════════════════ 用例 1：成功场景 ═════════════════════════════
def test_get_user_mock_success_both_directions(mock_requests_get):
    """模拟 200 成功，同时校验「发出去的请求」和「拿回来的数据」。"""

    # ── 第一步：安排「回来的数据」（方向二：出参）
    mock_requests_get.return_value.status_code = 200
    mock_requests_get.return_value.json.return_value = {
        "login": "octocat",
        "id": 583231,
        "name": "The Octocat",
    }

    # ── 第二步：调用被测函数。注意真正写 requests.get 的是 api_github，
    #     已经由 conftest.py 里的 fixture 替换成替身，这里不会真的发网络请求。
    response = api_github.get_user("octocat")
    data = response.json()

    # ── 第三步：断言「回来的数据」处理得对不对
    assert response.status_code == 200
    assert data["login"] == "octocat"
    assert data["id"] == 583231

    # ── 第四步：断言「发出去的请求」对不对（方向一：入参）
    # 4.1 只被调用了 1 次：防止代码里重复发请求（比如重试逻辑写错）
    assert mock_requests_get.call_count == 1

    # 4.2 URL 完全一致：字符串一模一样才算对
    actual_url = mock_requests_get.call_args.args[0]
    assert actual_url == "https://api.github.com/users/octocat"

    # 4.3 用户名确实被拼进了 URL：防止 URL 被写死，换个人名也看不出问题
    assert "octocat" in actual_url
    assert actual_url.endswith("/users/octocat")

    # 4.4 timeout 一致：超时时间配错了，线上就会卡死或误报
    assert mock_requests_get.call_args.kwargs["timeout"] == 10

    # 4.5 也等价于上面 4.2 + 4.4 的一行写法（面试常问的写法，效果相同）
    # mock_requests_get.assert_called_once_with(
    #     "https://api.github.com/users/octocat",
    #     timeout=10,
    # )


# ═════════════════════════════ 用例 2：404 异常场景 ═══════════════════════════
def test_get_user_mock_not_found_params(mock_requests_get):
    """模拟 404，异常场景同样要校验「请求参数」有没有传对。"""

    # 安排假响应
    mock_requests_get.return_value.status_code = 404
    mock_requests_get.return_value.json.return_value = {
        "message": "Not Found",
        "documentation_url": "https://docs.github.com/rest",
    }

    username = "thisuserdoesnotexist"
    response = api_github.get_user(username)

    # 校验回来的数据
    assert response.status_code == 404
    assert response.json()["message"] == "Not Found"

    # 校验发出去的请求：URL 里必须是刚才那个用户名
    actual_url = mock_requests_get.call_args.args[0]
    assert actual_url == f"https://api.github.com/users/{username}"
    assert username in actual_url
    assert mock_requests_get.call_args.kwargs["timeout"] == 10


# ═════════════════════════════ 用例 3：超时异常场景 ═══════════════════════════
def test_get_user_mock_timeout_params(mock_requests_get):
    """模拟请求超时，验证两件事：异常能抛出来 + 请求参数仍然是对的。"""

    # side_effect = 调用时抛异常（区别于 return_value = 调用时返回对象）
    mock_requests_get.side_effect = requests.Timeout("模拟网络超时")

    with pytest.raises(requests.Timeout, match="模拟网络超时"):
        api_github.get_user("slowuser")

    # 异常场景也要看参数：很多人只写 pytest.raises 就结束了，
    # 结果 URL 拼错、timeout 没传都发现不了
    assert mock_requests_get.call_count == 1
    actual_url = mock_requests_get.call_args.args[0]
    assert actual_url == "https://api.github.com/users/slowuser"
    assert "slowuser" in actual_url
    assert mock_requests_get.call_args.kwargs["timeout"] == 10


# ═════════════════════════════ 用例 4：换个人名，验证不是写死的 ═════════════════
@pytest.mark.parametrize("username", ["octocat", "torvalds", "defunkt"])
def test_get_user_url_contains_username(mock_requests_get, username):
    """参数化 + 双向校验：3 个用户名分别跑一遍，确认 URL 随参数变化。

    如果 api_github 里把 URL 写成了死字符串 "…/users/octocat"，
    这一条用例就会在 torvalds / defunkt 上失败 —— 这正是参数校验的价值。
    """
    mock_requests_get.return_value.status_code = 200
    mock_requests_get.return_value.json.return_value = {"login": username, "id": 1}

    response = api_github.get_user(username)

    assert response.status_code == 200
    assert response.json()["login"] == username

    actual_url = mock_requests_get.call_args.args[0]
    assert actual_url == f"https://api.github.com/users/{username}"
    assert actual_url.split("/")[-1] == username  # 取最后一段，必须是用户名
    assert mock_requests_get.call_args.kwargs["timeout"] == 10
