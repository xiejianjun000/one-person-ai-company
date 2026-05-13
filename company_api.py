#!/usr/bin/env python3
"""
一人AI公司 — FastAPI Bridge
===========================
暴露 REST API 供 Dashboard 调用，桥接 Company 引擎。

端口: 9002 (避免与 OpenManus 9000/9001 冲突)
"""
import asyncio
import json
import logging
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 确保能 import company 模块
sys.path.insert(0, str(Path(__file__).resolve().parent))

from company import Company
from core.llm.client import LLMConfig

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")
logger = logging.getLogger("company-api")

app = FastAPI(title="一人AI公司 API Bridge", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# 全局 Company 实例
company: Optional[Company] = None
ws_clients: list[WebSocket] = []


class TaskRequest(BaseModel):
    message: str
    model: Optional[str] = None


class TaskResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[str] = None
    created_at: str


@app.on_event("startup")
async def startup():
    global company
    config = LLMConfig.from_env()
    company = Company(model=config.model)
    logger.info(f"🏢 一人AI公司 Bridge 启动 | 模型: {config.model}")


@app.get("/api/health")
async def health():
    return {"status": "ok", "company": "一人AI公司", "version": "1.0.0"}


@app.get("/api/company/status")
async def company_status():
    """获取公司状态 — 供 Dashboard 面板展示"""
    if not company:
        raise HTTPException(503, "Company not initialized")
    status = company.status()
    status["model"] = company.llm.config.model
    status["agents_available"] = list(company.agents.keys())
    return status


@app.post("/api/company/chat")
async def company_chat(req: TaskRequest):
    """CEO 处理任务"""
    if not company:
        raise HTTPException(503, "Company not initialized")

    task_id = str(uuid.uuid4())[:8]
    created_at = datetime.now().isoformat()

    # 广播开始事件
    await _broadcast({
        "type": "task_start",
        "task_id": task_id,
        "message": req.message[:200],
        "timestamp": created_at,
    })

    try:
        result = await company.chat(req.message)
        status = "completed"
    except Exception as e:
        result = f"执行失败: {e}"
        status = "failed"

    # 广播完成事件
    await _broadcast({
        "type": "task_complete",
        "task_id": task_id,
        "status": status,
        "timestamp": datetime.now().isoformat(),
    })

    return {
        "task_id": task_id,
        "status": status,
        "result": result[:5000],  # 截断防止过大
        "created_at": created_at,
    }


@app.get("/api/company/tasks")
async def company_tasks(limit: int = 10):
    """获取最近任务列表"""
    if not company:
        raise HTTPException(503, "Company not initialized")
    return {"tasks": company.memory.get_recent_tasks(limit=limit)}


@app.get("/api/company/agents")
async def company_agents():
    """获取一人公司 Agent 列表"""
    return {
        "agents": [
            {
                "id": f"company-{role}",
                "name": role.upper(),
                "role": role,
                "status": "online" if role in (company.agents if company else {}) else "idle",
                "source": "一人AI公司",
            }
            for role in ["ceo", "developer", "qa", "devops", "sales", "support"]
        ]
    }


@app.websocket("/ws/company")
async def company_websocket(ws: WebSocket):
    """实时日志推送 — 供 Dashboard 实时展示"""
    await ws.accept()
    ws_clients.append(ws)
    try:
        while True:
            await ws.receive_text()  # keep-alive
    except WebSocketDisconnect:
        ws_clients.remove(ws)


async def _broadcast(data: dict):
    """向所有 WebSocket 客户端广播"""
    dead = []
    for ws in ws_clients:
        try:
            await ws.send_json(data)
        except Exception:
            dead.append(ws)
    for ws in dead:
        ws_clients.remove(ws)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9002, log_level="info")
