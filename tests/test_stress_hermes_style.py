#!/usr/bin/env python3
"""
Hermes风格压力测试 — 一人AI公司项目
参照 Hermes Agent tests/stress/ + run_interrupt_test.py
测试: 并发/连续请求/中断恢复/日志监控
"""
import subprocess, json, threading, time, sys, os

BASE = "http://localhost:3000"
PASS, FAIL = "✅", "❌"

class StressTest:
    def __init__(self):
        self.total = 0
        self.passed = 0
        self.failed = 0
        self.baseline_errors = 0

    def count_current_errors(self):
        """获取当前日志中Error数量作为基线"""
        try:
            r = subprocess.run(["grep", "-c", "Error", "/tmp/next.log"],
                capture_output=True, text=True, timeout=3)
            return int(r.stdout.strip() or "0")
        except:
            return 0

    def check_new_errors(self, label):
        """检查是否有新Error产生"""
        current = self.count_current_errors()
        new = current - self.baseline_errors
        if new > 0:
            print(f"  ⚠️  {label}: 新增 {new} 个Error")
            # 显示最新Error
            r = subprocess.run(["grep", "Error", "/tmp/next.log"],
                capture_output=True, text=True, timeout=3)
            lines = r.stdout.strip().split("\n")
            for line in lines[-min(3, len(lines)):]:
                print(f"      {line[-120:]}")
        return new

    def test_concurrent(self, n=5):
        """并发请求测试 — 模拟n个CEO同时提问"""
        print(f"\n{'='*60}")
        print(f"🔴 压力测试 #1: {n}路并发CEO请求")
        print(f"{'='*60}")
        
        results = {"ok": 0, "fail": 0, "times": []}
        lock = threading.Lock()
        
        def send(msg, idx):
            body = json.dumps({
                "messages": [{"role": "user", "content": msg}],
                "ceoName": "小林",
                "companyName": "湖南广通",
                "sessionId": f"stress-conc-{idx}"
            })
            start = time.time()
            try:
                r = subprocess.run(["curl", "-s", "-X", "POST",
                    f"{BASE}/api/ceo-chat",
                    "-H", "Content-Type: application/json",
                    "-d", body,
                    "--max-time", "90"],
                    capture_output=True, text=True, timeout=95)
                elapsed = time.time() - start
                ok = "[DONE]" in r.stdout and "error" not in r.stdout.lower()
                with lock:
                    if ok:
                        results["ok"] += 1
                    else:
                        results["fail"] += 1
                    results["times"].append(elapsed)
                    print(f"  {PASS if ok else FAIL} 并发#{idx} {elapsed:.1f}s {len(r.stdout)}B")
            except Exception as e:
                with lock:
                    results["fail"] += 1
                    print(f"  {FAIL} 并发#{idx} CRASH: {str(e)[:80]}")
        
        threads = []
        for i in range(n):
            t = threading.Thread(target=send, args=(f"并发测试消息{i+1}：请简要介绍公司的核心业务和竞争优势", i))
            threads.append(t)
            t.start()
        for t in threads:
            t.join()
        
        errors = self.check_new_errors("并发后")
        ok = results["fail"] == 0
        self.total += 1
        if ok: self.passed += 1
        else: self.failed += 1
        
        print(f"\n  并发{n}路: {results['ok']}通过 {results['fail']}失败")
        if results["times"]:
            print(f"  耗时: min={min(results['times']):.1f}s max={max(results['times']):.1f}s avg={sum(results['times'])/len(results['times']):.1f}s")
        return ok

    def test_sequential_20(self):
        """连续20轮请求 — 稳定性测试"""
        print(f"\n{'='*60}")
        print(f"🔴 压力测试 #2: 连续20轮请求")
        print(f"{'='*60}")
        
        ok_count = 0
        times = []
        
        for i in range(20):
            msg = f"第{i+1}轮测试消息：公司目前的业务进展如何"
            body = json.dumps({
                "messages": [{"role": "user", "content": msg}],
                "ceoName": "小林",
                "companyName": "湖南广通",
                "sessionId": "stress-seq"
            })
            start = time.time()
            try:
                r = subprocess.run(["curl", "-s", "-X", "POST",
                    f"{BASE}/api/ceo-chat",
                    "-H", "Content-Type: application/json",
                    "-d", body,
                    "--max-time", "60"],
                    capture_output=True, text=True, timeout=65)
                elapsed = time.time() - start
                ok = "[DONE]" in r.stdout
                if ok:
                    ok_count += 1
                    times.append(elapsed)
                status = PASS if ok else FAIL
                print(f"  {status} 轮次#{i+1:2d} {elapsed:.1f}s {len(r.stdout)}B")
                if not ok:
                    print(f"      响应尾: {r.stdout[-200:]}")
            except Exception as e:
                print(f"  {FAIL} 轮次#{i+1:2d} CRASH: {str(e)[:80]}")
            
            if i < 19:
                time.sleep(0.5)
        
        errors = self.check_new_errors("连续20轮后")
        
        self.total += 1
        if ok_count >= 19:
            self.passed += 1
            ok = True
        else:
            self.failed += 1
            ok = False
        
        print(f"\n  连续20轮: {ok_count}/20 通过")
        if times:
            print(f"  耗时: min={min(times):.1f}s max={max(times):.1f}s avg={sum(times)/len(times):.1f}s")
        return ok

    def test_interrupt_recovery(self):
        """中断恢复测试 — 长请求执行中发短请求，验证不阻塞"""
        print(f"\n{'='*60}")
        print(f"🔴 压力测试 #3: 中断恢复测试")
        print(f"{'='*60}")
        
        # 长消息
        long_msg = "公司是一家致力于为中小企业和创业者提供全方位一站式数字化转型解决方案的高科技企业，业务涵盖云计算、大数据、人工智能、物联网等多个前沿技术领域" * 5
        body_long = json.dumps({
            "messages": [{"role": "user", "content": long_msg}],
            "ceoName": "小林",
            "companyName": "湖南广通",
            "sessionId": "stress-interrupt-long"
        })
        body_short = json.dumps({
            "messages": [{"role": "user", "content": "你好，请确认你在工作"}],
            "ceoName": "小林",
            "companyName": "湖南广通",
            "sessionId": "stress-interrupt-short"
        })
        
        # 发长请求(后台不等待) + 等1s后发短请求
        start = time.time()
        p_long = subprocess.Popen(
            ["curl", "-s", "-X", "POST", f"{BASE}/api/ceo-chat",
             "-H", "Content-Type: application/json", "-d", body_long,
             "--max-time", "30", "-o", "/dev/null"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        time.sleep(0.5)  # 让长请求先到达服务器
        
        # 发短请求，验证不被阻塞
        try:
            r = subprocess.run(["curl", "-s", "-X", "POST",
                f"{BASE}/api/ceo-chat",
                "-H", "Content-Type: application/json",
                "-d", body_short,
                "--max-time", "45"],
                capture_output=True, text=True, timeout=50)
            elapsed = time.time() - start
            ok = "[DONE]" in r.stdout
            print(f"  {PASS if ok else FAIL} 长请求执行中 → 短请求 {'正常响应' if ok else '被阻塞'} ({elapsed:.1f}s) {len(r.stdout)}B")
            if not ok:
                print(f"      响应尾: {r.stdout[-300:]}")
        except Exception as e:
            ok = False
            print(f"  {FAIL} 短请求超时: {str(e)[:80]}")
        
        # 等长请求结束
        try:
            p_long.wait(timeout=10)
        except:
            p_long.kill()
        
        errors = self.check_new_errors("中断恢复后")
        
        self.total += 1
        if ok: self.passed += 1
        else: self.failed += 1
        
        return ok

    def test_session_persistence(self):
        """会话持久化压力测试 — 验证会话正确保存并可加载"""
        print(f"\n{'='*60}")
        print(f"🔴 压力测试 #4: 会话持久化")
        print(f"{'='*60}")
        
        sid = "stress-persist"
        msgs = [
            "我在做一个AI项目",
            "涉及碳排放监测",
            "需要技术选型建议",
            "预算大概50万",
        ]
        
        # 发送多轮对话
        for i, msg in enumerate(msgs):
            body = json.dumps({
                "messages": [{"role": "user", "content": msg}],
                "ceoName": "小林",
                "companyName": "湖南广通",
                "sessionId": sid
            })
            start = time.time()
            try:
                r = subprocess.run(["curl", "-s", "-X", "POST",
                    f"{BASE}/api/ceo-chat",
                    "-H", "Content-Type: application/json",
                    "-d", body, "--max-time", "60"],
                    capture_output=True, text=True, timeout=65)
                elapsed = time.time() - start
                ok = "[DONE]" in r.stdout
                print(f"  {PASS if ok else FAIL} 会话轮#{i+1} {elapsed:.1f}s")
            except Exception as e:
                print(f"  {FAIL} 会话轮#{i+1} CRASH: {str(e)[:80]}")
                ok = False
            
            if not ok:
                break
        
        # 验证会话文件
        session_file = os.path.expanduser(f"~/workspace/one-person-ai-company/dashboard/data/sessions/{sid}.jsonl")
        if os.path.exists(session_file):
            with open(session_file) as f:
                lines = f.readlines()
            print(f"  ✅ 会话文件: {len(lines)} 行 JSONL")
        else:
            print(f"  ❌ 会话文件不存在: {session_file}")
        
        # 通过API验证会话列表
        try:
            r = subprocess.run(["curl", "-s", f"{BASE}/api/sessions"],
                capture_output=True, text=True, timeout=10)
            data = json.loads(r.stdout)
            sessions = data.get("sessions", [])
            has_session = any(s.get("id") == sid for s in sessions)
            print(f"  {PASS if has_session else FAIL} API会话列表包含 {sid}: {has_session}")
            ok = has_session
        except:
            ok = False
            print(f"  {FAIL} API会话列表查询失败")
        
        errors = self.check_new_errors("会话持久化后")
        
        self.total += 1
        if ok: self.passed += 1
        else: self.failed += 1
        return ok

    def run_all(self):
        print("=" * 60)
        print("一人AI公司 — Hermes风格压力测试")
        print(f"服务: {BASE}")
        print("=" * 60)
        
        self.baseline_errors = self.count_current_errors()
        print(f"基线Error数: {self.baseline_errors}")
        
        # 快速预检
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
            f"{BASE}/chairman"], capture_output=True, text=True, timeout=5)
        if r.stdout.strip() != "200":
            print(f"{FAIL} 服务不可达 (HTTP {r.stdout.strip()})")
            return 1
        
        results = []
        results.append(("并发5路", self.test_concurrent(5)))
        results.append(("连续20轮", self.test_sequential_20()))
        results.append(("中断恢复", self.test_interrupt_recovery()))
        results.append(("会话持久化", self.test_session_persistence()))
        
        # 汇总
        print(f"\n{'='*60}")
        print(f"📊 压力测试汇总")
        print(f"{'='*60}")
        for name, ok in results:
            print(f"  {PASS if ok else FAIL} {name}")
        
        total_errors = self.count_current_errors() - self.baseline_errors
        print(f"\n  测试项: {self.passed}/{self.total} 通过")
        print(f"  新增Error: {total_errors}")
        
        if self.failed == 0 and total_errors == 0:
            print(f"\n  ✅ 压力测试全部通过！")
            return 0
        else:
            print(f"\n  ⚠️  有 {self.failed} 项失败 / {total_errors} 个新Error")
            return 1

if __name__ == "__main__":
    t = StressTest()
    sys.exit(t.run_all())
