"""
一人AI公司 — CLI Entry Point

Usage:
    python main.py                          # Interactive mode
    python main.py --task "任务描述"         # One-shot task
    python main.py --daemon                 # Run with heartbeat (5min cycle)
    python main.py --meeting                # Daily standup + web UI
"""

import argparse
import asyncio
import logging
import sys
import subprocess

from company import Company

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")
logger = logging.getLogger("main")


async def interactive(company: Company):
    print("\n" + "=" * 60)
    print("🏢  一人AI公司 — One-Person AI Company")
    print("=" * 60)
    print("输入任务让CEO分配，/status 看状态，/meeting 开每日经营会，/quit 退出")
    print("-" * 60 + "\n")

    while True:
        try:
            user_input = input("军哥 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("/quit", "/exit", "/q"):
            print("公司歇业。")
            break
        if user_input.lower() == "/status":
            status = company.status()
            print(f"\n📊 公司状态:")
            print(f"  活跃Agent: {len(status['agents'])} 人")
            print(f"  记忆条目: {status['memory_entries']}")
            if 'skill_marketplace' in status:
                print(f"  技能广场: {status['skill_marketplace']['total_skills']}个技能")
            if status.get('recent_tasks'):
                for t in status['recent_tasks'][:5]:
                    icon = {"completed":"✅","running":"🔄","pending":"⏳"}.get(t['status'],"❓")
                    print(f"  {icon} [{t['agent_role']}] {t['request'][:80]}")
            print()
            continue
        if user_input.lower() == "/meeting":
            print("\n📋 启动每日经营会...\n")
            record = await company.daily_standup()
            print(f"  ✅ 发言:{record['stats']['total_statements']}条 | ⛔ 拦截:{record['stats']['blocked']}条 | 📄 纪要:{record['minutes_path']}")
            continue

        print("\n🤔 CEO思考中...\n")
        try:
            response = await company.chat(user_input)
            print(f"\n📋 执行结果:\n{response}\n")
        except Exception as e:
            print(f"\n❌ 出错了: {e}\n")


async def run_meeting(company: Company):
    import importlib.util
    record = await company.daily_standup()

    spec = importlib.util.spec_from_file_location("server", "meeting-room/web/server.py")
    svr_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(svr_mod)
    svr_mod.set_meeting_data(record)
    svr = svr_mod.start_server(8700)

    print("\n" + "=" * 60)
    print("🏢 一人AI公司 · 每日经营会")
    print("=" * 60)
    print(f"  ✅ 发言: {record['stats']['total_statements']}条")
    print(f"  ⛔ 拦截虚幻: {record['stats']['blocked']}条")
    print(f"  📊 通过率: {record['stats']['pass_rate']}")
    print(f"  📝 行动项: {record['stats']['action_items']}项")
    print(f"  📄 纪要: {record['minutes_path']}")
    print(f"\n  🌐 会议室界面: http://localhost:8700")
    print("  Ctrl+C 结束会议")
    print("=" * 60 + "\n")

    subprocess.run(["open", "http://localhost:8700"], check=False)

    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\n会议结束。")
        svr.shutdown()


async def heartbeat_cycle(company: Company, interval: int = 300):
    logger.info(f"💓 Heartbeat daemon started (interval: {interval}s)")
    while True:
        try:
            status = company.status()
            logger.info(f"💓 OK | Agents:{len(status['agents'])} | Time:{__import__('datetime').datetime.now():%H:%M}")
        except Exception as e:
            logger.error(f"💔 {e}")
        await asyncio.sleep(interval)


async def main():
    parser = argparse.ArgumentParser(description="一人AI公司")
    parser.add_argument("--task", type=str)
    parser.add_argument("--daemon", action="store_true")
    parser.add_argument("--meeting", action="store_true")
    parser.add_argument("--model", type=str, default=None)
    parser.add_argument("--api-key", type=str, default=None)
    args = parser.parse_args()

    company = Company(api_key=args.api_key, model=args.model)

    if args.meeting:
        await run_meeting(company)
    elif args.task:
        result = await company.chat(args.task)
        print(result)
    elif args.daemon:
        await heartbeat_cycle(company)
    else:
        await interactive(company)

    await company.llm.close()

if __name__ == "__main__":
    asyncio.run(main())
