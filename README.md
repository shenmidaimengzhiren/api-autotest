# GitHub API 接口自动化测试项目

![CI](https://github.com/shenmidaimengzhiren/api-autotest/actions/workflows/ci.yml/badge.svg)

基于 Python + pytest 的接口自动化测试实践项目，以 GitHub 公开 REST API 为被测对象，
覆盖正常场景、异常场景与参数化数据驱动，使用分层设计组织代码。

## 被测对象

| 接口 | 方法 | 说明 |
|---|---|---|
| `/users/{username}` | GET | 查询用户信息 |
| `/users/{username}/repos` | GET | 查询用户的公开仓库列表 |

接口文档：https://docs.github.com/rest

## 技术栈

- **Python 3.15** — 编程语言
- **requests** — HTTP 请求库
- **pytest** — 测试框架（用例组织、断言、参数化）
- **pytest-html** — HTML 测试报告

## 目录结构

```
.
├── shop/                   # 商城业务项目（被测系统 + 测试用例）
│   ├── app.py              # 被测系统：注册/登录/token 鉴权/下单/订单查询
│   ├── api_shop.py         # 商城接口封装层
│   ├── order_db.py         # SQLite 订单持久化（落库 + 查库）
│   ├── conftest.py         # fixture：测试客户端、已登录用户、订单自动清理
│   ├── test_shop_api.py    # 29 条用例：正向/反向/鉴权/越权/参数化/响应时间/结构
│   ├── test_db_check.py    # 2 条数据库校验用例
│   ├── test_shop_flow.py   # 1 条完整业务流程用例（注册→登录→查余额→下单→查订单）
│   ├── test_order_failure_state.py  # 2 条失败下单无副作用用例
│   ├── test_order_qty_validation.py # 3 条数量类型边界用例
│   ├── test_username_handling.py    # 1 条用户名首尾空格回归用例
│   └── test_mock_shop_flow.py       # 5 条商城流程 Mock 用例
├── ui_demo_app.py          # Selenium 被测页面：极简登录页
├── test_ui_login.py        # 2 条 UI 用例：登录成功 / 错误密码
├── sql_practice.py         # SQLite 入门练习（SELECT / WHERE / COUNT）
├── api_github.py          # 封装层：接口定义、BASE_URL、超时时间
├── conftest.py            # pytest 公共配置文件，提供 fixture 与 Mock fixture
├── test_github_api.py     # 3 条 GitHub API 用例（Mock 化）
├── test_param.py          # 9 条参数化数据驱动用例（Mock 化）
├── test_mock_demo.py      # 6 条 Mock 场景用例（成功/404/超时）
├── test_mock_multicall.py # 3 条多次请求 Mock 用例
├── requirements.txt       # 依赖清单
├── report.html            # 测试报告（运行后生成）
└── .gitignore
```

### 分层设计

```
用例层 test_*.py  →  只写断言（验证什么）
      ↓ 调用
封装层 api_github.py  →  只管发请求（怎么发）
      ↓ 由 conftest.py 注入
公共层 conftest.py  →  fixture、环境配置
```

这样设计的好处：切换测试环境只需修改 `api_github.py` 中的 `BASE_URL` 一处，
全部用例自动生效；新增接口只需在封装层加一个函数，用例层直接调用。

## 测试用例设计

共 **12 条用例**，覆盖以下场景：

| 场景类型 | 用例说明 | 断言要点 |
|---|---|---|
| 正常场景 | 查询存在的用户（4 个真实用户） | 状态码 200、`login` 与请求一致、`id` 为正 |
| 异常场景 | 查询不存在的用户 | 状态码 404、`message` = `Not Found` |
| 异常场景 | 访问不存在的路径 | 状态码 404 |
| 关联场景 | 查询用户及其仓库列表 | 状态码 200 |

用例数据通过 `@pytest.mark.parametrize` 参数化，一个测试函数生成多条独立用例，
单条失败不影响其他用例执行。

## 运行方式

```bash
# 安装依赖
python -m pip install -r requirements.txt

# 运行全部用例
python -m pytest -v

# 运行并生成 HTML 报告
python -m pytest -v --html=report.html --self-contained-html

# 只运行某个文件
python -m pytest test_param.py -v
```

## 测试报告

`report.html` 为自包含单文件报告（样式内嵌），可直接用浏览器打开或分享，
内容包括用例总数、通过/失败统计、每条用例耗时与失败详情。

## 商城业务项目（shop/）

自建被测系统（Flask 实现的模拟商城后端）+ 接口测试，覆盖真实业务常见的测试场景：

| 模块 | 场景 | 考察点 |
|---|---|---|
| 注册 | 成功 / 密码缺失 / **弱密码（长度<6）** / 重复注册 | 正向 + 边界 + 唯一性约束 |
| 登录 | 成功 / 密码错误 / 用户不存在 | token 发放、参数化异常场景 |
| 商品 | 列表查询 | 数据校验 |
| 下单 | 成功 / 余额不足 / 库存不足 / 商品不存在 / 数量非法 | 业务规则、联动校验（余额扣减、库存扣减） |
| 鉴权 | 无 token / 伪造 token / 格式错误 | 安全场景参数化 |
| 订单查询 | 查自己 / 查他人（越权 403）/ 订单不存在 | **越权访问**安全测试 |

全项目共 **66 条用例**，一次运行全部通过（`66 passed`）：商城接口 29 + 数据库校验 2 + 商城流程/异常/回归/Mock 12 + Selenium UI 2 + GitHub API 12（已全面 Mock 化）+ Mock 专项 9 = 66。

商城系统的业务规则特意模拟真实工作：token 鉴权、库存校验、余额校验、
越权拦截，便于练习"从需求推导测试点"的完整过程。

## Selenium UI 自动化

`ui_demo_app.py` 提供一个极简登录页，`test_ui_login.py` 使用 Selenium 驱动 Chrome：

- 打开登录页
- 通过 `id` 定位用户名、密码输入框和登录按钮
- 输入账号密码并点击
- 使用显式等待断言页面出现“登录成功”或“登录失败”

覆盖登录成功与错误密码两个场景。本地运行会打开浏览器，CI 中自动使用无头模式。
ChromeDriver 在本地从国内镜像手动下载并放在 `drivers/`（已 gitignore），
CI 中由 Selenium Manager 自动管理。

## 持续集成（CI）

项目通过 GitHub Actions 实现自动化回归：每次推送到 `main` 分支，
云端自动搭建 Python 环境、安装依赖、执行全部用例并生成测试报告。

- CI 配置：`.github/workflows/ci.yml`
- 运行记录：仓库的 **Actions** 标签页
- 测试报告：每次运行结束后可在运行详情页下载 Artifact `test-report`

README 顶部的徽章实时反映最近一次构建状态：
绿色 passing 表示全部用例通过，红色 failing 表示有用例失败。

## 已知限制

- GitHub API 用例已通过 `unittest.mock` 全面 Mock 化，不再依赖公网与 60 次/小时限流；
  若后续要跑真实联调，需单独提供 token 或切换 `BASE_URL`
- 商城系统为本地 Flask 模拟服务，测试使用 Flask test client 与独立 SQLite 测试库，
  执行前后自动清理订单，避免用例间数据污染

## 后续计划

- [ ] 引入 `conftest.py` 中的 session 级 fixture 复用 HTTP 连接
- [x] 接入 Allure 报告，支持用例分级与历史趋势（`pytest --alluredir=allure-results` 后 `allure serve allure-results`）
- [x] 接入 GitHub Actions，实现提交即触发回归
- [ ] 补充 token 鉴权场景（Header 传 token，验证限流提升至 5000 次/小时）
