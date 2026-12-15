#!/usr/bin/env python3
"""规则上游自动同步：把各配置文件里以 jsDelivr 提交号钉住的上游规则引用，
前移到登记分支的最新提交。

口径（站长定死，不许擅自更改）：
- 只许动引用里的提交号（@<12位>），文件结构、分组、分类、命名、规则取舍一概不动；
- 只跟随 scripts/upstreams.json 登记过的仓库与分支；发现未登记的上游引用直接失败；
- 上游若删改了被引用的文件（路径不存在），判失败、不发布、由工作流开 issue 留痕，
  不许把新类别/新路径擅自映射进来；
- 单个被引用文件条目数骤降超过 30% 判可疑失败（防上游掏空/改版式）；
- 全部核查通过后才落盘改文件；没变化就安静退出。

退出码：0 = 成功（含无变化）；3 = 核查失败（未改任何文件）。
摘要 JSON 写到 $SUMMARY_OUT（默认 update-summary.json）。
"""
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "scripts", "upstreams.json")
SUMMARY_OUT = os.environ.get("SUMMARY_OUT", os.path.join(ROOT, "update-summary.json"))
REF_RE = re.compile(r"https://cdn\.jsdelivr\.net/gh/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)@([0-9a-f]{12})/([^\s\"'\)\],\}#]+)")
SKIP_DIRS = {".git", ".github"}
DROP_LIMIT = 0.30


