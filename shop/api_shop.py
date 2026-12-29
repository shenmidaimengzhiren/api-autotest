# -*- coding: utf-8 -*-
# ─────────────────────────────────────────────────────────────
# 商城接口封装层（requests 版）
#
# 为什么单独写这一层？
#   shop/app.py 是被测系统，本来用 Flask test_client 直接调（不占端口）。
#   但真实项目里，测试要对着「部署好的服务」发 HTTP 请求，
#   所以这里补一层 requests 版封装，专门用来练 Mock：
#   被测代码负责「怎么发」，用例只负责「发得对不对」。
#
# 注意每个函数都带 headers 或 json，因为商城接口要鉴权和传业务参数，
# 而这些参数正是 Mock 要校验的重点。
# ─────────────────────────────────────────────────────────────
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 5


def auth_header(token):
    """统一的鉴权头格式，避免每个函数各写一遍、写岔了。"""
    return {"Authorization": f"Bearer {token}"}


def login(username, password):
    """POST /api/login —— 登录，成功返回含 token 的响应。"""
    return requests.post(
        f"{BASE_URL}/api/login",
        json={"username": username, "password": password},
        timeout=TIMEOUT,
    )


def create_order(token, product_id, qty=1):
    """POST /api/orders —— 下单，必须带 token。"""
    return requests.post(
        f"{BASE_URL}/api/orders",
        json={"product_id": product_id, "qty": qty},
        headers=auth_header(token),
        timeout=TIMEOUT,
    )


def get_order(token, order_id):
    """GET /api/orders/<order_id> —— 查订单，必须带 token。"""
    return requests.get(
        f"{BASE_URL}/api/orders/{order_id}",
        headers=auth_header(token),
        timeout=TIMEOUT,
    )
