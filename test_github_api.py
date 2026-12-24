# -*- coding: utf-8 -*-
# pytest 第 3 课：用例分层后的测试文件
#
# 现在这个文件只剩一件事：断言（验证什么），一行"怎么发请求"都没有。
# 所有 GitHub 请求都由 mock_requests_get 模拟，测试不再依赖真实网络。


# ───────────────────────────────────────────────
# 测试 1：最简单的用例 —— 接口通不通
# mock_requests_get 是 conftest.py 自动提供的请求替身
# ───────────────────────────────────────────────
def test_octocat_exists(github, mock_requests_get):
    mock_requests_get.return_value.status_code = 200
    mock_requests_get.return_value.json.return_value = {
        "login": "octocat",
        "id": 583231,
    }

    resp = github.get_user("octocat")
    assert resp.status_code == 200


# ───────────────────────────────────────────────
# 测试 2：字段断言 —— 返回的数据对不对
# 对应你在 Apifox 里配的：$.login 等于 octocat
# ───────────────────────────────────────────────
def test_octocat_login(github, mock_requests_get):
    mock_requests_get.return_value.status_code = 200
    mock_requests_get.return_value.json.return_value = {
        "login": "octocat",
        "id": 583231,
    }

    resp = github.get_user("octocat")
    data = resp.json()
    assert data["login"] == "octocat"


# ───────────────────────────────────────────────
# 测试 3：异常用例 —— 不存在的用户必须返回 404
# 断言 404，所以接口"报错"反而是测试通过
# ───────────────────────────────────────────────
def test_user_not_found(github, mock_requests_get):
    mock_requests_get.return_value.status_code = 404
    mock_requests_get.return_value.json.return_value = {
        "message": "Not Found",
    }

    resp = github.get_user("thisuserdoesnotexist123abc")
    assert resp.status_code == 404
    assert resp.json()["message"] == "Not Found"
