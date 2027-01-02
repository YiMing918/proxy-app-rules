#!/usr/bin/env python3
"""由 surge/Surge.conf 机械生成 egern/Egern.yaml（2026-12-12 补 Egern 家族）。

口径：分组名/默认首位/顺位链/地区识别正则/规则顺序/兜底与 Surge 家族
逐项一致，不另立一套。Egern 官方支持 Surge 规则集（rule_set 直接引
Surge .list），故规则集 URL 与 Surge 共用同一上游同一钉版，每日
update_pins.py 前移钉版时两份一起动；本脚本在自动更新工作流里
于 update_pins 之后重跑，Surge 结构若人工改动，Egern 同轮跟上，
防两份漂移。生成后自检：引用闭环（组内 policies、规则 policy
都必须存在）、default 兜底压尾且指向漏网之鱼。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "surge", "Surge.conf")
DST = os.path.join(ROOT, "egern", "Egern.yaml")
SUB_GROUP = "📥 订阅节点"
TYPE_MAP = {"select": "select", "url-test": "auto_test",
            "fallback": "fallback", "load-balance": "load_balance"}


def q(s):
    return json.dumps(s, ensure_ascii=False)


def parse_surge(text):
    groups, rules, section = [], [], None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("["):
            section = s.lower()
            continue
        if not s or s.startswith(("#", ";", "//")):
            continue
        if section == "[proxy group]" and "=" in s:
            name, rest = s.split("=", 1)
            if name.strip() == SUB_GROUP:
                continue  # Surge 订阅占位组由下面 external 组同名承接
            filt = None
            m = re.search(r",policy-regex-filter=(.*)$", rest)
            if m:
                filt = m.group(1).strip()
                rest = rest[:m.start()]
            parts = [p.strip() for p in rest.split(",")]
            gtype, members, opts = parts[0], [], {}
            for p in parts[1:]:
                if p.startswith(("include-other-group=", "include-all-proxies=")):
                    continue  # Surge 成员来源参数，Egern 用 policies+flatten 承接
                if "=" in p and p.split("=", 1)[0] in (
                        "url", "interval", "tolerance", "timeout"):
                    k, v = p.split("=", 1)
                    opts[k] = v
                elif p:
                    members.append(p)
            groups.append({"name": name.strip(), "type": gtype,
                           "members": members, "filter": filt,
                           "opts": opts})
        elif section == "[rule]":
            rules.append(s)
    return groups, rules


def main():
    with open(SRC, encoding="utf-8") as fh:
        groups, rules = parse_surge(fh.read())
    names = [g["name"] for g in groups]
    assert len(names) == len(set(names)), "Surge 分组重名"
    out = []
    out.append("# ============================================================")
    out.append("# Egern 完整配置（iOS / iPadOS，2026-12-12 新增家族）")
    out.append("# 由 scripts/gen_egern.py 从 surge/Surge.conf 机械生成，勿手改：")
    out.append("# 分组/默认/顺位链/地区识别/规则顺序/兜底与 Surge 家族逐项一致。")
    out.append("# QuixoticHeart 规则集引 Egern 原生 .yaml（Surge .list 路径机械映射），钉版同 Surge，")
    out.append("# 每日自动更新同轮前移。测速分档（2026-12-31 站长定）：自动+核心8区 interval=7200 秒（120 分钟）、13顺位 fallback interval=600 秒（10 分钟，2027-01-02 真机卡泰国修复：顺位只测地区代表、结果有效期 7200 秒太长会卡错地区）、故障转移 interval=0（停自动健康检查）；负载均衡 Egern 官方无 interval/timeout 字段，不写（无停测开关）；tolerance=50 毫秒真选最快。")
    out.append("# 用法：把下面「📥 订阅节点」的 url 换成你自己的订阅链接，其余不用动。")
    out.append("# 导入步骤与各家族出入见本文件夹 README.md。")
    out.append("# ============================================================")
    out.append("")
    out.append("ipv6: false")
    out.append("vif_only: true")
    out.append("hijack_dns:")
    out.append("  - '*:53'")
    out.append("proxy_latency_test_url: https://www.bing.com/favicon.ico")
    out.append("direct_latency_test_url: https://www.bing.com/favicon.ico")
    out.append("real_ip_domains:")
    for d in ("*.lan", "*.local", "*.msftconnecttest.com",
              "*.msftncsi.com", "*.srv.nintendo.net",
              "*.stun.playstation.net", "*.xboxlive.com",
              "*.battlenet.com", "*.blizzard.com", "*.music.163.com",
              "*.126.net"):
        out.append(f'  - "{d}"')
    out.append("")
    out.append("dns:")
    out.append("  bootstrap:")
    out.append("    - 223.5.5.5")
    out.append("    - 119.29.29.29")
    out.append("  upstreams:")
    out.append("    国内加密:")
    out.append("      - https://dns.alidns.com/dns-query")
    out.append("      - https://doh.pub/dns-query")
    out.append("    国外加密:")
    out.append("      - https://dns.cloudflare.com/dns-query")
    out.append("      - https://dns.google/dns-query")
    out.append("  forward:")
    out.append("    - domain_suffix:")
    out.append('        match: "cn"')
    out.append("        value: 国内加密")
    out.append("    - wildcard:")
    out.append("        match: '*'")
    out.append("        value: 国外加密")
    out.append("")
    out.append("policy_groups:")
    out.append("  - external:")
    out.append(f"      name: {q(SUB_GROUP)}")
    out.append("      type: select")
    out.append("      urls:")
    out.append('        - "https://example.com/把这里换成你的订阅链接"')
    out.append("      update_interval: 86400")
    for g in groups:
        etype = TYPE_MAP[g["type"]]
        out.append(f"  - {etype}:")
        out.append(f"      name: {q(g['name'])}")
        members = list(g["members"])
        if g["filter"]:
            members = [SUB_GROUP] + members
            out.append("      policies:")
            for m in members:
                out.append(f"        - {q(m)}")
            out.append("      flatten: true")
            out.append(f"      filter: {q(g['filter'])}")
        elif members:
            out.append("      policies:")
            for m in members:
                out.append(f"        - {q(m)}")
        if etype in ("auto_test", "fallback"):
            interval = g["opts"].get("interval", "7200")
            if interval == "604800":
                # Surge 系无停测开关，用 604800（7 天）近乎停测；Egern
                # 官方 fallback interval=0 即停自动健康检查，映射为 0，
                # 不许把 Surge 的 604800 照抄进 Egern（2026-12-31 事故）。
                interval = "0"
            out.append(f"      interval: {interval}")
            if etype == "auto_test":
                out.append(
                    f"      tolerance: {g['opts'].get('tolerance', '20')}")
            out.append(f"      timeout: {g['opts'].get('timeout', '5')}")
        # load_balance：Egern 官方文档只有 algorithm，无 interval/timeout
        # 字段（interval 仅 auto_test/fallback 有效），不写无效字段；
        # 其健康检查无停测开关，靠默认行为。
    out.append("")
    out.append("rules:")
    for cidr in ("192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12",
                 "127.0.0.0/8"):
        out.append("  - ip_cidr:")
        out.append(f"      match: {cidr}")
        out.append("      policy: DIRECT")
        out.append("      no_resolve: true")
    rule_policies = []
    for r in rules:
        parts = r.split(",")
        kind = parts[0].strip().upper()
        if kind in ("RULE-SET", "DOMAIN-SET"):
            url, policy = parts[1].strip(), parts[2].strip()
            if url == "LAN":
                continue
            m_qh = re.match(r"(https://(?:cdn|testingcf)\.jsdelivr\.net/gh/QuixoticHeart/rule-set@[0-9a-f]{12}/)surge/([a-z0-9-]+)\.list$", url)
            if m_qh:
                url = f"{m_qh.group(1)}egern/{m_qh.group(2)}.yaml"
            out.append("  - rule_set:" if kind == "RULE-SET" else "  - domain_set:")
            out.append(f"      match: {q(url)}")
            out.append(f"      policy: {q(policy)}")
            out.append("      update_interval: 86400")
            rule_policies.append(policy)
        elif kind == "DOMAIN-WILDCARD":
            # Egern 无 wildcard 类型，换等价 domain_regex（* -> .*，全锚定）
            pat = "^" + re.escape(parts[1].strip()).replace(r"\*", ".*") + "$"
            out.append("  - domain_regex:")
            out.append(f"      match: {q(pat)}")
            out.append(f"      policy: {q(parts[2].strip())}")
            rule_policies.append(parts[2].strip())
        elif kind in ("DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"):
            key = {"DOMAIN": "domain", "DOMAIN-SUFFIX": "domain_suffix",
                   "DOMAIN-KEYWORD": "domain_keyword"}[kind]
            out.append(f"  - {key}:")
            out.append(f"      match: {q(parts[1].strip())}")
            out.append(f"      policy: {q(parts[2].strip())}")
            rule_policies.append(parts[2].strip())
        elif kind in ("IP-CIDR", "IP-CIDR6"):
            # 尊重源行 no-resolve：Cloudflare 全段直连故意不带（带了域名
            # 请求跳过、治不了绕圈），Telegram 段带了就照带
            out.append("  - ip_cidr:" if kind == "IP-CIDR" else "  - ip_cidr6:")
            out.append(f"      match: {parts[1].strip()}")
            out.append(f"      policy: {q(parts[2].strip())}")
            if any(p.strip() == "no-resolve" for p in parts[3:]):
                out.append("      no_resolve: true")
            rule_policies.append(parts[2].strip())
        elif kind == "IP-ASN":
            out.append("  - asn:")
            out.append(f"      match: {q('AS' + parts[1].strip())}")
            out.append(f"      policy: {q(parts[2].strip())}")
            rule_policies.append(parts[2].strip())
        elif kind == "GEOIP":
            out.append("  - geoip:")
            out.append(f"      match: {parts[1].strip()}")
            out.append(f"      policy: {q(parts[2].strip())}")
            out.append("      no_resolve: true")
            rule_policies.append(parts[2].strip())
        elif kind == "FINAL":
            out.append("  - default:")
            out.append(f"      policy: {q(parts[1].strip())}")
            rule_policies.append(parts[1].strip())
        else:
            raise SystemExit(f"未识别的 Surge 规则类型 {kind}，生成中止：{r}")
    text = "\n".join(out) + "\n"
    known = set(names) | {SUB_GROUP, "DIRECT", "REJECT"}
    for g in groups:
        for m in g["members"]:
            assert m in known, f"组 {g['name']} 引用不存在的 {m}"
    for p in rule_policies:
        assert p in known, f"规则引用不存在的策略 {p}"
    assert rule_policies[-1] == "🐟 漏网之鱼", "兜底必须压尾指向漏网之鱼"
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(DST, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Egern 生成 OK：{len(groups)} 组 + 订阅组，{len(rule_policies)} 条规则"
          f"（另含私有直连 4 条）→ egern/Egern.yaml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
