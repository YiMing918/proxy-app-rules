#!/usr/bin/env python3
"""Prototype: Shadowrocket [Rule] -> Anywhere .arrs sets + one .amod module.

Official format (NodePassProject/Anywhere Documentations/Routing.md, Module.md):
  .arrs: header lines `name = ...`, `routing = 0|1|2` (Default/Direct/Reject,
         first import only), rule lines `<type>, <value>` with type
         0=IPv4 CIDR 1=IPv6 CIDR 2=Domain Suffix 3=Domain Keyword 4=Process Name.
  .amod: [Module] header, then repeated [Routing] sections, each an .arrs body.
  The proxy target is NOT in the file: a set's action (Default/PROXY/DIRECT/
  REJECT/specific proxy/chain) is assigned per set in the app. There are no
  proxy groups, url-test, fallback, regex region filters or intervals to emit.

Conversion rules / losses (all recorded in conversion-report.json):
  DOMAIN-SUFFIX -> 2 ; DOMAIN -> 2 (broadens to subdomains, flagged)
  DOMAIN-KEYWORD -> 3 ; IP-CIDR -> 0 ; IP-CIDR6 -> 1 ; PROCESS-NAME -> 4
  DOMAIN-WILDCARD -> 3 with the longest literal token (approximation, flagged)
  RULE-SET,<url>,<target> -> NOT expanded offline; recorded as pending.
    With --expand-dir DIR, a local file named after the URL basename
    (e.g. ai.list) is parsed as Shadowrocket-style rules and merged into
    the target set. cn.list/ad/proxy must not be expanded blindly:
    cn.list alone is >100k rules (per-set cap) and is replaced by the
    built-in Country Bypass; see report.
  IP-ASN / GEOIP / FINAL -> dropped, recorded (GEOIP,CN -> Country Bypass;
    FINAL -> Anywhere default route).
  Identical (type,value) in several targets: first occurrence in the source
  rule order wins (Shadowrocket is sequential; Anywhere ties go to the set
  higher in the Routing list / earlier in the module, so sets are emitted
  in first-occurrence order and duplicates removed).
  Ancestor/descendant suffix overlaps across targets are reported: Anywhere
  always lets the deeper suffix win, which can differ from source order.
"""
import argparse, ipaddress, json, os, re, sys
from collections import OrderedDict

# target -> (file slug, seed routing, manual assignment instruction)
ASSIGN = {
    "DIRECT": ("direct", 1, "DIRECT（routing=1 首次导入自动种下）"),
    "REJECT": ("reject", 2, "REJECT（routing=2 首次导入自动种下）"),
    "🤖 AI服务": ("ai", 0, "手动指派美国节点（默认美国；顺位：美→日→新→韩→马→泰，无港台，文件表达不了）"),
    "📺 YouTube": ("youtube", 0, "手动指派日本节点（默认日本；顺位：日→新→美→韩，无港台）"),
    "🔍 Google服务": ("google", 0, "手动指派节点选择（默认节点选择；顺位：日→新→美→韩，无港台）"),
    "🔔 FCM推送": ("fcm", 0, "手动指派新加坡节点（顺位：新→日→美…无港台）"),
    "✈️ Telegram": ("telegram", 0, "手动指派新加坡节点（顺位：新→美→日…无港台）"),
    "🎬 流媒体": ("streaming", 0, "手动指派节点选择（默认节点选择；顺位：日→新→美→韩，无港台）"),
    "🎮 游戏平台": ("games", 0, "手动指派节点选择（默认节点选择；顺位：日→新→美→韩，无港台）"),
    "🐙 GitHub": ("github", 0, "手动指派节点选择（默认节点选择；顺位：日→新→美→韩，无港台）"),
    "📱 社交媒体": ("social", 0, "手动指派日本节点（默认日本；顺位：日→新→美→韩，无港台）"),
    "💰 支付平台": ("payment", 0, "手动指派美国节点（顺位：美→加→英→德）"),
    "₿ 加密货币": ("crypto", 0, "手动指派美国节点（默认美国；顺位：美→加→英→德，无港台）"),
    "⏩ 测速": ("speedtest", 0, "手动指派节点选择（默认与顺位都只节点选择）"),
    "🚀 节点选择": ("proxy", 0, "Default/PROXY（跟随当前选中的默认节点）"),
    "📺 哔哩哔哩": ("bilibili", 1, "DIRECT（现行组默认 DIRECT，routing=1 种下）"),
    "🍎 苹果服务": ("apple", 1, "DIRECT（现行组默认 DIRECT，routing=1 种下）"),
    "Ⓜ️ 微软服务": ("microsoft", 1, "DIRECT（现行组默认 DIRECT，routing=1 种下）"),
    "🖥️ 远控工具": ("remote", 1, "DIRECT（现行组默认 DIRECT，routing=1 种下）"),
    "🛑 广告拦截": ("adblock", 2, "REJECT（routing=2 种下）；或用内置 Purify/ADBlock，二选一别叠"),
    "🐟 漏网之鱼": ("final", 0, "无规则可写：Anywhere 未命中走默认节点，默认节点手动选新加坡（顺位首位）"),
}
TYPEMAP = {"IP-CIDR": 0, "IP-CIDR6": 1, "DOMAIN-SUFFIX": 2, "DOMAIN": 2,
           "DOMAIN-KEYWORD": 3, "PROCESS-NAME": 4}

