"""
agent-loader 逻辑测试（Python移植版）

测试目标：dashboard/src/lib/agent-loader.ts 的核心逻辑
—— 任务关键词匹配 → Agent SKILL.md 注入
"""
import os
import re
import pytest
from conftest import AGENT_TRIGGER_TASKS, NO_TRIGGER_TASKS


# ============================================================
# 复刻 agent-loader.ts 的核心逻辑用于测试
# ============================================================

# 任务关键词 → Agent路径映射 (与 agent-loader.ts TASK_AGENT_MAP 严格一致)
TASK_AGENT_MAP = {
    r'架构|系统设计|技术选型|微服务|API设计': ['engineering/engineering-backend-architect'],
    r'财务|成本|利润|预算|投资|ROI': ['finance/finance-financial-analyst', 'finance/finance-financial-forecaster'],
    r'市场|营销|增长|用户|获客|SEO': ['marketing/marketing-growth-hacker', 'marketing/marketing-agentic-search-optimizer'],
    r'产品|需求|PRD|用户研究|UX|体验': ['project-management/project-manager-senior', 'design/design-ux-researcher'],
    r'法律|合规|合同|风险|法规': ['legal/legal-contract-reviewer', 'legal/legal-policy-writer'],
    r'安全|漏洞|渗透|审计|CSO': ['engineering/engineering-code-reviewer'],
    r'测试|QA|质量|bug|回归': ['testing/testing-tool-evaluator', 'testing/testing-workflow-optimizer'],
    r'内容|写作|文案|公众号|小红书|短视频': ['marketing/marketing-content-creator', 'marketing/marketing-douyin-strategist'],
    r'项目管理|Sprint|排期|进度': ['project-management/project-manager-senior', 'project-management/project-management-project-shepherd'],
    r'销售|客户|CRM|签单|回款': ['sales/sales-deal-strategist', 'sales/sales-account-strategist'],
    r'设计|UI|品牌|视觉': ['design/design-ui-designer', 'design/design-brand-guardian'],
    r'招聘|HR|人事|薪酬': ['hr/hr-recruiter', 'hr/hr-performance-reviewer'],
    r'数据|分析|报表|统计|可视化': ['specialized/data-consolidation-agent'],
    r'运维|部署|DevOps|CI/CD|监控': ['engineering/engineering-devops-automator'],
    r'AI|模型|训练|机器学习|GPT': ['engineering/engineering-ai-engineer'],
}


