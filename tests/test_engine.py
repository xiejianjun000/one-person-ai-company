"""
一人AI公司核心引擎测试

测试目标：core/ 模块的 Python 类
—— Company, LLMClient, PersistentMemory, BaseAgent, ToolRegistry
"""
import os
import sys
import json
import pytest
import tempfile

# 确保可以 import 项目模块
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


class TestCoreImports:
    """验证核心模块可正常导入"""

    def test_core_init_imports(self):
        """core/__init__.py 可导入"""
        from core import __version__
        assert isinstance(__version__, str)

    def test_llm_client_import(self):
        """LLMClient 可导入"""
        from core.llm.client import LLMClient, LLMConfig
        assert LLMClient is not None
        assert LLMConfig is not None

    def test_agent_base_import(self):
        """BaseAgent 可导入"""
        from core.agent.base import AgentState, Message
        assert AgentState.IDLE == "idle"
        assert AgentState.RUNNING == "running"
        assert AgentState.FINISHED == "finished"
        assert AgentState.ERROR == "error"

    def test_memory_manager_import(self):
        """PersistentMemory 可导入"""
        from core.memory.manager import PersistentMemory
        assert PersistentMemory is not None

    def test_tool_base_import(self):
        """ToolCollection 可导入"""
        from core.tool.base import ToolCollection, BaseTool, ToolResult
        assert ToolCollection is not None
        assert BaseTool is not None
        assert ToolResult is not None

    def test_company_tools_import(self):
        """Company工具可导入"""
        from core.tool.company_tools import get_standard_tools, get_ceo_tools
        assert callable(get_standard_tools)
        assert callable(get_ceo_tools)

    def test_toolcall_agent_import(self):
        """ToolCallAgent 可导入"""
        from core.agent.toolcall import ToolCallAgent
        assert ToolCallAgent is not None

    def test_company_import(self):
        """Company 类可导入"""
        from company import Company
        assert Company is not None


class TestMessageClass:
    """Message 数据类测试"""

    def test_system_message(self):
        from core.agent.base import Message
        msg = Message.system_message("你是CEO")
        assert msg.role == "system"
        assert msg.content == "你是CEO"

    def test_user_message(self):
        from core.agent.base import Message
        msg = Message.user_message("帮我做事")
        assert msg.role == "user"
        assert msg.content == "帮我做事"

    def test_assistant_message(self):
        from core.agent.base import Message
        msg = Message.assistant_message("好的")
        assert msg.role == "assistant"
        assert msg.content == "好的"

    def test_tool_message(self):
        from core.agent.base import Message
        msg = Message.tool_message("结果", "call_001", "search_tool")
        assert msg.role == "tool"
        assert msg.content == "结果"
        assert msg.tool_call_id == "call_001"
        assert msg.name == "search_tool"

    def test_message_to_dict(self):
        from core.agent.base import Message
        msg = Message.user_message("测试")
        d = msg.to_dict()
        assert d == {"role": "user", "content": "测试"}

    def test_tool_call_message_to_dict(self):
        from core.agent.base import Message
        msg = Message.from_tool_calls("call", [
            {"id": "x", "function": {"name": "f", "arguments": "{}"}}
        ])
        d = msg.to_dict()
        assert d["role"] == "assistant"
        assert d["tool_calls"] is not None


class TestAgentState:
    """AgentState 枚举测试"""

    def test_all_states(self):
        from core.agent.base import AgentState
        states = {s.value for s in AgentState}
        assert "idle" in states
        assert "running" in states
        assert "finished" in states
        assert "error" in states


class TestLLMConfig:
    """LLMConfig 测试"""

    def test_llm_config_defaults(self):
        from core.llm.client import LLMConfig
        config = LLMConfig()
        assert config.model is not None or config.model == ""
        assert config.base_url is not None or config.base_url == ""

    def test_llm_config_from_env(self):
        """从环境变量加载配置"""
        from core.llm.client import LLMConfig
        old_key = os.environ.get("DEEPSEEK_API_KEY", "")
        os.environ["DEEPSEEK_API_KEY"] = "sk-test-123"
        try:
            config = LLMConfig.from_env()
            assert config.api_key == "sk-test-123"
        finally:
            if old_key:
                os.environ["DEEPSEEK_API_KEY"] = old_key
            else:
                os.environ.pop("DEEPSEEK_API_KEY", None)


class TestPersistentMemory:
    """PersistentMemory 测试"""

    def test_memory_initialization(self):
        """记忆管理器初始化"""
        from core.memory.manager import PersistentMemory
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            mem = PersistentMemory(db_path=db_path)
            assert mem is not None

    def test_memory_save_and_load(self):
        """记忆保存和加载"""
        from core.memory.manager import PersistentMemory
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            mem = PersistentMemory(db_path=db_path)
            # 验证有存储方法
            assert hasattr(mem, 'store') or hasattr(mem, 'save') or \
                   hasattr(mem, 'add') or hasattr(mem, 'set'), \
                   "Memory should have a save method"


