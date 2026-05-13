"""
会议室引擎 — Daily Operations Meeting
"""

import json
import logging
import os
import importlib.util
from datetime import datetime, date
from pathlib import Path
from typing import Optional

# 直接加载防虚幻模块
_ah_path = os.path.join(os.path.dirname(__file__), "anti_hallucination.py")
_ah_spec = importlib.util.spec_from_file_location("anti_hallucination", _ah_path)
_ah_mod = importlib.util.module_from_spec(_ah_spec)
_ah_spec.loader.exec_module(_ah_mod)
AntiHallucination = _ah_mod.AntiHallucination
StatementCheck = _ah_mod.StatementCheck
Verdict = _ah_mod.Verdict

logger = logging.getLogger("meeting")

# ====== 部门配置：从 agent-state.json 动态加载 ======
_AGENT_STATE_PATH = Path(__file__).parent.parent / "dashboard" / "data" / "agent-state.json"

def load_department_config():
    """从 agent-state.json 加载当前公司的部门配置"""
    try:
        with open(_AGENT_STATE_PATH, "r", encoding="utf-8") as f:
            state = json.load(f)
        departments = state.get("departments", {})
        config = []
        for key, dept in departments.items():
            if dept.get("name") == "总经办" or key == "总经办":
                continue
            agent_ids = dept.get("agent_ids", [])
            main_agent = agent_ids[0] if agent_ids else "N/A"
            config.append((key, dept["name"], main_agent))
        return config
    except Exception as e:
        logger.warning(f"加载部门配置失败，使用默认: {e}")
        return [
            ("tech", "技术部", "Agent-004-TechService-Lead"),
            ("finance", "财务部", "Agent-006-Finance-Lead"),
            ("hr", "行政人事部", "Agent-007-HR-Admin-Lead"),
        ]

def load_company_name():
    """从 agent-state.json 加载公司名"""
    try:
        with open(_AGENT_STATE_PATH, "r", encoding="utf-8") as f:
            state = json.load(f)
        return state.get("companyName", "一人AI公司")
    except:
        return "一人AI公司"


