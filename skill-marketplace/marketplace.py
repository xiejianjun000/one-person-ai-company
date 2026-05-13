"""
公司技能广场 — Internal Skill Marketplace

规则：
1. CEO 可以从外部平台（NEXUS等）安装技能
2. 其他 Agent 只能从公司内部技能广场安装
3. Agent 完成任务后可自学习生成技能 → 提交CEO审查 → 批准后上架
4. CEO 具备 GitHub/ClawHub 技能规范审查能力
5. 所有 Agent 标配办公技能包（飞书/Word/PDF/PPT）
"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional


# 技能审查标准（参考 GitHub SKILL.md 规范和 ClawHub 技能标准）
SKILL_REVIEW_STANDARDS = {
    "github_skill_md": {
        "required_fields": ["name", "description", "version", "author"],
        "required_sections": ["概述", "使用场景", "操作步骤", "注意事项"],
        "quality_checks": [
            "SKILL.md 有完整 YAML frontmatter",
            "描述清晰，非Agent可理解其用途",
            "有具体的触发条件或使用场景",
            "操作步骤可执行，不是抽象描述",
            "有 pitfalls/注意事项",
        ],
    },
    "clawhub_standard": {
        "required_fields": ["name", "description", "category", "tags"],
        "quality_checks": [
            "技能名称使用英文slug格式（lowercase-hyphens）",
            "category 属于预定义的分类之一",
            "tags 至少包含2个标签",
            "内容中文无 Unicode转义符",
            "代码片段可直接复制运行",
        ],
    },
}

# 技能状态
SKILL_STATUS_PENDING = "pending_review"   # 待CEO审查
SKILL_STATUS_APPROVED = "approved"          # 已批准，已上架
SKILL_STATUS_REJECTED = "rejected"          # 已驳回，附原因


class SkillMarketplace:
    """公司内部技能广场——Agent的技能App Store"""

    def __init__(self, base_dir: str = None):
        self.base_dir = Path(base_dir or os.path.dirname(__file__))
        self.skills_dir = self.base_dir / "skills"
        self.registry_path = self.base_dir / "registry" / "skills.json"
        self.install_log = self.base_dir / "registry" / "install_log.jsonl"
        self._ensure_dirs()
        self._load_registry()

    def _ensure_dirs(self):
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.registry_path.exists():
            self.registry_path.write_text("{}")

    def _load_registry(self):
        self.registry = json.loads(self.registry_path.read_text())

    def _save_registry(self):
        self.registry_path.write_text(json.dumps(self.registry, ensure_ascii=False, indent=2))

    def register(self, name: str, description: str, author: str,
                 category: str = "general", tags: list = None,
                 source: str = "internal") -> str:
        """注册一个技能到广场。返回 skill_id"""
        skill_id = f"skill-{uuid.uuid4().hex[:8]}"
        self.registry[skill_id] = {
            "name": name,
            "description": description,
            "author": author,  # Agent-XXX or "system"
            "category": category,
            "tags": tags or [],
            "source": source,  # "internal" / "external" / "self_learned"
            "version": "1.0.0",
            "installs": 0,
            "rating": 0,
            "created_at": datetime.now().isoformat(),
            "skill_dir": f"skills/{name}",
        }
        self._save_registry()
        return skill_id

    def get_skill(self, skill_id: str) -> Optional[dict]:
        return self.registry.get(skill_id)

    def search(self, query: str = None, category: str = None, tags: list = None) -> list[dict]:
        """搜索技能"""
        results = []
        for sid, skill in self.registry.items():
            if query and query.lower() not in skill["name"].lower() and \
               query.lower() not in skill["description"].lower():
                continue
            if category and skill["category"] != category:
                continue
            if tags and not set(tags).intersection(set(skill.get("tags", []))):
                continue
            results.append({"id": sid, **skill})
        return results

    def list_all(self, source: str = None) -> list[dict]:
        """列出所有技能"""
        results = []
        for sid, skill in self.registry.items():
            if source and skill["source"] != source:
                continue
            results.append({"id": sid, **skill})
        return results

    def install(self, agent_id: str, skill_id: str) -> dict:
        """Agent安装技能。返回安装结果"""
        skill = self.registry.get(skill_id)
        if not skill:
            return {"ok": False, "error": f"技能 {skill_id} 不存在"}

        # 权限检查：非CEO只能安装内部技能
        if agent_id != "Agent-001" and skill["source"] == "external":
            return {
                "ok": False,
                "error": f"{agent_id} 无权安装外部技能。只有CEO可以从外部平台安装技能。请从公司内部技能广场选择。"
            }

        # 记录安装
        skill["installs"] += 1
        self._save_registry()

        log_entry = {
            "agent_id": agent_id,
            "skill_id": skill_id,
            "skill_name": skill["name"],
            "action": "install",
            "timestamp": datetime.now().isoformat(),
        }
        with open(self.install_log, "a") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        return {
            "ok": True,
            "skill_id": skill_id,
            "skill_name": skill["name"],
            "skill_dir": str(self.skills_dir / skill["name"] / "SKILL.md"),
            "message": f"{agent_id} 成功安装技能: {skill['name']}",
        }

    def uninstall(self, agent_id: str, skill_id: str) -> dict:
        """卸载技能"""
        skill = self.registry.get(skill_id)
        if not skill:
            return {"ok": False, "error": "技能不存在"}

        log_entry = {
            "agent_id": agent_id,
            "skill_id": skill_id,
            "skill_name": skill["name"],
            "action": "uninstall",
            "timestamp": datetime.now().isoformat(),
        }
        with open(self.install_log, "a") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        return {"ok": True, "message": f"{agent_id} 已卸载技能: {skill['name']}"}

    def get_agent_skills(self, agent_id: str) -> list[dict]:
        """查询某个Agent已安装的技能"""
        if not self.install_log.exists():
            return []
        installed = {}
        with open(self.install_log) as f:
            for line in f:
                entry = json.loads(line)
                if entry["agent_id"] == agent_id:
                    if entry["action"] == "install":
                        installed[entry["skill_id"]] = entry
                    elif entry["action"] == "uninstall":
                        installed.pop(entry["skill_id"], None)
        return list(installed.values())

    def learn_and_upload(self, agent_id: str, task_summary: str,
                         success_pattern: str, code_snippets: str = "") -> Optional[str]:
        """
        自学习管道：Agent完成任务后，从中提取可复用的模式，生成技能。
        ⚠️ 生成后进入CEO审查队列，不是直接上架。

        参数:
        - agent_id: 哪个Agent学的
        - task_summary: 任务描述
        - success_pattern: 成功的关键模式（文字描述）
        - code_snippets: 相关代码片段

        返回: review_id 或 None（如果模式太简单不值得保存）
        """
        if len(success_pattern) < 50:
            return None

        skill_name = f"auto-{agent_id.lower()}-{uuid.uuid4().hex[:6]}"
        skill_desc = f"自学习技能 - {agent_id} 从任务中习得: {task_summary[:100]}"

        # 写入技能文件到待审区
        review_dir = self.base_dir / "review_queue"
        review_dir.mkdir(parents=True, exist_ok=True)
        skill_dir = review_dir / skill_name
        skill_dir.mkdir(parents=True, exist_ok=True)

        skill_md = f"""---
