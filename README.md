# 学途智导 —— AI 学业规划与竞赛导航助手

基于 FastAPI + Vue3 的 AI 学业规划与竞赛导航助手，包含学业数据看板、绩点测算、AI 问答（RAG）、竞赛导航、组队匹配、学业规划与报告生成等功能。

## 目录结构

- `backend/`：后端（FastAPI + SQLAlchemy + SQLite）
- `backend_rag/`：RAG 知识库服务
- `frontend/`：前端（Vue3 + Vite + Element Plus + ECharts）
- `frontend-prototype/`：前端原型
- `docs/`：PRD、数据库设计、部署说明、申报材料、PPT 与路演稿

详细结构与启动步骤见 `项目结构说明.md` 和 `运行说明.txt`。

## 快速启动

```bash
# 后端
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts\init_db.py
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 前端（另开一个终端）
cd frontend
npm install
npm run dev
```

访问 http://127.0.0.1:5173 ，首次使用请先注册。

技术栈：FastAPI + SQLAlchemy + SQLite / Vue3 + Vite + Element Plus
