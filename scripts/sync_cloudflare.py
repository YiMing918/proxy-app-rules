#!/usr/bin/env python3
"""Cloudflare 全段直连自动同步（2026-12-21 真机事故后新增）。

病根：挂 Cloudflare 的站解析到 CF 地址，GEOIP 判不进 CN、又没被域名
规则接住时落兜底走自有 CF 节点，请求经自己的节点绕回 CF，TLS 握手
失败（ERR_SSL_PROTOCOL_ERROR）。治法不是逐站加域名规则，而是整段直连：
- 支持 IP-ASN 的客户端（Loon/Surge/小火箭/圈X/Egern/Stash/mihomo）加一条
  IP-ASN,13335,DIRECT：CF 未来新增段当天就覆盖、双栈全覆盖；
- 全部客户端再加官方静态段（ips-v4 15 段 + ips-v6 7 段）作双保险：
  ASN 库没下下来/过期时静态段照样命中，所见即所得；
- IP 块位置压在全部域名规则之后、兜底之前，且不带 no-resolve；
- 2027-01-01 真机补第二层：远程 proxy.list/geolocation 名单含
  cloudflare.com 走节点，Loon/小火箭/圈X 域名类天生优先于 IP 类、
  顺序型家族远程名单行又在 IP 块之前，dash 被送进坏节点报 SSL，
  IP 直连根本轮不到。故各家族本地另加 cloudflare.com/pages.dev/
  workers.dev 域名直连，压在通用国外名单之前（Loon/圈X 靠本地优先
  于订阅/远程），gateway.ai/speed 两个更具体例外保持在前；
- 本脚本每日在 auto-update 工作流里拉官方 ips-v4/ips-v6 对账更新静态段，
  校验不过（段数骤变/含私有段/拉不到）保旧版并以非零码留痕，绝不写坏。

口径：只动标记块（# >>> cloudflare-direct ... # <<< cloudflare-direct）
与 JSON 里的 CF 规则条目，分组/默认/测速/基本模式一概不动；
公开仓不写任何私人域名。生成件（Egern/Surfboard/mrs/Karing/Exclave 备份）
由各自 gen 脚本从源配置重生成，本脚本只改源文件。
"""
import ipaddress
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "scripts", "cloudflare_ips.json")
SRC_V4 = "https://www.cloudflare.com/ips-v4"
SRC_V6 = "https://www.cloudflare.com/ips-v6"
BEGIN = "cloudflare-direct >>>"
END = "<<< cloudflare-direct"
COMMENT = ("Cloudflare 全段直连：挂 CF 的站不再被送进自有 CF 节点绕圈报 SSL 错误；"
           "cloudflare.com/pages.dev/workers.dev 已另有本地域名直连压远程名单（2027-01-01），"
           "其余域名规则优先（AI/YouTube 等照走节点），只有没被域名规则接住的 CF 站才靠本块直连；"
           "不带 no-resolve；静态段由 scripts/sync_cloudflare.py 每日拉官方自动更新，勿手改标记块内。")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "proxy-app-rules-cf-sync"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def parse_cidrs(text, version):
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        net = ipaddress.ip_network(s)  # 畸形直接抛，整轮保旧版
        assert net.version == version, f"版本不对：{s}"
        assert net.is_global, f"非公网段，拒绝写入：{s}"
        out.append(str(net))
    return out


def load_store():
    if os.path.exists(STORE):
        return json.load(open(STORE, encoding="utf-8"))
    return {"ipv4": [], "ipv6": []}


def get_ips(offline):
    old = load_store()
    if offline:
        return old["ipv4"], old["ipv6"], "offline（用仓内留底）"
    v4 = parse_cidrs(fetch(SRC_V4), 4)
    v6 = parse_cidrs(fetch(SRC_V6), 6)
    # 防掏空/改版式：段数与已知锚点对不上就保旧版留痕（同 update_pins 口径）
    for name, new, prev, lo, hi in (("ips-v4", v4, old["ipv4"], 10, 40),
                                    ("ips-v6", v6, old["ipv6"], 4, 30)):
        assert lo <= len(new) <= hi, f"{name} 段数异常 {len(new)}，保旧版"
        if prev and len(new) < len(prev) * 0.7:
            raise AssertionError(f"{name} 段数骤降 {len(prev)}->{len(new)}，保旧版")
    assert "104.16.0.0/13" in v4 and "2606:4700::/32" in v6, "锚点段缺失，保旧版"
    return v4, v6, "cloudflare.com 官方 ips-v4/ips-v6"


