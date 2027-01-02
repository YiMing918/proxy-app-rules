#!/usr/bin/env python3
"""由 surge/Surge.conf 机械生成 surfboard/Surfboard.conf（2026-12-15 补专用版）。

口径：分组名/默认首位/顺位链/地区识别正则/规则顺序/兜底与 Surge 家族
逐项一致，只做 Surfboard 官方语法要求的那几处适配（依据 Surfboard
官方 Profile Syntax Reference，2026-12-15 核对）：
- 测速 URL 必须 http://（proxy-test-url / internet-test-url / 组 url），
  https 的 generate_204 在 Surfboard 会被判不合规，故只换 scheme，
  host/path 不动；
- [General] 只保留 Surfboard 认的键（exclude-simple-hostnames 不在
  官方键表里，删）；
- 带 policy-regex-filter 的组补 include-all-proxies=true：Surfboard 的
  filter 只过滤 policy-path / include-all-proxies / include-other-group
  带进来的成员，不补这句地区组会是空的；
- Surge 的「📥 订阅节点」占位组（policy-path 填订阅链接）与各组的
  include-other-group 引用不带进 Surfboard：Surfboard 在 App 里加订阅、
  靠 include-all-proxies 进组，带进来会与 App 订阅重复；
- load-balance 在 Surfboard 只有 persistent 参数，url/interval/timeout
  删（其余组 interval/tolerance/timeout 照 Surge）；
- RULE-SET,LAN Surfboard 不支持，换成本地网段 IP-CIDR 直连四条；
- [MITM] 段 Surfboard 不认（Android 证书限制），整段删；模块/脚本同理
  不进本文件。
生成后自检：分组集合与 Surge 逐组相同、无 [MITM]、无 https 测速 URL。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "surge", "Surge.conf")
DST = os.path.join(ROOT, "surfboard", "Surfboard.conf")
GENERAL_KEEP = ("dns-server", "encrypted-dns-server", "skip-proxy", "ipv6",
                "test-timeout", "internet-test-url", "proxy-test-url",
                "always-real-ip")
LAN_CIDRS = ("192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12", "127.0.0.0/8")
HEAD = """# ============================================================
# Surfboard 专用配置（安卓，2026-12-15 新增；此前与 Surge 共用一份）
# 由 scripts/gen_surfboard.py 从 surge/Surge.conf 机械生成，勿手改：
# 分组/默认/顺位链/地区识别/规则顺序/兜底与 Surge 家族逐项一致。
# 与 Surge 版的差别只有 Surfboard 官方语法适配：测速 URL 用 http://
# （Surfboard 要求，https 不合规）、地区组补 include-all-proxies=true
# （不补 filter 过滤不到成员、组会空；Surge 的订阅占位组不带进来，
# Surfboard 在 App 里加订阅）、load-balance 只留 persistent、
# RULE-SET,LAN 换本地网段 IP-CIDR 直连、删 [MITM] 段与不认的
# [General] 键。Surfboard 不支持模块/脚本，去广告靠本配置域名规则。
# 测速分档（2026-12-31 站长定）：自动+核心8区 7200 秒（120 分钟）、13顺位 fallback interval=600 秒（10 分钟，2027-01-02 真机卡泰国修复：顺位只测地区代表、结果有效期 7200 秒太长会卡错地区）、故障转移 604800 秒（7 天，近乎停自动测速）、负载均衡无间隔参数；tolerance=50 毫秒真选最快。导入步骤见本文件夹 README.md。
# ============================================================"""


def group_names(text):
    names, in_section = [], False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("["):
            in_section = s.lower() == "[proxy group]"
            continue
        if in_section and s and not s.startswith(("#", ";", "//")):
            names.append(s.split("=", 1)[0].strip())
    return names


def convert(text):
    out, section = [HEAD, ""], None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            section = s.lower()
            if section == "[mitm]":
                continue
            out.append(line)
            continue
        if section == "[mitm]":
            continue
        if section is None:
            continue  # Surge 头注释换成本文件头
        if section == "[general]" and s and not s.startswith("#"):
            key = s.split("=", 1)[0].strip()
            if key not in GENERAL_KEEP:
                continue
            line = line.replace("https://www.bing.com/favicon.ico",
                                "http://www.bing.com/favicon.ico")
        elif section == "[proxy group]" and s and not s.startswith("#"):
            if s.startswith("📥 订阅节点"):
                continue
            line = line.replace(',include-other-group="📥 订阅节点"', "")
            line = line.replace("url=https://www.bing.com/favicon.ico",
                                "url=http://www.bing.com/favicon.ico")
            if "= load-balance," in line:
                line = re.sub(r",url=http://[^,]+,interval=\d+,timeout=\d+",
                              ",persistent=true", line, count=1)
            if "policy-regex-filter=" in line and "include-all-proxies" not in line:
                line = line.replace(",policy-regex-filter=",
                                    ",include-all-proxies=true,policy-regex-filter=", 1)
        elif section == "[rule]" and s.startswith("IP-ASN,"):
            continue  # Surfboard 官方无 IP-ASN 类型，靠同块静态 CIDR 段直连
        elif section == "[rule]" and s == "RULE-SET,LAN,DIRECT":
            out.extend(f"IP-CIDR,{cidr},DIRECT,no-resolve" for cidr in LAN_CIDRS)
            continue
        elif section == "[proxy]" and s.startswith("#"):
            line = "# 节点不在这里写：在 Surfboard 里添加你的订阅，节点会自动进各地区组"
        out.append(line)
    text = "\n".join(out).rstrip() + "\n"
    return text


def main():
    with open(SRC, encoding="utf-8") as fh:
        src = fh.read()
    text = convert(src)
    assert group_names(text) == [n for n in group_names(src) if n != "📥 订阅节点"], \
        "Surfboard 与 Surge 分组不一致（除订阅占位组外应逐组相同）"
    assert "\n[MITM]" not in text, "Surfboard 版不应含 [MITM]"
    assert "url=https://" not in text and "test-url = https://" not in text, \
        "Surfboard 测速 URL 必须 http://"
    assert "\nRULE-SET,LAN" not in text, "Surfboard 不支持 RULE-SET,LAN"
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(DST, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Surfboard 生成 OK：{len(group_names(text))} 组 → surfboard/Surfboard.conf")
    return 0


if __name__ == "__main__":
    sys.exit(main())
