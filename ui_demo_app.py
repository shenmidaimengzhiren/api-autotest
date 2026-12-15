"""
UI 自动化演示：一个极简登录页

这是"被测页面"，不是测试代码。
真实项目里前端可能是 Vue/React，这里用 Flask 返回一段 HTML，
方便我们专心学习 Selenium：打开页面 → 定位元素 → 输入 → 点击 → 断言。
"""

from flask import Flask, request

app = Flask(__name__)

LOGIN_PAGE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>商城登录</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f5f6fa; }
        .box { width: 320px; margin: 100px auto; padding: 30px;
               background: white; border-radius: 10px;
               box-shadow: 0 2px 12px rgba(0,0,0,.1); }
        input { width: 100%; padding: 10px; margin: 8px 0; box-sizing: border-box; }
        button { width: 100%; padding: 10px; background: #4a6cf7;
                 color: white; border: none; border-radius: 5px; cursor: pointer; }
        #message { margin-top: 15px; text-align: center; }
    </style>
</head>
<body>
    <div class="box">
        <h2>商城登录</h2>
        <form method="post" action="/login">
            <input id="username" name="username" placeholder="用户名">
            <input id="password" name="password" type="password" placeholder="密码">
            <button id="login-btn" type="submit">登录</button>
        </form>
        <div id="message"></div>
    </div>
</body>
</html>
"""


@app.get("/")
def index():
    return LOGIN_PAGE


@app.post("/login")
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    if username == "admin" and password == "123456":
        return f"""
        <div class="box">
            <h2 id="message">登录成功，欢迎 {username}</h2>
        </div>
        """
    return f"""
    <div class="box">
        <h2 id="message">登录失败：用户名或密码错误</h2>
    </div>
    """


if __name__ == "__main__":
    app.run(port=5001, debug=False)
