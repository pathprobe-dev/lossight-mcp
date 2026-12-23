# Lossight: offline pcap analyzer with a local MCP server (docs and config examples)

> Plain-language findings for `.pcap` and `.pcapng` captures, as text, an HTML report, JSON or NDJSON, plus a local stdio MCP server (`lossight mcp`) with 25 tools across 28 analysis modules. Free 72-hour trial (compare, find, index and the MCP tools `capture_compare` and `find_packets` need a paid license).

**This repository has documentation and config examples only. Lossight is commercial, closed-source software; no source code is published here.** Download Lossight 0.6.0 from https://getpathprobe.com/lossight/ or the direct links below.

<p align="center"><img src="assets/lossight-logo-400.png" alt="Lossight logo: a robot in a detective hat" width="160"></p>

This README describes Lossight 0.6.0 and follows https://getpathprobe.com/lossight/for-agents/, https://getpathprobe.com/lossight/llms.txt, and https://getpathprobe.com/.well-known/mcp.json.

- Official MCP Registry name: `com.getpathprobe/lossight` ([registry entry](https://registry.modelcontextprotocol.io/v0/servers?search=lossight))
- Product page and downloads: https://getpathprobe.com/lossight/
- Agent setup page: https://getpathprobe.com/lossight/for-agents/
- Comparison for AI agents (Lossight vs Wireshark, tshark and Zeek): https://getpathprobe.com/lossight/vs-wireshark/
- Lossight 0.6.0 release video: https://youtu.be/aKRdTNBChfw
- llms.txt: https://getpathprobe.com/lossight/llms.txt
- Install notes for agents: [llms-install.md](llms-install.md)
- Support: service@getpathprobe.com

## What it does

Give Lossight a capture file and it returns plain-language findings with the evidence behind each one: the frame numbers and, where one applies, a Wireshark display filter to check it by hand. Every finding explains how it was spotted and what to do. It runs locally on your computer; captures and reports are not uploaded.

### Where it fits: detect, diagnose, fix

- **Detect: [PathProbe](https://github.com/pathprobe-dev/pathprobe-mcp).** Test the live network path: interfaces, link state, LAN scan, internet check, traceroute, hop timeline, outside-in probes, and simulated DHCP runs.
- **Diagnose: Lossight** (this repository). Explain a `.pcap` / `.pcapng` capture in plain language, with frame-level evidence behind each finding.
- **Fix: [JackedIN](https://github.com/pathprobe-dev/jackedin-mcp).** Work on routers, switches, firewalls, Linux hosts and serial consoles over SSH, Telnet and serial, with human approval before config changes in MCP sessions.

### Highlights in 0.6.0

- **25 MCP tools across 28 analysis modules** (23 run in the free trial; `capture_compare` and `find_packets` need a paid license), including offline threat hunting (`capture_beacon`, `capture_dns_tunnel`, `capture_exfil`), the executive summary (`capture_report`), symptom-driven `analyze`, DHCP DORA (`capture_dhcp`), subscriber binding segments (`capture_binding_segments`), scan/sweep detection (`capture_scans`), TCP throughput diagnosis (`capture_throughput`), NTP audit (`capture_ntp`), and protocol interop checks (`capture_interop`). symptom-driven `analyze`, DHCP DORA (`capture_dhcp`), subscriber binding segments (`capture_binding_segments`), scan/sweep detection (`capture_scans`), TCP throughput diagnosis (`capture_throughput`), NTP audit (`capture_ntp`), and protocol interop checks (`capture_interop`).
- **Cleaner terminal and JSON reports:** repeated findings are grouped into one line each with a count and hosts, summary first and advice once per finding type, weak-crypto lines fit in 80 columns, and answering servers are excluded from Telnet/cleartext client counts (`server_excluded` in JSON).
- **Authenticode-signed Windows binaries** with an offline startup signature check and tamper hardening.
- **PowerShell-safe MCP stdio:** skips a leading UTF-8 byte-order mark (BOM) on input so Windows pipes work on the first request.
- **Capture compare and indexed find (paid license):** diff two captures for missing, delayed (>5 ms), and TTL-changed packets, and jump to packets in 1 GB+ captures with `.lsidx` indexes.

## Downloads (v0.6.0)

| Platform | Direct download |
|---|---|
| Windows 10/11 x64 | https://downloads.getpathprobe.com/lossight/v0.6.0/lossight-windows-amd64.exe |
| Linux x86_64 | https://downloads.getpathprobe.com/lossight/v0.6.0/lossight-linux-amd64 |
| Linux arm64 / Raspberry Pi OS 64-bit | https://downloads.getpathprobe.com/lossight/v0.6.0/lossight-linux-arm64 |
| Checksums (`SHA256SUMS`) | https://downloads.getpathprobe.com/lossight/v0.6.0/SHA256SUMS |
| Signature (`SHA256SUMS.sig`) | https://downloads.getpathprobe.com/lossight/v0.6.0/SHA256SUMS.sig |
| Verification guide (`VERIFY.md`) | https://downloads.getpathprobe.com/lossight/v0.6.0/VERIFY.md |

One standalone binary per platform. No admin rights, no Npcap, and no Wireshark required. No macOS build. Verify every download against `SHA256SUMS`.

## The MCP server

`lossight mcp` is a local stdio MCP server. There is no hosted endpoint and no API token. It reads only capture files under its working directory or under the directories listed in `LOSSIGHT_ALLOW_DIRS`. 24 of the 25 tools are read-only and offline; `find_packets` is offline and can write a local `.lsidx` index file beside the capture when indexing is requested. None of the tools send network probes.

### All 25 MCP tools (Lossight 0.6.0)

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
| 21 | `capture_beacon` | `file` (req) | Score per-flow inter-arrival periodicity and jitter for command-and-control style beacons (needs enough samples and a low coefficient of variation). | Trial |
| 22 | `capture_dns_tunnel` | `file` (req) | Detect DNS tunneling: Shannon entropy on labels, long FQDNs, and high NXDOMAIN or TXT/NULL ratios per base domain. | Trial |
| 23 | `capture_exfil` | `file` (req) | Detect outbound exfiltration spikes: asymmetric upload/download ratios and large bursts to rare external IPs or non-standard ports. | Trial |
| 24 | `capture_mac_inventory` | `file` (req) | Inventory observed MAC addresses with the offline OUI table, flag multiple MACs per IP or gateway, and list unexpected internal services. | Trial |
| 25 | `capture_report` | `file` (req), `include_html` | Return an executive summary of one capture and, when `include_html` is true, the self-contained HTML report. Does not write a file. | Trial |

Every tool returns a JSON object or array in MCP `content[0].text`, with `isError: true` on invalid path, missing license, or parse error.

## 10-Second AI Test Kit

[`examples/sample-hunt.pcap`](examples/sample-hunt.pcap) is a small synthetic capture (87,946 bytes, 354 packets, about 11.9 minutes) made only from documentation and private addresses: internal hosts `10.10.0.10`-`10.10.0.12` and resolver `10.10.0.53` (RFC 1918), external hosts in `192.0.2.0/24`, `198.51.100.0/24` and `203.0.113.0/24` (RFC 5737), locally administered MACs `02:00:00:00:00:01`, `02:00:00:00:00:10`-`02:00:00:00:00:12`, and names under `example.com` and `example.net`. It holds normal background DNS, HTTP and TLS (HTTPS with SNI) traffic plus three planted hunt scenarios. SHA-256 `873aebff257cd5b5c989c33a317f88c61aa18b1ee036b6bf9a0f2e3d2e9a48ba`.

Verified with the signed Lossight 0.6.0 Linux x86_64 binary over MCP stdio (`tools/call`):

| Tool | Result on `examples/sample-hunt.pcap` |
|---|---|
| `capture_beacon` | 1 C2 beacon (Low): one internal host contacted one external host on port 443 on a regular interval (9 samples, interval 1m0s, jitter CV 0%). |
| `capture_dns_tunnel` | 1 DNS tunnel (High): 20 TXT queries with long, high-entropy labels under `t.example.net` (label entropy 4.48). |
| `capture_exfil` | 1 exfil spike (High): one internal host uploaded 43,524 bytes to a rare external host on port 443 and downloaded 537 bytes (ratio 81:1). |
| `capture_report` | Hunt totals 1 beacon, 1 DNS tunnel, 1 exfil spike; verdict "Likely cause: dns-tunnel"; health score 53. |

By default Lossight redacts IP addresses in its output (shown as `ip-1`, `ip-2` and so on). Re-create the capture, or make the larger scale capture used in the benchmark, with [`examples/generate_sample.py`](examples/generate_sample.py) (needs Python 3 and `pip install scapy`; output is deterministic for a given seed):

```bash
python3 examples/generate_sample.py examples/sample-hunt.pcap
python3 examples/generate_sample.py --scale 20 large-hunt.pcap
```

### Get the sample

```bash
git clone https://github.com/pathprobe-dev/lossight-mcp.git
```

Or download just the file: https://raw.githubusercontent.com/pathprobe-dev/lossight-mcp/main/examples/sample-hunt.pcap

Lossight reads capture files under the MCP server's working directory or under the directories listed in `LOSSIGHT_ALLOW_DIRS`. Give the tools the **full absolute path** to `sample-hunt.pcap`, and if the client reports `path is outside the allowed folders`, add the folder that holds the file to `LOSSIGHT_ALLOW_DIRS` in the server config (the `.mcpb` bundle does not set it).

### Copy-paste prompts

**Claude Desktop (.mcpb bundle):** install the Lossight 0.6.0 `.mcpb` for your platform from the list under [MCP bundles](#mcp-bundles-mcpb), clone or download the sample as above, then send:

```text
Use Lossight to run capture_beacon, capture_dns_tunnel, capture_exfil and capture_report on /full/path/to/lossight-mcp/examples/sample-hunt.pcap and summarize what each tool found.
```

**Cursor:** add Lossight to `.cursor/mcp.json` as shown under [Setup](#setup), set `LOSSIGHT_ALLOW_DIRS` to the folder with the sample, then ask in Agent chat:

```text
Use Lossight to run capture_beacon, capture_dns_tunnel, capture_exfil and capture_report on /full/path/to/lossight-mcp/examples/sample-hunt.pcap and summarize what each tool found.
```

**Claude Code:** run `claude mcp add lossight -e LOSSIGHT_ALLOW_DIRS=/full/path/to/lossight-mcp/examples -- /full/path/to/lossight-linux-amd64 mcp`, then send:

```text
Use Lossight to run capture_beacon, capture_dns_tunnel, capture_exfil and capture_report on /full/path/to/lossight-mcp/examples/sample-hunt.pcap and summarize what each tool found.
```

The hunt tools run in the free 72-hour trial.

## Verified benchmark: tshark vs Lossight 0.6.0 MCP

Same goal on both sides: check for periodic C2 beacons, check for DNS tunneling, check for outbound exfiltration spikes, and produce a full triage overview of the capture.

- **tshark workflow, 5 commands:** TCP connection-start timing for the beacon check (`-Y "tcp.flags.syn==1 && tcp.flags.ack==0" -T fields`), DNS query names and types (`-Y "dns.flags.response==0" -T fields`), TCP conversations for the exfil check (`-z conv,tcp`), IP conversations (`-z conv,ip`) and the protocol hierarchy (`-z io,phs`). A second variant runs the same output in 3 commands by asking one `tshark` process for the three statistics together. Either way, tshark returns raw rows and statistics; spotting the beacon interval, the encoded DNS labels and the upload spike is left to the reader or the model.
- **Lossight 0.6.0 MCP:** one `lossight mcp` stdio session with the MCP `initialize` handshake and 4 `tools/call` requests (`capture_beacon`, `capture_dns_tunnel`, `capture_exfil`, `capture_report`), each called with the bare file name from the capture's folder so the echoed path does not change the output size. Each hunt tool returns scored findings with a verdict, severity and evidence frames.

Measured on a Linux x86_64 machine (Intel Xeon, Debian 13) with TShark (Wireshark) 4.4.19 and Lossight 0.6.0 (signed Linux x86_64 build). Wall-clock time is the median of 11 runs after 1 warmup run and includes process startup. ~tokens is stdout characters / 4, a rough estimate, not a real tokenizer.

| Capture | Tool | Commands / tool calls | Median wall-clock (ms) | Stdout bytes | Stdout chars | ~tokens (chars/4) |
|---|---|---|---|---|---|---|
| `sample-hunt.pcap` (87,946 bytes, 354 packets) | tshark, 5 commands | 5 | 709.3 | 9,439 | 9,439 | 2,360 |
| | tshark, 3 commands | 3 | 412.4 | 9,439 | 9,439 | 2,360 |
| | Lossight MCP, all JSON-RPC stdout | 4 | 139.4 | 9,414 | 9,414 | 2,354 |
| | Lossight MCP, tool-result text | 4 | 139.4 | 4,237 | 4,237 | 1,059 |
| `large-hunt.pcap` (1,589,966 bytes, 6,935 packets, from `generate_sample.py --scale 20`) | tshark, 5 commands | 5 | 909.2 | 120,297 | 120,297 | 30,074 |
| | tshark, 3 commands | 3 | 578.7 | 120,297 | 120,297 | 30,074 |
| | Lossight MCP, all JSON-RPC stdout | 4 | 605.7 | 9,864 | 9,864 | 2,466 |
| | Lossight MCP, tool-result text | 4 | 605.7 | 4,453 | 4,453 | 1,113 |

"All JSON-RPC stdout" counts every response line the server writes, including the `initialize` reply and JSON string escaping. "Tool-result text" is the text inside each tool result, which is what an MCP client normally hands to the model.

What the numbers show:

- **Output size:** on the large capture, Lossight's tool-result text is 4,453 chars against 120,297 chars from the tshark workflow (about 27x less), and stays close to its size on the small capture because it returns findings, not per-packet or per-conversation rows. On the small capture the gap is smaller: 4,237 vs 9,439 chars of tool-result text, while all JSON-RPC stdout (9,414 bytes) is about the same as tshark.
- **Commands:** Lossight needs 4 tool calls in one server session; the tshark workflow needs 5 commands, or 3 if the statistics share one process.
- **Speed:** on the small capture Lossight finished in 139.4 ms against 412.4-709.3 ms for tshark, mostly because each `tshark` command pays its own startup. On the large capture tshark with 3 commands (578.7 ms) was slightly faster than Lossight (605.7 ms), within run-to-run variation; only the 5-command tshark run (909.2 ms) was slower. tshark is fast at dumping raw packet and conversation data, and its rows are the right tool when you need to inspect individual packets.
- **Scale capture caveat:** on `large-hunt.pcap` Lossight also reports findings beyond the three planted scenarios (scan/sweep patterns, UDP volume, and one cleartext finding), so its large-capture output includes those too.

Reproduce it with [`examples/run_benchmark.py`](examples/run_benchmark.py) (Python 3 standard library, `tshark` on `PATH`; Lossight must be in its trial or licensed, because the MCP server needs a trial or paid license):

```bash
python3 examples/generate_sample.py --scale 20 large-hunt.pcap
python3 examples/run_benchmark.py --lossight /full/path/to/lossight-linux-amd64 examples/sample-hunt.pcap large-hunt.pcap
```

Timings depend on the machine; byte and character counts should match when the large capture is named `large-hunt.pcap`, because `capture_report` echoes the file name.

## Setup

1. Download Lossight 0.6.0 for your platform from the table above (or https://getpathprobe.com/lossight/).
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

For MCP clients and registries that install MCP Bundle (`.mcpb`) packages, Lossight 0.6.0 is also published as one bundle per platform on the [v0.6.0 release](https://github.com/pathprobe-dev/lossight-mcp/releases/tag/v0.6.0). Each bundle holds a `manifest.json` and the unmodified Lossight 0.6.0 binary for that platform (same SHA-256 as the direct downloads above). No source code is included.

- Windows 10/11 x64: https://github.com/pathprobe-dev/lossight-mcp/releases/download/v0.6.0/lossight-mcp-0.6.0-windows-amd64.mcpb (SHA-256 `39e46432827e7a05d0c485bf8e849c13aa99d83bc28598768849a6baf205ede3`)
- Linux x86_64: https://github.com/pathprobe-dev/lossight-mcp/releases/download/v0.6.0/lossight-mcp-0.6.0-linux-amd64.mcpb (SHA-256 `d3f65bf6bbbd850ec72e1a2bd3162b12e837c47fe602f950a27f011fae939581`)
- Linux arm64 / Raspberry Pi OS 64-bit: https://github.com/pathprobe-dev/lossight-mcp/releases/download/v0.6.0/lossight-mcp-0.6.0-linux-arm64.mcpb (SHA-256 `798f938ba3f9d28529a376f906afe3f3a2a3f1d534031f40a6221e49df99581`)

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

- **Free 72-hour trial:** starts on first run, no card and no email. Includes 23 of the 25 MCP tools (`capture_compare` and `find_packets` need a paid license and return exit code 3 / an error during the trial). After the trial, the free tier still runs `capture_summary` counts.
- **Lossight:** **$19 USD one-time** (launch price **$14.99** with code `LOSSIGHTLAUNCH`, applied automatically by the buy link): https://getpathprobe.com/lossight/?price_id=pri_01m9rayk9hhrqpw7dxyvannxgg
- **Bundles:** PathProbe Pro + Lossight **$24.99**; Lab Bundle + Lossight (PathProbe Pro + JackedIN + Lossight) **$34.99**.
- **Rule updates:** 1 year of signed rule updates is included; renewal is $6.99/year. Lossight keeps working after the year; only new rule packs stop.
- **License & refunds:** 1 license = 1 computer, non-transferable. Activate with `lossight license activate --key <key>`. A person completes checkout on Paddle (agents cannot purchase autonomously). All sales are final, no refunds except where required by law (https://getpathprobe.com/refund.html).
- **Support:** service@getpathprobe.com

Use Lossight only on captures you are authorized to analyze.

## License

The documentation and examples in this repository: Copyright (c) 2026 Lossight/PathProbe. All rights reserved. See [LICENSE](LICENSE). Lossight itself is commercial software; its license terms come with the purchase.

Lossight, PathProbe and JackedIN are trademarks of PathProbe. (c) 2026 Lossight/PathProbe. All rights reserved.
