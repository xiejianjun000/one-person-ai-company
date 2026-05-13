"""
公司知识库引擎 — Company Knowledge Base

行政人事部(Agent-007)负责管理，每日根据营业情况梳理更新。

架构：
- categories/    按业务线分类的知识条目（Markdown）
- reports/       每日/每周/每月知识整理报告
- daily/         每日营业数据快照（自动生成）
"""

import json
import os
from datetime import datetime, date
from pathlib import Path
from typing import Optional


class KnowledgeBase:
    """公司知识库——由Agent-007行政人事部管理"""

    CATEGORIES = [
        "ecommerce",      # 跨境电商：选品案例、比价策略、平台规则
        "brand",          # 品牌推广：爆款文案、投放策略、粉丝增长
        "tech_service",   # 技术代维：客户案例、报价基准、技术方案
        "lottery",        # 双色球分析：统计方法、回测结果、策略库
        "finance",        # 财务：税务知识、成本优化、报表模板
        "hr_admin",       # 行政人事：招聘经验、合同模板、制度文档
        "company",        # 公司整体：战略方向、军哥决策记录、里程碑
    ]

    def __init__(self, base_dir: str = None):
        self.base_dir = Path(base_dir or os.path.dirname(__file__))
        self.categories_dir = self.base_dir / "categories"
        self.reports_dir = self.base_dir / "reports"
        self.daily_dir = self.base_dir / "daily"
        self._ensure_dirs()
        self._init_categories()

    def _ensure_dirs(self):
        for d in [self.categories_dir, self.reports_dir, self.daily_dir]:
            d.mkdir(parents=True, exist_ok=True)
        for cat in self.CATEGORIES:
            (self.categories_dir / cat).mkdir(exist_ok=True)

    def _init_categories(self):
        """初始化各分类的README"""
        for cat in self.CATEGORIES:
            readme = self.categories_dir / cat / "README.md"
            if not readme.exists():
                readme.write_text(
                    f"# {cat} 知识库\n\n由行政人事部每日更新。\n\n"
                    f"最后更新: {datetime.now():%Y-%m-%d %H:%M}\n",
                    encoding="utf-8"
                )

    def add_entry(self, category: str, title: str, content: str,
                  source: str = "manual", tags: list = None) -> str:
        """添加一条知识"""
        if category not in self.CATEGORIES:
            return f"错误：未知分类 {category}。可选: {self.CATEGORIES}"

        filename = f"{datetime.now():%Y%m%d_%H%M%S}_{title[:30]}.md"
        filepath = self.categories_dir / category / filename

        entry = f"""---
title: {title}
category: {category}
source: {source}
tags: {json.dumps(tags or [])}
created_at: {datetime.now().isoformat()}
---

# {title}

{content}

---
*由行政人事部自动整理 | {datetime.now():%Y-%m-%d %H:%M}*
"""
        filepath.write_text(entry, encoding="utf-8")
        return str(filepath)

    def search(self, query: str, category: str = None, limit: int = 10) -> list[dict]:
        """搜索知识库"""
        results = []
        search_dirs = [self.categories_dir / category] if category else \
                      [self.categories_dir / c for c in self.CATEGORIES]

        for d in search_dirs:
            if not d.exists():
                continue
            for f in sorted(d.glob("*.md"), key=lambda x: x.stat().st_mtime, reverse=True):
                if f.name == "README.md":
                    continue
                text = f.read_text(encoding="utf-8", errors="replace")
                if query.lower() in text.lower():
                    results.append({
                        "file": str(f.relative_to(self.base_dir)),
                        "title": self._extract_title(text),
                        "preview": text[:200],
                        "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
                    })
                if len(results) >= limit:
                    break
            if len(results) >= limit:
                break
        return results

    def _extract_title(self, text: str) -> str:
        for line in text.split("\n"):
            if line.startswith("# "):
                return line[2:].strip()
        return "未命名"

    def daily_snapshot(self, company_metrics: dict) -> str:
        """生成每日营业数据快照"""
        today = date.today().isoformat()
        filepath = self.daily_dir / f"{today}.json"

        snapshot = {
            "date": today,
            "metrics": company_metrics,
            "generated_at": datetime.now().isoformat(),
        }
        filepath.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2))
        return str(filepath)

    def generate_daily_report(self) -> str:
        """行政Agent调用：生成每日知识整理报告"""
        today = date.today()
        report_path = self.reports_dir / f"daily-{today.isoformat()}.md"

        # 收集今天新增的知识
        today_str = today.strftime("%Y%m%d")
        new_entries = []
        for cat in self.CATEGORIES:
            cat_dir = self.categories_dir / cat
            if not cat_dir.exists():
                continue
            for f in cat_dir.glob(f"{today_str}*.md"):
                new_entries.append({"category": cat, "file": f.name})

        # 生成报告
        report = f"""# 每日知识整理报告 — {today.isoformat()}

## 今日新增知识

| 分类 | 条目 |
|------|------|
"""
        for e in new_entries:
            report += f"| {e['category']} | {e['file']} |\n"

        if not new_entries:
            report += "| — | 今日无新增知识条目 |\n"

        report += f"""

## 知识库概况

| 分类 | 条目数 | 最后更新 |
|------|--------|---------|
"""
        for cat in self.CATEGORIES:
            cat_dir = self.categories_dir / cat
            count = len([f for f in cat_dir.glob("*.md") if f.name != "README.md"])
            latest = "—"
            files = sorted(cat_dir.glob("*.md"), key=lambda x: x.stat().st_mtime, reverse=True)
            if files:
                latest = datetime.fromtimestamp(files[0].stat().st_mtime).strftime("%m-%d %H:%M")
            report += f"| {cat} | {count} | {latest} |\n"

        report += f"\n---\n*由行政人事部(Agent-007)自动生成 | {datetime.now():%Y-%m-%d %H:%M}*\n"

        report_path.write_text(report, encoding="utf-8")
        return str(report_path)

    def weekly_report(self) -> str:
        """生成每周知识总结"""
        week = date.today().strftime("%Y-W%W")
        report_path = self.reports_dir / f"weekly-{week}.md"

        report = f"""# 每周知识总结 — {week}

## 本周营业概况

（由行政人事部根据每日快照汇总）

## 各部门知识积累

"""
        for cat in self.CATEGORIES:
            report += f"### {cat}\n\n"
            cat_dir = self.categories_dir / cat
            files = sorted(cat_dir.glob("*.md"), key=lambda x: x.stat().st_mtime, reverse=True)[:5]
            for f in files:
                if f.name == "README.md":
                    continue
                text = f.read_text(encoding="utf-8", errors="replace")[:200]
                title = self._extract_title(text)
                report += f"- [{title}]({f.name})\n"
            report += "\n"

        report += f"\n---\n*由行政人事部(Agent-007)自动生成 | {datetime.now():%Y-%m-%d %H:%M}*\n"

        report_path.write_text(report, encoding="utf-8")
        return str(report_path)

    def stats(self) -> dict:
        """知识库统计"""
        total = 0
        by_category = {}
        for cat in self.CATEGORIES:
            cat_dir = self.categories_dir / cat
            count = len([f for f in cat_dir.glob("*.md") if f.name != "README.md"])
            by_category[cat] = count
            total += count
        return {
            "total_entries": total,
            "by_category": by_category,
            "daily_reports": len(list(self.daily_dir.glob("*.json"))),
            "last_daily_report": self._latest_file(self.reports_dir, "daily-*.md"),
            "last_weekly_report": self._latest_file(self.reports_dir, "weekly-*.md"),
        }

    def _latest_file(self, directory: Path, pattern: str) -> str:
        files = sorted(directory.glob(pattern), key=lambda x: x.stat().st_mtime, reverse=True)
        return files[0].name if files else "—"
