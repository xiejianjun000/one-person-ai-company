#!/usr/bin/env python3
"""一人公司自我修复脚本 — CEO可自主调用"""

import subprocess, json, os, sys

HERMES_HOME = os.path.expanduser("~/workspace/one-person-ai-company/hermes-home")
DASHBOARD = os.path.expanduser("~/workspace/one-person-ai-company/dashboard")

def run(cmd, cwd=None):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd, timeout=30)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return False, "", str(e)

results = {}

# 1. 检查服务是否在线
ok, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://localhost:3000/chairman")
results["dashboard"] = out == "200"

# 2. 检查SOUL.md完整性
soul_path = os.path.join(HERMES_HOME, "SOUL.md")
if os.path.exists(soul_path):
    with open(soul_path) as f:
        soul = f.read()
    results["soul_has_nexus"] = "NEXUS" in soul
    results["soul_has_identity"] = "你不是军哥" not in soul and "CEO" in soul
else:
    results["soul_missing"] = True

# 3. 检查会话系统
sessions_index = os.path.join(DASHBOARD, "data", "sessions", "index.json")
results["sessions_ok"] = os.path.exists(sessions_index)

# 4. 检查API可用性
ok, out, err = run("curl -s http://localhost:3000/api/init")
try:
    state = json.loads(out)
    results["api_ok"] = "companyName" in state
except:
    results["api_ok"] = False

# 5. 检查agent-state.json
state_path = os.path.join(DASHBOARD, "data", "agent-state.json")
if os.path.exists(state_path):
    with open(state_path) as f:
        state = json.load(f)
    results["company_set"] = state.get("companyName", "") not in ["", None]
    results["ceo_set"] = state.get("ceoName", "") not in ["", None]

# 6. 端口占用
ok, out, err = run("lsof -ti :3000")
results["port_3000"] = bool(out.strip())

# 输出诊断报告
print("=" * 50)
print("一人公司 自我诊断报告")
print("=" * 50)
all_ok = True
for k, v in sorted(results.items()):
    icon = "✅" if v else "❌"
    if not v: all_ok = False
    print(f"  {icon} {k}: {v}")

print()
if all_ok:
    print("🎉 全部健康，无需修复")
else:
    print("🔧 发现问题，开始自动修复...")
    
    # 自动修复逻辑
    if not results.get("port_3000"):
        print("  → 启动Dashboard...")
        subprocess.Popen(
            ["npx", "next", "dev", "-p", "3000"],
            cwd=DASHBOARD,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        print("  ✅ Dashboard已启动")
    
    if not results.get("sessions_ok"):
        print("  → 修复会话索引...")
        os.makedirs(os.path.dirname(sessions_index), exist_ok=True)
        with open(sessions_index, 'w') as f:
            json.dump({"sessions":[],"active":""}, f)
        print("  ✅ 会话索引已重建")
    
    print("🔧 修复完成，请重新诊断验证")
