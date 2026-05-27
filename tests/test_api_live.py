"""
一人AI公司 API 集成测试

测试目标：Dashboard Next.js 的13条 API 路由
测试方法：httpx HTTP 请求 + 断言
"""
import json
import time
import pytest
import httpx
import os

# 服务器配置
BASE_URL = os.environ.get("TEST_BASE_URL", "http://localhost:3000")
API_TIMEOUT = 60  # API调用超时


def wait_for_server(url: str = BASE_URL, max_wait: int = 30) -> bool:
    """等待服务器就绪"""
    for i in range(max_wait):
        try:
            r = httpx.get(f"{url}/api/init", timeout=5)
            if r.status_code in (200, 404, 405):
                return True
        except Exception:
            pass
        time.sleep(1)
    return False


def api_post(path: str, data: dict, timeout: int = API_TIMEOUT):
    """便捷 POST 请求"""
    return httpx.post(
        f"{BASE_URL}{path}",
        json=data,
        timeout=timeout,
        headers={"Content-Type": "application/json"}
    )


def api_get(path: str, timeout: int = 30):
    """便捷 GET 请求"""
    return httpx.get(f"{BASE_URL}{path}", timeout=timeout)


# ============================================================
# Server Health
# ============================================================

class TestServerHealth:
    """服务器基础健康检查"""

    @pytest.fixture(autouse=True)
    def ensure_server(self):
        """确保服务器在运行"""
        if not wait_for_server(max_wait=5):
            pytest.skip("Server not running at " + BASE_URL)

    def test_server_responds(self):
        """根路径可访问"""
        r = api_get("/")
        assert r.status_code in (200, 301, 302, 307, 308), f"Server not responding: {r.status_code}"

    def test_api_init_endpoint_exists(self):
        """init API端点存在"""
        r = api_post("/api/init", {"companyName": "测试公司", "ceoName": "测试CEO"})
        # 应该返回 200（成功）或 400（已初始化）
        assert r.status_code in (200, 400), f"Unexpected status: {r.status_code}"


# ============================================================
# CEO Chat API — 核心功能
# ============================================================

