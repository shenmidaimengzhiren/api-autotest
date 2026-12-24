"""接口 Mock 入门：不访问真实网络，也能测试接口代码。

Mock 可以理解成“替身演员”：
- 真实接口还没准备好 -> 用假数据顶替
- 真实接口不稳定 -> 模拟超时、500 等异常
- 想验证请求参数 -> 检查代码有没有正确调用接口
"""

from unittest.mock import patch

import pytest
import requests

import api_github


def test_get_user_with_mock_success():
    """模拟 GitHub 返回 200，验证封装代码能正确取数据。"""
    with patch("api_github.requests.get") as mock_get:
        # 安排替身演员：被调用时返回什么
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "login": "octocat",
            "id": 583231,
            "name": "The Octocat",
        }

        # 调用真正的业务代码，但底层 HTTP 请求已被替换
        response = api_github.get_user("octocat")
        data = response.json()

        assert response.status_code == 200
        assert data["login"] == "octocat"
        assert data["id"] == 583231

        # 验证请求地址和超时时间是否正确
        mock_get.assert_called_once_with(
            "https://api.github.com/users/octocat",
            timeout=10,
        )


def test_get_user_with_mock_timeout():
    """模拟第三方接口超时，验证我们的代码会收到异常。"""
    with patch("api_github.requests.get") as mock_get:
        mock_get.side_effect = requests.Timeout("模拟网络超时")

        with pytest.raises(requests.Timeout, match="模拟网络超时"):
            api_github.get_user("octocat")

        mock_get.assert_called_once()


def test_get_user_with_mock_not_found():
    """模拟 GitHub 返回 404，验证用户不存在时的响应。"""
    with patch("api_github.requests.get") as mock_get:
        mock_get.return_value.status_code = 404
        mock_get.return_value.json.return_value = {
            "message": "Not Found",
            "documentation_url": "https://docs.github.com/rest",
        }

        response = api_github.get_user("thisuserdoesnotexist")

        assert response.status_code == 404
        assert response.json()["message"] == "Not Found"
        mock_get.assert_called_once_with(
            "https://api.github.com/users/thisuserdoesnotexist",
            timeout=10,
        )
