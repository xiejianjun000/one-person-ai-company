"""
LLM Client — OpenAI-compatible API (DeepSeek / MiniMax / etc.)

Adapted from OpenManus app/llm.py
"""

import json
import os
from dataclasses import dataclass, field
from typing import Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential


@dataclass
class LLMConfig:
    model: str = "deepseek-v4-pro"
    base_url: str = "https://api.deepseek.com/v1"
    api_key: str = ""
    max_tokens: int = 4096
    temperature: float = 0.0

    @classmethod
    def from_env(cls) -> "LLMConfig":
        return cls(
            model=os.getenv("OPAIC_MODEL", "deepseek-v4-pro"),
            base_url=os.getenv("OPAIC_BASE_URL", "https://api.deepseek.com/v1"),
            api_key=os.getenv("OPAIC_API_KEY", os.getenv("DEEPSEEK_API_KEY", "")),
        )


@dataclass
class ToolCall:
    id: str
    function_name: str
    arguments: dict


@dataclass
class LLMResponse:
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)


class LLMClient:
    """OpenAI-compatible LLM client with retry logic."""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig.from_env()
        self.client = httpx.AsyncClient(timeout=120.0)

    async def ask(
        self,
        messages: list[dict],
        system_msgs: Optional[list[dict]] = None,
        temperature: Optional[float] = None,
    ) -> str:
        """Simple chat completion without tools."""
        all_messages = (system_msgs or []) + messages
        response = await self._call_api(all_messages, temperature=temperature)
        return response.content

    async def ask_tool(
        self,
        messages: list[dict],
        system_msgs: Optional[list[dict]] = None,
        tools: list[dict] = None,
        tool_choice: str = "auto",
    ) -> LLMResponse:
        """Chat completion with tool calling."""
        all_messages = (system_msgs or []) + messages
        return await self._call_api(all_messages, tools=tools, tool_choice=tool_choice)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=30))
    async def _call_api(
        self,
        messages: list[dict],
        tools: list[dict] = None,
        tool_choice: str = None,
        temperature: Optional[float] = None,
    ) -> LLMResponse:
        url = f"{self.config.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": temperature if temperature is not None else self.config.temperature,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = tool_choice or "auto"

        resp = await self.client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()

        choice = data["choices"][0]
        msg = choice.get("message", {})
        content = msg.get("content", "") or ""

        tool_calls = []
        for tc in msg.get("tool_calls", []):
            func = tc.get("function", {})
            try:
                args = json.loads(func.get("arguments", "{}"))
            except json.JSONDecodeError:
                args = {}
            tool_calls.append(
                ToolCall(id=tc["id"], function_name=func.get("name", ""), arguments=args)
            )

        return LLMResponse(content=content, tool_calls=tool_calls)

    async def close(self):
        await self.client.aclose()
