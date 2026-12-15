"""
Selenium UI 自动化测试：登录流程

运行方式：
    python -m pytest test_ui_login.py -v

说明：
- 本地运行会打开 Chrome 浏览器，你能看到自动化操作过程
- CI 环境会自动使用无头模式（后台运行，不弹浏览器）
"""

import os
import threading
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from werkzeug.serving import make_server

from ui_demo_app import app


@pytest.fixture(scope="module")
def base_url():
    """启动本地登录页服务，测试结束后自动关闭"""
    server = make_server("127.0.0.1", 0, app)  # 端口 0 = 系统自动分配，避免冲突
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    thread.join(timeout=5)


@pytest.fixture()
def browser():
    """创建 Chrome 浏览器；CI 中自动无头运行"""
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1280,800")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    if os.getenv("CI"):  # GitHub Actions 等 CI 环境没有桌面，必须无头
        options.add_argument("--headless=new")

    # 本地 Windows 优先使用手动下载的驱动，避免 Selenium Manager 下载卡住
    local_driver = Path(__file__).parent / "drivers" / "chromedriver-win64" / "chromedriver.exe"
    service = Service(executable_path=str(local_driver)) if local_driver.exists() else None
    driver = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(5)  # 找不到元素时最多等 5 秒
    yield driver
    driver.quit()


def test_login_success(browser, base_url):
    """UI 正向：正确账号密码登录成功"""
    browser.get(base_url)

    # 定位用户名输入框并输入 admin
    browser.find_element(By.ID, "username").send_keys("admin")
    # 定位密码输入框并输入 123456
    browser.find_element(By.ID, "password").send_keys("123456")
    # 点击登录按钮
    browser.find_element(By.ID, "login-btn").click()

    # 显式等待：等"登录成功"文字出现，最多 5 秒
    message = WebDriverWait(browser, 5).until(
        EC.text_to_be_present_in_element((By.ID, "message"), "登录成功")
    )
    assert "欢迎 admin" in browser.find_element(By.ID, "message").text


def test_login_failure(browser, base_url):
    """UI 反向：错误密码登录失败"""
    browser.get(base_url)

    browser.find_element(By.ID, "username").send_keys("admin")
    browser.find_element(By.ID, "password").send_keys("wrongpass")
    browser.find_element(By.ID, "login-btn").click()

    WebDriverWait(browser, 5).until(
        EC.text_to_be_present_in_element((By.ID, "message"), "登录失败")
    )
    assert "用户名或密码错误" in browser.find_element(By.ID, "message").text
