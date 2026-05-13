"""
Built-in productivity tools for AI company agents.

These give agents the real-world capabilities they need:
- Shell commands (DevOps, Developer)
- File operations (all roles)
- Web search (Research, Sales)
- Python execution (Data analysis)
"""

import asyncio
import json
import os
import subprocess
from pathlib import Path

from core.tool.base import BaseTool, ToolResult


class ShellTool(BaseTool):
    name = "shell"
    description = "Execute a shell command and return output. Use for: git, npm, pip, docker, file ops, builds, tests."
    parameters = {
        "type": "object",
        "properties": {
            "command": {"type": "string", "description": "Shell command to execute"},
            "workdir": {"type": "string", "description": "Working directory (optional)"},
        },
        "required": ["command"],
    }

    async def execute(self, command: str, workdir: str = None, **kwargs) -> str:
        try:
            cwd = workdir or os.getcwd()
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True,
                timeout=120, cwd=cwd
            )
            output = result.stdout
            if result.stderr:
                output += f"\n[stderr]:\n{result.stderr}"
            if result.returncode != 0:
                output += f"\n[exit code: {result.returncode}]"
            return output[:5000]
        except subprocess.TimeoutExpired:
            return "Error: command timed out (120s)"
        except Exception as e:
            return f"Error: {e}"


class FileReadTool(BaseTool):
    name = "file_read"
    description = "Read contents of a file. Use to inspect code, configs, logs, documents."
    parameters = {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Absolute file path"},
            "lines": {"type": "integer", "description": "Max lines to read (default: 100)"},
        },
        "required": ["path"],
    }

    async def execute(self, path: str, lines: int = 100, **kwargs) -> str:
        try:
            p = Path(path).expanduser()
            if not p.exists():
                return f"Error: file not found: {path}"
            content = p.read_text(encoding="utf-8", errors="replace")
            line_list = content.split("\n")
            if len(line_list) > lines:
                return "\n".join(line_list[:lines]) + f"\n... ({len(line_list) - lines} more lines)"
            return content
        except Exception as e:
            return f"Error: {e}"


class FileWriteTool(BaseTool):
    name = "file_write"
    description = "Write content to a file (overwrites). Use for creating code, configs, reports."
    parameters = {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Absolute file path"},
            "content": {"type": "string", "description": "Content to write"},
        },
        "required": ["path", "content"],
    }

    async def execute(self, path: str, content: str, **kwargs) -> str:
        try:
            p = Path(path).expanduser()
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            return f"Written {len(content)} chars to {path}"
        except Exception as e:
            return f"Error: {e}"


class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the web for information. Use for research, fact-checking, market analysis."
    parameters = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query"},
        },
        "required": ["query"],
    }

    async def execute(self, query: str, **kwargs) -> str:
        try:
            import urllib.request
            import urllib.parse
            url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
            req = urllib.request.Request(url, headers={"User-Agent": "OnePersonAICompany/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                html = resp.read().decode("utf-8", errors="replace")
            # Quick extract of result snippets
            import re
            snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', html, re.DOTALL)
            results = []
            for s in snippets[:5]:
                clean = re.sub(r'<[^>]+>', '', s).strip()
                if clean:
                    results.append(clean)
            return "\n\n".join(results) if results else "No results found"
        except Exception as e:
            return f"Search error: {e}"


class PythonExecTool(BaseTool):
    name = "python_exec"
    description = "Execute Python code and return output. Use for data analysis, calculations, automation."
    parameters = {
        "type": "object",
        "properties": {
            "code": {"type": "string", "description": "Python code to execute"},
        },
        "required": ["code"],
    }

    async def execute(self, code: str, **kwargs) -> str:
        try:
            result = subprocess.run(
                ["python3", "-c", code],
                capture_output=True, text=True, timeout=30
            )
            output = result.stdout
            if result.stderr:
                output += f"\n[stderr]:\n{result.stderr}"
            return output[:3000] or "(no output)"
        except subprocess.TimeoutExpired:
            return "Error: code timed out (30s)"
        except Exception as e:
            return f"Error: {e}"


class TaskAssignTool(BaseTool):
    name = "task_assign"
    description = "Assign a task to another AI agent in the company. Use when you need specialized help."
    parameters = {
        "type": "object",
        "properties": {
            "role": {
                "type": "string",
                "enum": ["developer", "qa", "devops", "sales", "support", "ceo"],
                "description": "Agent role to assign task to",
            },
            "task": {"type": "string", "description": "Task description for the agent"},
        },
        "required": ["role", "task"],
    }

    # This tool is special - handled by company orchestrator
    assigned_tasks: list = []

    async def execute(self, role: str, task: str, **kwargs) -> str:
        self.assigned_tasks.append({"role": role, "task": task})
        return f"Task assigned to {role}: {task[:200]}"


def get_standard_tools() -> list:
    """Returns the standard tool set for most agents."""
    return [
        ShellTool(),
        FileReadTool(),
        FileWriteTool(),
        WebSearchTool(),
        PythonExecTool(),
    ]


def get_ceo_tools() -> list:
    """CEO gets all tools plus task assignment."""
    return get_standard_tools() + [TaskAssignTool()]
