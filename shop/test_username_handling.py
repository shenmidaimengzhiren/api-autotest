# -*- coding: utf-8 -*-
"""REG-016 用户名首尾空格：期望“注册/登录统一去除首尾空格”。

注意：该规则尚未经产品确认，属于“建议的预期行为”。
"已按方案 A 修复，转正式回归用例"
如果产品最终确认“空格是合法字符”，应删除本文件的期望，
改为“允许空格、按原样精确匹配”的正向用例。
"""

import secrets




def register(client, username, password="pass123456"):
    return client.post("/api/register", json={
        "username": username, "password": password})


def login(client, username, password="pass123456"):
    return client.post("/api/login", json={
        "username": username, "password": password})



def test_username_should_be_trimmed(client):
    """带空格注册后，用户名应被规范化为不带空格的形式。"""
    base = "alice_" + secrets.token_hex(4)
    spaced = f"  {base}  "

    # 第 1 步：带空格注册
    reg_resp = register(client, spaced)
    assert reg_resp.status_code == 201
    # TODO(你来填 1)：注册响应里的 username，期望等于去掉空格后的哪个变量？
    assert reg_resp.get_json()["data"]["username"] == base  # 把 None 换成 base

    # 第 2 步：用不带空格的用户名登录，应该成功
    login_resp = login(client, base)
    # TODO(你来填 2)：登录成功的 HTTP 状态码是多少？（填数字）
    assert login_resp.status_code == 200  # 把 None 换成正确状态码

    # 第 3 步：再用干净用户名注册一次，应被判定为重复用户
    dup_resp = register(client, base)
    # TODO(你来填 3)：重复注册的 HTTP 状态码是多少？（填数字）
    assert dup_resp.status_code == 409  # 把 None 换成正确状态码