def http_get(url, token=None):
    headers = {"User-Agent": "proxy-app-rules-auto-update"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.status, resp.read()


def fetch_rule(repo, ref, path, retries=3):
    """先 jsDelivr（APP 实际拉取的通道），不行再用 raw 兜底判存在性。"""
    jsd = f"https://cdn.jsdelivr.net/gh/{repo}@{ref}/{path}"
    raw = f"https://raw.githubusercontent.com/{repo}/{ref}/{path}"
    last = None
    for attempt in range(retries):
        try:
            status, data = http_get(jsd)
            if status == 200:
                return 200, data, "jsdelivr"
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(3 * (attempt + 1))
    try:
        status, data = http_get(raw)
        if status == 200:
            return 200, data, "raw-fallback"
    except Exception as e:  # noqa: BLE001
        last = e
    return getattr(last, "code", 0) or 0, b"", "fail"


def count_entries(path, data):
    """数规则条目数；二进制 .srs 数不了，返回 None（改报体积）。"""
    if path.endswith(".srs"):
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if path.endswith(".json"):
        try:
            doc = json.loads(text)
        except json.JSONDecodeError:
            return None
        keys = ("domain", "domain_suffix", "domain_keyword", "domain_regex", "ip_cidr")

        def walk(node):
            total = 0
            if isinstance(node, dict):
                for k, v in node.items():
                    if k in keys and isinstance(v, list):
                        total += len(v)
                    else:
                        total += walk(v)
            elif isinstance(node, list):
                for item in node:
                    total += walk(item)
            return total

        return walk(doc)
    lines = [ln.strip() for ln in text.splitlines()
             if ln.strip() and not ln.strip().startswith(("#", "//", ";"))]
    if path.endswith((".yaml", ".yml")):
        return sum(1 for ln in lines if ln.startswith("-"))
    return len(lines)


def scan_refs():
    """扫全仓文本文件，返回 {repo: {"pin": pin, "files": {relpath: [upstreampath,...]}}}"""
    refs = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, ROOT)
            try:
                with open(full, encoding="utf-8") as fh:
                    text = fh.read()
            except (UnicodeDecodeError, OSError):
                continue
            for repo, pin, upath in REF_RE.findall(text):
                entry = refs.setdefault(repo, {"pin": pin, "files": {}})
                if entry["pin"] != pin:
                    raise SystemExit(f"FAIL: {repo} 在仓内出现两个不同钉版 {entry['pin']} / {pin}")
                entry["files"].setdefault(rel, []).append(upath)
    return refs


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    manifest = {u["repo"]: u for u in json.load(open(MANIFEST, encoding="utf-8"))["upstreams"]}
    summary = {"changed": False, "failed": False, "upstreams": [], "notes": []}
    try:
        refs = scan_refs()
    except SystemExit as e:
        summary["failed"] = True
        summary["notes"].append(str(e))
        json.dump(summary, open(SUMMARY_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(str(e))
        return 3

    unknown = [r for r in refs if r not in manifest]
    if unknown:
        summary["failed"] = True
        summary["notes"].append(f"发现未登记的上游引用：{unknown}，不擅自跟随，请站长确认后登记进 scripts/upstreams.json")
        json.dump(summary, open(SUMMARY_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(summary["notes"][-1])
        return 3

    plan = []  # (repo, old_pin, new_pin, {relpath: [upaths]})
    for repo, info in sorted(refs.items()):
        meta = manifest[repo]
        if meta.get("mode") != "pin":
            continue
        if meta.get("freeze_pin"):
            # 应急冻结：坏上游先在 upstreams.json 给该仓加 freeze_pin（上一好版），
            # 配置 pin 回退到该值后自动同步不再把它推回坏版；上游修好删掉字段解冻。
            summary["upstreams"].append({"repo": repo, "branch": meta["branch"],
                                          "old": info["pin"], "new": meta["freeze_pin"],
                                          "status": "frozen"})
            summary["notes"].append(f"{repo} 已冻结在 {meta['freeze_pin']}，本轮不跟随分支头")
            continue
        try:
            _, data = http_get(f"https://api.github.com/repos/{repo}/branches/{meta['branch']}", token=token)
            head = json.loads(data)["commit"]["sha"][:12]
        except Exception as e:  # noqa: BLE001
            summary["failed"] = True
            summary["notes"].append(f"{repo} 取分支 {meta['branch']} 最新提交失败：{e}")
            continue
        if head == info["pin"]:
            summary["upstreams"].append({"repo": repo, "branch": meta["branch"],
                                          "old": info["pin"], "new": head, "status": "latest"})
        else:
            plan.append((repo, info["pin"], head, info["files"]))
            summary["upstreams"].append({"repo": repo, "branch": meta["branch"],
                                          "old": info["pin"], "new": head, "status": "bump",
                                          "files": {}})

    if summary["failed"]:
        json.dump(summary, open(SUMMARY_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return 3

    # 先全部核查（存在性 + 条目数），一条不过就不落盘
    for repo, old_pin, new_pin, files in plan:
        up = next(u for u in summary["upstreams"] if u["repo"] == repo)
        for rel, upaths in files.items():
            for upath in sorted(set(upaths)):
                o_status, o_data, _ = fetch_rule(repo, old_pin, upath)
                n_status, n_data, via = fetch_rule(repo, new_pin, upath)
                if n_status != 200:
                    summary["failed"] = True
                    summary["notes"].append(
                        f"{repo}@{new_pin} 缺文件 {upath}（HTTP {n_status}）：上游可能改了结构/路径，不擅自映射，请站长定")
                    continue
                oe = count_entries(upath, o_data) if o_status == 200 else None
                ne = count_entries(upath, n_data)
                if o_status == 200 and o_data and len(o_data) > 1024 and n_data is not None and (len(o_data) - len(n_data)) / len(o_data) > DROP_LIMIT:
                    summary["failed"] = True
                    summary["notes"].append(
                        f"{repo} {upath} 体积骤降 {len(o_data)} → {len(n_data)} 字节（降幅超过 30%），疑似上游改版式/二进制损坏，不发布")
                    continue
                if oe is not None and ne is not None and oe > 0 and (oe - ne) / oe > DROP_LIMIT:
                    summary["failed"] = True
                    summary["notes"].append(
                        f"{repo} {upath} 条目数骤降 {oe} → {ne}（降幅超过 30%），疑似上游改版式，不发布")
                    continue
                up["files"][upath] = {"old_entries": oe, "new_entries": ne,
                                      "old_bytes": len(o_data) if o_status == 200 else None,
                                      "new_bytes": len(n_data), "via": via}
    if summary["failed"]:
        json.dump(summary, open(SUMMARY_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("\n".join(summary["notes"]))
        return 3

    # 落盘：只替换该上游引用里的 @旧钉版 → @新钉版
    for repo, old_pin, new_pin, files in plan:
        for rel in files:
            full = os.path.join(ROOT, rel)
            with open(full, encoding="utf-8") as fh:
                text = fh.read()
            new_text = text.replace(f"gh/{repo}@{old_pin}/", f"gh/{repo}@{new_pin}/")
            if new_text != text:
                with open(full, "w", encoding="utf-8") as fh:
                    fh.write(new_text)
                summary["changed"] = True

    json.dump(summary, open(SUMMARY_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
