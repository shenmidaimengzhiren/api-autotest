"""
SQL 练习第 1 课：SQLite 入门
==========================================
目标：用 Python 自带的 sqlite3 模块，跑通第一条 SQL 查询

不需要安装任何软件！sqlite3 是 Python 自带的。

运行方式：在 VS Code 终端输入
    python sql_practice.py
"""

# 第 1 步：导入 sqlite3（Python 自带，不用 pip install）
import sqlite3

# 第 2 步：连接数据库
# ":memory:" 表示内存数据库，程序关闭后数据就没了（练习最方便，不用管文件）
conn = sqlite3.connect(":memory:")

# 第 3 步：拿到"游标"（cursor）—— 后面所有 SQL 都通过它执行
cursor = conn.cursor()

# 第 4 步：建一张 users 表（id / name / age 三个字段）
cursor.execute("""
    CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        name TEXT,
        age INTEGER
    )
""")

# 第 5 步：插入 3 条数据
cursor.execute("INSERT INTO users (name, age) VALUES ('张三', 28)")
cursor.execute("INSERT INTO users (name, age) VALUES ('李四', 25)")
cursor.execute("INSERT INTO users (name, age) VALUES ('王五', 30)")

# 第 6 步：查询所有数据
cursor.execute("SELECT * FROM users")
rows = cursor.fetchall()   # fetchall = 取出所有查询结果

# 第 7 步：打印出来看看
print("查询结果：")
for row in rows:
    print(row)

# 第 9 步：条件查询 WHERE —— 只查年龄大于 25 的
cursor.execute("SELECT * FROM users WHERE age > 25")
print("年龄大于25的：", cursor.fetchall())

# 第 10 步：只查名字叫张三的
cursor.execute("SELECT * FROM users WHERE name = '张三'")
print("张三：", cursor.fetchall())

# 第 11 步：统计总人数（COUNT 计数）
cursor.execute("SELECT COUNT(*) FROM users")
print("总人数：", cursor.fetchone()[0])

# 第 12 步：关闭连接（好习惯）—— 关闭必须放在所有查询之后
conn.close()


