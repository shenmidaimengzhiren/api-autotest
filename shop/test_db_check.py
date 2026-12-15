"""
数据库校验测试 —— 接口测试 + SQL 查库结合

为什么重要：
真实工作里验证"下单成功"不能只看接口返回 201，
还要去数据库查这条订单是不是真的存进去了、金额对不对。
这就是面试常说的"数据校验"。

本课用到 order_db 的：
- query_order(order_id)  按订单号查库
- count_orders()         统计订单总数
"""

import secrets

from app import app
import order_db
from test_shop_api import register, login, auth_header


def _place_order(client):
    """造一个已登录用户并下单，返回 (token, 接口返回的订单)"""
    username = "user_" + secrets.token_hex(4)
    register(client, username)
    token = login(client, username)
    # 用商品 3（显示器 999 元），避免扣商品 1 库存干扰其他用例
    resp = client.post("/api/orders", headers=auth_header(token), json={
        "product_id": 3, "qty": 1})
    assert resp.status_code == 201
    return token, resp.get_json()["data"]


def test_order_saved_in_db(client):
    """下单后，数据库里能查到这条订单，且字段与接口返回一致"""
    token, api_order = _place_order(client)
    order_id = api_order["order_id"]

    # 用 SQL 查库（你刚学的 SELECT ... WHERE）
    db_order = order_db.query_order(order_id)

    # 断言：库里的订单和接口返回的一致
    assert db_order is not None, "数据库里查不到这条订单！"
    assert db_order["order_id"] == order_id
    assert db_order["amount"] == 999       # 显示器 999 元
    assert db_order["qty"] == 1
    assert db_order["status"] == "已支付"


def test_order_count_increases(client):
    """下单后，数据库订单总数应该 +1（用刚学的 COUNT）"""
    before = order_db.count_orders()

    _place_order(client)

    after = order_db.count_orders()
    assert after == before + 1, "下单后订单总数没有增加！"
