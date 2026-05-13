"""
Tool abstracts — adapted from OpenManus app/tool/base.py
"""

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class ToolResult:
    output: Any = None
    error: Optional[str] = None

    def __str__(self):
        return f"Error: {self.error}" if self.error else str(self.output)


class BaseTool(ABC):
    name: str = ""
    description: str = ""
    parameters: dict = None

    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """Execute the tool."""

    def to_param(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }

    def success(self, data) -> ToolResult:
        if isinstance(data, str):
            return ToolResult(output=data)
        return ToolResult(output=json.dumps(data, ensure_ascii=False))

    def fail(self, msg: str) -> ToolResult:
        return ToolResult(error=msg)


class ToolCollection:
    def __init__(self, *tools: BaseTool):
        self.tools: list[BaseTool] = list(tools)
        self.tool_map: dict[str, BaseTool] = {t.name: t for t in tools}

    def add_tool(self, tool: BaseTool):
        self.tools.append(tool)
        self.tool_map[tool.name] = tool

    def add_tools(self, *tools: BaseTool):
        for t in tools:
            self.add_tool(t)

    def to_params(self) -> list[dict]:
        return [t.to_param() for t in self.tools]

    async def execute(self, name: str, tool_input: dict) -> str:
        tool = self.tool_map.get(name)
        if not tool:
            return f"Error: unknown tool '{name}'"
        try:
            result = await tool.execute(**tool_input)
            return str(result)
        except Exception as e:
            return f"Error executing '{name}': {e}"

    def __iter__(self):
        return iter(self.tools)

    def __len__(self):
        return len(self.tools)
