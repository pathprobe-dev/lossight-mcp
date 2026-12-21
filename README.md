# Lossight: offline pcap analyzer with a local MCP server (docs and config examples)

> Plain-language findings for `.pcap` and `.pcapng` captures, as text, an HTML report, JSON or NDJSON, plus a local stdio MCP server (`lossight mcp`) with 20 tools across 28 analysis modules. Free 72-hour trial (compare, find, index and the MCP tools `capture_compare` and `find_packets` need a paid license).

**This repository has documentation and config examples only. Lossight is commercial, closed-source software; no source code is published here.** Download Lossight 0.5.0 from https://getpathprobe.com/lossight/ or the direct links below.

<p align="center"><img src="assets/lossight-logo-400.png" alt="Lossight logo: a robot in a detective hat" width="160"></p>

This README describes Lossight 0.5.0 and follows https://getpathprobe.com/lossight/for-agents/, https://getpathprobe.com/lossight/llms.txt, and https://getpathprobe.com/.well-known/mcp.json.

- Official MCP Registry name: `com.getpathprobe/lossight` ([registry entry](https://registry.modelcontextprotocol.io/v0/servers?search=lossight))
- Product page and downloads: https://getpathprobe.com/lossight/
- Agent setup page: https://getpathprobe.com/lossight/for-agents/
- Comparison for AI agents (Lossight vs Wireshark, tshark and Zeek): https://getpathprobe.com/lossight/vs-wireshark/
- Lossight 0.5.0 release video: https://youtu.be/aKRdTNBChfw
- llms.txt: https://getpathprobe.com/lossight/llms.txt
- Install notes for agents: [llms-install.md](llms-install.md)
- Support: service@getpathprobe.com

## What it does

Give Lossight a capture file and it returns plain-language findings with the evidence behind each one: the frame numbers and, where one applies, a Wireshark display filter to check it by hand. Every finding explains how it was spotted and what to do. It runs locally on your computer; captures and reports are not uploaded.

### Where it fits: detect, diagnose, fix

- **Detect: [PathProbe](https://github.com/pathprobe-dev/pathprobe-mcp).** Test the live network path: interfaces, link state, LAN scan, internet check, traceroute, hop timeline, outside-in probes, and simulated DHCP runs.
- **Diagnose: Lossight** (this repository). Explain a `.pcap` / `.pcapng` capture in plain language, with frame-level evidence behind each finding.
- **Fix: [JackedIN](https://github.com/pathprobe-dev/jackedin-mcp).** Work on routers, switches, firewalls, Linux hosts and serial consoles over SSH, Telnet and serial, with human approval before config changes in MCP sessions.

### Highlights in 0.5.0

- **20 working MCP tools across 28 analysis modules**, including symptom-driven `analyze`, DHCP DORA (`capture_dhcp`), subscriber binding segments (`capture_binding_segments`), scan/sweep detection (`capture_scans`), TCP throughput diagnosis (`capture_throughput`), NTP audit (`capture_ntp`), and protocol interop checks (`capture_interop`).
- **Cleaner terminal and JSON reports:** repeated findings are grouped into one line each with a count and hosts, summary first and advice once per finding type, weak-crypto lines fit in 80 columns, and answering servers are excluded from Telnet/cleartext client counts (`server_excluded` in JSON).
- **Authenticode-signed Windows binaries** with an offline startup signature check and tamper hardening.
- **PowerShell-safe MCP stdio:** skips a leading UTF-8 byte-order mark (BOM) on input so Windows pipes work on the first request.
- **Capture compare and indexed find (paid license):** diff two captures for missing, delayed (>5 ms), and TTL-changed packets, and jump to packets in 1 GB+ captures with `.lsidx` indexes.

## Downloads (v0.5.0)

| Platform | Direct download |
|---|---|
| Windows 10/11 x64 | https://downloads.getpathprobe.com/lossight/v0.5.0/lossight-windows-amd64.exe |
| Linux x86_64 | https://downloads.getpathprobe.com/lossight/v0.5.0/lossight-linux-amd64 |
| Linux arm64 / Raspberry Pi OS 64-bit | https://downloads.getpathprobe.com/lossight/v0.5.0/lossight-linux-arm64 |
| Checksums (`SHA256SUMS`) | https://downloads.getpathprobe.com/lossight/v0.5.0/SHA256SUMS |
| Signature (`SHA256SUMS.sig`) | https://downloads.getpathprobe.com/lossight/v0.5.0/SHA256SUMS.sig |
| Verification guide (`VERIFY.md`) | https://downloads.getpathprobe.com/lossight/v0.5.0/VERIFY.md |

One standalone binary per platform. No admin rights, no Npcap, and no Wireshark required. No macOS build. Verify every download against `SHA256SUMS`.

## The MCP server

`lossight mcp` is a local stdio MCP server. There is no hosted endpoint and no API token. It reads only capture files under its working directory or under the directories listed in `LOSSIGHT_ALLOW_DIRS`. Nineteen tools are read-only and offline; `find_packets` is offline and can write a local `.lsidx` index file beside the capture when indexing is requested. None of the tools send network probes.

### All 20 MCP tools (Lossight 0.5.0)

| # | Tool | Parameters | What it does | License |
|---|---|---|---|---|
| 1 | `analyze` | `file` (req), `problem`, `symptom`, `target`, `guess` | Diagnose one capture from a symptom (`no-connect`, `slow`, `drops`, `dns`, `voice-video`, `loss`, `circuit`, `unsure`, or free text) and return verdict, talkers, inventory, vendor policy, advisor, and findings. | Trial |
| 2 | `capture_summary` | `file` (req) | Summarize packet counts, protocols, talkers, and explainable 0-100 health score. Free tier returns counts only. | Trial |
| 3 | `capture_findings` | `file` (req) | Return the full finding list (credential exposure, vendor policy, jitter, path findings) with secrets masked as `[REDACTED]`. Frame evidence needs a license or trial. | Trial |
| 4 | `capture_vantage` | `file` (req) | Report where the capture appears to have been taken (tap, SPAN, or unclear point) before trusting a one-sided loss conclusion. | Trial |
| 5 | `capture_udp_gaps` | `file` (req) | Report UDP sequence gaps, duplicates, reorders, and timing gaps, including RTP. | Trial |
| 6 | `capture_jitter` | `file` (req) | Report RFC 3550 RTP interarrival jitter and packet-timing jitter. | Trial |
| 7 | `capture_dhcp` | `file` (req), `validate_dhcp_options` | Analyze DHCPv4 DORA (discover, offer, request, ack, nak, delays, rogue/multiple servers). | Trial |
| 8 | `capture_binding_segments` | `file` (req) | Break subscriber binding setup into segments: DHCP relay/Option 82, PPPoE discovery, RADIUS latency, and Diameter CER/CCR timing. RADIUS `User-Password` is never returned. | Trial |
| 9 | `capture_crypto` | `file` (req) | List clients and servers using weak or outdated TLS/SSH and cleartext credential exposure (secret values are never returned). | Trial |
| 10 | `capture_scans` | `file` (req) | Detect scan and sweep patterns (SYN, FIN, NULL, Xmas, ACK, UDP, ARP, ICMP fan-out) with confidence levels. | Trial |
| 11 | `capture_throughput` | `file` (req) | Diagnose TCP throughput limits: small/zero receive window, missing window scaling, retransmissions, long RTT, and MSS clamping (receiver-side vs path-side). | Trial |
| 12 | `capture_compare` | `file` (req), `other` (req) | Diff two captures of the same traffic: missing packets, added delay (>5 ms), TTL shifts, and consistent frame changes (pad, VLAN, DSCP, MSS). | **Paid license; refused in trial** |
| 13 | `find_packets` | `file` (req), `packet`, `ip`, `port`, `limit`, `index` | Open packet numbers cited by a finding using a `.lsidx` index when present. Building an index writes `FILE.lsidx` beside the capture. | **Paid license; refused in trial** |
| 14 | `capture_ntp` | `file` (req) | Audit NTP on UDP 123: stratum, unsynchronized clocks, Kiss-o'-Death, large dispersion, unanswered queries, and backward timestamps. | Trial |
| 15 | `capture_interop` | `file` (req) | Check protocol mismatches: OSPF timers/mask/area/DBD MTU, duplicate DHCP options, TLS handshake alerts, and STP root/topology-change churn. | Trial |
| 16 | `mac_vendor_lookup` | `mac` (req) | Look up one MAC vendor from the offline table; locally administered addresses are reported as randomized and not guessed. | Trial |
| 17 | `rules_status` | none | Show the installed signed rule pack version and date. | Trial |
| 18 | `list_modules` | none | List Lossight analysis modules and which ones this build runs. | Trial |
| 19 | `run_profile` | `file` (req), `profile` (req) | Run a saved or built-in analysis profile against a capture. | Trial |
| 20 | `check_policy` | `policy` (req) | Load a policy file and report its hash and native VLAN without changing the capture or network. | Trial |

Every tool returns a JSON object or array in MCP `content[0].text`, with `isError: true` on invalid path, missing license, or parse error.

## Setup

1. Download Lossight 0.5.0 for your platform from the table above (or https://getpathprobe.com/lossight/).
2. Verify the SHA-256 hash against `SHA256SUMS`.
3. On Linux, mark the binary executable (`chmod +x lossight-linux-amd64` or `lossight-linux-arm64`).
4. Add the MCP server to your client with the **full absolute path** to the binary and set `LOSSIGHT_ALLOW_DIRS` to the folder holding your captures.

### Binary, PATH, and headless Linux

- **Full absolute path in client configs:** MCP clients often do not inherit your shell `PATH`, and the downloaded files are named `lossight-linux-amd64`, `lossight-linux-arm64`, and `lossight-windows-amd64.exe` (not `lossight`). Put the **full absolute path** to the binary in `"command"`, or rename it to `lossight` (`lossight.exe` on Windows) and place it on the `PATH` the client sees.
- **Headless Linux:** Lossight is a single standalone binary with no WebKit/GTK desktop library requirements, so it runs on headless Linux servers and Raspberry Pi as-is. There is no separate CLI binary; the command is `lossight-linux-amd64 mcp` (or `lossight mcp` if renamed).
- **EULA:** Lossight has no separate EULA-accept command before first MCP use.
- **Windows:** the Windows binary is Authenticode-signed. Use doubled backslashes (`"C:\\Tools\\lossight-windows-amd64.exe"`) or forward slashes (`"C:/Tools/lossight-windows-amd64.exe"`) in JSON.

### Claude Desktop (`claude_desktop_config.json`)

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

### Claude Code (command line)

```bash
claude mcp add lossight -- /full/path/to/lossight-linux-amd64 mcp
```

Windows (PowerShell): `claude mcp add lossight -- "C:\Tools\lossight-windows-amd64.exe" mcp`.

### Cursor (`.cursor/mcp.json`)

See [examples/cursor-mcp.json](examples/cursor-mcp.json). Uses the same `mcpServers` block as Claude Desktop.

### VS Code (`.vscode/mcp.json`)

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

### Cline (`cline_mcp_settings.json`)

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

### GitHub Copilot in VS Code

GitHub Copilot agent mode uses the same VS Code MCP configuration ([examples/vscode-mcp.json](examples/vscode-mcp.json)): create `.vscode/mcp.json` in your workspace (or run **MCP: Open User Configuration** from the Command Palette) with the `servers` block above, then start the server from that file and pick Lossight's tools in the Copilot Chat agent tools list.

### MCP bundles (.mcpb)

For MCP clients and registries that install MCP Bundle (`.mcpb`) packages, Lossight 0.5.0 is also published as one bundle per platform on the [v0.5.0 release](https://github.com/pathprobe-dev/lossight-mcp/releases/tag/v0.5.0). Each bundle holds a `manifest.json` and the unmodified Lossight 0.5.0 binary for that platform (same SHA-256 as the direct downloads above). No source code is included.

- Windows 10/11 x64: https://github.com/pathprobe-dev/lossight-mcp/releases/download/v0.5.0/lossight-mcp-0.5.0-windows-amd64.mcpb (SHA-256 `6ddbb0c5897b00f64afdbea4861de72e1e8d423df120887009c2115a50c1a3fb`)
- Linux x86_64: https://github.com/pathprobe-dev/lossight-mcp/releases/download/v0.5.0/lossight-mcp-0.5.0-linux-amd64.mcpb (SHA-256 `d14afb5aa024da2f2c3e956917036fd399756ef56b61dc9c74a6ae0b899befbd`)
- Linux arm64 / Raspberry Pi OS 64-bit: https://github.com/pathprobe-dev/lossight-mcp/releases/download/v0.5.0/lossight-mcp-0.5.0-linux-arm64.mcpb (SHA-256 `1d2d086de20281dda5b55bef243277fe79b2a122a3f62a4211690acf25bb8fbd`)

Cline loads MCP servers when a session starts. After editing `cline_mcp_settings.json`, start a new Cline task or session (in VS Code, reload the MCP servers), then call `capture_summary` or `analyze`.

## Command line

These examples assume the file was renamed to `lossight` and put on `PATH`; otherwise use the full path to the binary.

```bash
lossight analyze capture.pcapng                          # plain-text findings
lossight analyze capture.pcapng --report report.html     # HTML report to hand to someone
lossight analyze capture.pcapng --json --fail-on high    # JSON, exit 1 on findings at or above "high"
lossight verify report.html                              # check a report was not altered
```

Exit codes for `analyze`: `0` nothing at or above `--fail-on`, `1` findings, `2` input error, `3` license needed for full detail. Paid-license commands: `lossight compare A.pcap B.pcap`, `lossight index FILE`, and `lossight find FILE`.

## Commercial disclosure and pricing

Lossight is **commercial, closed-source software** made by PathProbe.

- **Free 72-hour trial:** starts on first run, no card and no email. Includes 18 of the 20 MCP tools (`capture_compare` and `find_packets` need a paid license and return exit code 3 / an error during the trial). After the trial, the free tier still runs `capture_summary` counts.
- **Lossight:** **$19 USD one-time** (launch price **$14.99** with code `LOSSIGHTLAUNCH`, applied automatically by the buy link): https://getpathprobe.com/lossight/?price_id=pri_01m9rayk9hhrqpw7dxyvannxgg
- **Bundles:** PathProbe Pro + Lossight **$24.99**; Lab Bundle + Lossight (PathProbe Pro + JackedIN + Lossight) **$34.99**.
- **Rule updates:** 1 year of signed rule updates is included; renewal is $6.99/year. Lossight keeps working after the year; only new rule packs stop.
- **License & refunds:** 1 license = 1 computer, non-transferable. Activate with `lossight license activate --key <key>`. A person completes checkout on Paddle (agents cannot purchase autonomously). All sales are final, no refunds except where required by law (https://getpathprobe.com/refund.html).
- **Support:** service@getpathprobe.com

Use Lossight only on captures you are authorized to analyze.

## License

The documentation and examples in this repository: Copyright (c) 2026 Lossight/PathProbe. All rights reserved. See [LICENSE](LICENSE). Lossight itself is commercial software; its license terms come with the purchase.

Lossight, PathProbe and JackedIN are trademarks of PathProbe. (c) 2026 Lossight/PathProbe. All rights reserved.
