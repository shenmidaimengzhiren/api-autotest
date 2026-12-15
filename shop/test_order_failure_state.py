"""异常流程测试：下单失败后，业务数据不能发生变化。"""

import pytest

import order_db


def get_balance(client, headers):
    resp = client.get("/api/me", headers=headers)
    assert resp.status_code == 200
    return resp.get_json()["data"]["balance"]


def get_stock(client, product_id):
    resp = client.get("/api/products")
    assert resp.status_code == 200
    products = {item["id"]: item for item in resp.get_json()["data"]}
    return products[product_id]["stock"]


@pytest.mark.parametrize("product_id,qty,expected_message", [
    (3, 2, "余额不足"),
    (2, 1, "库存不足"),
])
def test_failed_order_has_no_side_effects(auth, product_id, qty, expected_message):
    """余额不足/库存不足时，余额、库存、订单总数都不能变化。"""
    client, token, _ = auth
    headers = {"Authorization": f"Bearer {token}"}

    balance_before = get_balance(client, headers)
    stock_before = get_stock(client, product_id)
    order_count_before = order_db.count_orders()

    resp = client.post("/api/orders", headers=headers, json={
        "product_id": product_id,
        "qty": qty,
    })

    assert resp.status_code == 409
    assert expected_message in resp.get_json()["message"]
    assert get_balance(client, headers) == balance_before, "失败下单不能扣余额"
    assert get_stock(client, product_id) == stock_before, "失败下单不能扣库存"
    assert order_db.count_orders() == order_count_before, "失败下单不能生成新订单"
