#!/usr/bin/env python3
"""Reproducible benchmark: raw tshark workflow vs Lossight 0.6.0 MCP.

Workflow (same goal on both sides): check for periodic C2 beacons, check for DNS
tunneling, check for outbound exfiltration spikes, and produce a full triage report.

tshark side: 5 tshark commands (listed in TSHARK_STEPS), each a separate process,
stdout concatenated. A second tshark variant runs the same statistics in 3 commands
by asking one tshark process for conv,tcp, conv,ip and io,phs together. Lossight side: one 'lossight mcp' stdio session with the MCP
initialize handshake and 4 tools/call requests (capture_beacon, capture_dns_tunnel,
capture_exfil, capture_report); stdout is every JSON-RPC response line.

Measured per run: wall-clock time from launching the first process until the last
process has exited and all stdout is read; stdout bytes; stdout characters.
~tokens = stdout characters / 4 (rough estimate, not a real tokenizer).
For Lossight, sizes are given twice: all JSON-RPC stdout lines, and the tool-result
text only (what an MCP client normally hands to the model).
Reported time is the median of --runs measured runs after --warmup warmup runs.

Usage:
  python3 run_benchmark.py --lossight /path/to/lossight-linux-amd64 sample-hunt.pcap [more.pcap ...]
Requires tshark on PATH. Lossight must be in its trial or licensed (the MCP server
needs a trial or paid license).
"""
import argparse, json, os, platform, shutil, statistics, subprocess, sys, time

TSHARK_STEPS = [
    ("beacon", ["-Y", "tcp.flags.syn==1 && tcp.flags.ack==0", "-T", "fields",
                "-e", "frame.time_relative", "-e", "ip.src", "-e", "ip.dst", "-e", "tcp.srcport", "-e", "tcp.dstport"]),
    ("dns", ["-Y", "dns.flags.response==0", "-T", "fields",
             "-e", "frame.number", "-e", "ip.src", "-e", "dns.qry.type", "-e", "dns.qry.name"]),
    ("exfil", ["-q", "-z", "conv,tcp"]),
    ("triage-conversations", ["-q", "-z", "conv,ip"]),
    ("triage-protocols", ["-q", "-z", "io,phs"]),
]
LOSSIGHT_TOOLS = ["capture_beacon", "capture_dns_tunnel", "capture_exfil", "capture_report"]


