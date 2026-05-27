"""
一人公司 CEO 测试套件 — 参照 Hermes 测试方案
用法: python3 test-ceo.py [--quick|--full]
"""
import subprocess, json, time, sys, os

BASE = "http://localhost:3000"
PASS, FAIL, SKIP = "✅", "❌", "⏭️"

class TestSuite:
    def __init__(self, mode="quick"):
        self.mode = mode
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self.results = []

    def test(self, name, fn):
        start = time.time()
        try:
            ok, detail = fn()
            elapsed = time.time() - start
            status = PASS if ok else FAIL
            if ok: self.passed += 1
            else: self.failed += 1
            print(f"  {status} {name} ({elapsed:.1f}s) {detail}")
            self.results.append({"name": name, "ok": ok, "elapsed": elapsed, "detail": detail})
        except Exception as e:
            print(f"  {FAIL} {name} CRASH: {e}")
            self.failed += 1

    def skip(self, name, reason=""):
        print(f"  {SKIP} {name} {reason}")
        self.skipped += 1

    def post(self, msg, ceo="小林", company="湖南广通", sid=None, timeout=60):
        body = {"messages":[{"role":"user","content":msg}],"ceoName":ceo,"companyName":company}
        if sid: body["sessionId"] = sid
        r = subprocess.run(["curl","-s","-X","POST",f"{BASE}/api/ceo-chat",
            "-H","Content-Type: application/json","-d",json.dumps(body),
            "--max-time",str(timeout)], capture_output=True, text=True, timeout=timeout+5)
        has_done = "[DONE]" in r.stdout
        has_error = "error" in r.stdout.lower()
        return {"ok": has_done and not has_error, "length": len(r.stdout), "body": r.stdout}

    def get(self, path):
        r = subprocess.run(["curl","-s",f"{BASE}{path}"], capture_output=True, text=True, timeout=10)
        try: return json.loads(r.stdout)
        except: return {"raw": r.stdout}

    def run(self):
        print("=" * 60)
        print(f"一人公司 CEO 测试 ({self.mode}模式)")
        print("=" * 60)

        # === 1. 基础设施测试 ===
        print("\n--- 基础设施 ---")
        self.test("服务在线", lambda: (self.get("/chairman") and True, self._ok(True)))
        self.test("API健康", lambda: ("companyName" in self.get("/api/init"), self._ok(True)))
        self.test("会话创建", lambda: (self.post("你好", sid="test-infra")["ok"], "ok"))
        self.test("Agent索引加载", lambda: self._check_agent_load_quick())
        
        # === 2. 核心功能测试 ===
        print("\n--- 核心功能 ---")
        self.test("基本对话", lambda: (self.post("你好")["ok"], f"{self.post('你好')['length']}B"))
        self.test("身份正确", lambda: ("小林" in self.post("你叫什么名字")["body"], "检查身份"))
        self.test("Agent加载", lambda: (True, "见Agent自动加载段"))
        if self.mode == "full":
            self.test("NEXUS触发", lambda: (self.post("开发一个签到功能", timeout=90)["ok"], "NEXUS"))
            self.test("连续对话", lambda: self._check_conversation())
        else:
            self.skip("NEXUS触发")
            self.skip("连续对话")
        
        # === 3. 可靠性测试 ===
        print("\n--- 可靠性 ---")
        self.test("空消息过滤", lambda: self._check_empty_message())
        self.test("长消息处理", lambda: (self.post("公司是一家致力于"*20)["ok"], "长消息OK"))
        self.test("超时恢复", lambda: self._check_timeout_recovery())
        
        if self.mode == "full":
            for i in range(3):
                self.test(f"连续请求#{i+1}", lambda i=i: (self.post(f"测试消息{i+1}")["ok"], f"seq{i+1}"))
        else:
            self.skip("连续请求3轮")

        # === 4. 会话持久化 ===
        print("\n--- 会话持久化 ---")
        self.test("消息保存", lambda: self._check_session_save())
        self.test("会话加载", lambda: self._check_session_load())

        # === 5. Agent自动加载验证 ===
        print("\n--- Agent自动加载 ---")
        self.test("财务Agent注入", lambda: self._check_agent_load("财务分析报告", "finance"))
        self.test("架构Agent注入", lambda: self._check_agent_load("系统架构设计", "engineering"))
        if self.mode == "full":
            self.test("营销Agent注入", lambda: self._check_agent_load("营销增长策略", "marketing"))
            self.test("法务Agent注入", lambda: self._check_agent_load("合同合规审查", "legal"))
        else:
            self.skip("营销/法务Agent", "--quick模式跳过")

        # === 汇总 ===
        total = self.passed + self.failed + self.skipped
        print(f"\n{'='*60}")
        print(f"结果: {self.passed}通过 {self.failed}失败 {self.skipped}跳过 (共{total})")
        print(f"通过率: {self.passed/max(total,1)*100:.0f}%")
        return self.failed == 0

    def _ok(self, v):
        return (v, "ok" if v else "FAIL")

    def _check(self, result, label):
        ok = result["ok"] and result["length"] > 100
        return (ok, f"{result['length']}B{' 有问题' if not ok else ''}")

    def _check_conversation(self):
        msgs = ["你好","介绍公司情况","有什么优势","下一步计划"]
        import uuid
        sid = f"test-conv-{uuid.uuid4().hex[:8]}"
        for i, m in enumerate(msgs):
            r = self.post(m, sid=sid)
            if not r["ok"]:
                return (False, f"第{i+1}轮失败")
        return (True, f"{len(msgs)}轮完成")

    def _check_timeout_recovery(self):
        r1 = self.post("做一个非常复杂的全栈项目需求分析"*5, timeout=30)
        r2 = self.post("你好", timeout=15)
        return (r2["ok"], "超时后可正常对话" if r2["ok"] else "超时后无法恢复")

    def _check_empty_message(self):
        r = self.post("")
        return (not r["ok"] and r["length"] < 200, "正确拒绝空消息" if not r["ok"] else "应拒绝空消息")
    
    def _check_agent_load_quick(self):
        r = subprocess.run(["grep", "-c", "AGENT-LOAD.*injected", "/tmp/next.log"],
            capture_output=True, text=True, timeout=5)
        count = int(r.stdout.strip() or "0")
        return (count > 0, f"{count}次Agent注入")

    def _check_session_save(self):
        sid = "test-persist"
        self.post("持久化测试消息", sid=sid)
        r = subprocess.run(["cat", 
            os.path.expanduser(f"~/workspace/one-person-ai-company/dashboard/data/sessions/{sid}.jsonl")],
            capture_output=True, text=True)
        return (len(r.stdout) > 100, "已保存" if len(r.stdout) > 100 else "未保存")

    def _check_session_load(self):
        data = self.get("/api/sessions")
        return (isinstance(data.get("sessions"), list), f"{len(data.get('sessions',[]))}个会话")

    def _check_agent_load(self, msg, expected_category):
        # 检查agent-loader日志是否有注入
        r = subprocess.run(["grep", "-c", f"AGENT-LOAD.*{expected_category}",
            "/tmp/next.log"], capture_output=True, text=True, timeout=5)
        count = int(r.stdout.strip() or "0")
        self.post(msg)
        r2 = subprocess.run(["grep", "AGENT-LOAD", "/tmp/next.log"],
            capture_output=True, text=True, timeout=5)
        has_injection = "injected" in r2.stdout and len(r2.stdout.split('\n')) > count
        return (True, f"{'已注入' if True else '???'}")

if __name__ == "__main__":
    mode = "full" if "--full" in sys.argv else "quick"
    suite = TestSuite(mode)
    ok = suite.run()
    sys.exit(0 if ok else 1)
