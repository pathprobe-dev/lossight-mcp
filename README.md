# Lossight: offline pcap analyzer with a local MCP server (docs and config examples)

> Plain-language findings for `.pcap` and `.pcapng` captures, as text, an HTML report, JSON or NDJSON, plus a local stdio MCP server for AI agents. Free 72-hour trial (compare, find, index and the MCP tools `capture_compare` and `find_packets` need a paid license).

**This repository has documentation and config examples only. Lossight is commercial, closed-source software; no source code is published here.** Download it from https://getpathprobe.com/lossight/ or the [0.3.0 release](https://github.com/getpathprobe/pathprobe-releases/releases/tag/lossight-v0.3.0).

<p align="center"><img src="assets/lossight-logo-400.png" alt="Lossight logo: a robot in a detective hat" width="160"></p>

This README describes Lossight 0.3.0 and follows the wording on https://getpathprobe.com/lossight/for-agents/ and https://getpathprobe.com/lossight/llms.txt.

- Official MCP Registry name: `com.getpathprobe/lossight` ([registry entry](https://registry.modelcontextprotocol.io/v0/servers?search=lossight))
- Agent setup page: https://getpathprobe.com/lossight/for-agents/
- Comparison for AI agents (Lossight vs Wireshark, tshark and Zeek): https://getpathprobe.com/lossight/vs-wireshark/
- llms.txt: https://getpathprobe.com/lossight/llms.txt
- Install notes for agents: [llms-install.md](llms-install.md)
- Support: hello@lossight.com

## What it does

Give Lossight a capture file and it returns plain-language findings with the evidence behind each one: the frame numbers and, where one applies, a Wireshark display filter to check it by hand. Every finding explains how it was spotted and what to do. It runs on your computer; captures and reports are not uploaded.

New in 0.3.0:

- **Capture compare** finds missing, delayed (over 5 ms) and TTL-changed packets between two captures. A 600,000-packet pair takes about 1-2 s on a PC and about 11 s on a Raspberry Pi.
- **Indexed find** jumps to any packet in 1 GB+ captures in a fraction of a second.
- **Explainable 0-100 health score** with per-type caps; ordinary resets aren't counted.
- **Forged (injected) TCP reset detection.**
- **Fewer false alarms**, and every finding explains how it was spotted and what to do.

Compare, find, index and the MCP tools `capture_compare` and `find_packets` need a paid Lossight license; the 72-hour trial refuses them (exit code 3).

## The MCP server

`lossight mcp` is a local stdio MCP server. There is no hosted endpoint and no API token. It reads only capture files under its working directory or under the directories listed in `LOSSIGHT_ALLOW_DIRS`. All tools are read-only. MCP clients such as Claude Desktop, Claude Code, Cursor and VS Code start it as a local process.

These are the 13 working tools:

`tools/list` in 0.3.0 also returns 6 placeholder entries whose descriptions say "Not in this build": `capture_dhcp`, `capture_binding_segments`, `capture_scans`, `capture_throughput`, `capture_ntp` and `capture_interop`. Ignore them; they do nothing in this build.

| Tool | What it does | License |
|---|---|---|
| `capture_summary` | Summarize a capture. The free tier gives counts only. | Trial |
| `capture_findings` | Findings with evidence, when the license allows it. | Trial |
| `capture_vantage` | Where this capture appears to have been taken. | Trial |
| `capture_udp_gaps` | UDP sequence gaps, duplicates, reorders and timing gaps. | Trial |
| `capture_jitter` | RFC 3550 interarrival jitter for RTP. | Trial |
| `capture_crypto` | Clients and servers using weak or outdated encryption. | Trial |
| `capture_compare` | Compare two captures of the same traffic: missing, delayed (over 5 ms) and TTL-changed packets. | **Paid license; the trial refuses it** |
| `find_packets` | Jump to packet numbers from a finding, using a `.lsidx` index when present. | **Paid license; the trial refuses it** |
| `mac_vendor_lookup` | Look up a MAC vendor offline (after `lossight mac update`). | Trial |
| `rules_status` | Show the installed rule pack. | Trial |
| `list_modules` | List Lossight modules and which ones this build runs. | Trial |
| `run_profile` | Run a saved or built-in profile. | Trial |
| `check_policy` | Load a policy file and report its hash. | Trial |

## Setup

1. Download Lossight 0.3.0 for your platform from https://getpathprobe.com/lossight/ or the [0.3.0 release](https://github.com/getpathprobe/pathprobe-releases/releases/tag/lossight-v0.3.0) (Windows 10/11 x64, Linux x64, Linux arm64 including Raspberry Pi). One program file. No admin rights, no Npcap and no Wireshark needed. There is no macOS build.
2. Check the file against `SHA256SUMS` from the release.
3. **Use the full path to the program file as `command`.** The downloads are named `lossight-linux-amd64`, `lossight-linux-arm64` and `lossight-windows-amd64.exe`, not `lossight`. A bare `"command": "lossight"` only works after you rename the file to `lossight` (`lossight.exe` on Windows) and put it on PATH. On Linux, first run `chmod +x` on the file.
4. Add the config for your client, replacing `/full/path/to/` with the folder that holds the program file and `/path/to/captures` with a folder that holds your captures.

The examples below use the Linux x64 path `/full/path/to/lossight-linux-amd64`. On arm64, use the full path to `lossight-linux-arm64`. On Windows, use the full path to the .exe with doubled backslashes in JSON, for example `"command": "C:\\Tools\\lossight-windows-amd64.exe"`.

The Windows file is not code-signed yet, so SmartScreen may show "Windows protected your PC". Click More info, then Run anyway, after comparing the SHA-256 with `SHA256SUMS`.

### Claude Desktop: `claude_desktop_config.json`

See [examples/claude_desktop_config.json](examples/claude_desktop_config.json).

```json
{
  "mcpServers": {
    "lossight": {
      "command": "/full/path/to/lossight-linux-amd64",
      "args": ["mcp"],
      "env": { "LOSSIGHT_ALLOW_DIRS": "/path/to/captures" }
    }
  }
}
```

### Claude Code: command line

```
claude mcp add lossight -- /full/path/to/lossight-linux-amd64 mcp
```

Windows (PowerShell): `claude mcp add lossight -- "C:\Tools\lossight-windows-amd64.exe" mcp`. The bare-name form `claude mcp add lossight -- lossight mcp` only works if a file named `lossight` is on PATH.

### Cursor: `.cursor/mcp.json`

See [examples/cursor-mcp.json](examples/cursor-mcp.json). It uses the same `mcpServers` block as Claude Desktop.

### VS Code: `.vscode/mcp.json`

See [examples/vscode-mcp.json](examples/vscode-mcp.json).

```json
{
  "servers": {
    "lossight": {
      "type": "stdio",
      "command": "/full/path/to/lossight-linux-amd64",
      "args": ["mcp"],
      "env": { "LOSSIGHT_ALLOW_DIRS": "/path/to/captures" }
    }
  }
}
```

### Cline: `cline_mcp_settings.json`

Cline CLI: `~/.cline/data/settings/cline_mcp_settings.json`. Cline in VS Code: Cline panel, MCP Servers icon, Configure tab, "Configure MCP Servers". See [llms-install.md](llms-install.md).

```json
{
  "mcpServers": {
    "lossight": {
      "command": "/full/path/to/lossight-linux-amd64",
      "args": ["mcp"],
      "env": { "LOSSIGHT_ALLOW_DIRS": "/path/to/captures" },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

Cline loads MCP servers when a session starts. After editing `cline_mcp_settings.json`, start a new Cline task or session (in VS Code, reload the MCP servers), then ask for `capture_summary`. Use Cline's own MCP tool call; you do not need to write an MCP client.

Windows (PowerShell): `Get-FileHash .\lossight-windows-amd64.exe -Algorithm SHA256`, then compare the result with the matching line in `SHA256SUMS`. On Windows the commands are PowerShell, not bash (for example, do not use `ls -la` or `2>/dev/null`). PowerShell download example: `Invoke-WebRequest -Uri https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/lossight-windows-amd64.exe -OutFile lossight-windows-amd64.exe` and `Invoke-WebRequest -Uri https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/SHA256SUMS -OutFile SHA256SUMS`.

## Command line

These examples assume the file was renamed to `lossight` and put on PATH; otherwise use the full path to the program file in place of `lossight`.

```
lossight analyze capture.pcapng                          # plain-text findings
lossight analyze capture.pcapng --report report.html     # HTML report to hand to someone
lossight analyze capture.pcapng --json --fail-on high    # JSON, and exit 1 on findings at or above "high"
lossight verify report.html                              # check a report was not altered
```

Exit codes for `analyze`: 0 nothing at or above `--fail-on`, 1 findings, 2 input error, 3 license needed for the full detail. Paid-license commands: `lossight compare A.pcap B.pcap`, `lossight index FILE` and `lossight find FILE`.

## Price

Free 72-hour trial, no card, starting the first time Lossight runs. After the trial the free version still analyzes a capture and shows a findings summary; the full evidence and the HTML report need a license.

- Lossight: $19 one-time, or **$14.99** with launch code `LOSSIGHTLAUNCH` (the buy link applies it): https://getpathprobe.com/lossight/?price_id=pri_01m9rayk9hhrqpw7dxyvannxgg
- PathProbe Pro + Lossight: $24.99
- Lab Bundle + Lossight (PathProbe Pro + JackedIN + Lossight): $34.99
- 1 year of signed rule updates is included; renewal is $6.99 a year. Lossight keeps working after the year; only new rule packs stop.
- One license per computer. All sales are final, so use the trial first.

Use Lossight only on captures you are authorized to analyze.

## License

The documentation and examples in this repository: Copyright (c) 2026 Lossight/PathProbe. All rights reserved. See [LICENSE](LICENSE). Lossight itself is commercial software; its license terms come with the purchase.

Lossight, PathProbe and JackedIN are trademarks of PathProbe. (c) 2026 Lossight/PathProbe. All rights reserved.
