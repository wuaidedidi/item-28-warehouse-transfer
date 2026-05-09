# 项目物资仓储与调拨平台

面向工程项目、活动执行和企业采购团队的仓储协同系统，覆盖“采购入库 -> 项目调拨 -> 仓库出库 -> 领用确认 -> 库存更新”以及“盘点差异 -> 调整审核”的完整业务闭环。

## 技术栈
- Frontend: Vue 3 + Vite + Element Plus + Pinia + Vue Router + ECharts
- Backend: Python FastAPI + SQLAlchemy 2.x + Pydantic
- Database: SQLite，数据库文件位于 `backend/data/app.db`
- Infra: Dockerfile + Nginx

## 启动指南
1. 确保 Docker Desktop 已启动。
2. 在交付目录执行：`docker build -t warehouse-transfer-platform .`
3. 启动容器：`docker run --rm -p 3000:3000 warehouse-transfer-platform`
4. 等待日志出现 `Warehouse platform is available at http://localhost:3000` 后访问前端和接口。

## 服务地址
- Frontend: http://localhost:3000
- Backend Swagger: http://localhost:3000/docs
- Backend Health: http://localhost:3000/health
- Database: SQLite 文件 `backend/data/app.db`，无独立数据库端口

## 测试账号
- Admin: `admin` / `123456`
- 仓库管理员: `warehouse01` / `123456`
- 项目负责人: `project01` / `123456`
- 领用人员: `staff01` / `123456`

## 系统架构
```mermaid
flowchart LR
  User[用户浏览器] --> Frontend[Vue 3 + Element Plus]
  Frontend --> Nginx[Nginx 静态服务与 /api 代理]
  Nginx --> FastAPI[FastAPI API 服务]
  FastAPI --> ORM[SQLAlchemy 2.x]
  ORM --> SQLite[(backend/data/app.db)]
  FastAPI --> Seed[启动初始化与演示数据]
```

核心模块：
- 物资台账：维护物资、库存阈值、仓位和供应商。
- 入库登记：采购入库后写入入库记录并增加库存。
- 调拨申请：项目提交申请，仓库审批后生成出库记录。
- 出库领用：领用人员确认出库，调拨状态闭环。
- 库存预警：自动识别低于阈值的物资。
- 盘点差异：登记实盘数量，生成调整记录并审核更新库存。

## 数据设计
```mermaid
erDiagram
  suppliers ||--o{ materials : supplies
  materials ||--o{ inbound_records : receives
  materials ||--o{ transfer_requests : requested
  transfer_requests ||--o| outbound_records : generates
  materials ||--o{ outbound_records : ships
  materials ||--o{ stock_warnings : warns
  inventory_checks ||--o{ adjustment_logs : creates
  materials ||--o{ adjustment_logs : adjusts
  users ||--o{ transfer_requests : requests
  users ||--o{ inventory_checks : checks
```

数据库初始化：
- 后端启动时自动创建表结构。
- 若 `admin` 不存在会自动创建。
- 若 `admin` 密码、角色或启用状态不符合要求，会自动修正为 `admin / 123456`、系统管理员、启用。
- 演示数据会在首次启动时写入供应商、物资、入库、调拨、盘点和预警数据。

## 功能介绍
- 仓储看板：当前库存总量、低库存物资数、今日调拨数、盘点差异数、热门物资排行。
- 库存台账：物资新增、编辑、删除保护、供应商关联、库存阈值维护。
- 入库登记：真实写入 SQLite 并同步增加库存。
- 调拨申请：提交、批准、拒绝，批准后生成出库记录并扣减库存。
- 出库领用：待确认出库记录可完成领用确认。
- 盘点差异：盘点单生成差异调整，审核通过后按实盘数量修正库存。

## 接口说明
所有业务接口统一返回：
```json
{ "code": 200, "message": "操作成功", "data": {} }
```

主要接口：
- `POST /api/auth/login`：登录，JSON 参数 `userName`、`password`
- `POST /api/auth/register`：注册领用人员账号
- `GET /api/dashboard/stats`：仓储看板指标
- `GET/POST/PUT/DELETE /api/materials`：物资台账
- `GET/POST/PUT/DELETE /api/suppliers`：供应商档案
- `GET/POST /api/inbounds`：入库登记
- `GET/POST /api/transfers`：调拨申请
- `PUT /api/transfers/{id}/review`：调拨审批
- `GET /api/outbounds`：出库记录
- `PUT /api/outbounds/{id}/confirm`：领用确认
- `GET /api/warnings`：库存预警
- `GET/POST /api/checks`：盘点登记
- `GET /api/adjustments`、`PUT /api/adjustments/{id}/review`：差异审核

## 📁 项目结构
```text
.
├── backend/                 # FastAPI 后端服务
│   ├── app/api/             # 路由、鉴权依赖
│   ├── app/models/          # SQLAlchemy 实体
│   ├── app/schemas/         # Pydantic 请求校验
│   ├── app/services/        # 业务逻辑与初始化数据
│   └── data/                # SQLite 数据文件目录
├── frontend/                # Vue 3 前端应用
│   ├── src/api/             # API 封装
│   ├── src/layouts/         # 后台应用壳
│   ├── src/router/          # 路由守卫
│   ├── src/stores/          # 登录态与用户资料
│   └── src/views/           # 业务页面
└── README.md                # 交付说明
```

## 专业工程实践
| 维度 | 实现情况 |
| --- | --- |
| 日志系统 | 后端使用 Python `logging` 输出结构化运行日志，可通过 `docker logs` 查看 |
| 错误处理 | 后端统一 `{code, message, data}`，前端拦截器 2 秒去重并合并相同错误 |
| 数据校验 | 后端 Pydantic 校验请求，前端 Element Plus 表单提供中文校验提示 |
| 接口设计 | REST 风格资源接口，登录使用 `POST + JSON`，分页查询使用 `GET + URL 参数` |
| 持久化 | SQLite 文件挂载到 `backend/data/app.db`，容器重启数据不丢 |
| 权限控制 | 路由守卫与后端依赖共同限制角色可访问模块 |
| 响应式 | 登录页、后台布局、表格工具栏和弹窗表单均适配移动端 |

## Docker 镜像源配置
- Docker 基础镜像使用官方 Docker Hub 镜像：`node:20-bookworm-slim`、`python:3.11-slim-bookworm`
- 运行镜像安装 Debian 官方仓库中的 Nginx，避免额外服务容器
- 前端构建配置 npm 镜像源：`https://registry.npmmirror.com`
- 前端容器构建使用 `npm ci`，依赖由 `package-lock.json` 锁定
