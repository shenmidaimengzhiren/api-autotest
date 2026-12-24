"""接口 Mock + fixture：复用模拟逻辑，测试代码更聚焦。"""

import pytest
import requests

import api_github


def test_get_user_with_mock_success(mock_requests_get):
    """fixture 已替换请求，这里只安排成功数据并验证结果。"""
    mock_requests_get.return_value.status_code = 200
    mock_requests_get.return_value.json.return_value = {
        "login": "octocat",
        "id": 583231,
        "name": "The Octocat",
    }

    response = api_github.get_user("octocat")
    data = response.json()

    assert response.status_code == 200
    assert data["login"] == "octocat"
    assert data["id"] == 583231
    mock_requests_get.assert_called_once_with(
        "https://api.github.com/users/octocat",
        timeout=10,
    )


def test_get_user_with_mock_timeout(mock_requests_get):
    """复用同一个 fixture，把返回行为改成抛超时异常。"""
    mock_requests_get.side_effect = requests.Timeout("模拟网络超时")

    with pytest.raises(requests.Timeout, match="模拟网络超时"):
        api_github.get_user("octocat")

    mock_requests_get.assert_called_once()


def test_get_user_with_mock_not_found(mock_requests_get):
    """复用同一个 fixture，把返回状态码改成 404。"""
    mock_requests_get.return_value.status_code = 404
    mock_requests_get.return_value.json.return_value = {
        "message": "Not Found",
        "documentation_url": "https://docs.github.com/rest",
    }

    response = api_github.get_user("thisuserdoesnotexist")

    assert response.status_code == 404
    assert response.json()["message"] == "Not Found"
    mock_requests_get.assert_called_once_with(
        "https://api.github.com/users/thisuserdoesnotexist",
        timeout=10,
    )
