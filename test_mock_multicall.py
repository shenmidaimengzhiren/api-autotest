# -*- coding: utf-8 -*-
# ─────────────────────────────────────────────────────────────
# 第 5 课：一个函数里连发两次请求，怎么分别校验？
#
# 上一课用的 call_args 只会记住【最后一次】调用。
# 发两次请求时，就必须改用 call_args_list（调用记录列表）。
#
#   mock.call_args_list          → 列表，每个元素代表一次调用
#   mock.call_args_list[0]       → 第 1 次调用
#   mock.call_args_list[1]       → 第 2 次调用
#   mock.call_args_list[0].args  → 第 1 次的位置参数，args[0] 是 URL
#   mock.call_args_list[0].kwargs→ 第 1 次的关键字参数，kwargs["timeout"]
#   len(mock.call_args_list)     → 一共调用了几次（等同 call_count）
# ─────────────────────────────────────────────────────────────

from unittest.mock import MagicMock

import api_github


# ══════════════════ 用例 1：只校验「两次请求的参数」 ══════════════════
def test_two_requests_params(mock_requests_get):
    """一个函数连发两次，逐次校验 URL 和 timeout。"""
    # 两次调用都返回同一个默认假响应即可，这条用例只关心「发出去的参数」
    user, repos = api_github.get_user_and_repos("octocat")

    calls = mock_requests_get.call_args_list

    # 1. 必须正好调了两次：少一次说明有请求没发，多一次说明重复发了
    assert mock_requests_get.call_count == 2
    assert len(calls) == 2

    # 2. 第 1 次：查用户信息
    assert calls[0].args[0] == "https://api.github.com/users/octocat"
    assert calls[0].kwargs["timeout"] == 10

    # 3. 第 2 次：查仓库列表，URL 多一节 /repos
    assert calls[1].args[0] == "https://api.github.com/users/octocat/repos"
    assert calls[1].kwargs["timeout"] == 10

    # 4. 用户名两次都拼进去了，且不是写死的
    assert "octocat" in calls[0].args[0]
    assert "octocat" in calls[1].args[0]
    assert calls[1].args[0].endswith("/users/octocat/repos")

    # 5. 顺序校验：必须先查用户、再查仓库（倒过来业务就错了）
    assert calls[0].args[0].endswith("/users/octocat")
    assert calls[1].args[0].endswith("/repos")


# ══════════════════ 用例 2：两次返回不同数据（接口关联场景） ══════════════════
def test_two_requests_different_responses(mock_requests_get):
    """第 1 次返回 200 + 用户数据，第 2 次返回 403，验证代码分别处理。

    side_effect 给一个列表 = 按顺序「一次用一个」：
      第一次调用 → 用列表第 1 个
      第二次调用 → 用列表第 2 个
    这比 return_value 更贴近真实（真实接口每次返回不可能一样）。
    """

    # 造两个假响应对象（spec 不是必须的，初学直接 MagicMock 就够）
    user_resp = MagicMock()
    user_resp.status_code = 200
    user_resp.json.return_value = {"login": "octocat", "id": 583231}

    repos_resp = MagicMock()
    repos_resp.status_code = 403
    repos_resp.json.return_value = {"message": "rate limit exceeded"}

    mock_requests_get.side_effect = [user_resp, repos_resp]

    user, repos = api_github.get_user_and_repos("octocat")

    # 校验「回来的数据」：两次响应各不相同，必须分别断言
    assert user.status_code == 200
    assert user.json()["login"] == "octocat"
    assert repos.status_code == 403
    assert repos.json()["message"] == "rate limit exceeded"

    # 校验「发出去的参数」：两次都要对，不能只看最后一次
    calls = mock_requests_get.call_args_list
    assert calls[0].args[0] == "https://api.github.com/users/octocat"
    assert calls[1].args[0] == "https://api.github.com/users/octocat/repos"
    assert calls[0].kwargs["timeout"] == 10
    assert calls[1].kwargs["timeout"] == 10


# ══════════════════ 用例 3：换个人名，确认两次 URL 都跟着变 ══════════════════
def test_two_requests_username_not_hardcoded(mock_requests_get):
    """用 torvalds 跑一遍，两次 URL 都必须带 torvalds。

    如果封装层把第 1 个 URL 写死了，这条就会红 —— 这就是参数校验的价值。
    """
    user, repos = api_github.get_user_and_repos("torvalds")

    calls = mock_requests_get.call_args_list
    assert calls[0].args[0] == "https://api.github.com/users/torvalds"
    assert calls[1].args[0] == "https://api.github.com/users/torvalds/repos"
    assert calls[0].args[0].split("/")[-1] == "torvalds"
    assert calls[1].args[0].split("/")[-2] == "torvalds"