# ---------- 各家族标记块渲染 ----------
def block_conf(v4, v6, asn=True, v6_kind="IP-CIDR6"):
    lines = [f"# >>> {BEGIN}（{COMMENT}）"]
    if asn:
        lines.append("IP-ASN,13335,DIRECT")
    lines += [f"IP-CIDR,{c},DIRECT" for c in v4]
    lines += [f"{v6_kind},{c},DIRECT" for c in v6]
    lines.append(f"# {END}")
    return lines


def block_qx(v4, v6):
    lines = [f"# >>> {BEGIN}（{COMMENT}）", "ip-asn, 13335, direct"]
    lines += [f"ip-cidr, {c}, direct" for c in v4]
    lines += [f"ip6-cidr, {c}, direct" for c in v6]
    lines.append(f"# {END}")
    return lines


def block_yaml(v4, v6, indent="  - "):
    lines = [f"{indent}# >>> {BEGIN}（{COMMENT}）" if indent.startswith(" ")
             else f"# >>> {BEGIN}（{COMMENT}）",
             f"{indent}IP-ASN,13335,DIRECT"]
    lines += [f"{indent}IP-CIDR,{c},DIRECT" for c in v4]
    lines += [f"{indent}IP-CIDR6,{c},DIRECT" for c in v6]
    lines.append(f"{indent}# {END}" if indent.startswith(" ") else f"# {END}")
    return lines


def block_js(v4, v6):
    lines = [f"    // >>> {BEGIN}（{COMMENT}）",
             '    "IP-ASN,13335,DIRECT",']
    lines += [f'    "IP-CIDR,{c},DIRECT",' for c in v4]
    lines += [f'    "IP-CIDR6,{c},DIRECT",' for c in v6]
    lines.append(f"    // {END}")
    return lines


# 文件 -> (渲染函数, 首次插入锚点正则：块插在锚点行之前)
TEXT_TARGETS = [
    ("loon/Loon.conf", lambda a, b: block_conf(a, b), r"^GEOIP,CN,DIRECT$"),
    ("surge/Surge.conf", lambda a, b: block_conf(a, b), r"^GEOIP,CN,DIRECT$"),
    # 小火箭 IP-CIDR6 写法保存报错（社区实测），v6 段写 IP-CIDR
    ("shadowrocket/Shadowrocket.conf",
     lambda a, b: block_conf(a, b, v6_kind="IP-CIDR"), r"^GEOIP,CN,DIRECT$"),
    ("quantumultx/QuantumultX.conf", block_qx, r"^geoip, cn, direct$"),
    ("mihomo/mihomo-universal.yaml", lambda a, b: block_yaml(a, b),
     r"^  - MATCH,"),
    ("stash/Stash.yaml", lambda a, b: block_yaml(a, b), r"^  - MATCH,"),
    ("openclash/openclash-rules-module.yaml",
     lambda a, b: block_yaml(a, b, indent="- "), r"^- MATCH,"),
    ("mihomo/FlClash_override.js", block_js, r'^\s+"MATCH,'),
    ("mihomo/Bettbox_override.js", block_js, r'^\s+"MATCH,'),
]


