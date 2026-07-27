# 洪水预报系统 (Flood Forecast System)

基于 Python 全栈开发的洪水预报系统，支持水文数据管理、多模型预报、预警推送和可视化大屏。

## 功能概览

- **数据采集与处理** — 站点管理、CSV批量导入、数据质量控制
- **洪水预报模型** — 新安江模型、水箱模型、XGBoost 机器学习模型
- **可视化大屏** — 概览面板、站点分布、水位过程线
- **预警推送** — 四级预警规则（蓝/黄/橙/红）、自动触发与解除
- **历史数据管理** — 多场次洪水对比、预报精度评定

## 技术栈

| 层次 | 技术 |
|------|------|
| 后端框架 | FastAPI |
| 数据库 | SQLite (可切换 PostgreSQL) |
| ORM | SQLAlchemy 2.0 + Alembic |
| 科学计算 | NumPy, SciPy, Pandas |
| 机器学习 | XGBoost (可选) |
| 前端框架 | Vue 3 + Vite + TypeScript |
| UI 组件 | Element Plus |
| 图表 | ECharts |

## 快速开始

### 安装依赖

```bash
# 后端
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 前端
cd frontend
npm install
```

### 初始化数据库

```bash
cd backend
alembic upgrade head
```

### 启动服务

```bash
# 终端 1: 后端
cd backend
uvicorn app.main:app --reload --port 8000

# 终端 2: 前端
cd frontend
npm run dev
```

打开 http://localhost:5173 访问系统。
API 文档: http://localhost:8000/docs

### Docker 部署

```bash
docker-compose up -d
```

## 项目结构

```
xin/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── api/                  # API 路由
│   │   ├── models/               # ORM 模型 + 预报模型
│   │   ├── schemas/              # Pydantic 模式
│   │   └── services/             # 业务逻辑
│   └── tests/
└── frontend/
    └── src/
        ├── pages/                # 页面组件
        ├── components/           # 可复用组件
        └── api/                  # API 客户端
```

## API 概览

| 模块 | 路径 | 说明 |
|------|------|------|
| 站点 | `/api/stations` | CRUD 操作 |
| 观测数据 | `/api/observations` | 水位/流量/降雨查询与导入 |
| 预报 | `/api/forecasts` | 模型执行与结果查询 |
| 预警 | `/api/alerts` | 规则配置与记录管理 |

## 许可证

MIT
