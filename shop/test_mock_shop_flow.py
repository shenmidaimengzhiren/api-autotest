# -*- coding: utf-8 -*-
# ─────────────────────────────────────────────────────────────
# 第 6 课：把 Mock 用到真实业务链路 —— 登录 → 下单 → 查订单
#
# 和前几课的区别：
#   1. 这里有两个被测方法（requests.post 和 requests.get），所以要 patch 两次
#   2. 每一步的入参来自上一步的出参（token、order_id），必须校验「传对了没」
#   3. 除 URL/timeout 外，还要校验 json 请求体和 headers 鉴权头
#
# 三个 fixture 的关系：patch 目标写 "api_shop.requests.post"，
# 意思是「替换 api_shop 这个模块里看到的 requests.post」，
# 不能写成 "requests.post"，否则 api_shop 里用的还是真函数。
# ─────────────────────────────────────────────────────────────

from unittest.mock import MagicMock, patch

import pytest

import api_shop


@pytest.fixture
def mock_post():
    """替换 api_shop 里的 requests.post（登录、下单都走它）。"""
    with patch("api_shop.requests.post") as m:
        yield m


@pytest.fixture
def mock_get():
    """替换 api_shop 里的 requests.get（查订单走它）。"""
    with patch("api_shop.requests.get") as m:
        yield m


# ═════════════════════ 用例 1：完整链路 + 三次请求全部校验 ═════════════════════
def test_login_order_query_chain(mock_post, mock_get):
    """一条用例跑完业务链，并逐次校验每次请求的参数。"""

    # ── 第一步：安排三次假响应（顺序对应调用顺序）
    login_resp = MagicMock()
    login_resp.status_code = 200
    login_resp.json.return_value = {"code": 200, "message": "登录成功",
                                    "data": {"token": "tok_abc123"}}

    create_resp = MagicMock()
    create_resp.status_code = 201
    create_resp.json.return_value = {"code": 201, "message": "下单成功",
                                     "data": {"order_id": "ORD9F2A", "amount": 299,
                                              "product_id": 1, "qty": 1}}

    query_resp = MagicMock()
    query_resp.status_code = 200
    query_resp.json.return_value = {"code": 200, "message": "ok",
                                    "data": {"order_id": "ORD9F2A", "product_id": 1,
                                             "qty": 1, "amount": 299}}

    mock_post.side_effect = [login_resp, create_resp]  # post 被调 2 次
    mock_get.side_effect = [query_resp]                # get 被调 1 次

    # ── 第二步：走链路，参数从上一步的响应里取（这就是接口关联）
    login_response = api_shop.login("flow_user", "pass123456")
    token = login_response.json()["data"]["token"]

    order_response = api_shop.create_order(token, product_id=1, qty=1)
    order_id = order_response.json()["data"]["order_id"]

    query_response = api_shop.get_order(token, order_id)

    # ── 第三步：校验「回来的数据」
    assert login_response.status_code == 200
    assert token == "tok_abc123", "token 必须从登录响应里取出来"
    assert order_response.status_code == 201
    assert order_id == "ORD9F2A", "order_id 必须从下单响应里取出来"
    assert query_response.status_code == 200
    assert query_response.json()["data"]["order_id"] == order_id

    # ── 第四步：校验 post 的两次请求参数
    post_calls = mock_post.call_args_list
    assert mock_post.call_count == 2
    assert len(post_calls) == 2

    # 第 1 次：登录
    assert post_calls[0].args[0] == f"{api_shop.BASE_URL}/api/login"
    assert post_calls[0].kwargs["json"] == {"username": "flow_user",
                                           "password": "pass123456"}
    assert post_calls[0].kwargs["timeout"] == 5
    assert "headers" not in post_calls[0].kwargs, "登录前还没有 token，不该传鉴权头"

    # 第 2 次：下单
    assert post_calls[1].args[0] == f"{api_shop.BASE_URL}/api/orders"
    assert post_calls[1].kwargs["json"] == {"product_id": 1, "qty": 1}
    assert post_calls[1].kwargs["headers"] == {"Authorization": "Bearer tok_abc123"}, \
        "下单必须带登录拿到的 token"
    assert post_calls[1].kwargs["timeout"] == 5

    # ── 第五步：校验 get 的那次请求参数
    get_calls = mock_get.call_args_list
    assert mock_get.call_count == 1
    assert get_calls[0].args[0] == f"{api_shop.BASE_URL}/api/orders/ORD9F2A", \
        "查询订单必须把下单拿到的 order_id 拼进 URL"
    assert get_calls[0].kwargs["headers"] == {"Authorization": "Bearer tok_abc123"}
    assert get_calls[0].kwargs["timeout"] == 5


# ═════════════════════ 用例 2：登录失败 401，链路要在这里断掉 ═════════════════════
def test_login_failed_401(mock_post):
    """登录返回 401 时，token 取不到，后续请求不该被发出。"""
    fail_resp = MagicMock()
    fail_resp.status_code = 401
    fail_resp.json.return_value = {"code": 401, "message": "用户名或密码错误"}
    mock_post.side_effect = [fail_resp]

    response = api_shop.login("flow_user", "wrongpass")

    assert response.status_code == 401
    assert response.json()["message"] == "用户名或密码错误"
    # 只发了登录这一次，没有多余的请求
    assert mock_post.call_count == 1
    assert mock_post.call_args.args[0] == f"{api_shop.BASE_URL}/api/login"
    # 密码确实把错的那个传进去了，而不是被代码兜成默认值
    assert mock_post.call_args.kwargs["json"]["password"] == "wrongpass"
    assert mock_post.call_args.kwargs["timeout"] == 5


# ═════════════════════ 用例 3：order_id 必须真的拼进 URL ═════════════════════
@pytest.mark.parametrize("order_id", ["ORD9F2A", "ORD1234", "ORD0000"])
def test_get_order_url_contains_order_id(mock_get, order_id):
    """3 个订单号各跑一遍：URL 末尾必须等于传进去的 order_id。"""
    ok_resp = MagicMock()
    ok_resp.status_code = 200
    ok_resp.json.return_value = {"code": 200, "data": {"order_id": order_id}}
    mock_get.side_effect = [ok_resp]

    response = api_shop.get_order("tok_abc123", order_id)

    assert response.status_code == 200
    actual_url = mock_get.call_args.args[0]
    assert actual_url == f"{api_shop.BASE_URL}/api/orders/{order_id}"
    assert actual_url.split("/")[-1] == order_id
    assert mock_get.call_args.kwargs["headers"] == {"Authorization": "Bearer tok_abc123"}
