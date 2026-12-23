#!/usr/bin/env python3
"""Generate the Lossight synthetic threat-hunt sample captures.

All addresses, MACs and names are synthetic:
  internal hosts  10.10.0.0/24 (RFC 1918)
  external hosts  192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24 (RFC 5737)
  MACs            02:00:00:00:00:xx (locally administered)
  names           *.example.com, *.example.net (RFC 2606)

Usage:
  python3 generate_sample.py sample-hunt.pcap            # small kit capture
  python3 generate_sample.py --scale 60 large-hunt.pcap  # larger capture for scale tests

Requires: pip install scapy
"""
import argparse, random
from scapy.all import Ether, IP, TCP, UDP, DNS, DNSQR, DNSRR, Raw, wrpcap
from scapy.layers.tls.handshake import TLSClientHello, TLSServerHello
from scapy.layers.tls.extensions import TLS_Ext_ServerName, ServerName
from scapy.layers.tls.record import TLS

GW_MAC = "02:00:00:00:00:01"
HOST_MAC = {"10.10.0.10": "02:00:00:00:00:10", "10.10.0.11": "02:00:00:00:00:11",
            "10.10.0.12": "02:00:00:00:00:12", "10.10.0.53": "02:00:00:00:00:53"}
DNSR = "10.10.0.53"
BASE = 1766400000.0  # 2025-12-22 10:40:00 UTC


def self_uniform(g, a, b):
    return g.r.uniform(a, b)


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.pk = []
        self.ports = {}

    def add(self, t, p):
        p.time = t
        self.pk.append(p)

    def eth(self, src_ip_is_internal_sender, host):
        if src_ip_is_internal_sender:
            return Ether(src=HOST_MAC[host], dst=GW_MAC)
        return Ether(src=GW_MAC, dst=HOST_MAC[host])

    def dns(self, t, host, name, qtype="A", answer=None, nxdomain=False):
        tid = self.r.randint(1, 0x3fff); sp = 53000 + int(host.split(".")[-1])
        self.add(t, self.eth(True, host) / IP(src=host, dst=DNSR, ttl=64) / UDP(sport=sp, dport=53) /
                 DNS(id=tid, rd=1, qd=DNSQR(qname=name, qtype=qtype)))
        resp = DNS(id=tid, qr=1, rd=1, ra=1, qd=DNSQR(qname=name, qtype=qtype))
        if nxdomain:
            resp.rcode = 3
        elif answer:
            resp.an = DNSRR(rrname=name, type=qtype, ttl=300, rdata=answer)
        self.add(t + self.r.uniform(0.004, 0.03), self.eth(False, host) / IP(src=DNSR, dst=host, ttl=64) /
                 UDP(sport=53, dport=sp) / resp)

    def tcp(self, t0, host, dst, dport, out_payloads, in_payloads, sport=None, gap=0.004):
        """One TCP session: handshake, alternating data, close. Returns nothing."""
        sport = sport or self.r.randint(49152, 60999)
        eo, ei = self.eth(True, host), self.eth(False, host)
        cs, ss = self.r.randint(1000, 2**31), self.r.randint(1000, 2**31)
        t = t0
        self.add(t, eo / IP(src=host, dst=dst, ttl=64) / TCP(sport=sport, dport=dport, flags="S", seq=cs)); t += 0.018
        self.add(t, ei / IP(src=dst, dst=host, ttl=53) / TCP(sport=dport, dport=sport, flags="SA", seq=ss, ack=cs + 1)); t += 0.0006
        self.add(t, eo / IP(src=host, dst=dst, ttl=64) / TCP(sport=sport, dport=dport, flags="A", seq=cs + 1, ack=ss + 1)); t += 0.004
        cseq, sseq = cs + 1, ss + 1
        steps = max(len(out_payloads), len(in_payloads))
        for i in range(steps):
            if i < len(out_payloads):
                d = out_payloads[i]
                self.add(t, eo / IP(src=host, dst=dst, ttl=64) / TCP(sport=sport, dport=dport, flags="PA", seq=cseq, ack=sseq) / Raw(d))
                cseq += len(d); t += gap
                if i % 4 == 3 or len(out_payloads) < 8:
                    self.add(t, ei / IP(src=dst, dst=host, ttl=53) / TCP(sport=dport, dport=sport, flags="A", seq=sseq, ack=cseq)); t += 0.0004
            if i < len(in_payloads):
                d = in_payloads[i]
                self.add(t, ei / IP(src=dst, dst=host, ttl=53) / TCP(sport=dport, dport=sport, flags="PA", seq=sseq, ack=cseq) / Raw(d))
                sseq += len(d); t += gap
                self.add(t, eo / IP(src=host, dst=dst, ttl=64) / TCP(sport=sport, dport=dport, flags="A", seq=cseq, ack=sseq)); t += 0.0004
        self.add(t, eo / IP(src=host, dst=dst, ttl=64) / TCP(sport=sport, dport=dport, flags="FA", seq=cseq, ack=sseq)); t += 0.017
        self.add(t, ei / IP(src=dst, dst=host, ttl=53) / TCP(sport=dport, dport=sport, flags="FA", seq=sseq, ack=cseq + 1)); t += 0.0006
        self.add(t, eo / IP(src=host, dst=dst, ttl=64) / TCP(sport=sport, dport=dport, flags="A", seq=cseq + 1, ack=sseq + 1))

    def rand(self, n):
        # random payload bytes with 0xFF removed, so filler never looks like Telnet IAC negotiation
        return bytes(self.r.randrange(255) for _ in range(n))

    def tls_hello(self, name):
        return bytes(TLS(type=22, version=0x0301) / TLSClientHello(
            version=0x0303, gmt_unix_time=0, random_bytes=self.rand(28), sid=b"",
            ciphers=[0x1301, 0x1302, 0xC02F, 0xC030],
            ext=[TLS_Ext_ServerName(servernames=[ServerName(servername=name)])]))

    def tls_server(self):
        return bytes(TLS(type=22, version=0x0303) / TLSServerHello(
            version=0x0303, gmt_unix_time=0, random_bytes=self.rand(28), sid=b"", cipher=0x1301))