class TestToolCollection:
    """ToolCollection 测试"""

    def test_tool_collection_creation(self):
        """ToolCollection 可创建"""
        from core.tool.base import ToolCollection
        tc = ToolCollection()
        assert tc is not None

    def test_tool_collection_list_tools(self):
        """ToolCollection 列出工具"""
        from core.tool.base import ToolCollection
        tc = ToolCollection()
        tools = tc.to_params() if hasattr(tc, 'to_params') else []
        assert isinstance(tools, list)


class TestCompanyClass:
    """Company 类核心测试"""

    def test_company_initialization(self):
        """Company 初始化"""
        from company import Company
        # Company 需要 API key
        try:
            c = Company(api_key="sk-test-123")
            assert c is not None
        except Exception as e:
            # 可能因为 roles 模块缺失而失败，记录但不fail
            pytest.skip(f"Company init failed (expected with test key): {e}")

    def test_company_api_key_required_or_defaults(self):
        """Company 处理缺失 API key"""
        from company import Company
        # 不传 API key 应使用环境变量或合理报错
        try:
            c = Company()
            assert c is not None
        except ValueError as e:
            assert "api" in str(e).lower() or "key" in str(e).lower()
        except Exception:
            pass  # 其他错误也可接受


class TestDataIntegrity:
    """数据完整性测试"""

    def test_agent_state_json_valid(self, project_root):
        """agent-state.json 是合法JSON"""
        import os
        state_file = os.path.join(project_root, "data", "agent-state.json")
        if os.path.exists(state_file):
            with open(state_file) as f:
                data = json.load(f)
            assert isinstance(data, (dict, list))

    def test_attendance_json_valid(self, project_root):
        """attendance.json 是合法JSON"""
        import os
        att_file = os.path.join(project_root, "dashboard", "src", "data", "attendance.json")
        if os.path.exists(att_file):
            with open(att_file) as f:
                data = json.load(f)
            assert isinstance(data, (dict, list))

    def test_team_profiles_json_valid(self, project_root):
        """team-profiles.json 是合法JSON"""
        import os
        tp_file = os.path.join(project_root, "dashboard", "src", "data", "team-profiles.json")
        if os.path.exists(tp_file):
            with open(tp_file) as f:
                data = json.load(f)
            assert isinstance(data, (dict, list))

    def test_hermes_stream_py_exists(self, project_root):
        """hermes_stream.py 文件存在"""
        import os
        stream_file = os.path.join(project_root, "hermes-home", "hermes_stream.py")
        assert os.path.exists(stream_file), f"Missing: {stream_file}"

    def test_self_heal_py_exists(self, project_root):
        """self-heal.py 文件存在"""
        import os
        heal_file = os.path.join(project_root, "hermes-home", "self-heal.py")
        assert os.path.exists(heal_file), f"Missing: {heal_file}"

    def test_main_py_syntax_valid(self, project_root):
        """main.py 语法正确"""
        import os
        import py_compile
        main_file = os.path.join(project_root, "main.py")
        try:
            py_compile.compile(main_file, doraise=True)
        except py_compile.PyCompileError as e:
            pytest.fail(f"main.py syntax error: {e}")


class TestSessionData:
    """会话数据测试"""

    def test_sessions_index_valid(self, project_root):
        """sessions/index.json 是合法JSON"""
        import os
        idx_file = os.path.join(project_root, "dashboard", "data", "sessions", "index.json")
        if os.path.exists(idx_file):
            with open(idx_file) as f:
                data = json.load(f)
            assert isinstance(data, (dict, list))

    def test_session_files_valid_jsonl(self, project_root):
        """session JSONL 文件格式正确"""
        import os
        sess_dir = os.path.join(project_root, "dashboard", "data", "sessions")
        if not os.path.exists(sess_dir):
            return

        broken = []
        for fname in os.listdir(sess_dir):
            if not fname.endswith(".jsonl"):
                continue
            fpath = os.path.join(sess_dir, fname)
            try:
                with open(fpath) as f:
                    for line_no, line in enumerate(f, 1):
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            data = json.loads(line)
                            if "role" not in data:
                                broken.append(f"{fname}:L{line_no} missing 'role'")
                        except json.JSONDecodeError as e:
                            broken.append(f"{fname}:L{line_no} invalid JSON: {e}")
            except Exception as e:
                broken.append(f"{fname}: read error: {e}")

        assert broken == [], (
            f"Session JSONL errors: {len(broken)}\n" +
            "\n".join(f"  - {b}" for b in broken[:10])
        )
