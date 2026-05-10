# MCP 智能工具助手

基于 MCP 协议的 AI 智能助手，用自然语言调用工具（天气查询、文件写入）。

## 功能

- 🌤️ 天气查询（当前 + 预报）
- 💡 天气建议
- 📝 文件写入

## 快速开始

### 一键启动（推荐）

直接双击 `start.bat` 文件

### 手动启动

```bash
# 终端 1 - 后端
python api_server.py

# 终端 2 - 前端
streamlit run streamlit_app.py
```

然后打开浏览器访问 http://localhost:8501

## 技术栈

- 前端：Streamlit
- 后端：FastAPI
- AI：LangChain、LangGraph、langchain-openai、langchain-mcp-adapters
- 模型：火山引擎豆包大模型
- 工具：MCP 协议

## 配置

在 `.env` 文件中配置 API Key：

```
OPENAI_API_KEY=你的火山引擎API Key
OPENAI_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
MODEL_NAME=你的模型名称
```
