"""
Base Agent — ReAct pattern adapted from OpenManus

Think → Act → Observe → loop
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class AgentState(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    FINISHED = "finished"
    ERROR = "error"


@dataclass
class Message:
    role: str  # system / user / assistant / tool
    content: str = ""
    tool_calls: list = field(default_factory=list)
    tool_call_id: Optional[str] = None
    name: Optional[str] = None

    @classmethod
    def system_message(cls, content: str) -> "Message":
        return cls(role="system", content=content)

    @classmethod
    def user_message(cls, content: str) -> "Message":
        return cls(role="user", content=content)

    @classmethod
    def assistant_message(cls, content: str) -> "Message":
        return cls(role="assistant", content=content)

    @classmethod
    def tool_message(cls, content: str, tool_call_id: str, name: str) -> "Message":
        return cls(role="tool", content=content, tool_call_id=tool_call_id, name=name)

    @classmethod
    def from_tool_calls(cls, content: str, tool_calls: list) -> "Message":
        return cls(role="assistant", content=content, tool_calls=tool_calls)

    def to_dict(self) -> dict:
        d = {"role": self.role}
        if self.content:
            d["content"] = self.content
        if self.tool_calls:
            d["tool_calls"] = self.tool_calls
        if self.tool_call_id:
            d["tool_call_id"] = self.tool_call_id
        if self.name:
            d["name"] = self.name
        return d


@dataclass
class Memory:
    messages: list[Message] = field(default_factory=list)

    def add_message(self, msg: Message):
        self.messages.append(msg)

    def add_messages(self, msgs: list[Message]):
        self.messages.extend(msgs)

    def to_dicts(self) -> list[dict]:
        return [m.to_dict() for m in self.messages]

    @property
    def last_message(self) -> Optional[Message]:
        return self.messages[-1] if self.messages else None


class BaseAgent(ABC):
    """ReAct agent base class."""

    name: str = "base"
    description: str = "A base agent"

    def __init__(self):
        self.state = AgentState.IDLE
        self.memory = Memory()
        self.max_steps: int = 30
        self.current_step: int = 0

    @abstractmethod
    async def think(self) -> bool:
        """Think about what to do next. Returns True if there's action to take."""

    @abstractmethod
    async def act(self) -> str:
        """Execute the decided action. Returns observation."""

    async def step(self) -> str:
        """One think→act cycle."""
        should_act = await self.think()
        if not should_act:
            return "No action needed"
        return await self.act()

    async def run(self, request: str) -> str:
        """Run the agent loop: think→act→observe until done."""
        self.state = AgentState.RUNNING
        self.current_step = 0

        # Add user request
        self.memory.add_message(Message.user_message(request))

        results = []
        while self.current_step < self.max_steps and self.state == AgentState.RUNNING:
            self.current_step += 1
            step_result = await self.step()
            results.append(step_result)
        return "\n".join(results)