def slugify(target):
    return ASSIGN.get(target, (re.sub(r"[^a-z0-9]+", "-", target.lower()).strip("-") or "set", 0, "手动指派"))[0]

def convert_rule(parts, report, origin):
    """Return (target, (type, value)) or None; record losses in report."""
    kind = parts[0].strip().upper()
    if kind == "RULE-SET" and len(parts) >= 3:
        report["remote_rule_sets"].append({"url": parts[1].strip(), "target": parts[2].strip(), "origin": origin})
        return None
    if kind in ("GEOIP", "FINAL", "IP-ASN") or kind not in TYPEMAP and kind != "DOMAIN-WILDCARD":
        report["dropped"].append({"rule": ",".join(parts), "origin": origin,
            "reason": {"GEOIP": "无 GEOIP 类型；CN 直连改用内置 Country Bypass=中国",
                       "FINAL": "无 FINAL；未命中走 Anywhere 默认节点",
                       "IP-ASN": "无 IP-ASN 类型；须在管线里展开 ASN→CIDR 或放弃"}.get(kind, f"不支持的类型 {kind}")})
        return None
    # target is last field unless trailing no-resolve
    fields = [p.strip() for p in parts]
    if fields[-1] == "no-resolve":
        fields.pop()
    value, target = fields[1], fields[-1]
    if kind == "DOMAIN":
        report["approximations"].append({"rule": ",".join(parts), "origin": origin,
            "note": "DOMAIN 精确域名 -> 2 后缀，连子域名一起命中（变宽）"})
    if kind == "DOMAIN-WILDCARD":
        tokens = [t for t in re.split(r"[*.\-]", value) if len(t) >= 4]
        token = max(tokens, key=len) if tokens else value.replace("*", "")
        report["approximations"].append({"rule": ",".join(parts), "origin": origin,
            "note": f"DOMAIN-WILDCARD -> 3 关键词 {token!r}（近似，可能误命中）"})
        return target, (3, token.lower())
    t = TYPEMAP[kind]
    if t in (0, 1):
        try:
            net = ipaddress.ip_network(value, strict=False)
        except ValueError:
            report["dropped"].append({"rule": ",".join(parts), "origin": origin, "reason": "CIDR 不合法"})
            return None
        value = str(net)
        t = 0 if net.version == 4 else 1  # 源里 CF v6 段标 IP-CIDR，按地址版本定型
    else:
        value = value.lower()
    return target, (t, value)

