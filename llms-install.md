# Lossight: install notes for agents (llms-install.md)

Lossight is a closed-source, local program. An agent can download it directly (step 1); no account or installer is needed. Paid features need a license bought by a person at https://getpathprobe.com/lossight/.

1. Download the file for your platform (direct links):
   - Linux x64: https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/lossight-linux-amd64
   - Linux arm64 / Raspberry Pi: https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/lossight-linux-arm64
   - Windows 10/11 x64: https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/lossight-windows-amd64.exe
   - SHA256SUMS: https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/SHA256SUMS
   For example: `curl -fLO https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/lossight-linux-amd64 && curl -fLO https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/SHA256SUMS`
   On Windows the commands are PowerShell, not bash (for example, do not use `ls -la` or `2>/dev/null`). PowerShell download example: `Invoke-WebRequest -Uri https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/lossight-windows-amd64.exe -OutFile lossight-windows-amd64.exe` and `Invoke-WebRequest -Uri https://github.com/getpathprobe/pathprobe-releases/releases/download/lossight-v0.3.0/SHA256SUMS -OutFile SHA256SUMS`.
2. Check it against `SHA256SUMS` from the same release. On Linux: `sha256sum -c --ignore-missing SHA256SUMS`. On Windows (PowerShell): `Get-FileHash .\lossight-windows-amd64.exe -Algorithm SHA256`, then compare the result with the matching line in `SHA256SUMS`.
3. Linux: `chmod +x lossight-linux-amd64` (or `-arm64`). Then either use the full path to the file as `command`, or rename it to `lossight` and put it on PATH. Windows: the file is `lossight-windows-amd64.exe`; use its full path as `command`, or rename it to `lossight.exe` and put it on PATH. In JSON, double each backslash and do not add extra quote characters inside the string, for example `"command": "C:\\path\\to\\lossight-windows-amd64.exe"`. Forward slashes also work: `"command": "C:/path/to/lossight-windows-amd64.exe"`.
4. Cline: add the server to Cline's MCP settings file. Cline CLI: `~/.cline/data/settings/cline_mcp_settings.json`. Cline in VS Code: open the Cline panel, MCP Servers icon, Configure tab, "Configure MCP Servers". Use the JSON below, replacing `/full/path/to/` with the folder that holds the downloaded file and `/path/to/captures` with the folder that holds your captures. Keep `LOSSIGHT_ALLOW_DIRS`: without it, Lossight reads only captures under Cline's working directory. `cline mcp add lossight --yes -- /full/path/to/lossight-linux-amd64 mcp` also registers the server, but it cannot set `LOSSIGHT_ALLOW_DIRS`, so add it by editing the file afterwards.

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

5. Add this MCP server config with the full path to the file (Linux x64 shown; on Windows use `"C:\\path\\to\\lossight-windows-amd64.exe"`), and set `LOSSIGHT_ALLOW_DIRS` to the folder that holds your captures:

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

   Claude Code: `claude mcp add lossight -- /full/path/to/lossight-linux-amd64 mcp` (Windows PowerShell: `claude mcp add lossight -- "C:\path\to\lossight-windows-amd64.exe" mcp`).

6. Ask the agent to run `capture_summary` on a capture file. The 72-hour trial starts on first run. `capture_compare` and `find_packets` need a paid license and return an error during the trial.

`tools/list` in 0.3.0 also returns 6 placeholder entries whose descriptions say "Not in this build": `capture_dhcp`, `capture_binding_segments`, `capture_scans`, `capture_throughput`, `capture_ntp` and `capture_interop`. Ignore them; they do nothing in this build.

More: https://getpathprobe.com/lossight/for-agents/ and https://getpathprobe.com/lossight/llms.txt . Support: hello@lossight.com

(c) 2026 Lossight/PathProbe. All rights reserved.
