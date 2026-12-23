# Lossight 0.6.0: install notes for agents (llms-install.md)

Lossight is a closed-source, local offline pcap/pcapng analyzer with a built-in stdio MCP server (`lossight mcp`, 25 tools across 28 analysis modules). An agent can download it directly (step 1); no account or installer is needed. Paid features (`capture_compare`, `find_packets`, and CLI `compare`/`index`/`find`) need a license bought by a person at https://getpathprobe.com/lossight/ ($19 USD one-time, 1 license = 1 computer; 72-hour free trial starts on first run with no card).

## 1. Download Lossight 0.6.0

Direct verified download links:
- **Linux x64:** https://downloads.getpathprobe.com/lossight/v0.6.0/lossight-linux-amd64
- **Linux arm64 / Raspberry Pi OS 64-bit:** https://downloads.getpathprobe.com/lossight/v0.6.0/lossight-linux-arm64
- **Windows 10/11 x64 (Authenticode-signed):** https://downloads.getpathprobe.com/lossight/v0.6.0/lossight-windows-amd64.exe
- **Checksums (`SHA256SUMS`):** https://downloads.getpathprobe.com/lossight/v0.6.0/SHA256SUMS
- **Signature (`SHA256SUMS.sig`):** https://downloads.getpathprobe.com/lossight/v0.6.0/SHA256SUMS.sig
- **Verification guide (`VERIFY.md`):** https://downloads.getpathprobe.com/lossight/v0.6.0/VERIFY.md

Linux example:
```bash
curl -fLO https://downloads.getpathprobe.com/lossight/v0.6.0/lossight-linux-amd64
curl -fLO https://downloads.getpathprobe.com/lossight/v0.6.0/SHA256SUMS
sha256sum -c --ignore-missing SHA256SUMS
chmod +x lossight-linux-amd64
```

Windows PowerShell example (do not use bash commands like `ls -la` or `2>/dev/null` on Windows):
```powershell
Invoke-WebRequest -Uri https://downloads.getpathprobe.com/lossight/v0.6.0/lossight-windows-amd64.exe -OutFile lossight-windows-amd64.exe
Invoke-WebRequest -Uri https://downloads.getpathprobe.com/lossight/v0.6.0/SHA256SUMS -OutFile SHA256SUMS
Get-FileHash .\lossight-windows-amd64.exe -Algorithm SHA256
```
Compare the PowerShell hash output with the matching line in `SHA256SUMS`.

## 2. PATH, headless Linux, and EULA notes

- **Use the full absolute path in `"command"`** (for example `/full/path/to/lossight-linux-amd64` or `C:\\Tools\\lossight-windows-amd64.exe`). MCP clients often do not inherit your shell `PATH`, and the downloaded files are not named `lossight`. A bare `"command": "lossight"` only works if you rename the file to `lossight` (`lossight.exe` on Windows) and place it on the `PATH` the client sees.
- **Headless Linux:** the Linux binary has no GUI/WebKit/GTK dependencies and runs on headless servers and Raspberry Pi as-is. No admin rights, no Npcap, and no Wireshark are required.
- **EULA:** there is no EULA-accept command to run before first MCP use.
- **Windows JSON paths:** double each backslash (`"C:\\Tools\\lossight-windows-amd64.exe"`) or use forward slashes (`"C:/Tools/lossight-windows-amd64.exe"`).

## 3. Configure your MCP client

Keep `LOSSIGHT_ALLOW_DIRS` set to the folder holding your captures; without it, Lossight reads only captures under the client's working directory.

### Cline (`cline_mcp_settings.json`)

- **Cline CLI:** `~/.cline/data/settings/cline_mcp_settings.json`
- **Cline in VS Code:** Cline panel -> MCP Servers icon -> Configure tab -> **Configure MCP Servers**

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

(`cline mcp add lossight --yes -- /full/path/to/lossight-linux-amd64 mcp` also registers the server, but cannot set `LOSSIGHT_ALLOW_DIRS`, so add `env` in `cline_mcp_settings.json` afterwards.)

### Claude Desktop (`claude_desktop_config.json`) and Cursor (`.cursor/mcp.json`)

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

Claude Code: `claude mcp add lossight -- /full/path/to/lossight-linux-amd64 mcp` (Windows PowerShell: `claude mcp add lossight -- "C:\Tools\lossight-windows-amd64.exe" mcp`).

### VS Code (`.vscode/mcp.json`)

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

## 4. Verify the setup

1. Restart or start a new session in your MCP client so it loads the config (in VS Code Cline, reload MCP servers).
2. Call `list_modules` with `{}` or `capture_summary` with `{"file": "/path/to/captures/sample.pcapng"}`.
3. Lossight 0.6.0 exposes 25 tools: `analyze`, `capture_summary`, `capture_findings`, `capture_vantage`, `capture_udp_gaps`, `capture_jitter`, `capture_dhcp`, `capture_binding_segments`, `capture_crypto`, `capture_scans`, `capture_throughput`, `capture_compare`, `find_packets`, `capture_ntp`, `capture_interop`, `mac_vendor_lookup`, `rules_status`, `list_modules`, `run_profile`, `check_policy`, `capture_beacon`, `capture_dns_tunnel`, `capture_exfil`, `capture_mac_inventory`, and `capture_report`.
4. The 72-hour trial starts on first run. `capture_compare` and `find_packets` require a paid license and return an error during the trial.

More: https://getpathprobe.com/lossight/for-agents/ , https://getpathprobe.com/lossight/llms.txt , and https://youtu.be/aKRdTNBChfw . Support: service@getpathprobe.com

(c) 2026 Lossight/PathProbe. All rights reserved.
