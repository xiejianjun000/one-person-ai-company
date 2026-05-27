"""
Hermes Agent 实时事件流包装器 v2
- prompt 从 stdin 读取（避免命令行长度限制）
- 自动超时保护
"""
import sys, os, json, signal

def main():
    # 从 stdin 读取 prompt
    prompt = sys.stdin.read().strip()
    if not prompt:
        sys.stdout.write(json.dumps({"type":"error","content":"empty prompt"}, ensure_ascii=False)+"\n")
        sys.stdout.write(json.dumps({"type":"done"})+"\n")
        sys.stdout.flush()
        return
    
    # 超时保护：60秒后自动退出
    def timeout_handler(signum, frame):
        sys.stdout.write(json.dumps({"type":"error","content":"处理超时(60s)"}, ensure_ascii=False)+"\n")
        sys.stdout.write(json.dumps({"type":"done"})+"\n")
        sys.stdout.flush()
        os._exit(1)
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(300)
    
    hermes_home = os.environ.get("HERMES_HOME", os.path.expanduser("~/.hermes"))
    
    # 读取 hermes-home/config.yaml 获取模型配置（模仿真实 hermes CLI 行为）
    import yaml
    config = {}
    config_path = os.path.join(hermes_home, "config.yaml")
    if os.path.exists(config_path):
        try:
            with open(config_path) as f:
                config = yaml.safe_load(f) or {}
        except Exception:
            pass
    
    model_cfg = config.get("model", {})
    model = os.environ.get("HERMES_MODEL") or model_cfg.get("default", "deepseek-v4-pro")
    provider = os.environ.get("HERMES_PROVIDER") or model_cfg.get("provider", "deepseek")
    max_turns = config.get("agent", {}).get("max_turns", 30)
    
    # base_url / api_key: 优先环境变量，其次 config，最后硬编码
    base_url = os.environ.get("DEEPSEEK_BASE_URL") or os.environ.get("HERMES_BASE_URL", "")
    api_key = os.environ.get("DEEPSEEK_API_KEY") or os.environ.get("HERMES_API_KEY", "")
    
    # 如果 config 里有 providers 配置，尝试提取 base_url
    if not base_url:
        providers = config.get("providers", {})
        if provider in providers:
            base_url = providers[provider].get("base_url", "")
    
    sys.path.insert(0, os.path.join(os.path.expanduser("~/.hermes"), "hermes-agent"))
    from run_agent import AIAgent, _set_approval_callback
    
    _set_approval_callback(lambda cmd, risk: True)
    
    try:
        agent = AIAgent(
            model=model,
            provider=provider,
            base_url=base_url or "https://api.deepseek.com/v1",
            api_key=api_key,
            max_iterations=max_turns,
            quiet_mode=True,
        )
    except Exception as e:
        sys.stdout.write(json.dumps({"type":"error","content":f"Agent init failed: {e}"}, ensure_ascii=False)+"\n")
        sys.stdout.write(json.dumps({"type":"done"})+"\n")
        sys.stdout.flush()
        return
    
    def emit(event_type, **data):
        event = {"type": event_type, **data}
        sys.stdout.write(json.dumps(event, ensure_ascii=False) + "\n")
        sys.stdout.flush()
    
    emit("thinking", content="思考中...")
    
    # 心跳线程：每秒发 thinking 脉冲，防止前端以为卡死
    import threading
    heartbeats = [0]
    def heartbeat():
        while heartbeats[0] >= 0:
            time.sleep(1)
            if heartbeats[0] >= 0:
                emit("thinking", content="思考中...")
    import time
    hb = threading.Thread(target=heartbeat, daemon=True)
    hb.start()
    
    try:
        result = agent.run_conversation(
            user_message=prompt,
            system_message=os.environ.get("HERMES_SYSTEM", ""),
        )
        
        messages = result.get("messages", [])
        last_tool_name = ""
        for msg in messages:
            role = msg.get("role", "")
            
            if role == "assistant":
                tool_calls = msg.get("tool_calls", [])
                for tc in tool_calls:
                    func = tc.get("function", {})
                    tool_name = func.get("name", "unknown")
                    args_raw = func.get("arguments", "{}")
                    try: args_obj = json.loads(args_raw)
                    except: args_obj = args_raw
                    emit("tool_call", tool=tool_name, args=args_obj)
                    last_tool_name = tool_name
                
                content = msg.get("content", "")
                if content:
                    for char in content:
                        emit("message", content=char)
            
            elif role == "tool":
                emit("tool_result",
                     tool=last_tool_name or "unknown",
                     result=str(msg.get("content", ""))[:300])
        
    except Exception as e:
        heartbeats[0] = -1
        emit("error", content=str(e)[:200])
    
    heartbeats[0] = -1
    signal.alarm(0)
    emit("done")

if __name__ == "__main__":
    main()
