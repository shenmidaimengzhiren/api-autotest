"""业务流程测试：注册 → 登录 → 下单 → 查询订单。

重点练习接口关联：
- 登录响应的 token 用于后续鉴权
- 下单响应的 order_id 用于查询订单
- 下单前的余额用于验证下单后的扣款
"""

import secrets


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_complete_order_flow(client):
    # ---------- 1. 准备阶段：注册新用户 ----------
    username = "flow_" + secrets.token_hex(4)
    password = "pass123456"

    register_resp = client.post("/api/register", json={
        "username": username,
        "password": password,
    })
    assert register_resp.status_code == 201

    # ---------- 2. 登录：提取 token ----------
    login_resp = client.post("/api/login", json={
        "username": username,
        "password": password,
    })
    assert login_resp.status_code == 200
    token = login_resp.get_json()["data"]["token"]
    assert token, "登录响应必须返回 token"
    headers = auth_header(token)

    # ---------- 3. 下单前：查询余额 ----------
    before_resp = client.get("/api/me", headers=headers)
    assert before_resp.status_code == 200
    balance_before = before_resp.get_json()["data"]["balance"]

    # ---------- 4. 下单：提取 order_id ----------
    order_resp = client.post("/api/orders", headers=headers, json={
        "product_id": 1,
        "qty": 1,
    })
    assert order_resp.status_code == 201
    created_order = order_resp.get_json()["data"]
    order_id = created_order["order_id"]
    assert order_id, "下单响应必须返回 order_id"

    # ---------- 5. 查询订单：复用上一步的 order_id ----------
    query_resp = client.get(f"/api/orders/{order_id}", headers=headers)
    assert query_resp.status_code == 200
    queried_order = query_resp.get_json()["data"]

    # ---------- 6. 下单后：核对余额变化 ----------
    after_resp = client.get("/api/me", headers=headers)
    assert after_resp.status_code == 200
    balance_after = after_resp.get_json()["data"]["balance"]

    # ---------- 7. 断言：三个接口的数据一致 ----------
    assert queried_order["order_id"] == created_order["order_id"]
    assert queried_order["username"] == username
    assert queried_order["product_id"] == 1
    assert queried_order["qty"] == 1
    assert queried_order["amount"] == created_order["amount"] == 299
    assert balance_before - balance_after == 299
    print(f"流程通过：{order_id}，余额 {balance_before} -> {balance_after}")