def parse_rules(lines, report, origin, fixed_target=None):
    out = []
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith(("#", ";", "//")):
            continue
        parts = s.split(",")
        if fixed_target and parts[0].strip().upper() in TYPEMAP:
            core = [p for p in parts if p.strip() != "no-resolve"]
            if len(core) == 2:
                parts = core + [fixed_target]  # bare list lines: TYPE,value[,no-resolve]
        r = convert_rule(parts, report, origin)
        if r:
            out.append(r)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="shadowrocket/Shadowrocket.conf",
                    help="Shadowrocket.conf 路径（默认仓内现行版，每日管线直接跑）")
    ap.add_argument("--out", default="anywhere",
                    help="输出目录（默认仓内 anywhere/）")
    ap.add_argument("--expand-dir", help="本地已下载的 .list 目录（按 URL 文件名匹配）")
    a = ap.parse_args()

    text = open(a.src, encoding="utf-8").read()
    section, rule_lines = None, []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            section = s.lower(); continue
        if section == "[rule]":
            rule_lines.append(line)

    report = {"source": a.src, "remote_rule_sets": [], "dropped": [],
              "approximations": [], "duplicates_removed": [], "overlaps": [], "sets": {}}
    converted = parse_rules(rule_lines, report, "shadowrocket [Rule]")

    if a.expand_dir:
        for rs in list(report["remote_rule_sets"]):
            local = os.path.join(a.expand_dir, os.path.basename(rs["url"]))
            if os.path.exists(local):
                converted += parse_rules(open(local, encoding="utf-8").read().splitlines(),
                                         report, local, fixed_target=rs["target"])
                rs["expanded_from"] = local

    sets = OrderedDict()          # target -> list[(type,value)] first-occurrence order
    seen = {}                     # (type,value) -> target (first wins)
    for target, rule in converted:
        if rule in seen:
            if seen[rule] != target:
                report["duplicates_removed"].append(
                    {"rule": f"{rule[0]}, {rule[1]}", "kept": seen[rule], "removed_from": target})
            continue
        seen[rule] = target
        sets.setdefault(target, []).append(rule)

    # ancestor/descendant suffix overlaps across targets (specificity vs order)
    suffixes = [(v, t) for (ty, v), t in seen.items() if ty == 2]
    for v, t in suffixes:
        labels = v.split(".")
        for i in range(1, len(labels)):
            anc = ".".join(labels[i:])
            owner = seen.get((2, anc))
            if owner and owner != t:
                report["overlaps"].append({"deeper": v, "deeper_target": t,
                                           "ancestor": anc, "ancestor_target": owner,
                                           "note": "Anywhere 深后缀恒胜，与源顺序无关"})

    os.makedirs(os.path.join(a.out, "rulesets"), exist_ok=True)
    module = ["name = YM 分流（Anywhere）",
              "description = 由 Shadowrocket 现行规则机械转换；国内直连靠 Country Bypass=中国，AI 等业务集导入后在 App 内手动指派节点（顺位/测速文件表达不了）。", ""]
    for target, rules in sets.items():
        slug, seed, assign = ASSIGN.get(target, (slugify(target), 0, "手动指派"))
        assert len(rules) <= 100_000, f"{target} 超 100000 条上限"
        name = f"YM·{target}" if target not in ("DIRECT", "REJECT") else f"YM·{'国内直连' if target=='DIRECT' else '拒绝'}"
        body = [f"name = {name}", f"routing = {seed}",
                f"# 导入后指派：{assign}"]
        body += [f"{t}, {v}" for t, v in rules]
        with open(os.path.join(a.out, "rulesets", f"{slug}.arrs"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(body) + "\n")
        module += ["[Routing]", ""] + body + [""]
        report["sets"][target] = {"file": f"rulesets/{slug}.arrs", "rules": len(rules),
                                  "seed_routing": seed, "assignment": assign}
    assert len(sets) <= 64, "模块规则集超 64 上限"
    with open(os.path.join(a.out, "YM-Anywhere.amod"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(module).rstrip() + "\n")
    # rough module JSON size estimate: official doc ~35 bytes/domain rule
    total = sum(len(r) for r in sets.values())
    report["totals"] = {"sets": len(sets), "rules": total,
                        "module_json_estimate_bytes": total * 35,
                        "module_json_limit_bytes": 900_000}
    with open(os.path.join(a.out, "conversion-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(f"sets={len(sets)} rules={total} remote_pending="
          f"{sum(1 for r in report['remote_rule_sets'] if 'expanded_from' not in r)} "
          f"dropped={len(report['dropped'])} approx={len(report['approximations'])} "
          f"dup={len(report['duplicates_removed'])} overlaps={len(report['overlaps'])}")
    for t, s in report["sets"].items():
        print(f"  {t}: {s['rules']} 条 seed={s['seed_routing']} -> {s['file']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