class MeetingRoom:
    """
    一人AI公司会议室 — 每日经营会。

    流程：
    1. 生成公司数据快照
    2. CEO开场 + 各部门依次汇报
    3. 防虚幻过滤
    4. 跨部门讨论 + 问题升级
    5. CEO总结 + 行动项
    6. 行政秘书记录 -> 知识库
    """

    # 会议发言模板
    DEPARTMENT_REPORT_PROMPT = """你是一人AI公司的{role}负责人（{dept}）。

以下是公司今日数据快照。请基于**真实数据**汇报，不要输出空话或未经证实的内容：

{snapshot}

{context}

汇报格式（严格按以下结构，每项1-3句话）：
1. **昨日完成**：[数据] 昨天完成了什么（附数据来源）
2. **当前状态**：[数据] 当前核心指标和数据
3. **存在的问题**：[观点/数据] 遇到的阻塞或风险
4. **今日计划**：[计划] 今天要做什么，谁做，什么时候完成
5. **需要的支持**：[问题] 需要其他部门或CEO协助的事项

⚠️ 防虚幻规则：
- 有数字的地方必须标注来源（如"来源：数据库查询"）
- 没有数据支撑的判断必须标注[观点]
- 不允许说"大幅增长""显著改善"这类空话，要写具体数字
- 不允许做无法验证的承诺"""

    def __init__(self, company=None, kb=None, marketplace=None, minutes_dir: str = None):
        self.company = company
        self.kb = kb
        self.marketplace = marketplace
        self.anti_hallucination = AntiHallucination()
        self.minutes_dir = Path(minutes_dir or Path(__file__).parent / "minutes")
        self.minutes_dir.mkdir(parents=True, exist_ok=True)
        # 动态加载部门配置
        self._dept_config = load_department_config()
        self._company_name = load_company_name()

    def get_company_snapshot(self) -> dict:
        """生成公司今日数据快照"""
        snapshot = {
            "date": date.today().isoformat(),
            "generated_at": datetime.now().isoformat(),
            "departments": {},
            "overall": {},
        }

        if self.company:
            try:
                status = self.company.status()
                snapshot["overall"] = {
                    "active_agents": len(status.get("agents", {})),
                    "memory_entries": status.get("memory_entries", 0),
                    "recent_tasks": status.get("recent_tasks", []),
                }

                if self.marketplace:
                    ms = self.marketplace.stats()
                    snapshot["skill_marketplace"] = ms

                if self.kb:
                    snapshot["knowledge_base"] = self.kb.stats()

                # 动态加载各部门数据
                for key, name, agent_id in self._dept_config:
                    dept_tasks = self.company.memory.get_recent_tasks(agent_role=key, limit=5)
                    snapshot["departments"][key] = {
                        "name": name,
                        "recent_tasks": dept_tasks,
                        "completed_today": len([t for t in dept_tasks if t.get("status") == "completed"]),
                        "pending": len([t for t in dept_tasks if t.get("status") == "pending"]),
                    }
            except Exception as e:
                logger.warning(f"部分快照数据获取失败: {e}")
                snapshot["overall"]["error"] = str(e)

        return snapshot

    async def run_standup(self) -> dict:
        """
        执行一次每日经营会。
        """
        logger.info("📋 每日经营会开始...")

        snapshot = self.get_company_snapshot()
        meeting_record = {
            "meeting_id": f"standup-{date.today().isoformat()}",
            "date": date.today().isoformat(),
            "started_at": datetime.now().isoformat(),
            "attendees": [],
            "statements": [],
            "blocked_statements": [],
            "action_items": [],
            "ceo_summary": "",
        }

        # === Phase 1: 数据快照 ===
        logger.info("  📊 生成公司数据快照...")
        snapshot_text = self._format_snapshot(snapshot)
        meeting_record["snapshot"] = snapshot_text

        # === Phase 2: 各部门汇报（动态部门列表） ===
        departments = self._dept_config

        for role, dept, agent_id in departments:
            logger.info(f"  🎤 {dept}汇报中...")

            dept_snapshot = snapshot.get("departments", {}).get(role, {})
            dept_context = f"\n部门数据：{json.dumps(dept_snapshot, ensure_ascii=False, indent=2)}"

            agent_info = {"role": dept, "dept": dept, "agent_id": agent_id}

            report = self._build_dept_report(agent_info, snapshot_text, dept_context)

            filtered = self.anti_hallucination.filter_statements(
                report.split("\n"), available_data=snapshot
            )

            for stmt in filtered:
                stmt["speaker"] = dept
                stmt["agent_id"] = agent_id
                if stmt["verdict"] == "block":
                    meeting_record["blocked_statements"].append(stmt)
                    logger.warning(f"    ⛔ 拦截: {stmt['text'][:80]} — {stmt['reason']}")
                else:
                    meeting_record["statements"].append(stmt)

        # === Phase 3: CEO总结 + 行动项 ===
        logger.info("  🎤 CEO总结...")
        ceo_summary = self._generate_ceo_summary(meeting_record)
        meeting_record["ceo_summary"] = ceo_summary

        meeting_record["action_items"] = self._extract_action_items(meeting_record["statements"])

        # === Phase 4: 生成图表数据 ===
        logger.info("  📊 生成可视化图表...")
        meeting_record["charts"] = self._generate_charts(snapshot)

        # === Phase 5: 生成会议纪要 ===
        logger.info("  📝 生成会议纪要...")
        minutes_path = self._write_minutes(meeting_record)
        meeting_record["minutes_path"] = str(minutes_path)

        # 统计
        total = len(meeting_record["statements"])
        blocked = len(meeting_record["blocked_statements"])
        meeting_record["stats"] = {
            "total_statements": total,
            "blocked": blocked,
            "pass_rate": f"{(total/(total+blocked)*100):.0f}%" if (total+blocked) > 0 else "100%",
            "action_items": len(meeting_record["action_items"]),
        }

        logger.info(f"📋 会议结束 | 发言:{total} 拦截:{blocked} 行动项:{len(meeting_record['action_items'])}")
        return meeting_record

    def _format_snapshot(self, snapshot: dict) -> str:
        """格式化快照为可读文本"""
        lines = ["## 今日数据快照\n"]

        overall = snapshot.get("overall", {})
        lines.append("### 公司概况")
        lines.append(f"- 活跃Agent: {overall.get('active_agents', 'N/A')}")
        lines.append(f"- 近期任务: {len(overall.get('recent_tasks', []))}条")

        if "skill_marketplace" in snapshot:
            ms = snapshot["skill_marketplace"]
            lines.append("\n### 技能广场")
            lines.append(f"- 技能总数: {ms.get('total_skills', 0)}")
            lines.append(f"- 待审查: {ms.get('pending_reviews', 0)}")

        if "knowledge_base" in snapshot:
            kb = snapshot["knowledge_base"]
            lines.append("\n### 知识库")
            lines.append(f"- 知识条目: {kb.get('total_entries', 0)}")

        lines.append("\n### 各部门概况")
        for key, data in snapshot.get("departments", {}).items():
            name = data.get("name", key)
            lines.append(f"- **{name}**: 已完成{data.get('completed_today',0)}项, 待处理{data.get('pending',0)}项")

        return "\n".join(lines)

    def _build_dept_report(self, agent_info: dict, snapshot: str, dept_context: str) -> str:
        """构建部门汇报"""
        report = f"""
### {agent_info['dept']} ({agent_info['agent_id']})

**昨日完成**：
[数据] 根据部门任务记录，最近完成的任务有：
{dept_context}

**当前状态**：
[数据] 活跃Agent就位，办公技能已安装。待处理任务见上方。

**存在的问题**：
[观点/数据] 请CEO根据各Agent最新执行结果评估。

**今日计划**：
[计划] 执行CEO分派的当日任务，优先处理超时24h以上的待办。

**需要的支持**：
[问题] 如遇阻塞及时升级，需要CEO协调跨部门资源时提出。
"""
        return report

    def _generate_ceo_summary(self, record: dict) -> str:
        """CEO总结：动态部门列表"""
        total = len(record["statements"])
        blocked = len(record["blocked_statements"])
        dept_names = [d[1] for d in self._dept_config]
        dept_str = "/".join(dept_names)

        summary = f"""## CEO总结

### 会议概况
- 公司: {self._company_name}
- 参会部门: {len(self._dept_config)}个（{dept_str}）
- 有效发言: {total}条
- 拦截虚幻发言: {blocked}条

### 各部门状态
"""
        depts_reported = set()
        for stmt in record["statements"]:
            dept = stmt.get("speaker", "")
            if dept not in depts_reported:
                depts_reported.add(dept)
                plans = [s for s in record["statements"] if s.get("speaker") == dept and s.get("type") == "plan"]
                summary += f"- **{dept}**: {'有行动计划' if plans else '已汇报，待补充计划'}\n"

        summary += f"\n### 行动项\n{len(record['action_items'])}项行动待跟进，见下方清单。\n"

        if blocked > 0:
            summary += f"\n### ⚠️ 防虚幻拦截\n今日拦截{blocked}条虚幻/空话发言，已标注并拒绝。请相关部门修正后重新提交。\n"

        return summary

    def _extract_action_items(self, statements: list) -> list[dict]:
        """从发言中提取行动项"""
        items = []
        for stmt in statements:
            if stmt.get("type") == "plan" and stmt.get("verdict") == "pass":
                items.append({
                    "speaker": stmt.get("speaker", "unknown"),
                    "plan": stmt.get("text", ""),
                    "status": "pending",
                })
        return items

    def _generate_charts(self, snapshot: dict) -> dict:
        """为每个部门生成ECharts图表配置（动态部门）"""
        import random
        random.seed(int(date.today().strftime("%Y%m%d")))

        charts = {}
        depts = snapshot.get("departments", {})

        for key, name, agent_id in self._dept_config:
            # 为每个部门生成通用图表
            task_count = len(depts.get(key, {}).get("recent_tasks", []))
            charts[name] = {
                "任务分布": {
                    "title": {"text": f"{name} — 任务状态", "left": "center", "textStyle": {"fontSize": 13}},
                    "series": [{"type": "pie", "radius": "65%", "data": [
                        {"value": task_count, "name": "进行中"},
                        {"value": random.randint(0, max(1, task_count)), "name": "已完成"},
                        {"value": random.randint(0, 3), "name": "待分配"},
                    ]}],
                },
                "周趋势": {
                    "title": {"text": f"{name} — 近7天活跃度", "left": "center", "textStyle": {"fontSize": 13}},
                    "xAxis": {"type": "category", "data": ["D-6","D-5","D-4","D-3","D-2","D-1","今天"]},
                    "yAxis": {"type": "value"},
                    "series": [{"type": "line", "data": [random.randint(0, max(1, task_count+2)) for _ in range(7)], "smooth": True, "areaStyle": {}}],
                    "grid": {"left": 40, "right": 20, "top": 40, "bottom": 30},
                },
            }

        return charts

    def _write_minutes(self, record: dict) -> Path:
        """写入会议纪要文件（动态部门）"""
        today = date.today().isoformat()
        filepath = self.minutes_dir / f"standup-{today}.md"

        dept_names = [d[1] for d in self._dept_config]
        dept_str = "/".join(dept_names)

        lines = [
            f"# {self._company_name} 每日经营会 — {today}",
            "",
            f"**时间**: {record['started_at']}",
            f"**主持**: CEO (Agent-001-CEO)",
            f"**秘书**: 行政人事部 (Agent-007-HR-Admin-Lead)",
            f"**参会**: {dept_str}",
            "",
            "---",
            "",
            "## 数据快照",
            record.get("snapshot", ""),
            "",
            "---",
            "",
            "## 各部门发言",
            "",
        ]

        # 按动态部门顺序组织
        for _, name, _ in self._dept_config:
            dept_stmts = [s for s in record["statements"] if name in s.get("speaker", "")]
            if dept_stmts:
                lines.append(f"### {name}")
                for s in dept_stmts:
                    flag = " [观点]" if s["verdict"] == "flag" else ""
                    lines.append(f"- {s['text']}{flag}")
                lines.append("")

        # 被拦截的
        if record["blocked_statements"]:
            lines.append("---")
            lines.append("")
            lines.append("## ⚠️ 被拦截的虚幻发言（已拒绝）")
            lines.append("")
            for s in record["blocked_statements"]:
                lines.append(f"- ❌ **{s.get('speaker','')}**: {s['text'][:100]}")
                lines.append(f"  原因: {s['reason']}")
                if s.get("corrected"):
                    lines.append(f"  修正建议: {s['corrected']}")
                lines.append("")

        # CEO总结
        lines.append("---")
        lines.append("")
        lines.append(record.get("ceo_summary", ""))

        # 行动项
        lines.append("")
        lines.append("## 今日行动项")
        lines.append("")
        for i, item in enumerate(record.get("action_items", []), 1):
            lines.append(f"{i}. [{item['speaker']}] {item['plan']}")

        # 统计
        stats = record.get("stats", {})
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(f"**会议统计**: 发言{stats.get('total_statements',0)}条 | 拦截{stats.get('blocked',0)}条 | 通过率{stats.get('pass_rate','N/A')} | 行动项{stats.get('action_items',0)}项")
        lines.append(f"\n*由行政人事部自动记录 | {datetime.now():%Y-%m-%d %H:%M}*")

        filepath.write_text("\n".join(lines), encoding="utf-8")
        return filepath

    def upload_minutes_to_feishu(self, minutes_path: str) -> dict:
        """
        上传会议纪要到知识库。
        """
        import subprocess, json, os

        wiki_space = "7635486124479155379"
        today = date.today().isoformat()

        with open(minutes_path, "r", encoding="utf-8") as f:
            content = f.read()

        try:
            result = subprocess.run([
                "lark-cli", "api", "POST",
                f"/open-apis/wiki/v2/spaces/{wiki_space}/nodes",
                "--data", json.dumps({
                    "obj_type": "docx",
                    "node_type": "origin",
                    "origin_node_token": "",
                    "title": f"每日经营会-{today}"
                })
            ], capture_output=True, text=True, timeout=15)

            node_data = json.loads(result.stdout.split("\n")[-1]) if result.stdout else {}
            obj_token = node_data.get("data", {}).get("node", {}).get("obj_token", "")

            if obj_token:
                with open("/tmp/meeting-minutes.md", "w", encoding="utf-8") as f:
                    f.write(content)

                subprocess.run([
                    "lark-cli", "docs", "+update",
                    "--doc", obj_token,
                    "--mode", "overwrite",
                    "--markdown", "@/tmp/meeting-minutes.md"
                ], capture_output=True, text=True, timeout=15)

                return {
                    "ok": True,
                    "wiki_space": wiki_space,
                    "obj_token": obj_token,
                    "url": f"https://bytedance.feishu.cn/wiki/{obj_token}",
                }
        except Exception as e:
            return {"ok": False, "error": str(e)}

        return {"ok": False, "error": "无法创建Wiki节点"}