def apply_text(path, render, anchor_re, v4, v6):
    full = os.path.join(ROOT, path)
    text = open(full, encoding="utf-8").read()
    block = "\n".join(render(v4, v6))
    pat = re.compile(r"^[^\n]*" + re.escape(BEGIN) + r"[^\n]*\n(?:.*\n)*?[^\n]*"
                     + re.escape(END) + r"[^\n]*$", re.M)
    if pat.search(text):
        new = pat.sub(lambda _: block, text, count=1)
    else:
        # 首次插入：先清掉旧式无标记的 CF 静态行（Loon 2026-12-21 首修版），防重复
        known = set(v4) | set(v6)
        kept = [ln for ln in text.splitlines()
                if not (re.match(r"^(IP-CIDR6?|ip-cidr|ip6-cidr)[, ]", ln.strip())
                        and any(c in ln for c in known) and "DIRECT" in ln.upper())]
        kept = [ln for ln in kept if "Cloudflare 全段直连（2026-12-21" not in ln
                and "官方 15 个 IPv4 段整段" not in ln
                and "域名类规则优先匹配，AI/YouTube" not in ln]
        lines, done = [], False
        for ln in kept:
            if not done and re.match(anchor_re, ln):
                lines += block.splitlines()
                done = True
            lines.append(ln)
        assert done, f"{path} 找不到插入锚点 {anchor_re}"
        new = "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    if new != text:
        open(full, "w", encoding="utf-8").write(new)
        return True
    return False


# ---------- JSON 家族（sing-box / Xray）：按条目识别替换，保格式重写 ----------
def dump_json(full, doc):
    old = open(full, encoding="utf-8").read()
    new = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    if new != old:
        open(full, "w", encoding="utf-8").write(new)
        return True
    return False


def apply_singbox(path, v4, v6):
    full = os.path.join(ROOT, path)
    doc = json.load(open(full, encoding="utf-8"))
    rules = doc["route"]["rules"]
    # 直连出站 tag 按文件区分：sing-box=direct、nekobox=bypass（写错指向不存在出站）
    tag = "bypass" if "nekobox" in path else "direct"
    cf = {"ip_cidr": v4 + v6, "outbound": tag}
    rules[:] = [r for r in rules if not (
        set(r) <= {"ip_cidr", "outbound"} and r.get("outbound") in ("direct", "bypass")
        and r.get("ip_cidr")) and r.get("action") != "resolve"]
    idx = next((i for i, r in enumerate(rules)
                if r.get("rule_set") == ["geosite-geolocation-not-cn"]),
               len(rules) - 1)
    # resolve 必须在 ip_cidr 之前：sing-box 域名请求不自动解析
    rules.insert(idx + 1, {"action": "resolve"})
    rules.insert(idx + 2, cf)  # 通用国外域名名单之后、兜底之前
    return dump_json(full, doc)


def apply_xray(path, v4, v6):
    """文本插入/替换 CF 条目，保原文件排版（整文件重写会大面积重排版）。"""
    full = os.path.join(ROOT, path)
    text = open(full, encoding="utf-8").read()
    ips = ",\n".join(f'"{c}"' for c in v4 + v6)
    if "Cloudflare 全段直连" in text:
        def repl(m):
            ind = m.group(1)
            body = "".join(f"{ind}    \"{c}\",\n" for c in (v4 + v6)[:-1])
            body += f"{ind}    \"{(v4 + v6)[-1]}\"\n{ind}  ]"
            return (f"{ind}  \"remarks\": \"Cloudflare 全段直连（防绕圈 SSL 错误）\",\n"
                    f"{ind}  \"outboundTag\": \"direct\",\n{ind}  \"ip\": [\n{body}")
        new = re.sub(r'^([ ]*)  "remarks": "Cloudflare 全段直连[^"]*",\n'
                     r'[ ]*"outboundTag": "direct",\n[ ]*"ip": \[[^\]]*\]',
                     repl, text, count=1, flags=re.M)
    else:
        m = re.search(r'^([ ]*)\{\n(?:[ ]*"[^"]+": [^\n]*\n)*?[ ]*"network": '
                      r'"tcp,udp"', text, re.M)
        assert m, f"{path} 找不到末条兜底规则"
        ind = m.group(1)
        block = (f"{ind}{{\n{ind}  \"type\": \"field\",\n"
                 f"{ind}  \"remarks\": \"Cloudflare 全段直连（防绕圈 SSL 错误）\",\n"
                 f"{ind}  \"outboundTag\": \"direct\",\n{ind}  \"ip\": [\n"
                 + "".join(f"{ind}    \"{c}\",\n" for c in (v4 + v6)[:-1])
                 + f"{ind}    \"{(v4 + v6)[-1]}\"\n{ind}  ]\n{ind}}},\n")
        new = text[:m.start()] + block + text[m.start():]
    json.loads(new)  # 写前验 JSON 合法
    if new != text:
        open(full, "w", encoding="utf-8").write(new)
        return True
    return False


