"""
ToolCallAgent — ReAct agent with tool-calling capability.
Adapted from OpenManus app/agent/toolcall.py
"""

import json
import logging

from core.agent.base import BaseAgent, Message, Memory, AgentState
from core.llm.client import LLMClient, ToolCall
from core.tool.base import ToolCollection

logger = logging.getLogger(__name__)

# Default prompts
SYSTEM_PROMPT = """You are {name}, {description}.
You work at a one-person AI company. Be efficient, professional, and deliver results.

You have access to various tools. Use them strategically to accomplish your tasks.
When you've completed the task successfully, provide a clear summary of what you achieved."""

NEXT_STEP_PROMPT = """Based on the current progress, what should I do next?
If the user's request has been FULLY satisfied, respond with just "TASK_COMPLETE" and a brief summary.
If you need to use tools to complete the task, call them now.
DO NOT start unrelated investigations or read random files."""


class ToolCallAgent(BaseAgent):
    """Agent that can call tools to accomplish tasks."""

    name: str = "toolcall"
    description: str = "a tool-calling agent"
    system_prompt: str = SYSTEM_PROMPT
    next_step_prompt: str = NEXT_STEP_PROMPT

    def __init__(self, llm: LLMClient = None, tools: ToolCollection = None):
        super().__init__()
        self.llm = llm or LLMClient()
        self.available_tools = tools or ToolCollection()

        # Format prompts
        self.system_prompt = self.system_prompt.format(
            name=self.name, description=self.description
        )

    async def think(self) -> bool:
        """Call LLM to decide next action."""
        if self.next_step_prompt and self.state == AgentState.RUNNING:
            self.memory.add_message(Message.user_message(self.next_step_prompt))

        try:
            response = await self.llm.ask_tool(
                messages=self.memory.to_dicts(),
                system_msgs=[Message.system_message(self.system_prompt).to_dict()],
                tools=self.available_tools.to_params(),
                tool_choice="auto",
            )
        except Exception as e:
            logger.error(f"LLM error: {e}")
            self.memory.add_message(Message.assistant_message(f"Error: {e}"))
            return False

        content = response.content

        # Build tool calls
        tool_calls_dicts = []
        for tc in response.tool_calls:
            tool_calls_dicts.append({
                "id": tc.id,
                "type": "function",
                "function": {"name": tc.function_name, "arguments": json.dumps(tc.arguments)},
            })

        logger.info(f"🤔 {self.name} thinks: {content[:200]}")
        if tool_calls_dicts:
            logger.info(f"🔧 {self.name} calls: {[tc.function_name for tc in response.tool_calls]}")

        # Detect TASK_COMPLETE signal
        if "TASK_COMPLETE" in (content or "").upper() and not tool_calls_dicts:
            logger.info(f"✅ {self.name} declares task complete")
            self.state = AgentState.FINISHED
            self.memory.add_message(Message.assistant_message(content))
            return False

        # Add assistant message with tool calls
        assistant_msg = Message.from_tool_calls(
            content=content,
            tool_calls=tool_calls_dicts,
        ) if tool_calls_dicts else Message.assistant_message(content)
        self.memory.add_message(assistant_msg)

        return bool(content or tool_calls_dicts)

    async def act(self) -> str:
        """Execute tool calls."""
        last_msg = self.memory.last_message
        if not last_msg or not last_msg.tool_calls:
            return last_msg.content if last_msg else "No action to take"

        results = []
        for tc in last_msg.tool_calls:
            func = tc["function"]
            name = func["name"]
            try:
                args = json.loads(func["arguments"]) if isinstance(func["arguments"], str) else func["arguments"]
            except json.JSONDecodeError:
                args = {}

            logger.info(f"⚡ {self.name} executes: {name}")
            result = await self.available_tools.execute(name=name, tool_input=args)

            # Truncate if needed
            if len(result) > 10000:
                result = result[:10000] + "\n...(truncated)"

            logger.info(f"✅ {name} result: {result[:200]}")

            tool_msg = Message.tool_message(
                content=result,
                tool_call_id=tc["id"],
                name=name,
            )
            self.memory.add_message(tool_msg)
            results.append(result)

        return "\n".join(results)

    async def run(self, request: str) -> str:
        """Run agent with system prompt injection."""
        # Clear memory from previous runs
        self.memory = Memory()
        self.state = AgentState.RUNNING
        self.current_step = 0

        # Add user request
        self.memory.add_message(Message.user_message(request))

        results = []
        while self.current_step < self.max_steps and self.state == AgentState.RUNNING:
            self.current_step += 1
            should_act = await self.think()
            if not should_act:
                break
            action_result = await self.act()
            results.append(action_result)

        # Return the final assistant message (summary), not just tool outputs
        last_msg = self.memory.last_message
        if last_msg and last_msg.role == "assistant" and last_msg.content:
            # Strip TASK_COMPLETE marker
            content = last_msg.content
            if "TASK_COMPLETE" in content.upper():
                content = content.replace("TASK_COMPLETE", "").replace("TASK_COMPLETE".lower(), "").strip()
                content = content.lstrip(":：-— \n\t")
            return content
        return "\n".join(results) if results else "Task completed."
