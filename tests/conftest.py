"""
共享测试配置和 fixtures
"""
import os
import sys
import pytest

# 确保可以 import 项目模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(scope="session")
def project_root():
    """项目根目录"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="session")
def skills_base(project_root):
    """Agent技能目录"""
    return os.path.join(project_root, "hermes-home", "skills", "agency-agents")


# ============================================================
# 测试数据
# ============================================================

VALID_CEO_NAMES = ["小林", "小明", "CEO", "小军"]
VALID_COMPANY_NAMES = ["湖南广通", "湖南美晟能源管理有限公司", "测试公司"]

# 各类任务关键词，均应触发对应Agent加载
AGENT_TRIGGER_TASKS = {
    "财务": ["帮我分析ROI", "算一下成本", "预算多少合适", "投资回报率"],
    "市场": ["怎么做营销", "增长方案", "用户获取策略", "SEO优化"],
    "产品": ["产品需求文档", "UX改进", "PRD怎么写", "用户研究"],
    "法律": ["合同合规吗", "法律风险评估", "法规问题"],
    "安全": ["安全漏洞扫描", "渗透测试", "安全审计"],
    "测试": ["QA流程", "回归测试", "自动化测试框架"],
    "内容": ["写一篇公众号", "小红书文案", "短视频脚本"],
    "架构": ["微服务架构设计", "系统设计", "API设计规范"],
    "数据": ["数据分析报表", "统计可视化", "数据挖掘"],
    "运维": ["CI/CD流水线", "部署方案", "监控告警"],
    "AI": ["模型训练", "机器学习方案", "GPT调优"],
    "销售": ["客户获取", "CRM策略", "签单技巧"],
    "设计": ["UI设计", "品牌视觉", "设计规范"],
    "招聘": ["HR招聘流程", "薪酬体系", "人事管理"],
    "项目管理": ["Sprint规划", "排期安排", "进度跟踪"],
}

# 不应触发Agent加载的无关任务
NO_TRIGGER_TASKS = [
    "你好",
    "今天天气怎么样",
    "帮我写个hello world",
    "",
    "ok",
    "谢谢",
]
