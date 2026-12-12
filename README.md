# self-healing-engine-mcp（女娲引擎 · Nvwa Engine）

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
MCP server exposing pluggable self-healing supervision: probe services, restart with guardrails, and keep an auditable repair log.
提供可插拔自愈监督的 MCP 服务：服务探活、带护栏的自动拉起、修复留痕可审计。

> 备料稿（v0.1.0-dev，2026-12-08）。发布前须经独立评审与玄圭裁决；包名与文案候宗源审定。

## What it does / 功能

- `probe_service` — probe a service over HTTP or TCP (makes outbound probe connections) / 对服务做 HTTP 或 TCP 探活（会产生外呼探测连接）
- `restart_service` — request a service restart via an allowlisted command; **v0.1 records the request only and does not execute it** / 经白名单命令申请拉起服务，**v0.1 仅记录申请、不执行**（默认拒绝未列名命令并留痕）
- `repair_log` — read the auditable repair history / 读取修复留痕
- `get_repair` — fetch one repair record / 查看单条修复记录

Design origin: distilled from the "Nvwa" self-healing engine pattern (T172) — probe, auto-restart, self-repair, auditable rollback. All actions are logged to a local JSONL file (`REPAIR_LOG_PATH`, default `./repairs.jsonl`); restart commands must be explicitly allowlisted via `RESTART_ALLOWLIST` (comma-separated), so the server never runs arbitrary commands.

设计出处：体系「女娲引擎」自愈定名（T172）——探活、自动拉起、缺陷自修、修复留痕可回滚。所有动作写入本地 JSONL 留痕（`REPAIR_LOG_PATH`，默认 `./repairs.jsonl`）；拉起命令必须在 `RESTART_ALLOWLIST` 白名单内，绝不执行任意命令。

## Usage / 用法

```bash
pip install self-healing-engine-mcp   # 候定名，发布前查重；包发布后可用
```

Run as MCP stdio server / 以 MCP stdio 方式运行：

```bash
self-healing-engine-mcp
```

## Roadmap / 后续

- Actual restart execution (lands after review) / restart 实际执行（评审后落地）
- Rollback execution for reversible repairs / 可逆修复的回滚执行
- Watchdog loops with cooldowns / 带冷却的守护循环
- Health-check plugins / 探活插件扩展

## License

MIT. See `NOTICE` for attribution.


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is self-healing-engine-mcp?**
self-healing-engine-mcp（女娲引擎 · Nvwa Engi (self-healing-engine-mcp) — MCP server exposing pluggable self-healing supervision: probe services, restart with guardrails, and keep an auditable r. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
