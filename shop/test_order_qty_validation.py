# -*- coding: utf-8 -*-
"""下单数量 qty 的类型与默认值校验（补充用例）。

对应测试用例设计表：
- ORD-010  qty 为字符串数字 "1" → 400
- ORD-002  qty 缺省时默认 1 件
- ORD-011  qty=true 布尔值 → 期望 400（当前为已知缺陷 BUG-002）

说明：原有 test_shop_api.py 已覆盖 [0, -1, "abc", 1.5]，本文件只补未覆盖的点。
"""

import pytest


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_qty_string_numeric_should_be_rejected(auth):
    """ORD-010：即使字符串内容是数字 "1"，类型不对也应返回 400，不做隐式转换。"""
    client, token, _ = auth
    resp = client.post("/api/orders", headers=auth_header(token), json={
        "product_id": 1, "qty": "1"})

    assert resp.status_code == 400
    assert "数量" in resp.get_json()["message"]


def test_qty_missing_defaults_to_one(auth):
    """ORD-002：不传 qty 时按默认 1 件下单，金额=299，落库 qty=1。"""
    client, token, _ = auth
    resp = client.post("/api/orders", headers=auth_header(token), json={
        "product_id": 1})

    assert resp.status_code == 201
    order = resp.get_json()["data"]
    assert order["qty"] == 1
    assert order["amount"] == 299




def test_qty_bool_true_should_be_rejected(auth):
    """ORD-011：布尔数量属于非法类型，必须 400，不能下单成功。"""
    client, token, _ = auth
    resp = client.post("/api/orders", headers=auth_header(token), json={
        "product_id": 1, "qty": True})

    assert resp.status_code == 400, (
        f"qty=true 应被拒绝，实际 {resp.status_code}: {resp.get_json()}"
    )
