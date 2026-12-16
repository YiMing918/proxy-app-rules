#!/usr/bin/env python3
"""由 mihomo/mihomo-universal.yaml 机械生成 mihomo/mihomo-mrs.yaml。

2026-12-12 补 mihomo 二进制规则格式：通用版的 GEOSITE/GEOIP 规则
在本版换成 MetaCubeX/meta-rules-dat 的 .mrs rule-providers
（behavior domain/ipcidr，format mrs），分组/默认/顺位/兜底/DNS
口径与通用版逐项一致；去广告 classical 文本集照旧（mrs 只支持
domain/ipcidr 两类行为，classical 混排集没有 mrs 形态）。
DNS nameserver-policy 同步换 rule-set: 引用，不再依赖 geodata 库。
钉版：从现有 mihomo-mrs.yaml 里读 MetaCubeX 当前钉版并原样保留
（每日 update_pins.py 前移钉版后本脚本在工作流里重跑，结构跟
通用版、钉版跟上游，两头不漂）；首次生成用参数传钉版。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "mihomo", "mihomo-universal.yaml")
DST = os.path.join(ROOT, "mihomo", "mihomo-mrs.yaml")
PIN_RE = re.compile(r"gh/MetaCubeX/meta-rules-dat@([0-9a-f]{12})/")


def provider_name(kind, cat):
    return ("geoip-" if kind == "GEOIP" else "geosite-") + \
        cat.lower().replace("!", "not-")


def main():
    pin = sys.argv[1] if len(sys.argv) > 1 else None
    if not pin and os.path.exists(DST):
        m = PIN_RE.search(open(DST, encoding="utf-8").read())
        pin = m.group(1) if m else None
    if not pin:
        raise SystemExit("缺 MetaCubeX 钉版：首次生成请传 12 位提交号参数")
    text = open(SRC, encoding="utf-8").read()
    lines = text.splitlines()
    providers = {}
    out_rules = []
    in_rules = False
    for line in lines:
        if line.startswith("rules:"):
            in_rules = True
            out_rules.append(line)
            continue
        if in_rules:
            if line and not line.startswith((" ", "-")):
                in_rules = False
            else:
                m = re.match(r"^(\s*- )(GEOSITE|GEOIP),([^,]+),(.+)$", line)
                if m:
                    kind, cat, rest = m.group(2), m.group(3), m.group(4)
                    name = provider_name(kind, cat)
                    providers[name] = (kind, cat.lower())
                    out_rules.append(f"{m.group(1)}RULE-SET,{name},{rest}")
                    continue
        out_rules.append(line)
    text = "\n".join(out_rules) + "\n"
    block = ["  # ---- mrs 二进制规则集（MetaCubeX/meta-rules-dat，"
             "每日自动跟随 meta 分支） ----"]
    for name in sorted(providers):
        kind, cat = providers[name]
        if kind == "GEOIP":
            behavior, path = "ipcidr", f"geo/geoip/{cat}.mrs"
        else:
            behavior, path = "domain", f"geo/geosite/{cat}.mrs"
        block.append(
            f"  {name}:\n"
            f"    {{type: http, behavior: {behavior}, format: mrs, "
            f"interval: 86400, url: \"https://cdn.jsdelivr.net/gh/"
            f"MetaCubeX/meta-rules-dat@{pin}/{path}\", "
            f"path: ./ruleset/{name}.mrs}}")
    text = text.replace("\nproxy-groups:",
                        "\n" + "\n".join(block) + "\n\nproxy-groups:", 1)
    text = text.replace('"geosite:cn,private":',
                        '"rule-set:geosite-cn,geosite-private":')
    text = text.replace('"geosite:geolocation-!cn":',
                        '"rule-set:geosite-geolocation-not-cn":')
    # 通用版已删 mixed-port/allow-lan（防 7890 占用，2026-12-16），
    # 头注释锚点改第一个真实配置键 mode:，不再写死 mixed-port
    head_end = text.index("\nmode:")
    head = ("# ============================================================\n"
            "# mihomo mrs 二进制规则版（2026-12-12 新增）\n"
            "# 由 scripts/gen_mrs.py 从 mihomo-universal.yaml 机械生成，勿手改：\n"
            "# 分组/默认/顺位/兜底/DNS 与通用版逐项一致，唯一差别是\n"
            "# GEOSITE/GEOIP 规则换成 MetaCubeX/meta-rules-dat 的 .mrs\n"
            "# 二进制 rule-providers（加载更快、占内存更小，不用下 geodata 库）；\n"
            "# 去广告 classical 文本集照旧。钉版每日自动跟随 meta 分支。\n"
            "# 用法同通用版：把 proxy-providers 里的订阅链接换成你自己的。\n"
            "# ============================================================")
    text = head + text[head_end:]
    assert "GEOSITE," not in text and "GEOIP," not in text, "仍有未转换的 GEO 规则"
    with open(DST, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"mrs 版生成 OK：{len(providers)} 个 mrs rule-providers，"
          f"钉版 {pin} → mihomo/mihomo-mrs.yaml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