def apply_exclave_txt(v4, v6):
    path = os.path.join(ROOT, "xray/Exclave-rules.txt")
    text = open(path, encoding="utf-8").read()
    block = ("24.5 Cloudflare 全段直连（挂 CF 的站防绕圈 SSL 错误，"
             "域名规则优先、只有没被接住的 CF 站才直连） → BYPASS（直连）\n"
             + "".join(f"   IP： {c}\n" for c in v4 + v6) + "\n")
    pat = re.compile(r"^24\.5 Cloudflare 全段直连.*?(?=^\d+\. )", re.M | re.S)
    if pat.search(text):
        new = pat.sub(lambda _: block, text, count=1)
    else:
        assert "\n25. " in text, "Exclave 清单找不到第 25 条锚点"
        new = text.replace("\n25. ", "\n" + block + "25. ", 1)
    if new != text:
        open(path, "w", encoding="utf-8").write(new)
        return True
    return False


def apply_v2rayng_txt(v4, v6):
    path = os.path.join(ROOT, "xray/v2rayNG-custom-rules.txt")
    text = open(path, encoding="utf-8").read()
    block = ("# >>> " + BEGIN + "（直连栏，挂 CF 的站防绕圈 SSL 错误）\n"
             + "\n".join(v4 + v6) + "\n# " + END + "\n")
    pat = re.compile(r"^# >>> " + re.escape(BEGIN) + r".*?^# "
                     + re.escape(END) + r"\n", re.M | re.S)
    if pat.search(text):
        new = pat.sub(lambda _: block, text, count=1)
    else:
        anchor = "===== 直连（DIRECT） =====\n"
        assert anchor in text, "v2rayNG 三栏清单找不到直连栏"
        new = text.replace(anchor, anchor + block, 1)
    if new != text:
        open(path, "w", encoding="utf-8").write(new)
        return True
    return False


def main():
    offline = "--offline" in sys.argv
    try:
        v4, v6, src = get_ips(offline)
    except Exception as e:  # 拉不到/校验不过：保旧版、非零码留痕，不写坏
        print(f"Cloudflare 段同步失败（保旧版）：{e}")
        return 3
    changed = []
    for path, render, anchor in TEXT_TARGETS:
        if apply_text(path, render, anchor, v4, v6):
            changed.append(path)
    for path in ("sing-box/sing-box-config.json", "sing-box/nekobox-config.json"):
        if apply_singbox(path, v4, v6):
            changed.append(path)
    for path in ("xray/xray-routing.json", "xray/xray-full-config.json",
                 "xray/Exclave-custom-config.json"):
        if apply_xray(path, v4, v6):
            changed.append(path)
    if apply_xray("xray/v2rayNG-V2rayN-routing.json", v4, v6):
        changed.append("xray/v2rayNG-V2rayN-routing.json")
    if apply_exclave_txt(v4, v6):
        changed.append("xray/Exclave-rules.txt")
    if apply_v2rayng_txt(v4, v6):
        changed.append("xray/v2rayNG-custom-rules.txt")
    store = {"source": [SRC_V4, SRC_V6], "ipv4": v4, "ipv6": v6}
    old_store = load_store()
    if {k: old_store.get(k) for k in ("ipv4", "ipv6")} != \
            {"ipv4": v4, "ipv6": v6} or not os.path.exists(STORE):
        with open(STORE, "w", encoding="utf-8") as fh:
            json.dump(store, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        changed.append("scripts/cloudflare_ips.json")
    print(f"Cloudflare 段同步 OK（{src}）：IPv4 {len(v4)} 段 + IPv6 {len(v6)} 段，"
          f"改动 {len(changed)} 文件：{changed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