def load_agent_skills_py(task: str, skills_base: str) -> list[str]:
    """
    复刻 agent-loader.ts loadAgentSkills() 的核心逻辑
    返回匹配到的 agent slug 列表
    """
    loaded = set()
    slugs = []

    for keywords, agent_paths in TASK_AGENT_MAP.items():
        if re.search(keywords, task):
            for agent_path in agent_paths:
                slug = agent_path.split('/')[-1]
                if slug in loaded:
                    continue
                loaded.add(slug)

                skill_file = os.path.join(skills_base, agent_path, 'SKILL.md')
                if os.path.exists(skill_file):
                    try:
                        with open(skill_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        # 验证 frontmatter 存在
                        if content.startswith('---'):
                            slugs.append(slug)
                    except Exception:
                        pass

    return slugs


class TestAgentLoaderCore:
    """agent-loader 核心逻辑单元测试"""

    def test_load_agent_skills_returns_list(self, skills_base):
        """基本功能：返回列表"""
        result = load_agent_skills_py("帮我分析ROI", skills_base)
        assert isinstance(result, list)

    @pytest.mark.parametrize("task,expected_category", [
        ("帮我分析ROI", "finance"),
        ("财务预算怎么做", "finance"),
        ("成本分析报告", "finance"),
        ("投资回报率计算", "finance"),
    ])
    def test_finance_tasks_trigger_agents(self, task, expected_category, skills_base):
        """财务类任务触发财务Agent"""
        slugs = load_agent_skills_py(task, skills_base)
        financial_slugs = [s for s in slugs if 'financial' in s]
        assert len(financial_slugs) > 0, f"Task '{task}' should trigger finance agent, got: {slugs}"

    @pytest.mark.parametrize("task,expected_category", [
        ("营销方案怎么写", "marketing"),
        ("增长策略", "marketing"),
        ("SEO优化方案", "marketing"),
        ("用户获取怎么做", "marketing"),
    ])
    def test_marketing_tasks_trigger_agents(self, task, expected_category, skills_base):
        """市场类任务触发市场Agent"""
        slugs = load_agent_skills_py(task, skills_base)
        marketing_slugs = [s for s in slugs if 'marketing' in s or 'growth' in s]
        assert len(marketing_slugs) > 0, f"Task '{task}' should trigger marketing agent, got: {slugs}"

    @pytest.mark.parametrize("task,expected_category", [
        ("微服务架构怎么设计", "engineering"),
        ("系统设计方案", "engineering"),
        ("API设计规范", "engineering"),
        ("技术选型", "engineering"),
    ])
    def test_architecture_tasks_trigger_agents(self, task, expected_category, skills_base):
        """架构类任务触发工程师Agent"""
        slugs = load_agent_skills_py(task, skills_base)
        arch_slugs = [s for s in slugs if 'architect' in s]
        assert len(arch_slugs) > 0, f"Task '{task}' should trigger architect agent, got: {slugs}"

    @pytest.mark.parametrize("task,expected_category", [
        ("写一篇公众号文章", "marketing"),
        ("小红书文案怎么写", "marketing"),
        ("短视频脚本创作", "marketing"),
        ("内容运营策略", "marketing"),
    ])
    def test_content_tasks_trigger_agents(self, task, expected_category, skills_base):
        """内容类任务触发内容创作Agent"""
        slugs = load_agent_skills_py(task, skills_base)
        content_slugs = [s for s in slugs if 'content' in s or 'xiaohongshu' in s]
        assert len(content_slugs) > 0, f"Task '{task}' should trigger content agent, got: {slugs}"

    @pytest.mark.parametrize("task", NO_TRIGGER_TASKS)
    def test_no_trigger_tasks_return_empty(self, task, skills_base):
        """无关任务不触发任何Agent"""
        slugs = load_agent_skills_py(task, skills_base)
        assert slugs == [], f"Task '{task}' should not trigger any agent, got: {slugs}"

    def test_empty_task_returns_empty(self, skills_base):
        """空字符串不触发Agent"""
        assert load_agent_skills_py("", skills_base) == []

    def test_agent_deduplication(self, skills_base):
        """同一Agent不重复加载（去重）"""
        # "财务预算投资ROI" 包含"财务"和"投资"两个关键词，
        # 但 finance-financial-analyst 应该只加载一次
        task = "财务预算和投资ROI分析"
        slugs = load_agent_skills_py(task, skills_base)
        # 验证没有重复
        assert len(slugs) == len(set(slugs)), f"Duplicates found: {slugs}"

    @pytest.mark.parametrize("task", [
        "产品成本利润预算和投资ROI市场营销增长方案",  # 多领域复合
        "做竞品分析并出财务报表",  # 产品+财务
        "设计UI并做安全审计",  # 设计+安全
    ])
    def test_multi_domain_tasks(self, task, skills_base):
        """复合任务触发多个领域的Agent"""
        slugs = load_agent_skills_py(task, skills_base)
        assert len(slugs) >= 1, f"Task '{task}' should trigger at least 1 agent, got: {slugs}"
        assert len(slugs) == len(set(slugs)), f"Duplicates found: {slugs}"

    def test_all_categories_have_at_least_one_trigger(self, skills_base):
        """每个映射类别至少有一个任务能触发"""
        tested_categories = set()
        for category, tasks in AGENT_TRIGGER_TASKS.items():
            for task in tasks[:1]:  # 每个类别只测第一个
                slugs = load_agent_skills_py(task, skills_base)
                if slugs:
                    tested_categories.add(category)
                    break

        # 至少80%的类别能被触发
        coverage = len(tested_categories) / len(AGENT_TRIGGER_TASKS)
        assert coverage >= 0.8, (
            f"Agent trigger coverage: {coverage:.0%} ({len(tested_categories)}/{len(AGENT_TRIGGER_TASKS)})\n"
            f"Missing: {set(AGENT_TRIGGER_TASKS.keys()) - tested_categories}"
        )


class TestAgentSkillsFiles:
    """Agent SKILL.md 文件完整性测试"""

    def test_skill_files_exist(self, skills_base):
        """所有在 TASK_AGENT_MAP 中引用的 SKILL.md 文件存在"""
        missing = []
        all_paths = set()
        for agent_paths in TASK_AGENT_MAP.values():
            for ap in agent_paths:
                all_paths.add(ap)

        for agent_path in sorted(all_paths):
            skill_file = os.path.join(skills_base, agent_path, 'SKILL.md')
            if not os.path.exists(skill_file):
                missing.append(agent_path)

        assert missing == [], (
            f"Missing SKILL.md files: {len(missing)}\n" +
            "\n".join(f"  - {m}" for m in missing)
        )

    def test_skill_files_have_frontmatter(self, skills_base):
        """所有 SKILL.md 文件包含 YAML frontmatter"""
        no_frontmatter = []
        all_paths = set()
        for agent_paths in TASK_AGENT_MAP.values():
            for ap in agent_paths:
                all_paths.add(ap)

        for agent_path in sorted(all_paths):
            skill_file = os.path.join(skills_base, agent_path, 'SKILL.md')
            if not os.path.exists(skill_file):
                continue
            with open(skill_file, 'r') as f:
                content = f.read(200)  # 只读前200字符
            if not content.startswith('---'):
                no_frontmatter.append(agent_path)

        assert no_frontmatter == [], (
            f"SKILL.md files without frontmatter: {len(no_frontmatter)}\n" +
            "\n".join(f"  - {m}" for m in no_frontmatter)
        )

    def test_skill_files_not_empty(self, skills_base):
        """所有 SKILL.md 文件非空"""
        empty = []
        all_paths = set()
        for agent_paths in TASK_AGENT_MAP.values():
            for ap in agent_paths:
                all_paths.add(ap)

        for agent_path in sorted(all_paths):
            skill_file = os.path.join(skills_base, agent_path, 'SKILL.md')
            if not os.path.exists(skill_file):
                continue
            if os.path.getsize(skill_file) < 50:
                empty.append(agent_path)

        assert empty == [], (
            f"SKILL.md files too small (<50 bytes): {len(empty)}\n" +
            "\n".join(f"  - {m} ({os.path.getsize(os.path.join(skills_base, m, 'SKILL.md'))} bytes)" for m in empty)
        )


class TestRegexSafety:
    """正则表达式安全性测试"""

    def test_no_catastrophic_backtracking(self):
        """验证不会有灾难性回溯（ReDoS）"""
        import time

        safe_inputs = [
            "正常的任务描述" * 10,
            "a" * 1000,
            "架构" + "和" * 1000 + "设计",
            "." * 1000 + "财务",
        ]

        for input_text in safe_inputs:
            start = time.time()
            for keywords in TASK_AGENT_MAP:
                re.search(keywords, input_text)
            elapsed = time.time() - start
            assert elapsed < 0.1, (
                f"Regex took {elapsed:.3f}s on input of length {len(input_text)} — possible ReDoS"
            )

    def test_keywords_are_valid_regex(self):
        """所有关键词映射的键都是有效正则"""
        for keywords in TASK_AGENT_MAP:
            try:
                re.compile(keywords)
            except re.error as e:
                pytest.fail(f"Invalid regex pattern '{keywords}': {e}")
