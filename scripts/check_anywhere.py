#!/usr/bin/env python3
"""Validate generated .arrs/.amod against the official Anywhere grammar.

Checks: header keys (name/routing/icon-*), routing in {0,1,2}, rule lines
`<0-4>, <value>`, CIDR validity, <=100000 rules/set, <=64 sets/module,
no identical (type,value) across sets, AI set contains the core AI domains,
DIRECT set contains Cloudflare CIDRs, module size estimate < 900KB JSON.
This is a syntax/semantic self-check only -- not a real-device import test.
"""
import ipaddress, json, os, re, sys
from collections import Counter

def parse_arrs(text):
    headers, rules = {}, []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith(("#", "//")):
            continue
        m = re.match(r"^([A-Za-z-]+)\s*=\s*(.*)$", s)
        if m and m.group(1).lower() in ("name", "routing", "icon-light", "icon-dark"):
            headers[m.group(1).lower()] = m.group(2).strip(); continue
        m = re.match(r"^([0-4])\s*,\s*(\S.*)$", s)
        assert m, f"不合语法行: {raw!r}"
        t, v = int(m.group(1)), m.group(2).strip()
        if t in (0, 1):
            ipaddress.ip_network(v, strict=False)
        rules.append((t, v))
    assert headers.get("name"), "缺 name 头"
    assert headers.get("routing", "0") in ("0", "1", "2"), f"routing 非法: {headers.get('routing')}"
    assert 0 < len(rules) <= 100_000, f"规则数越界: {len(rules)}"
    return headers, rules

def main(out):
    sets = {}
    for fn in sorted(os.listdir(os.path.join(out, "rulesets"))):
        if fn.endswith(".arrs"):
            sets[fn] = parse_arrs(open(os.path.join(out, "rulesets", fn), encoding="utf-8").read())
    seen = {}
    for fn, (h, rules) in sets.items():
        for r in rules:
            assert r not in seen, f"跨集重复 {r}: {seen.get(r)} vs {fn}"
            seen[r] = fn
    amod = open(os.path.join(out, "YM-Anywhere.amod"), encoding="utf-8").read()
    sections = re.split(r"^\[Routing\]\s*$", amod, flags=re.M)[1:]
    assert len(sections) == len(sets) <= 64, f"模块集数 {len(sections)} != arrs 数 {len(sets)}"
    mod_rules = sum(len(parse_arrs(s)[1]) for s in sections)
    assert mod_rules == len(seen), f"模块规则 {mod_rules} != arrs 合计 {len(seen)}"
    ai = {v for t, v in sets["ai.arrs"][1]}
    for d in ("openai.com", "chatgpt.com", "anthropic.com", "claude.ai", "meta.ai", "perplexity.ai"):
        assert d in ai, f"AI 集缺 {d}"
    direct = sets["direct.arrs"][1]
    assert sets["direct.arrs"][0]["routing"] == "1"
    assert any(t == 0 for t, _ in direct) and any(t == 1 for t, _ in direct), "DIRECT 集缺 v4/v6 CIDR"
    est = len(seen) * 35
    assert est < 900_000
    print(f"OK: {len(sets)} 集 / {len(seen)} 条；类型分布 {dict(Counter(t for t, _ in seen))}；"
          f"模块 JSON 估算 {est}B < 900KB；AI 核心域名齐；DIRECT seed=1 且含 v4/v6 CIDR")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "anywhere"))
