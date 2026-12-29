# -*- coding: utf-8 -*-
"""ORD-011 缺陷复现脚本：qty 传布尔值 true 会发生什么？

运行：python shop/repro_qty_bool.py
（文件名不是 test_ 开头，不会被 pytest 收集，仅用于手工复现留证）
"""
import os
import secrets
import sys

sys.path.insert(0, os.path.dirname(__file__))

import order_db
from app import app

order_db.clear_orders()

client = app.test_client()
username = "bool_" + secrets.token_hex(4)
client.post("/api/register", json={"username": username, "password": "pass123456"})
login_resp = client.post("/api/login", json={"username": username, "password": "pass123456"})
token = login_resp.get_json()["data"]["token"]

print("=" * 50)
print("请求：POST /api/orders  body = {'product_id': 1, 'qty': true}")
resp = client.post(
    "/api/orders",
    headers={"Authorization": f"Bearer {token}"},
    json={"product_id": 1, "qty": True},  # JSON true -> Python bool
)
print("HTTP 状态码:", resp.status_code)
print("响应体:", resp.get_json())

if resp.status_code == 201:
    qty = resp.get_json()["data"]["qty"]
    print(f"⚠️ 缺陷复现：qty 被接受，落库值 = {qty!r}，Python 类型 = {type(qty).__name__}")
else:
    print("✅ 已被拦截，未复现")

order_db.clear_orders()
