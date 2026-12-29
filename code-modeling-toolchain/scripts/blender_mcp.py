# -*- coding: utf-8 -*-
"""MCP for Blender 命令行客户端（stdio JSON-RPC）。

给没有原生 MCP 客户端的宿主用：子进程启动 mcp-for-blender，通过它调用 Blender 里的工具。

用法：
  python blender_mcp.py tools                       # 列出工具
  python blender_mcp.py <tool> '<json 参数>'         # 调工具；参数含中文时建议用 @文件
  python blender_mcp.py <tool> @args.json           # 从 UTF-8 文件读参数
  python blender_mcp.py <tool> @args.json --imgdir ./out   # 返回的图片落盘到指定目录

环境变量：
  MCP_FOR_BLENDER_EXE  mcp-for-blender 可执行文件路径；不设时从 PATH 找，或用 uvx 启动
  BLENDER_PORT         端口，默认 9876

前置：Blender 里已启用 MCP for Blender 插件并在 9876 端口监听（3D 视图 N 面板 → Start Server）。
"""
import base64
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time

PORT = os.environ.get("BLENDER_PORT", "9876")


def resolve_cmd(port):
    exe = os.environ.get("MCP_FOR_BLENDER_EXE") or shutil.which("mcp-for-blender")
    if exe:
        return [exe, "--port", str(port)]
    uvx = shutil.which("uvx")
    if uvx:
        return [uvx, "mcp-for-blender", "--port", str(port)]
    raise SystemExit(
        "找不到 mcp-for-blender。先安装（例如 `uv tool install mcp-for-blender`），"
        "或用环境变量 MCP_FOR_BLENDER_EXE 指定可执行文件路径。"
    )


class BlenderMCP:
    def __init__(self, port=PORT, timeout=120):
        self.timeout = timeout
        err = os.path.join(tempfile.gettempdir(), "blender_mcp_stderr.log")
        self.errf = open(err, "wb")
        self.p = subprocess.Popen(
            resolve_cmd(port),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=self.errf,
        )
        self.q = queue.Queue()
        threading.Thread(target=self._reader, daemon=True).start()
        self._id = 0
        self.request(
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "blender-mcp-cli", "version": "1.0"},
            },
        )
        self.notify("notifications/initialized")

    def _reader(self):
        for line in self.p.stdout:
            self.q.put(line.decode("utf-8", "replace"))

    def _send(self, obj):
        self.p.stdin.write((json.dumps(obj) + "\n").encode("utf-8"))
        self.p.stdin.flush()

    def notify(self, method, params=None):
        m = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            m["params"] = params
        self._send(m)

    def request(self, method, params=None):
        self._id += 1
        mid = self._id
        self._send({"jsonrpc": "2.0", "id": mid, "method": method, "params": params or {}})
        end = time.time() + self.timeout
        while time.time() < end:
            try:
                line = self.q.get(timeout=0.5)
            except queue.Empty:
                continue
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except Exception:
                continue
            if msg.get("id") == mid:
                return msg
        raise TimeoutError("MCP 无响应: " + method)

    def close(self):
        try:
            self.p.terminate()
        except Exception:
            pass
        try:
            self.errf.close()
        except Exception:
            pass


def _load_args(raw):
    if raw.startswith("@"):
        with open(raw[1:], "r", encoding="utf-8-sig") as f:
            return json.load(f)
    return json.loads(raw) if raw.strip() else {}


def main():
    argv = sys.argv[1:]
    if not argv:
        print(__doc__)
        return
    imgdir = None
    if "--imgdir" in argv:
        i = argv.index("--imgdir")
        imgdir = argv[i + 1]
        del argv[i:i + 2]
    bl = BlenderMCP()
    try:
        if argv[0] == "tools":
            r = bl.request("tools/list")
            for t in r["result"]["tools"]:
                print(t["name"], "-", (t.get("description") or "").strip().split("\n")[0][:110])
            return
        name = argv[0]
        args = _load_args(argv[1]) if len(argv) > 1 else {}
        r = bl.request("tools/call", {"name": name, "arguments": args})
        if "error" in r:
            print("ERROR", json.dumps(r["error"], ensure_ascii=False))
            return
        res = r.get("result", {})
        print("isError:", res.get("isError"))
        for i, c in enumerate(res.get("content", [])):
            tp = c.get("type")
            if tp == "text":
                print(c.get("text", ""))
            elif tp == "image":
                imgdir = imgdir or tempfile.gettempdir()
                os.makedirs(imgdir, exist_ok=True)
                p = os.path.join(imgdir, "bl_mcp_%s_%d.png" % (time.strftime("%H%M%S"), i))
                with open(p, "wb") as f:
                    f.write(base64.b64decode(c.get("data", "")))
                print("[image saved]", p, c.get("mimeType"))
            else:
                print("[%s]" % tp, str(c)[:200])
    finally:
        bl.close()


if __name__ == "__main__":
    main()