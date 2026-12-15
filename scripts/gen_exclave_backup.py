#!/usr/bin/env python3
"""从 xray/Exclave-rules.txt 生成 Exclave 规则备份（只含 rules，不含节点/设置）。

Exclave（SagerNet 衍生）备份格式：JSON {version, rules:[base64...]}，
每条 rule 是 RuleEntity 的 Android Parcel 序列化后 base64。
字段顺序按 SagerNet 系 RuleEntity（@Parcelize）：
id(Long) name(String) userOrder(Long) enabled(Boolean) domains ip port
sourcePort network source protocol attrs(String) outbound(Long)
reverse(Boolean) redirect(String) packages(List<String>)
outbound: 0=PROXY -1=BYPASS -2=BLOCK。
⚠️ 未真机导入验证：Exclave 若增删字段，导入会失败——失败就用逐条建清单。
"""
import base64, json, re, struct, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

def w_long(b, v): b += struct.pack("<q", v)
def w_int(b, v): b += struct.pack("<i", v)
def w_bool(b, v): b += struct.pack("<b", 1 if v else 0) + b"\x00\x00\x00"
def w_str(b, s):
    if s is None:
        w_int(b, -1); return
    w_int(b, len(s))
    b += s.encode("utf-16-le") + b"\x00\x00"
    while len(b) % 4: b += b"\x00"
def w_strlist(b, lst):
    w_int(b, len(lst))
    for s in lst: w_str(b, s)

def parcel_rule(order, name, domains, ips, port, network, outbound):
    b = bytearray()
    w_long(b, 0)                 # id 自增，导入时重新分配
    w_str(b, name)
    w_long(b, order)
    w_bool(b, True)              # enabled
    w_str(b, "\n".join(domains))
    w_str(b, "\n".join(ips))
    w_str(b, port)
    w_str(b, "")                 # sourcePort
    w_str(b, network)
    w_str(b, "")                 # source
    w_str(b, "")                 # protocol
    w_str(b, "")                 # attrs
    w_long(b, outbound)
    w_bool(b, False)             # reverse
    w_str(b, "")                 # redirect
    w_strlist(b, [])             # packages
    return base64.urlsafe_b64encode(bytes(b)).decode()

def parse(path):
    rules, cur = [], None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^[\d.]+\s+(.+?)\s+→\s+(PROXY|BYPASS|BLOCK)", line)
        if m:
            cur = {"name": m.group(1), "out": {"PROXY":0,"BYPASS":-1,"BLOCK":-2}[m.group(2)],
                   "domains": [], "ips": [], "port": "", "network": ""}
            rules.append(cur); continue
        if cur is None: continue
        m = re.match(r"^\s+(域名|IP|端口|网络)：\s*(.+)$", line)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if k == "域名": cur["domains"].append(v)
            elif k == "IP": cur["ips"].append(v)
            elif k == "端口": cur["port"] = v
            elif k == "网络": cur["network"] = v
    return rules

def main():
    rules = parse(os.path.join(ROOT, "xray/Exclave-rules.txt"))
    assert len(rules) >= 20, len(rules)
    out = {"version": 1,
           "rules": [parcel_rule(i, r["name"], r["domains"], r["ips"], r["port"], r["network"], r["out"])
                     for i, r in enumerate(rules)]}
    dst = os.path.join(ROOT, "xray/YM-Exclave-rules-backup.json")
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(dst, len(rules), "rules")

if __name__ == "__main__":
    main()