name: {skill_name}
description: {skill_desc}
author: {agent_id}
source: self_learned
auto_generated: true
status: pending_review
created_at: {datetime.now().isoformat()}
---

# {skill_name}

## 习得来源
- Agent: {agent_id}
- 任务: {task_summary}

## 成功模式
{success_pattern}

## 代码片段
```
{code_snippets}
```

## 使用场景
当遇到类似任务时，Agent可安装此技能来复用成功经验。

---
*待CEO审查 | {datetime.now():%Y-%m-%d %H:%M}*
"""
        (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")

        # 生成审查ID
        review_id = f"review-{uuid.uuid4().hex[:8]}"

        # 写入审查队列
        review_entry = {
            "review_id": review_id,
            "skill_name": skill_name,
            "description": skill_desc,
            "author": agent_id,
            "task_summary": task_summary[:200],
            "status": SKILL_STATUS_PENDING,
            "skill_dir": str(skill_dir),
            "submitted_at": datetime.now().isoformat(),
            "reviewed_at": None,
            "reviewer": None,
            "review_comment": None,
        }

        queue_path = self.base_dir / "registry" / "review_queue.jsonl"
        with open(queue_path, "a") as f:
            f.write(json.dumps(review_entry, ensure_ascii=False) + "\n")

        return review_id

    def get_review_queue(self) -> list[dict]:
        """获取审查队列——CEO专用"""
        queue_path = self.base_dir / "registry" / "review_queue.jsonl"
        if not queue_path.exists():
            return []
        items = []
        with open(queue_path) as f:
            for line in f:
                items.append(json.loads(line))
        return items

    def get_pending_reviews(self) -> list[dict]:
        """获取待审查的技能"""
        return [r for r in self.get_review_queue() if r["status"] == SKILL_STATUS_PENDING]

    def _check_github_standard(self, skill_md: str) -> dict:
        """按GitHub SKILL.md规范检查"""
        issues = []
        for field in SKILL_REVIEW_STANDARDS["github_skill_md"]["required_fields"]:
            if f"{field}:" not in skill_md[:500]:
                issues.append(f"缺少必填字段: {field}")
        for section in SKILL_REVIEW_STANDARDS["github_skill_md"]["required_sections"]:
            if f"# {section}" not in skill_md and f"## {section}" not in skill_md:
                issues.append(f"缺少必要章节: {section}")
        return {"standard": "github_skill_md", "issues": issues, "passed": len(issues) == 0}

    def _check_clawhub_standard(self, skill_md: str, skill_name: str) -> dict:
        """按ClawHub技能规范检查"""
        issues = []
        if "\\u" in skill_md:
            issues.append("包含Unicode转义符，应使用真实中文字符")
        if not skill_name.replace("-", "").replace("_", "").isalnum():
            issues.append("技能名称应使用英文slug格式(lowercase-hyphens)")
        if "\\u" in skill_md:
            issues.append("内容含Unicode转义符")
        return {"standard": "clawhub_standard", "issues": issues, "passed": len(issues) == 0}

    def review_skill(self, review_id: str, reviewer: str = "Agent-001",
                     action: str = "approve", comment: str = "") -> dict:
        """
        CEO审查技能——只有CEO(Agent-001)可以调用。

        action: "approve" 批准上架 | "reject" 驳回
        返回审查结果，包含GitHub和ClawHub双标准检查结果。
        """
        # 从队列找到审查项
        items = self.get_review_queue()
        target = None
        for item in items:
            if item["review_id"] == review_id:
                target = item
                break

        if not target:
            return {"ok": False, "error": f"审查ID {review_id} 不存在"}
        if target["status"] != SKILL_STATUS_PENDING:
            return {"ok": False, "error": f"该技能已审查过，当前状态: {target['status']}"}

        # 读取技能内容
        skill_path = Path(target["skill_dir"]) / "SKILL.md"
        skill_md = skill_path.read_text(encoding="utf-8") if skill_path.exists() else ""

        # 双标准检查
        github_check = self._check_github_standard(skill_md)
        clawhub_check = self._check_clawhub_standard(skill_md, target["skill_name"])

        review_result = {
            "review_id": review_id,
            "reviewer": reviewer,
            "action": action,
            "comment": comment,
            "standards_check": {
                "github": github_check,
                "clawhub": clawhub_check,
            },
            "reviewed_at": datetime.now().isoformat(),
        }

        if action == "approve":
            # 上架：从待审区移到正式技能区
            approved_dir = self.skills_dir / target["skill_name"]
            approved_dir.mkdir(parents=True, exist_ok=True)
            if skill_path.exists():
                # 更新状态
                new_md = skill_md.replace("status: pending_review", "status: approved")
                (approved_dir / "SKILL.md").write_text(new_md, encoding="utf-8")

            # 注册到广场
            skill_id = self.register(
                name=target["skill_name"],
                description=target["description"],
                author=target["author"],
                category="self_learned",
                tags=["auto", target["author"], "approved"],
                source="self_learned",
            )
            target["status"] = SKILL_STATUS_APPROVED
            review_result["skill_id"] = skill_id
            review_result["message"] = f"✅ 批准上架: {target['skill_name']} (skill_id: {skill_id})"
        else:
            target["status"] = SKILL_STATUS_REJECTED
            review_result["message"] = f"❌ 驳回: {target['skill_name']} — {comment or '未通过审查标准'}"

        # 更新审查队列
        target["reviewed_at"] = review_result["reviewed_at"]
        target["reviewer"] = reviewer
        target["review_comment"] = comment

        # 重写队列文件
        queue_path = self.base_dir / "registry" / "review_queue.jsonl"
        all_items = self.get_review_queue()
        updated = []
        for item in all_items:
            if item["review_id"] == review_id:
                updated.append(target)
            else:
                updated.append(item)
        with open(queue_path, "w") as f:
            for item in updated:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")

        return {"ok": True, **review_result}

    def stats(self) -> dict:
        """广场统计"""
        skills = list(self.registry.values())
        internal = [s for s in skills if s["source"] == "internal"]
        external = [s for s in skills if s["source"] == "external"]
        self_learned = [s for s in skills if s["source"] == "self_learned"]
        total_installs = sum(s["installs"] for s in skills)
        pending_reviews = len(self.get_pending_reviews())

        return {
            "total_skills": len(skills),
            "internal": len(internal),
            "external": len(external),
            "self_learned": len(self_learned),
            "total_installs": total_installs,
            "pending_reviews": pending_reviews,
            "categories": list(set(s["category"] for s in skills)),
        }
