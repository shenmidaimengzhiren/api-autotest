"""
pytest 公共配置（商城模块）

两个 fixture：
- client   : Flask 测试客户端，代替"启动真实服务 + 发 HTTP 请求"，
             用例直接调用接口，不占端口、不依赖网络，CI 里最稳定
- auth     : 一个"已注册并已登录"的用户，返回 (client, token, username)
"""

import sys
import os

# 保证能 import 同目录的 app.py
sys.path.insert(0, os.path.dirname(__file__))

import copy

import pytest
from app import app
import app as app_module
import order_db

# 导入时保存一份商品初始数据（库存等），每个用例前恢复，
# 防止"上一条用例下单扣了库存"影响下一条用例的绝对库存断言。
INITIAL_PRODUCTS = copy.deepcopy(app_module.products)


@pytest.fixture(autouse=True)
def clean_test_orders():
    """每条用例开始前、结束后都清空测试订单，避免测试间相互影响。"""
    order_db.clear_orders()
    yield
    order_db.clear_orders()


@pytest.fixture(autouse=True)
def reset_memory_state():
    """每条用例前重置 Flask 内存里的商品/用户/token/订单。

    app.py 用模块级字典存这些数据，进程内不会自动重置；
    不清的话，用例执行顺序一变，库存、用户名唯一性等断言就可能互相干扰。
    """
    app_module.products.clear()
    app_module.products.update(copy.deepcopy(INITIAL_PRODUCTS))
    app_module.users.clear()
    app_module.tokens.clear()
    app_module.orders.clear()
    yield


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


@pytest.fixture()
def auth(client):
    """注册 + 登录一个随机用户，返回 (client, token, username)"""
    import secrets
    username = "user_" + secrets.token_hex(4)
    password = "pass123456"

    resp = client.post("/api/register", json={
        "username": username, "password": password})
    assert resp.status_code == 201, "fixture 注册失败"

    resp = client.post("/api/login", json={
        "username": username, "password": password})
    assert resp.status_code == 200, "fixture 登录失败"
    token = resp.get_json()["data"]["token"]

    return client, token, username
