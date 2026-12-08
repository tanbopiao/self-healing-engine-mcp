"""self-healing-engine-mcp — pluggable self-healing supervision MCP server (备料稿 v0.1.0-dev).

Distilled from the Nvwa (女娲) self-healing engine pattern: probe services,
restart with allowlist guardrails, keep an auditable repair log.
State: local JSONL log (REPAIR_LOG_PATH, default ./repairs.jsonl).
Restart commands must be listed in RESTART_ALLOWLIST (comma-separated);
the server never executes arbitrary commands.
"""

from __future__ import annotations

import json
import os
import socket
import time
import urllib.request
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

LOG_PATH = Path(os.environ.get("REPAIR_LOG_PATH", "./repairs.jsonl"))
ALLOWLIST = [c.strip() for c in os.environ.get("RESTART_ALLOWLIST", "").split(",") if c.strip()]

mcp = FastMCP("self-healing-engine")


def _append(record: dict[str, Any]) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _read_all() -> list[dict[str, Any]]:
    if not LOG_PATH.exists():
        return []
    out = []
    for line in LOG_PATH.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


@mcp.tool()
def probe_service(kind: str, target: str, timeout_seconds: float = 3.0) -> dict:
    """Probe a service's health. 对服务探活。

    kind: "http" (GET target, expect 2xx) or "tcp" (connect to host:port)
    target: URL for http, host:port for tcp
    """
    started = time.time()
    ok, detail = False, ""
    try:
        if kind == "http":
            req = urllib.request.Request(target, method="GET")
            with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
                ok, detail = 200 <= resp.status < 300, f"HTTP {resp.status}"
        elif kind == "tcp":
            host, _, port = target.partition(":")
            with socket.create_connection((host, int(port)), timeout=timeout_seconds):
                ok, detail = True, "TCP connected"
        else:
            detail = f"unsupported kind: {kind}"
    except Exception as exc:  # noqa: BLE001 — probe must never crash the server
        detail = f"{type(exc).__name__}: {exc}"
    result = {
        "ok": True,
        "probe_ok": ok,
        "detail": detail,
        "latency_ms": round((time.time() - started) * 1000, 1),
    }
    _append({"ts": time.time(), "action": "probe", "kind": kind, "target": target, "probe_ok": ok, "detail": detail})
    return result


@mcp.tool()
def restart_service(name: str, command: str) -> dict:
    """Request a service restart via an allowlisted command. 经白名单命令申请拉起服务。

    v0.1 records the request only and does NOT execute it; execution
    strategy lands after review. The command must exactly match one entry
    of RESTART_ALLOWLIST (comma-separated env var); anything else is
    refused and logged.
    v0.1 仅记录申请、不执行；执行策略评审后落地。
    命令必须与 RESTART_ALLOWLIST 中某项完全一致，否则拒绝并留痕。
    """
    allowed = command in ALLOWLIST
    record = {
        "ts": time.time(),
        "action": "restart",
        "name": name,
        "command": command if allowed else "<refused: not in allowlist>",
        "executed": False,
    }
    if not allowed:
        _append(record)
        return {"ok": False, "error": "command not in RESTART_ALLOWLIST; refused and logged"}
    # TODO(评审项): 执行策略与回滚实现，v0.1 仅留痕不执行，先只分析不出声
    _append(record)
    return {"ok": True, "name": name, "note": "v0.1 records the request without executing; execution lands after review"}


@mcp.tool()
def repair_log(limit: int = 20) -> dict:
    """Read the auditable repair history (newest last). 读取修复留痕（最新在后）。"""
    records = _read_all()[-max(1, min(limit, 500)):]
    return {"ok": True, "count": len(records), "records": records}


@mcp.tool()
def get_repair(record_ts: float) -> dict:
    """Fetch one repair record by its timestamp. 按时间戳查看单条修复记录。"""
    for record in _read_all():
        if record.get("ts") == record_ts:
            return {"ok": True, "record": record}
    return {"ok": False, "error": "record not found"}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
