# 材料摘要

## 来源

- `README.md`：项目说明、目录结构、用例分布、运行方式、已知限制与后续计划。
- 仓库 Git 记录：最近提交为 `f516acc`，本地 `main` 与 `origin/main` 同步，工作区干净。
- pytest 收集结果：`38 tests collected`。
- `shop/app.py`：注册、登录、token 校验、库存/余额校验、越权拦截、密码至少 6 位。
- `shop/order_db.py`：SQLite 建表、订单落库、按订单号查询、订单计数，SQL 使用 `?` 占位符。
- `test_ui_login.py`：Selenium 登录成功与错误密码 2 条用例，本地有头、CI 无头，使用显式等待。
- `.github/workflows/ci.yml`：push/PR/手动触发，Python 3.12，安装依赖、执行 pytest、始终上传 HTML 报告。

## 可引用事实

- 项目合计 38 条用例：GitHub API 12、商城接口 22、数据库校验 2、UI 2。
- 项目仓库：`https://github.com/shenmidaimengzhiren/api-autotest`。
- 技术栈：Python、requests、pytest、pytest-html、Flask、SQLite、Selenium、Git、GitHub Actions。
- 已实现分层：用例层、接口封装层、fixture 公共层。
- 已完成缺陷闭环：弱密码用例先失败，补充密码长度校验后回归通过。
- 已知限制：GitHub 公共 API 未登录限流 60 次/小时；部分断言依赖真实公开用户数据，应迁移到可控测试环境。
