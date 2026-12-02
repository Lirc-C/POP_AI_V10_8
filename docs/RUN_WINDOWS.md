# Windows 运行
1. 安装并启动 Docker Desktop。
2. 解压项目。
3. 双击 `start.bat`。
4. 浏览器打开 `http://localhost:5173`。
5. API：`http://localhost:8000/docs`。
6. Neo4j：`http://localhost:7474`。

重复双击 start.bat 是允许的，Docker Compose 会复用相同服务，不会创建第二套同名容器。

如果端口冲突，修改 `.env` 中 BACKEND_PORT 或 FRONTEND_PORT，再执行 start_clean.bat。

如果 AI 没有生成式回答：
- 打开 `.env`
- 设置 `LLM_ENABLED=true`
- 设置 `LLM_BASE_URL`
- 设置 `LLM_API_KEY`
- 设置 `LLM_MODEL`
- 执行 `start_clean.bat`

没有 LLM Key 时，系统仍可运行，并通过 Neo4j + evidence fallback 给出不同的、带证据的健康教育回答。
