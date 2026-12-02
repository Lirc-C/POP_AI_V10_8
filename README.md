# POP AI V10.1 — Knowledge Graph + Evidence RAG + LLM

基于知识图谱的盆腔脏器脱垂（Pelvic Organ Prolapse, POP）问答及健康教育系统。V10.1 修复知识图谱显示、筛查描述和聊天区无限撑高问题。

Core stack: FastAPI + Neo4j + MySQL + jieba + Vue 3 + ECharts + optional OpenAI-compatible LLM.

## Windows
1. Install and start Docker Desktop.
2. Double-click `start.bat`.
3. Open `http://localhost:5173`.
4. API docs: `http://localhost:8000/docs`.
5. Neo4j: `http://localhost:7474`.

Repeated `start.bat` is safe because Docker Compose reconciles the same service names.

## AI configuration
Copy `.env.example` to `.env` and set `LLM_ENABLED=true`, `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL`.
Without an LLM key the system still runs with Neo4j + evidence fallback.

## Medical scope
This is health education/research software. It does not diagnose, prescribe, or assign POP-Q stage from chat alone.