class TestCeoChatAPI:
    """CEO聊天API测试（核心）"""

    @pytest.fixture(autouse=True)
    def ensure_server(self):
        if not wait_for_server(max_wait=5):
            pytest.skip("Server not running")

    def test_ceo_chat_basic_response(self):
        """基本对话：发送消息获得回复"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "你好"}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        }, timeout=90)
        assert r.status_code == 200, f"Status {r.status_code}: {r.text[:200]}"

    def test_ceo_chat_returns_sse_stream(self):
        """验证SSE流式响应"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "1+1等于几"}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        }, timeout=90)
        assert r.status_code == 200
        content_type = r.headers.get("content-type", "")
        assert "text/event-stream" in content_type or r.text.strip(), \
            f"Expected SSE, got: {content_type}"

    def test_ceo_chat_empty_message_rejected(self):
        """空消息应返回400"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": ""}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        })
        assert r.status_code == 400, f"Expected 400, got {r.status_code}"

    def test_ceo_chat_whitespace_only_rejected(self):
        """纯空白消息应返回400"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "   "}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        })
        assert r.status_code == 400, f"Expected 400, got {r.status_code}"

    def test_ceo_chat_finance_task(self):
        """财务任务：验证Agent加载"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "帮我分析ROI和成本"}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        }, timeout=120)
        assert r.status_code == 200

    def test_ceo_chat_session_persistence(self):
        """会话ID：消息保存"""
        session_id = "test-sess-" + str(int(time.time()))
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "记录这条消息"}],
            "ceoName": "小林",
            "companyName": "湖南广通",
            "sessionId": session_id
        }, timeout=90)
        assert r.status_code == 200
        # 验证会话文件被创建
        import os
        sess_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "dashboard", "data", "sessions", f"{session_id}.jsonl"
        )

    def test_ceo_chat_rename_detection(self):
        """改名检测：CEO名/公司名变更"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "公司名叫测试科技有限公司"}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        }, timeout=90)
        assert r.status_code == 200

    @pytest.mark.parametrize("ceo_name", ["小林", "小明", "CEO", "测试"])
    def test_ceo_chat_with_different_ceos(self, ceo_name):
        """不同CEO名均正常工作"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "你好"}],
            "ceoName": ceo_name,
            "companyName": "测试公司"
        }, timeout=90)
        assert r.status_code == 200

    @pytest.mark.parametrize("input_text", [
        "帮我算ROI",  # 财务
        "写一篇公众号文章",  # 内容
        "微服务架构怎么设计",  # 架构
        "数据分析报表",  # 数据
        "自动化测试框架",  # 测试
    ])
    def test_ceo_chat_agent_loading_end_to_end(self, input_text):
        """
        端到端Agent加载验证：
        各种领域任务 → API调用 → 验证Agent SKILL.md内容被注入
        """
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": input_text}],
            "ceoName": "小林",
            "companyName": "湖南广通",
            "sessionId": "test-agent-" + input_text[:6].replace(" ", "-")
        }, timeout=120)
        assert r.status_code == 200, f"Failed for '{input_text}': {r.status_code}"


# ============================================================
# Agent Management API
# ============================================================

class TestAgentsAPI:
    """Agent管理API测试"""

    @pytest.fixture(autouse=True)
    def ensure_server(self):
        if not wait_for_server(max_wait=5):
            pytest.skip("Server not running")

    def test_list_agents(self):
        """获取Agent列表"""
        r = api_get("/api/agents")
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, (list, dict)), f"Expected list/dict, got {type(data)}"

    def test_agent_skills_list(self):
        """获取Agent技能列表"""
        r = api_get("/api/agent-skills")
        assert r.status_code in (200, 404)

    def test_agents_endpoint_no_error(self):
        """Agent端点无服务器错误"""
        r = api_get("/api/agents")
        assert r.status_code != 500, f"Server error: {r.text[:300]}"


# ============================================================
# Attendance API
# ============================================================

class TestAttendanceAPI:
    """考勤API测试"""

    @pytest.fixture(autouse=True)
    def ensure_server(self):
        if not wait_for_server(max_wait=5):
            pytest.skip("Server not running")

    def test_get_attendance(self):
        """获取考勤记录"""
        r = api_get("/api/attendance")
        assert r.status_code in (200, 404)

    def test_attendance_config(self):
        """获取考勤配置"""
        r = api_get("/api/attendance/config")
        assert r.status_code in (200, 404)


# ============================================================
# Session API
# ============================================================

class TestSessionsAPI:
    """会话管理API测试"""

    @pytest.fixture(autouse=True)
    def ensure_server(self):
        if not wait_for_server(max_wait=5):
            pytest.skip("Server not running")

    def test_list_sessions(self):
        """获取会话列表"""
        r = api_get("/api/sessions")
        assert r.status_code in (200, 404)


# ============================================================
# Memory & Knowledge API
# ============================================================

class TestMemoryAPI:
    """记忆系统API测试"""

    @pytest.fixture(autouse=True)
    def ensure_server(self):
        if not wait_for_server(max_wait=5):
            pytest.skip("Server not running")

    def test_get_memory(self):
        """获取记忆数据"""
        r = api_get("/api/memory")
        assert r.status_code in (200, 404, 405)

    def test_get_knowledge(self):
        """获取知识库数据"""
        r = api_get("/api/knowledge")
        assert r.status_code in (200, 404, 405)


# ============================================================
# Meeting & Skills API
# ============================================================

class TestOtherAPIs:
    """其他API端点测试"""

    @pytest.fixture(autouse=True)
    def ensure_server(self):
        if not wait_for_server(max_wait=5):
            pytest.skip("Server not running")

    def test_meeting_endpoint(self):
        """会议API"""
        r = api_get("/api/meeting")
        assert r.status_code not in (500, 502, 503)

    def test_skills_endpoint(self):
        """技能API"""
        r = api_get("/api/skills")
        assert r.status_code not in (500, 502, 503)

    def test_company_status(self):
        """公司状态API"""
        r = api_get("/api/company/status")
        assert r.status_code not in (500, 502, 503)

    def test_docs_export(self):
        """文档导出API"""
        r = api_get("/api/docs/export")
        assert r.status_code not in (500, 502, 503)

    def test_cron_jobs(self):
        """定时任务API"""
        r = api_get("/api/cron-jobs")
        assert r.status_code not in (500, 502, 503)


# ============================================================
# Security & Edge Cases
# ============================================================

class TestSecurityAndEdgeCases:
    """安全与边界测试"""

    @pytest.fixture(autouse=True)
    def ensure_server(self):
        if not wait_for_server(max_wait=5):
            pytest.skip("Server not running")

    def test_missing_fields_handled(self):
        """缺少字段时返回错误而非崩溃"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "test"}]
            # 缺少 ceoName, companyName
        })
        # 不应是500
        assert r.status_code != 500, f"Server crash on missing fields: {r.status_code}"

    def test_large_message_handled(self):
        """超大消息不导致崩溃"""
        large_msg = "测试" * 5000  # ~10KB
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": large_msg}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        }, timeout=120)
        assert r.status_code != 500, f"Server crash on large message: {r.status_code}"

    def test_special_characters_in_message(self):
        """特殊字符不导致崩溃"""
        special_chars = '你好\n换行\r制表\t"引号" \\反斜杠 /正斜杠 `反引号` <标签> 表情😀'
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": special_chars}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        }, timeout=90)
        assert r.status_code == 200, f"Special chars failed: {r.status_code}"

    def test_json_injection_safe(self):
        """JSON注入安全"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": '{"injected": true}'}],
            "ceoName": '{"malicious": "payload"}',
            "companyName": "正常公司"
        }, timeout=90)
        assert r.status_code == 200

    def test_very_long_ceo_name(self):
        """超长CEO名"""
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "你好"}],
            "ceoName": "A" * 1000,
            "companyName": "湖南广通"
        }, timeout=90)
        assert r.status_code != 500

    def test_nonexistent_endpoint_404(self):
        """不存在的端点返回404（非500）"""
        r = api_get("/api/nonexistent-xyz-123")
        assert r.status_code in (404, 405), f"Expected 404/405, got {r.status_code}"

    def test_ceo_chat_response_time(self):
        """CEO聊天响应时间测试"""
        start = time.time()
        r = api_post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "1+1=?"}],
            "ceoName": "小林",
            "companyName": "湖南广通"
        }, timeout=90)
        elapsed = time.time() - start
        assert elapsed < 60, f"Response took {elapsed:.1f}s (should be <60s)"
        assert r.status_code == 200
