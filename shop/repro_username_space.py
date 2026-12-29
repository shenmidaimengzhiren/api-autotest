# -*- coding: utf-8 -*-
"""REG-016 复现脚本：用户名首尾空格，系统到底怎么处理？

运行（在项目根目录）：
    py -3.15 shop/repro_username_space.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import app

client = app.test_client()

# 每次用同一个名字即可：独立脚本每次运行都是全新进程，内存用户会清空
spaced_name = "  alice  "
clean_name = "alice"
password = "pass123456"


def show(title, resp):
    print("-" * 55)
    print(title)
    print("HTTP 状态码:", resp.status_code)
    print("响应:", resp.get_json())


# 第 1 步：注册带空格的用户名
r1 = client.post("/api/register", json={
    "username": spaced_name, "password": password})
show(f"1) 注册用户名 {spaced_name!r}", r1)

# 第 2 步：用不带空格的 alice 登录
r2 = client.post("/api/login", json={
    "username": clean_name, "password": password})
show(f"2) 用不带空格的 {clean_name!r} 登录", r2)

# 第 3 步：用带空格的原名登录
r3 = client.post("/api/login", json={
    "username": spaced_name, "password": password})
show(f"3) 用带空格的原名 {spaced_name!r} 登录", r3)

# 第 4 步：再注册一个不带空格的 alice，看是否算重复
r4 = client.post("/api/register", json={
    "username": clean_name, "password": password})
show(f"4) 再注册不带空格的 {clean_name!r}", r4)

print("-" * 55)
print("观察：第 2 步和第 3 步结果一样吗？第 4 步是 201 还是 409？")