def build(scale=1, seed=2026):
    g = Gen(seed)
    hosts = ["10.10.0.10", "10.10.0.11", "10.10.0.12"]
    duration = 12 * 60 * scale if scale > 1 else 12 * 60

    # --- normal background: DNS lookups + HTTPS (TLS with SNI) + HTTP browsing ---
    sites = [("www.example.com", "192.0.2.10"), ("cdn.example.com", "192.0.2.20"),
             ("shop.example.com", "198.51.100.10"), ("mail.example.com", "198.51.100.20")]
    n_bg = 10 * scale
    span = 800.0 * scale
    visits = []
    for k, h in enumerate(hosts[:2]):
        cnt = n_bg // 2 + (1 if k == 0 and n_bg % 2 else 0)
        tt = BASE + 3 + k * 37
        for j in range(cnt):
            visits.append((tt, h, j + k))
            tt += (span / max(cnt, 1)) * self_uniform(g, 0.35, 1.65)
    for i, (t, h, j) in enumerate(sorted(visits)):
        name, ip = sites[j % len(sites)]
        g.dns(t, h, name, "A", ip)
        if i % 4 == 3:
            body = ("GET /index.html HTTP/1.1\r\nHost: %s\r\nUser-Agent: Mozilla/5.0\r\nAccept: */*\r\n\r\n" % name).encode()
            resp = b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: 512\r\n\r\n" + b"<html>" + b"x" * 500
            g.tcp(t + 0.05, h, ip, 80, [body], [resp])
        else:
            out = [g.tls_hello(name)] + [g.rand(g.r.randint(40, 300))]
            inb = [g.tls_server() + g.rand(g.r.randint(300, 700))] + [g.rand(g.r.randint(400, 900)) for _ in range(g.r.randint(1, 3))]
            g.tcp(t + 0.05, h, ip, 443, out, inb)
    # a few ordinary NTP-free DNS AAAA lookups
    for i in range(3 * scale):
        g.dns(BASE + 30 + i * 97, hosts[i % 2], "www.example.com", "AAAA", "2001:db8::10")

    # --- periodic C2 beacon: one host checks in to 203.0.113.50:443 every ~60 s ---
    n_beacon = 9 * scale
    for i in range(n_beacon):  # distinct client ports per check-in
        tb = BASE + 5 + i * 60 + g.r.uniform(-0.3, 0.3)
        g.tcp(tb, "10.10.0.11", "203.0.113.50", 443,
              [g.tls_hello("update.example.net"), g.rand(96)],
              [g.tls_server() + g.rand(280)], sport=49700 + i)

    # --- DNS tunneling: long, high-entropy TXT labels under t.example.net ---
    n_dns = 20 * scale
    for i in range(n_dns):
        lab = "".join(g.r.choice("abcdefghijklmnopqrstuvwxyz234567") for _ in range(52))
        g.dns(BASE + 200 + i * 0.9, "10.10.0.12", lab + ".t.example.net", "TXT")

    # --- outbound exfiltration spike: large one-way upload to a rare external host ---
    n_ex = 30 + 20 * (scale - 1)
    g.tcp(BASE + 420, "10.10.0.10", "198.51.100.77", 443,
          [g.tls_hello("files.example.net")] + [g.rand(1400) for _ in range(n_ex)],
          [g.tls_server() + g.rand(90)], gap=0.002)

    g.pk.sort(key=lambda p: float(p.time))
    return g.pk


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--scale", type=int, default=1)
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    pk = build(a.scale, a.seed)
    wrpcap(a.out, pk)
    print("%s: %d packets" % (a.out, len(pk)))
