#!/usr/bin/env python3
"""圈X adrules 通配瘦身生成器（2027-01-02 真机报错落地）。

根因：QuixoticHeart quantumultx/adrules.list 含 379 条 HOST-WILDCARD，
圈X 开启时报「过多的 host-wildcard 类型规则会严重降低匹配效率，
建议控制在 100 以下」并拒绝启动（本地另有 6 条 TikTok 防误杀、
ai.list 1 条，合计 386）。

做法：管线每轮按 QuantumultX.conf 里 QuixoticHeart 的钉版拉上游
adrules，机械转换后落 quantumultx/adrules.list 自有分发：
- 能等价/近等价换 host-keyword / host-suffix 的换掉（特异字面段；
  父域为三级以上子域的换 host-suffix 父域）；
- 换不了的 host-wildcard 按字面特异度保留预算内 80 条
  （+本地 6 + ai.list 1 = 87 < 100，留余量）；
- 其余通配条目舍弃（约 0.1% 条目，234611 条 host-suffix 主体不动）。
分组/策略/基本模式一概不动。拉取失败退出非 0，管线保旧版。
"""
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONF = ROOT / "quantumultx" / "QuantumultX.conf"
OUT = ROOT / "quantumultx" / "adrules.list"
WILDCARD_BUDGET = 80


def convert(pattern):
    """返回 (类型, 值) 或 None（换不了、进通配预算池）。"""
    segs = pattern.split("*")
    cands = [s for s in segs
             if "." in s.strip(".") and not s.startswith(".") and len(s) >= 8]
    if cands:
        return "HOST-KEYWORD", max(cands, key=len)
    if pattern.startswith("*.") and pattern.count("*") == 1:
        return "HOST-SUFFIX", pattern[2:]
    if "." in pattern and "*" not in pattern.split(".", 1)[1]:
        parent = pattern.split(".", 1)[1]
        if len(parent.split(".")) >= 3:
            return "HOST-SUFFIX", parent
    return None


def main():
    conf = CONF.read_text(encoding="utf-8")
    m = re.search(r"QuixoticHeart/rule-set@([0-9a-f]+)/quantumultx/", conf)
    if not m:
        print("QuantumultX.conf 里找不到 QuixoticHeart 钉版", file=sys.stderr)
        return 1
    pin = m.group(1)
    url = (f"https://cdn.jsdelivr.net/gh/QuixoticHeart/rule-set@{pin}"
           "/quantumultx/adrules.list")
    try:
        data = urllib.request.urlopen(url, timeout=120).read().decode(
            "utf-8", "ignore")
    except Exception as e:
        print(f"拉上游 adrules 失败保旧版: {e}", file=sys.stderr)
        return 1
    lines = data.splitlines()
    if len(lines) < 100000:
        print(f"上游 adrules 只有 {len(lines)} 行，疑似坏版保旧版",
              file=sys.stderr)
        return 1
    out, pool, converted = [], [], 0
    for line in lines:
        s = line.strip()
        if s.lower().startswith("host-wildcard"):
            parts = [p.strip() for p in s.split(",")]
            pattern = parts[1]
            policy = parts[2] if len(parts) > 2 else "adrules"
            conv = convert(pattern)
            if conv:
                out.append(f"{conv[0]},{conv[1]},{policy}")
                converted += 1
            else:
                pool.append((pattern, line))
        else:
            out.append(line)
    # 通配预算：字面越长越特异优先保留，同长按字典序定版
    pool.sort(key=lambda x: (-len(x[0].replace("*", "")), x[0]))
    keep = {p for p, _ in pool[:WILDCARD_BUDGET]}
    dropped = 0
    final = []
    for line in out:
        final.append(line)
    # 保留的通配按原上游顺序插回末尾段（策略 force-policy 覆盖，顺序不敏感）
    kept_lines = [l for p, l in pool if p in keep]
    dropped = len(pool) - len(kept_lines)
    header = [
        "# 圈X adrules 通配瘦身版：由 scripts/gen_qx_adrules.py 按钉版 "
        f"{pin} 从 QuixoticHeart/rule-set quantumultx/adrules.list 机械生成",
        f"# host-wildcard 上游 {converted + len(pool)} 条 -> 转换 "
        f"{converted} 条为 host-keyword/host-suffix，保留 {len(kept_lines)} 条，"
        f"舍弃 {dropped} 条（圈X 通配须 <100，含本地 6 + ai.list 1 合计 "
        f"{len(kept_lines) + 7}）",
    ]
    text = "\n".join(header + final + kept_lines) + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"adrules 瘦身版：上游 {len(lines)} 行，转换 {converted}，"
          f"保留通配 {len(kept_lines)}，舍弃 {dropped}，"
          f"产出 {len(header) + len(final) + len(kept_lines)} 行")
    return 0


if __name__ == "__main__":
    sys.exit(main())
