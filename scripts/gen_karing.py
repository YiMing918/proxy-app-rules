#!/usr/bin/env python3
"""从 sing-box 主配置机械生成 Karing 自定义分流组规则集（source JSON）。
Karing 不执行完整配置的 route，只认 App 内分流组；每组一份远程规则集链接，
在 Karing「设置→分流→分流规则→编辑→自定义分流组」逐组粘贴。
每日 auto-update 同轮重生成，保证与 sing-box 口径一致。"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(ROOT, "sing-box/sing-box-config.json"), encoding="utf-8"))
# outbound -> (文件名, 说明)
GROUPS = {
    "🤖 AI服务": "ai", "📱 社交媒体": "social", "🎬 流媒体": "streaming",
    "🎮 游戏平台": "games", "💰 支付平台": "payment", "₿ 加密货币": "crypto",
    "⏩ 测速": "speedtest", "🚀 节点选择": "apple-store", "✈️ Telegram": "telegram", "🖥️ 远控工具": "remote", "direct": "cn-direct",
}
data = {v: {"domain_suffix": [], "domain": [], "domain_keyword": [], "domain_regex": [], "ip_cidr": []} for v in GROUPS.values()}
# Cloudflare 全段直连单独一组：Karing 国内直连组排在 AI 等服务组之前，
# CF 段塞进去会把走 CF 的 AI/YouTube 域名提前直连；独立组在备份包里
# 压在全部服务组之后、国外兜底之前（gen_karing_backup.py 的 G 顺序）
data["cloudflare"] = {"domain_suffix": [], "ip_cidr": []}
for r in cfg["route"]["rules"]:
    if r.get("outbound") == "direct" and "cloudflare.com" in r.get("domain_suffix", []):
        for d in r["domain_suffix"]:
            if d not in data["cloudflare"]["domain_suffix"]:
                data["cloudflare"]["domain_suffix"].append(d)
        continue
    if r.get("ip_cidr") and r.get("outbound") == "direct":
        for d in r["ip_cidr"]:
            if d not in data["cloudflare"]["ip_cidr"]:
                data["cloudflare"]["ip_cidr"].append(d)
        continue
    name = GROUPS.get(r.get("outbound"))
    if not name: continue
    for k in data[name]:
        for d in r.get(k, []):
            if d not in data[name][k]: data[name][k].append(d)
out = os.path.join(ROOT, "karing/rulesets"); os.makedirs(out, exist_ok=True)
for name, fields in data.items():
    rule = {k: v for k, v in fields.items() if v}
    doc = {"version": 1, "rules": [rule]}
    with open(os.path.join(out, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2); f.write("\n")
    print(name, sum(len(v) for v in rule.values()))
