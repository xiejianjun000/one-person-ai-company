"""启动会议室Web服务 + 运行测试会议"""
import sys, os, json, threading, time, importlib.util, asyncio

BASE = os.path.dirname(os.path.abspath(__file__))

# 1. 动态加载引擎（meeting-room 目录有连字符，不能直接 import）
mr_engine_path = os.path.join(BASE, "meeting-room", "engine.py")
spec = importlib.util.spec_from_file_location("mr_engine", mr_engine_path)
mr_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr_mod)

# 2. 动态加载 Web 服务器
mr_web_path = os.path.join(BASE, "meeting-room", "web", "server.py")
spec2 = importlib.util.spec_from_file_location("mr_web", mr_web_path)
web_mod = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(web_mod)

# 3. 启动Web服务器
server = web_mod.start_server(8700)
t = threading.Thread(target=server.serve_forever, daemon=True)
t.start()
time.sleep(0.3)
print("✅ 会议室Web已启动: http://localhost:8700")

# 4. 初始化引擎（不带 company/kb，用 fallback）
engine = mr_mod.MeetingRoom()
print(f"🏢 {engine._company_name}")
print(f"📋 部门: {[d[1] for d in engine._dept_config]}")

# 5. 生成快照
snapshot = engine.get_company_snapshot()
print(f"\n📊 数据快照:")
for key, name, aid in engine._dept_config:
    d = snapshot.get("departments", {}).get(key, {})
    print(f"  {name}: 完成{d.get('completed_today',0)} / 待处理{d.get('pending',0)}")

# 6. 运行会议
record = asyncio.run(engine.run_standup())

# 7. 推送到 Web
web_mod.set_meeting_data({
    "status": "completed",
    "meeting_id": record["meeting_id"],
    "date": record["date"],
    "stats": record["stats"],
    "ceo_summary": record["ceo_summary"],
    "minutes_path": record["minutes_path"],
    "charts": record.get("charts", {}),
    "statements": record["statements"][:20],
    "blocked": record["blocked_statements"],
    "action_items": record["action_items"],
})

print(f"\n📋 会议完成!")
print(f"  发言: {record['stats']['total_statements']}条")
print(f"  拦截: {record['stats']['blocked']}条")
print(f"  通过率: {record['stats']['pass_rate']}")
print(f"  行动项: {record['stats']['action_items']}项")
print(f"  纪要: {record['minutes_path']}")
print(f"\n✅ 测试通过！查看界面: http://localhost:8700")
print(f"📡 API: curl http://localhost:8700/api/meeting")
