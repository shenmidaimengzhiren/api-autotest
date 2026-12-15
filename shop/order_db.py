"""
订单数据库模块 —— 用 SQLite 把订单真正存进数据库

这是"落库层"：下单成功后，订单不再只存在内存里，而是写进 SQLite 文件，
程序重启后数据还在。测试就可以用 SQL 查库验证"订单真的存对了"。

学习点：
1. 建表用 CREATE TABLE IF NOT EXISTS（已存在就不重复建）
2. 插入用 ? 占位符（防止 SQL 注入，真实项目必须这样做）
3. 每个函数自己连接、操作、关闭 —— 对应你刚学的"连接→游标→执行→关闭"
"""

import sqlite3
import os

# 数据库文件放在 shop 目录下（.db 文件，重启程序数据不丢）
DB_PATH = os.path.join(os.path.dirname(__file__), "shop_test.db")


def init_db():
    """初始化：建一张 orders 表（如果还没有）"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            username TEXT,
            product_id INTEGER,
            qty INTEGER,
            amount INTEGER,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_order(order):
    """保存一条订单（? 占位符防 SQL 注入）"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO orders (order_id, username, product_id, qty, amount, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (order["order_id"], order["username"], order["product_id"],
          order["qty"], order["amount"], order["status"]))
    conn.commit()
    conn.close()


def query_order(order_id):
    """按订单号查一条订单，返回字典；查不到返回 None"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return None
    return {
        "order_id": row[0], "username": row[1], "product_id": row[2],
        "qty": row[3], "amount": row[4], "status": row[5],
    }


def count_orders():
    """统计订单总数（你刚学的 COUNT）"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM orders")
    n = cursor.fetchone()[0]
    conn.close()
    return n


def clear_orders():
    """清空测试订单，仅用于隔离测试数据，不能用于生产业务代码。"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM orders")
    conn.commit()
    conn.close()
