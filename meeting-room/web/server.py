"""
会议室 Web 服务器 — 轻量HTTP服务，渲染会议界面+提供数据API
"""

import json
import os
import asyncio
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

WEB_DIR = Path(__file__).parent

# 全局会议数据缓存
_meeting_cache = None


def set_meeting_data(data: dict):
    global _meeting_cache
    _meeting_cache = data


class MeetingHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_GET(self):
        if self.path == "/api/meeting":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            data = _meeting_cache or {"status": "waiting", "message": "会议尚未开始"}
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
        else:
            super().do_GET()

    def log_message(self, format, *args):
        pass  # 安静模式


def start_server(port: int = 8700):
    """启动会议室Web服务器"""
    server = HTTPServer(("0.0.0.0", port), MeetingHandler)
    print(f"🏢 会议室界面已启动: http://localhost:{port}")
    return server
