"""
一人AI公司 API 快速测试（无LLM调用）

只测试 HTTP 层结构：状态码、响应格式、边界行为
"""
import json
import time
import pytest
import httpx
import os

BASE_URL = os.environ.get("TEST_BASE_URL", "http://localhost:3000")


def wait_for_server(max_wait=5):
    for i in range(max_wait):
        try:
            r = httpx.get(f"{BASE_URL}/", timeout=3)
            if r.status_code in (200, 301, 302, 304, 307, 308):
                return True
        except:
            pass
        time.sleep(1)
    return False


def post(path, data, timeout=30):
    return httpx.post(f"{BASE_URL}{path}", json=data, timeout=timeout)


def get(path, timeout=30):
    return httpx.get(f"{BASE_URL}{path}", timeout=timeout)


def ensure_server():
    if not wait_for_server():
        pytest.skip("Server not running")


class TestServerBasic:
    def test_root_accessible(self):
        ensure_server()
        r = get("/")
        assert r.status_code in (200, 301, 302, 304, 307, 308)

    def test_init_endpoint(self):
        ensure_server()
        r = post("/api/init", {"companyName": "测试", "ceoName": "测试"})
        assert r.status_code in (200, 400)  # 200=成功, 400=已初始化

    def test_404_for_nonexistent(self):
        ensure_server()
        r = get("/api/nonexistent-xyz")
        assert r.status_code in (404, 405)


class TestCeoChatAPI:
    def test_empty_message_rejected(self):
        ensure_server()
        r = post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": ""}],
            "ceoName": "小林", "companyName": "湖南广通"
        })
        assert r.status_code == 400

    def test_whitespace_only_rejected(self):
        ensure_server()
        r = post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "   "}],
            "ceoName": "小林", "companyName": "湖南广通"
        })
        assert r.status_code == 400

    def test_missing_ceo_name_handled(self):
        ensure_server()
        r = post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "你好"}]
        })
        assert r.status_code != 500  # 不能崩溃

    def test_special_chars_no_crash(self):
        ensure_server()
        r = post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": '<>"\'\\\n\r\t😀'}],
            "ceoName": "小林", "companyName": "湖南广通"
        }, timeout=60)
        assert r.status_code != 500

    def test_json_injection_safe(self):
        ensure_server()
        r = post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": '{"injected": true}'}],
            "ceoName": '{"bad": 1}', "companyName": "正常"
        }, timeout=60)
        assert r.status_code != 500


class TestAllEndpoints:
    """验证所有 API 端点至少存在（返回非500）"""
    @pytest.mark.parametrize("method,path", [
        ("GET", "/api/agents"),
        ("GET", "/api/agent-skills"),
        ("GET", "/api/attendance"),
        ("GET", "/api/attendance/config"),
        ("GET", "/api/sessions"),
        ("GET", "/api/memory"),
        ("GET", "/api/knowledge"),
        ("GET", "/api/meeting"),
        ("GET", "/api/skills"),
        ("GET", "/api/company/status"),
        ("GET", "/api/docs/export"),
        ("GET", "/api/cron-jobs"),
    ])
    def test_endpoint_no_500(self, method, path):
        ensure_server()
        if method == "GET":
            r = get(path)
        assert r.status_code != 500, f"{path}: {r.status_code}"


class TestCeoChatQuickResponses:
    """快速 CEO 聊天测试（简单问题，期望快速响应）"""
    def test_simple_math_responds(self):
        ensure_server()
        r = post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "1+1=?"}],
            "ceoName": "小林", "companyName": "湖南广通"
        }, timeout=90)
        assert r.status_code == 200

    def test_hello_responds(self):
        ensure_server()
        r = post("/api/ceo-chat", {
            "messages": [{"role": "user", "content": "你好"}],
            "ceoName": "小林", "companyName": "湖南广通"
        }, timeout=90)
        assert r.status_code == 200
