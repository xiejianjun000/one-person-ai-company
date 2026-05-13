"""
WFGY 防虚幻层 — Anti-Hallucination for Meeting Discussions

基于 OpenTaiji TaijiVerify 两轮测试法（错误映射→正确映射）。
每条发言必须经过验证才能在会议中生效。

规则：
1. 数据断言必须有来源（数据库查询结果/API返回/文件内容）
2. 趋势判断必须标注置信度
3. 无数据支撑的观点必须标注 [观点] 标签
4. 禁止的表述：空话、鸡汤、无法验证的承诺
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class StatementType(str, Enum):
    DATA = "data"           # 有数据来源的事实
    OPINION = "opinion"     # 个人观点/判断
    PLAN = "plan"           # 行动计划
    QUESTION = "question"   # 提问
    HALLUCINATION = "hallucination"  # 虚假陈述（将被过滤）


class Verdict(str, Enum):
    PASS = "pass"           # 通过，可以发言
    FLAG = "flag"           # 标记为观点，可以发言但需标注
    BLOCK = "block"         # 虚假/空话，拒绝


@dataclass
class StatementCheck:
    text: str
    type: StatementType
    verdict: Verdict
    reason: str = ""
    source: str = ""
    confidence: str = ""  # high/medium/low/unknown


class AntiHallucination:
    """
    WFGY防虚幻引擎 — 会议发言的真实性过滤器。

    两轮测试法：
    第一轮：错误映射 — 识别发言中的虚幻模式
    第二轮：正确映射 — 提供可验证的替代方案
    """

    # 虚幻模式特征（第一轮：错误映射）
    HALLUCINATION_PATTERNS = [
        # 空话/套话
        (r"^我们要?加强.{0,10}(管理|建设|意识|能力).{0,10}$", "空话：无具体措施"),
        (r"^继续努力.{0,10}$", "空话：无具体方向"),
        (r"^未来.{0,20}会越来越好", "空话：无依据的乐观"),
        (r"^相信.{0,20}一定.{0,10}$", "空话：信念不等于计划"),

        # 无数据量化
        (r"大幅[提升增长增加上涨]", "虚幻：缺少具体数字。说'增长15%'而非'大幅增长'"),
        (r"显著[提升改善优化]", "虚幻：缺少具体数字"),
        (r"明显[好转改善进步]", "虚幻：缺少具体指标"),
        (r"很多|不少|大量|若干", "虚幻：缺少具体数量"),

        # 虚假承诺
        (r"保证[会能可以].{0,15}(中奖|盈利|赚钱|成功)", "幻觉：无法保证的承诺"),
        (r"100%|百分之百|绝对|肯定能", "幻觉：绝对化的虚假承诺"),
        (r"稳赚|包赚|必中|必赢", "幻觉：虚假承诺"),

        # 虚构数据
        (r"预计.{0,10}(收入|利润|销售额).{0,20}(万|亿)", "可疑：未标注数据来源或推算方法"),
        (r"市场.{0,10}(规模|份额|增长率).{0,10}[0-9]+%", "可疑：未标注数据来源"),
    ]

    # 正确映射模板（第二轮：正确映射）
    CORRECT_MAPPING = {
        "数字缺失": "请补充具体数字：从XX增长到XX（+XX%），数据来源：[系统/API/文件]",
        "来源缺失": "请标注数据来源：来自[数据库查询/API返回/文件路径/人工录入]",
        "计划模糊": "请具体化：做什么 → 谁做 → 什么时候完成 → 怎么衡量成功",
        "空话": "请替换为：上一个周期的实际数据 + 本周期的具体目标 + 需要的资源/支持",
    }

    def check(self, text: str, available_data: dict = None) -> StatementCheck:
        """
        验证一条会议发言。

        参数:
        - text: 发言内容
        - available_data: 当前可用的真实数据（公司快照），用于交叉验证

        返回: StatementCheck（类型/判定/原因）
        """
        text = text.strip().replace("\n", " ")

        # 第一步：检测虚幻模式
        for pattern, reason in self.HALLUCINATION_PATTERNS:
            if re.search(pattern, text):
                return StatementCheck(
                    text=text[:200],
                    type=StatementType.HALLUCINATION,
                    verdict=Verdict.BLOCK,
                    reason=reason,
                    source="hallucination_pattern",
                )

        # 第二步：分类发言类型
        stype = self._classify(text)

        # 第三步：根据类型验证
        if stype == StatementType.DATA:
            return self._check_data_statement(text, available_data)
        elif stype == StatementType.PLAN:
            return self._check_plan_statement(text)
        elif stype == StatementType.OPINION:
            return StatementCheck(
                text=text[:200],
                type=StatementType.OPINION,
                verdict=Verdict.FLAG,
                reason="观点（非数据事实），需标注[观点]",
                confidence="medium",
            )
        else:
            return StatementCheck(
                text=text[:200],
                type=stype,
                verdict=Verdict.PASS,
                reason="",
            )

    def _classify(self, text: str) -> StatementType:
        """分类发言类型"""
        # 包含具体数字 + 来源标记 → 数据
        has_number = bool(re.search(r"[0-9]+", text))
        has_source = bool(re.search(r"(来源|数据|查询|API|显示|统计|记录)", text))
        if has_number and has_source:
            return StatementType.DATA

        # 包含行动计划关键词 → 计划
        plan_keywords = ["今天", "本周", "明天", "计划", "要做", "执行", "下一步", "行动"]
        if any(kw in text for kw in plan_keywords):
            return StatementType.PLAN

        # 疑问句 → 提问
        if "?" in text or "？" in text or any(kw in text for kw in ["怎么", "如何", "为什么", "是否"]):
            return StatementType.QUESTION

        # 包含"我认为/觉得/判断/估计/可能" → 观点
        opinion_keywords = ["我认为", "我觉得", "估计", "可能", "大概", "应该", "判断", "倾向于"]
        if any(kw in text for kw in opinion_keywords):
            return StatementType.OPINION

        return StatementType.OPINION

    def _check_data_statement(self, text: str, available_data: dict) -> StatementCheck:
        """验证数据陈述"""
        # 有数据但没有来源标记
        if not re.search(r"(来源|查询|API|显示|统计|记录|从.*获取)", text):
            return StatementCheck(
                text=text[:200],
                type=StatementType.DATA,
                verdict=Verdict.FLAG,
                reason="数据陈述缺少来源标记。请加上'来源：[...]'",
            )

        # 检查数据是否在可用数据范围内（如果能匹配）
        if available_data:
            # 简单的交叉验证：发言中的数据指标是否能在快照中找到对应
            mentioned_metrics = re.findall(r"([\u4e00-\u9fa5]{2,6}(?:收入|利润|成本|数量|率|额|数|量))", text)
            for metric in mentioned_metrics:
                if metric not in str(available_data):
                    return StatementCheck(
                        text=text[:200],
                        type=StatementType.DATA,
                        verdict=Verdict.FLAG,
                        reason=f"提到了'{metric}'，但当前快照中无此数据。请确认来源。",
                    )

        return StatementCheck(
            text=text[:200],
            type=StatementType.DATA,
            verdict=Verdict.PASS,
            reason="数据陈述有来源标记",
            confidence="high",
        )

    def _check_plan_statement(self, text: str) -> StatementCheck:
        """验证行动计划"""
        # 计划必须有：做什么 + 谁做 + 什么时候
        has_what = bool(re.search(r"(做|执行|完成|提交|发布|上线|处理|联系|跟进)", text))
        has_time = bool(re.search(r"(今天|明天|本周|下周|X[月日]|[0-9]+[点时])", text))

        if not has_what:
            return StatementCheck(
                text=text[:200],
                type=StatementType.PLAN,
                verdict=Verdict.BLOCK,
                reason="计划模糊：没有说具体要做什么。请用'动词+对象'格式。",
            )

        if not has_time:
            return StatementCheck(
                text=text[:200],
                type=StatementType.PLAN,
                verdict=Verdict.FLAG,
                reason="计划缺少时间节点。请加上'今天X点前/明天X点前'。",
            )

        return StatementCheck(
            text=text[:200],
            type=StatementType.PLAN,
            verdict=Verdict.PASS,
            reason="计划具体可执行",
            confidence="high",
        )

    def filter_statements(self, statements: list[str], available_data: dict = None) -> list[dict]:
        """
        批量过滤发言，返回通过的和被拦截的。

        返回: [
            {"text": "...", "verdict": "pass/flag/block", "reason": "...", "corrected": "..."}
        ]
        """
        results = []
        for stmt in statements:
            check = self.check(stmt, available_data)
            result = {
                "text": check.text,
                "verdict": check.verdict.value,
                "type": check.type.value,
                "reason": check.reason,
            }

            # 正确映射：为被拦截的发言提供修正建议
            if check.verdict == Verdict.BLOCK:
                result["corrected"] = self._suggest_correction(stmt, check.reason)
            elif check.verdict == Verdict.FLAG:
                result["corrected"] = f"[{check.type.value}] {stmt}"

            results.append(result)

        return results

    def _suggest_correction(self, text: str, reason: str) -> str:
        """正确映射：为被拦截的发言提供修正方案"""
        if "数字缺失" in reason or "缺少具体" in reason:
            return f"{text}（修正：请补充具体数字和来源）"
        if "来源" in reason:
            return f"[需标注数据来源] {text}"
        if "计划模糊" in reason:
            return f"[需具体化：做什么+谁做+何时完成] {text}"
        if "空话" in reason:
            return f"[请替换为具体数据或可执行计划] {text}"
        return f"[{reason}] {text}"
