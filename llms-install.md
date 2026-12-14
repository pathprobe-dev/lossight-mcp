# Lossight: install notes for agents (llms-install.md)

Lossight is a closed-source, local program. An agent cannot install it silently; a person has to download the file and, for paid features, buy a license.

1. Download the file for your platform from https://getpathprobe.com/lossight/ or https://github.com/getpathprobe/pathprobe-releases/releases/tag/lossight-v0.3.0: `lossight-windows-amd64.exe`, `lossight-linux-amd64` or `lossight-linux-arm64`.
2. Check it against `SHA256SUMS` from the same release. On Linux: `sha256sum -c --ignore-missing SHA256SUMS`.
3. Linux: `chmod +x lossight-linux-amd64` (or `-arm64`). Then either use the full path to the file as `command`, or rename it to `lossight` and put it on PATH. Windows: the file is `lossight-windows-amd64.exe`; use its full path as `command` (quoted), or rename it to `lossight.exe` and put it on PATH.
4. Add this MCP server config with the full path to the file (Linux x64 shown; on Windows use `"C:\\path\\to\\lossight-windows-amd64.exe"`), and set `LOSSIGHT_ALLOW_DIRS` to the folder that holds your captures:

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

5. Ask the agent to run `capture_summary` on a capture file. The 72-hour trial starts on first run. `capture_compare` and `find_packets` need a paid license and return an error during the trial.

More: https://getpathprobe.com/lossight/for-agents/ and https://getpathprobe.com/lossight/llms.txt . Support: hello@lossight.com

(c) 2026 Lossight/PathProbe. All rights reserved.
