"""
Company Orchestrator — manages the one-person AI company.

The Company class is the main entry point. It:
- Initializes all role agents
- Manages the shared memory/knowledge base
- Routes user requests to appropriate agents
- Handles cross-agent task delegation
- Manages the internal Skill Marketplace (技能广场):
  * CEO can install from external platforms
  * Other agents only install from internal marketplace
  * Agents can self-learn and auto-upload skills
  * All agents get pre-installed office skills (飞书/Word/PDF/PPT)
"""

import asyncio
import importlib.util
import logging
import os
import uuid
from datetime import datetime
from typing import Optional

from core.llm.client import LLMClient, LLMConfig
from core.memory.manager import PersistentMemory
from roles import ROLES, CEOAgent

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")
logger = logging.getLogger("company")

# 办公技能标配（所有Agent启动时自动安装）
OFFICE_SKILLS = ["feishu-cli", "word-doc", "pdf-tools", "ppt-generator"]

# Agent编号到角色的映射
AGENT_ROLES = {
    "Agent-001": "ceo",
    "Agent-002": "ecommerce",
    "Agent-003": "brand",
    "Agent-004": "tech",
    "Agent-005": "lottery",
    "Agent-006": "finance",
    "Agent-007": "hr",
}


class Company:
    """One-Person AI Company — main orchestrator."""

    def __init__(self, api_key: str = None, model: str = None):
        config = LLMConfig.from_env()
        if api_key:
            config.api_key = api_key
        if model:
            config.model = model

        self.llm = LLMClient(config)
        self.memory = PersistentMemory()

        # 初始化技能广场
        self.marketplace = self._init_marketplace()

        # 初始化知识库（行政人事部管理）
        self.knowledge_base = self._init_knowledge_base()

        # 初始化会议室
        self.meeting_room = self._init_meeting_room()

        # 心跳注册表：每个Agent的独立心跳状态
        self.heartbeats: dict = {}
        self._init_heartbeats()

        # Initialize agents lazily (on first use)
        self.agents: dict = {}
        self._ceo: Optional[CEOAgent] = None

        # 启动时给所有Agent安装办公技能
        self._bootstrap_office_skills()

        logger.info(f"🏢 一人AI公司启动完成 | CEO就位 | 技能广场: {self.marketplace.stats()['total_skills']}个技能 | 模型: {config.model}")

    def _init_heartbeats(self):
        """初始化所有Agent的心跳注册表"""
        from datetime import datetime
        now = datetime.now().isoformat()
        for agent_id in AGENT_ROLES:
            self.heartbeats[agent_id] = {
                "agent_id": agent_id,
                "status": "idle",       # idle/running/error/timeout
                "last_heartbeat": now,
                "heartbeat_count": 0,
                "errors": 0,
                "current_task": None,
                "health": "healthy",    # healthy/degraded/down
            }
        # 技术子团队
        for agent_id in ["Agent-008", "Agent-009", "Agent-010", "Agent-011", "Agent-012"]:
            self.heartbeats[agent_id] = {
                "agent_id": agent_id,
                "status": "idle",
                "last_heartbeat": now,
                "heartbeat_count": 0,
                "errors": 0,
                "current_task": None,
                "health": "healthy",
            }

    def agent_heartbeat(self, agent_id: str, status: str = "alive",
                        current_task: str = None) -> dict:
        """
        Agent心跳上报。每个Agent定期调用以报告存活状态。

        返回: 心跳确认 + 待处理任务（如果有）
        """
        from datetime import datetime
        now = datetime.now()

        if agent_id not in self.heartbeats:
            return {"ok": False, "error": f"未知Agent: {agent_id}"}

        hb = self.heartbeats[agent_id]
        hb["last_heartbeat"] = now.isoformat()
        hb["heartbeat_count"] += 1
        hb["status"] = status
        hb["current_task"] = current_task

        # 检查上次心跳间隔
        last = datetime.fromisoformat(hb["last_heartbeat"]) if hb.get("_prev_hb") else now
        if hasattr(self, '_prev_hb_times'):
            prev = self._prev_hb_times.get(agent_id)
            if prev:
                gap = (now - prev).total_seconds()
                if gap > 600:  # 10分钟无心跳 → degraded
                    hb["health"] = "degraded"
                    logger.warning(f"💛 {agent_id} 心跳间隔{gap:.0f}s → degraded")
                elif gap > 1800:  # 30分钟无心跳 → down
                    hb["health"] = "down"
                    logger.error(f"❤️‍🔥 {agent_id} 心跳超时{gap:.0f}s → DOWN")
                else:
                    hb["health"] = "healthy"

        if not hasattr(self, '_prev_hb_times'):
            self._prev_hb_times = {}
        self._prev_hb_times[agent_id] = now

        # 检查是否有该Agent的待处理任务
        pending = self.memory.get_recent_tasks(
            agent_role=AGENT_ROLES.get(agent_id, "unknown"), limit=3
        )
        pending_tasks = [t for t in pending if t.get("status") == "pending"]

        return {
            "ok": True,
            "agent_id": agent_id,
            "heartbeat_count": hb["heartbeat_count"],
            "health": hb["health"],
            "pending_tasks": len(pending_tasks),
            "message": f"💓 {agent_id} heartbeat #{hb['heartbeat_count']} | health: {hb['health']}",
        }

    def check_all_heartbeats(self) -> dict:
        """
        CEO巡检所有Agent心跳，返回健康报告。
        在每日经营会或定时巡检时调用。
        """
        from datetime import datetime
        now = datetime.now()
        report = {
            "checked_at": now.isoformat(),
            "total": len(self.heartbeats),
            "healthy": 0,
            "degraded": 0,
            "down": 0,
            "agents": {},
        }

        for agent_id, hb in self.heartbeats.items():
            last = datetime.fromisoformat(hb["last_heartbeat"])
            gap = (now - last).total_seconds()

            status_detail = {
                "last_heartbeat": hb["last_heartbeat"],
                "gap_seconds": int(gap),
                "heartbeat_count": hb["heartbeat_count"],
                "health": hb["health"],
                "current_task": hb.get("current_task"),
            }

            if gap > 1800:
                hb["health"] = "down"
                report["down"] += 1
                status_detail["alert"] = f"⛔ 超过30分钟无心跳"
            elif gap > 600:
                hb["health"] = "degraded"
                report["degraded"] += 1
                status_detail["alert"] = f"⚠️ 超过10分钟无心跳"
            else:
                report["healthy"] += 1

            report["agents"][agent_id] = status_detail

        return report

    def _init_marketplace(self):
        """加载技能广场"""
        base_dir = os.path.join(os.path.dirname(__file__), "skill-marketplace")
        spec = importlib.util.spec_from_file_location(
            "marketplace", os.path.join(base_dir, "marketplace.py")
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.SkillMarketplace(base_dir=base_dir)

    def _init_knowledge_base(self):
        """加载知识库引擎"""
        kb_path = os.path.join(os.path.dirname(__file__), "knowledge-base", "engine.py")
        spec = importlib.util.spec_from_file_location("kb", kb_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.KnowledgeBase()

    def _init_meeting_room(self):
        """加载会议室引擎"""
        mr_path = os.path.join(os.path.dirname(__file__), "meeting-room", "engine.py")
        spec = importlib.util.spec_from_file_location("mr", mr_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.MeetingRoom(
            company=self,
            kb=self.knowledge_base,
            marketplace=self.marketplace,
        )

    def _bootstrap_office_skills(self):
        """启动时给所有Agent自动安装办公技能"""
        for agent_id in AGENT_ROLES:
            for skill_name in OFFICE_SKILLS:
                # 找skill_id
                for sid, skill in self.marketplace.registry.items():
                    if skill["name"] == skill_name:
                        # 检查是否已安装
                        existing = self.marketplace.get_agent_skills(agent_id)
                        already = [e["skill_name"] for e in existing]
                        if skill_name not in already:
                            self.marketplace.install(agent_id, sid)
                        break

    def get_agent(self, role: str):
        """Get or create an agent by role."""
        if role not in self.agents:
            agent_cls = ROLES.get(role)
            if not agent_cls:
                raise ValueError(f"Unknown role: {role}. Available: {list(ROLES.keys())}")
            self.agents[role] = agent_cls(llm=self.llm)
            logger.info(f"👤 {role} agent initialized")
        return self.agents[role]

    @property
    def ceo(self) -> CEOAgent:
        if self._ceo is None:
            self._ceo = CEOAgent(llm=self.llm)
            self.agents["ceo"] = self._ceo
        return self._ceo

    async def delegate(self, role: str, task: str, agent_id: str = None) -> str:
        """Delegate a task to a specific role agent."""
        agent = self.get_agent(role)
        task_id = str(uuid.uuid4())[:8]

        self.memory.save_task(task_id, role, task, "running")
        logger.info(f"📋 Task {task_id} → {role}: {task[:100]}")

        try:
            result = await agent.run(task)
            self.memory.complete_task(task_id, result)
            logger.info(f"✅ Task {task_id} completed by {role}")

            # 自学习：检查任务结果是否值得生成技能
            actual_id = agent_id or AGENT_ROLES.get(f"Agent-00{list(AGENT_ROLES.keys()).index(role)+1}" if role in AGENT_ROLES.values() else "", "")
            if actual_id and len(result) > 500:
                self._maybe_learn(actual_id, task, result)

            return result
        except Exception as e:
            error_msg = f"Error: {e}"
            self.memory.complete_task(task_id, error_msg)
            logger.error(f"❌ Task {task_id} failed: {e}")
            return error_msg

    def _maybe_learn(self, agent_id: str, task: str, result: str):
        """检查任务结果是否值得自学习。生成后进入CEO审查队列。"""
        if "error" in result.lower()[:100] or "失败" in result[:100]:
            return
        pattern = result[:500]
        try:
            review_id = self.marketplace.learn_and_upload(
                agent_id=agent_id,
                task_summary=task[:200],
                success_pattern=pattern,
            )
            if review_id:
                logger.info(f"🧠 自学习: {agent_id} 提交审查 {review_id}（待CEO批准）")
        except Exception as e:
            logger.debug(f"自学习跳过: {e}")

    async def handle_request(self, request: str) -> str:
        """Handle a user (军哥) request. Routes to CEO for planning and delegation."""
        self.memory.save("requests", f"req_{datetime.now().isoformat()}", request)

        logger.info(f"📨 收到任务: {request[:200]}")
        try:
            result = await self.ceo.run(request)
        except Exception as e:
            logger.error(f"CEO执行失败: {e}")
            return f"CEO处理出错: {e}"

        # Check for delegated tasks from CEO's tool calls
        try:
            from core.tool.company_tools import TaskAssignTool
            for tool in self.ceo.available_tools:
                if isinstance(tool, TaskAssignTool) and tool.assigned_tasks:
                    for assigned in tool.assigned_tasks:
                        sub_result = await self.delegate(assigned["role"], assigned["task"])
                        result += f"\n\n[{assigned['role']} 完成]:\n{sub_result[:500]}"
                    tool.assigned_tasks.clear()
        except Exception as e:
            logger.warning(f"子任务分派跳过: {e}")

        return result

    async def chat(self, message: str) -> str:
        """Simple chat interface."""
        return await self.handle_request(message)

    def install_skill(self, agent_id: str, skill_name: str) -> dict:
        """Agent安装技能。CEO可以装外部，其他人只能装内部。"""
        for sid, skill in self.marketplace.registry.items():
            if skill["name"] == skill_name:
                return self.marketplace.install(agent_id, sid)
        return {"ok": False, "error": f"技能 {skill_name} 不存在"}

    def search_skills(self, query: str = None) -> list[dict]:
        """搜索技能广场"""
        return self.marketplace.search(query=query)

    def marketplace_stats(self) -> dict:
        """技能广场统计"""
        return self.marketplace.stats()

    def get_pending_reviews(self) -> list[dict]:
        """CEO专用：获取待审查技能列表"""
        return self.marketplace.get_pending_reviews()

    def review_skill(self, review_id: str, action: str, comment: str = "") -> dict:
        """CEO专用：审查技能（批准/驳回），附带GitHub+ClawHub双标准检查"""
        return self.marketplace.review_skill(review_id=review_id, action=action, comment=comment)

    def kb_add(self, category: str, title: str, content: str) -> str:
        """行政人事部专用：添加知识条目"""
        return self.knowledge_base.add_entry(category, title, content, source="agent-007")

    def kb_search(self, query: str, category: str = None) -> list[dict]:
        """搜索知识库"""
        return self.knowledge_base.search(query, category)

    def kb_daily_report(self) -> str:
        """行政人事部专用：生成每日知识整理报告"""
        return self.knowledge_base.generate_daily_report()

    def kb_snapshot(self, metrics: dict) -> str:
        """保存每日营业快照"""
        return self.knowledge_base.daily_snapshot(metrics)

    async def daily_standup(self) -> dict:
        """
        每日经营会：各部门真实数据汇报 + 防虚幻过滤。
        返回完整会议记录。
        """
        return await self.meeting_room.run_standup()

    def upload_meeting_minutes(self, minutes_path: str) -> dict:
        """上传会议纪要"""
        return self.meeting_room.upload_minutes_to_feishu(minutes_path)

    def status(self) -> dict:
        """Get company status."""
        return {
            "agents": {role: "ready" for role in self.agents},
            "memory_entries": len(self.memory.get_all()),
            "recent_tasks": self.memory.get_recent_tasks(limit=5),
            "knowledge_entries": len(self.memory.get_knowledge()),
            "skill_marketplace": self.marketplace.stats(),
            "knowledge_base": self.knowledge_base.stats(),
            "heartbeats": self.check_all_heartbeats(),
        }
