# -*- coding: utf-8 -*-
# pytest 第 3 课（续）：参数化 + 分层 + Mock
#   数据表留在测试文件里 —— 因为"测哪些数据"是用例层的事
#   发请求交给 github（来自 conftest.py 的 fixture）
#   网络返回交给 mock_requests_get，保证测试稳定、可重复
import pytest

# ───────────────────────────────────────────────
# ① 数据表：每一行就是 CSV 里的一行，格式 (用户名, 期望状态码)
# ───────────────────────────────────────────────
USERS = [
    ("octocat", 200),
    ("torvalds", 200),
    ("defunkt", 200),
    ("gaearon", 200),
    ("thisuserdoesnotexist123abc", 404),
]


# ───────────────────────────────────────────────
# ② 用例：参数 fixture 和参数化变量可以混用
#    pytest 会把它们都注入进来
# ───────────────────────────────────────────────
@pytest.mark.parametrize("username, expected_status", USERS)
def test_user_status(github, mock_requests_get, username, expected_status):
    # 根据测试数据安排 Mock 的返回，而不是访问真实 GitHub
    mock_requests_get.return_value.status_code = expected_status
    if expected_status == 200:
        mock_requests_get.return_value.json.return_value = {
            "login": username,
            "id": 12345,
        }
    else:
        mock_requests_get.return_value.json.return_value = {
            "message": "Not Found",
        }

    resp = github.get_user(username)

    # 第一层：状态码对不对
    assert resp.status_code == expected_status

    # 第二层：只有成功的用例，才继续校验业务字段
    if expected_status == 200:
        data = resp.json()
        assert data["login"] == username
        assert data["id"] > 0


# ───────────────────────────────────────────────
# ③ 通用路径检查：用封装层的 get_endpoint()
# ───────────────────────────────────────────────
PATHS = [
    ("/users/octocat", 200),
    ("/users/octocat/repos", 200),
    ("/users/thisuserdoesnotexist123abc/repos", 404),
    ("/nonexistent-endpoint", 404),
]


@pytest.mark.parametrize("path, expected_code", PATHS)
def test_endpoints(github, mock_requests_get, path, expected_code):
    mock_requests_get.return_value.status_code = expected_code
    mock_requests_get.return_value.json.return_value = {}

    resp = github.get_endpoint(path)
    assert resp.status_code == expected_code