def run_tshark(tshark, pcap):
    t0 = time.perf_counter()
    out = b""
    for _, args in TSHARK_STEPS:
        r = subprocess.run([tshark, "-r", pcap] + args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if r.returncode != 0:
            raise SystemExit("tshark failed: %s" % args)
        out += r.stdout
    ms = (time.perf_counter() - t0) * 1000
    return ms, out, len(TSHARK_STEPS)


def run_lossight(binary, pcap):
    reqs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                        "clientInfo": {"name": "lossight-benchmark", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"}]
    for i, tool in enumerate(LOSSIGHT_TOOLS):
        reqs.append({"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call",
                     "params": {"name": tool, "arguments": {"file": os.path.basename(pcap)}}})
    data = "".join(json.dumps(r) + "\n" for r in reqs).encode()
    t0 = time.perf_counter()
    # Run in the capture's folder with the bare file name, so the path echoed by
    # capture_report (and so the output size) does not depend on the clone location.
    exe = os.path.abspath(binary) if os.sep in binary else binary
    p = subprocess.run([exe, "mcp"], input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       cwd=os.path.dirname(os.path.abspath(pcap)))
    ms = (time.perf_counter() - t0) * 1000
    if p.returncode != 0 or not p.stdout.strip():
        raise SystemExit("lossight mcp failed: " + p.stderr.decode(errors="replace").strip())
    ids = set()
    for line in p.stdout.splitlines():
        d = json.loads(line)
        if "error" in d or d.get("result", {}).get("isError"):
            raise SystemExit("lossight mcp error: " + line.decode()[:300])
        ids.add(d.get("id"))
    missing = [10 + i for i in range(len(LOSSIGHT_TOOLS)) if 10 + i not in ids]
    if missing:
        raise SystemExit("missing MCP responses: %s" % missing)
    return ms, p.stdout, len(LOSSIGHT_TOOLS)


def measure(fn, *args, runs, warmup):
    for _ in range(warmup):
        fn(*args)
    times, out = [], b""
    for _ in range(runs):
        ms, out, calls = fn(*args)
        times.append(ms)
    res = {"calls": calls, "median_ms": statistics.median(times), "min_ms": min(times), "max_ms": max(times)}
    res.update(sizes(out))
    if fn is run_lossight:
        # what an MCP client passes to the model: the text of each tool result
        text = "".join(json.loads(l)["result"]["content"][0]["text"] for l in out.splitlines()
                       if "content" in json.loads(l).get("result", {}))
        res["tool_text"] = sizes(text.encode())
    return res


def sizes(out):
    text = out.decode("utf-8", errors="replace")
    return {"stdout_bytes": len(out), "stdout_chars": len(text), "tokens_est": len(text) / 4}


TSHARK_COMBINED_STEPS = [
    TSHARK_STEPS[0][1],
    TSHARK_STEPS[1][1],
    ["-q", "-z", "conv,tcp", "-z", "conv,ip", "-z", "io,phs"],
]


def run_tshark_combined(tshark, pcap):
    """Same tshark output, but the three statistics share one tshark process (3 commands)."""
    t0 = time.perf_counter()
    out = b""
    for args in TSHARK_COMBINED_STEPS:
        r = subprocess.run([tshark, "-r", pcap] + args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if r.returncode != 0:
            raise SystemExit("tshark failed: %s" % args)
        out += r.stdout
    return (time.perf_counter() - t0) * 1000, out, len(TSHARK_COMBINED_STEPS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pcaps", nargs="+")
    ap.add_argument("--lossight", default=os.environ.get("LOSSIGHT_BIN", "lossight"))
    ap.add_argument("--tshark", default="tshark")
    ap.add_argument("--runs", type=int, default=7)
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    lb = shutil.which(a.lossight) or a.lossight
    tv = subprocess.run([a.tshark, "--version"], stdout=subprocess.PIPE, text=True).stdout.splitlines()[0]
    lv = subprocess.run([lb, "version"], stdout=subprocess.PIPE, text=True).stdout.splitlines()[0]
    meta = {"tshark": tv, "lossight": lv, "platform": platform.platform(), "machine": platform.machine(),
            "cpu": next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
            if os.path.exists("/proc/cpuinfo") else platform.processor(),
            "runs": a.runs, "warmup": a.warmup}
    results = []
    for pcap in a.pcaps:
        size = os.path.getsize(pcap)
        t = measure(run_tshark, a.tshark, pcap, runs=a.runs, warmup=a.warmup)
        l = measure(run_lossight, lb, pcap, runs=a.runs, warmup=a.warmup)
        c = measure(run_tshark_combined, a.tshark, pcap, runs=a.runs, warmup=a.warmup)
        results.append({"pcap": os.path.basename(pcap), "pcap_bytes": size, "tshark": t,
                        "tshark_combined": c, "lossight_mcp": l})
    if a.json:
        print(json.dumps({"meta": meta, "results": results}, indent=1))
        return
    print("tshark:   %s" % meta["tshark"])
    print("lossight: %s" % meta["lossight"])
    print("platform: %s %s, %s" % (meta["platform"], meta["machine"], meta["cpu"]))
    print("timing:   median of %d runs after %d warmup run(s)" % (a.runs, a.warmup))
    print()
    print("%-26s %-16s %5s %10s %12s %12s %18s" % ("pcap", "tool", "calls", "median ms", "stdout bytes", "stdout chars", "~tokens (chars/4)"))
    for r in results:
        rows = [("tshark", "tshark (5 cmds)", r["tshark"]),
                ("tshark_combined", "tshark (3 cmds)", r["tshark_combined"]),
                ("lossight_mcp", "Lossight stdio", r["lossight_mcp"]),
                ("tool_text", "Lossight text", r["lossight_mcp"]["tool_text"])]
        for i, (key, label, m) in enumerate(rows):
            print("%-26s %-16s %5s %10s %12d %12d %18.0f" % (
                "%s (%d B)" % (r["pcap"], r["pcap_bytes"]) if i == 0 else "", label,
                m.get("calls", ""), ("%.1f" % m["median_ms"]) if "median_ms" in m else "",
                m["stdout_bytes"], m["stdout_chars"], m["tokens_est"]))
    print()
    print("Lossight stdio = every JSON-RPC response line, including the initialize reply and JSON string escaping.")
    print("Lossight text  = the tool-result text an MCP client hands to the model (compact JSON).")


if __name__ == "__main__":
    main()
