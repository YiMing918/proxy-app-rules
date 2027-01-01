#!/usr/bin/env python3
"""净化模块核心176可选版（modules/，八平台；738默认版由gen_extended每日重生成）上游每日同步（2026-12-16 新增）。

背景：模块里的规则/重写是转写进仓的，但脚本运行时直连作者仓分支
（fmz200 / Hey-sayiwanna / xingjiu29 / Maasea / kokoryh / app2smile 等），
作者更新自动跟随——好处是新版自动到，风险是脚本被删、改名、或被塞进
解锁/伪 VIP/去水印逻辑时，用户会无声地吃到坏版。此前只有每周一次的
upstream_health.py 探活报警，死脚本最长挂 7 天，且版本化文件名
（WeiboPure.v28.js 这类）上游发新版后引用永远停在旧版、靠人工跟进。

本脚本每天在 auto-update.yml 里、发布前自检之前跑：
1. 清点八平台模块文件里全部外部脚本/规则 URL，逐条对 scripts/upstreams.json
   登记表：未登记的上游仓、或分支与登记不符 → 硬失败不发布（防擅自跟随
   来历不明的源，与 update_pins.py 同口径）；
2. 逐条实拉验活（jsDelivr 失败用 raw 兜底判存在性，同 check.py 口径）；
   确认 404（原通道与 raw 都 404）→ 自动剔除八平台里引用该 URL 的条目
   （Stash 连 script-provider 与引用它的 script 条目一起剔），留标记注释，
   工作流开 issue 留痕——失效剔除不等人工；
3. 脚本内容合规扫描：解锁会员/伪 VIP/去水印/RevenueCat 解锁等强信号
   （见 COMPLIANCE_PATTERNS，带否定语境过滤）→ 同上自动剔除并留痕。
   合规口径：解锁/伪 VIP/去水印不收，上游后加也不许无声跟随。
   唯一登记豁免：fmz200 小红书脚本本体含去水印逻辑、但触发行已全剔
   （check.py 守触发行不回潮），只豁免它的 watermark 一项；
4. 版本化文件名自动跟新版：查上游目录同前缀更高版本，实拉 200 且合规
   扫描干净才把引用前移（八平台同步）。只前移「已在追最新版」的引用，
   故意滞后的引用（如 Loon 版腾讯视频 v1.21 落后 Surge 版 v1.31）
   不擅自拉齐，保持基本模式不动；
5. 网络抖动等无法确认的（非 404）：不剔除、不硬失败，摘要留痕开 issue，
   次日自动重试——误剔比晚一天剔更伤。

基本模式不动：分组/App 取舍/pattern 本体一概不碰，只动外部引用条目
的存废与版本化文件名。摘要 JSON 写到 $SUMMARY_OUT（默认 module-summary.json）。
退出码：0 = 成功（含剔除/升级/无法确认留痕）；3 = 未登记上游等硬失败。
"""
import concurrent.futures
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "scripts", "upstreams.json")
SUMMARY_OUT = os.environ.get("SUMMARY_OUT", os.path.join(ROOT, "module-summary.json"))
MODULE_FILES = [
    "modules/surge/YM-AdClean-Core176.sgmodule",
    "modules/shadowrocket/YM-AdClean-Core176.sgmodule",
    "modules/clash/YM-AdClean-Core176.sgmodule",
    "modules/loon/YM-AdClean-Core176.plugin",
    "modules/quantumultx/YM-AdClean-Core176.conf",
    "modules/stash/YM-AdClean-Core176.stoverride",
    "modules/flclash/YM-AdClean-Core176.sgmodule",
    "modules/egern/YM-AdClean-Core176.sgmodule",
]
SELF_REPO = "YiMing918/proxy-app-rules"
URL_RE = re.compile(
    r"https://(?:raw\.githubusercontent\.com|github\.com|"
    r"(?:cdn|fastly|testingcf|gcore)\.jsdelivr\.net)/[^\s\"'\)\],}#`<>]+")
MARKER = "[module-sync] 已自动剔除一条失效/违规上游脚本引用（详见 issue 留痕）"

# 强合规信号：命中即剔除。只收「伪造会员状态/解锁付费/去水印下载」这类
# 明确动作，不收 vip 字样本身（去 VIP 广告横幅、vip 域名 REJECT 是净化本职）。
COMPLIANCE_PATTERNS = [
    ("伪VIP字段", re.compile(r"bought_vip\s*[:=]")),
    ("伪造会员状态", re.compile(
        r"\b(?:is_?vip|isVip|vip_status|member_status|is_?member|is_?premium)\b"
        r"\s*[:=]\s*(?:true|1\b|999)")),
    ("解锁付费", re.compile(
        r"解锁.{0,12}(?:会员|VIP|vip|付费|Premium|premium)"
        r"|(?:会员|VIP|付费|Premium).{0,12}解锁")),
    ("去水印", re.compile(r"去水印|无水印下载|remove_?watermark", re.I)),
    ("RevenueCat解锁", re.compile(
        r"revenuecat.{0,120}(?:entitlement|premium|unlock)", re.I | re.S)),
    ("会员到期伪造", re.compile(
        r"(?i)(?:expire|expiry|valid_until|vip_end|member_end).{0,30}"
        r"(?:9999|2099-12-31|4102444800|253402300799)")),
]
NEGATION_RE = re.compile(r"不解锁|未解锁|禁止|不收|未收|不做|no unlock|not unlock", re.I)
# 登记豁免：(repo, path 后缀) → 豁免的信号名集合。理由见模块说明第 3 条。
COMPLIANCE_ALLOW = {
    ("fmz200/wool_scripts", "Scripts/xiaohongshu/xiaohongshu.js"): {"去水印"},
    # myBlockAds.js 的 is_vip=true 在上游为注释状态（JavDB 段），本仓触发
    # 范围只限小米商城开屏接口，不会执行到；只豁免该项，其余信号照扫。
    ("fmz200/wool_scripts", "Scripts/myBlockAds.js"): {"伪造会员状态"},
}


def parse_url(url):
    """外部 URL → (repo, branch, path)；认不出返回 None。"""
    m = re.match(r"https://raw\.githubusercontent\.com/([^/]+/[^/]+)/"
                 r"(?:refs/heads/)?([^/]+)/(.+)$", url)
    if m:
        return m.group(1), m.group(2), m.group(3)
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/raw/([^/]+)/(.+)$", url)
    if m:
        return m.group(1), m.group(2), m.group(3)
    m = re.match(r"https://(?:cdn|fastly|testingcf|gcore)\.jsdelivr\.net/gh/"
                 r"([^/]+/[^/]+)@([^/]+)/(.+)$", url)
    if m:
        return m.group(1), m.group(2), m.group(3)
    return None


def raw_url(repo, branch, path):
    return f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"


def http_get(url, token=None, timeout=30):
    headers = {"User-Agent": "proxy-app-rules-module-sync"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(
        urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%-._~"), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception:  # noqa: BLE001 - 网络抖动归无法确认，不误剔
        return 0, b""


def fetch_url(url, repo, branch, path):
    """实拉一条引用。返回 (状态, 内容字节, 通道)：
    状态 200=活、404=确认失效（原通道与 raw 都 404）、0=无法确认。"""
    last = 0
    for attempt in range(3):
        status, data = http_get(url)
        if status == 200:
            return 200, data, "原通道"
        last = status
        time.sleep(2 * (attempt + 1))
    # jsDelivr/github-raw 通道失败时用 raw 兜底判文件是否真实存在
    alt = raw_url(repo, branch, path)
    if alt != url:
        for attempt in range(2):
            status, data = http_get(alt)
            if status == 200:
                return 200, data, "raw兜底"
            last = status if status else last
            time.sleep(2 * (attempt + 1))
    if last == 404:
        return 404, b"", "原通道+raw均404"
    return 0, b"", f"无法确认（最后状态 {last or '网络异常'}）"


def compliance_hits(repo, path, data):
    if not path.endswith(".js"):
        return []
    text = data.decode("utf-8", "replace")
    allow = COMPLIANCE_ALLOW.get((repo, path), set())
    hits = []
    for name, pat in COMPLIANCE_PATTERNS:
        if name in allow:
            continue
        for line in text.splitlines():
            if pat.search(line) and not NEGATION_RE.search(line):
                hits.append(name)
                break
    return hits


def inventory():
    """{url: (repo, branch, path)}，只收模块文件里的外部引用。"""
    refs = {}
    for rel in MODULE_FILES:
        text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        for url in URL_RE.findall(text):
            url = url.rstrip(".,;")
            parsed = parse_url(url)
            if not parsed or parsed[0] == SELF_REPO:
                continue
            refs[url] = parsed
    return refs


def remove_url(url, reason):
    """八平台剔除引用该 URL 的条目，返回剔除行数。Stash 特殊处理。"""
    removed = 0
    for rel in MODULE_FILES:
        full = os.path.join(ROOT, rel)
        lines = open(full, encoding="utf-8").read().splitlines(keepends=True)
        if rel.endswith(".stoverride"):
            # 同一 URL 可对应多个 provider（微博 34 处引用实证：首轮只剔
            # 第一个 provider，残留次轮才剔净），循环到 URL 消失为止
            n = 0
            while any(url in ln for ln in lines):
                lines, k = remove_from_stash(lines, url)
                if not k:
                    break
                n += k
        else:
            kept, n, marked = [], 0, False
            for line in lines:
                if url in line:
                    n += 1
                    if not marked:
                        kept.append(f"# {MARKER}\n")
                        marked = True
                    continue
                kept.append(line)
            lines = kept
        if n:
            removed += n
            with open(full, "w", encoding="utf-8") as fh:
                fh.writelines(lines)
    return removed


def remove_from_stash(lines, url):
    """Stash：删 script-provider 块（名/url/interval 三行）与引用该
    provider 名的 script 条目块（- match/name/type 三行）。"""
    # 先找 provider 名
    provider = None
    for i, line in enumerate(lines):
        if url in line and i > 0:
            m = re.match(r"^  ([^\s:]+):\s*$", lines[i - 1])
            if m:
                provider = m.group(1)
            break
    if provider is None:
        kept = [ln for ln in lines if url not in ln]
        return kept, len(lines) - len(kept)
    kept, n, i, marked = [], 0, 0, False
    while i < len(lines):
        line = lines[i]
        # provider 块
        if re.match(rf"^  {re.escape(provider)}:\s*$", line):
            n += 1
            i += 1
            while i < len(lines) and re.match(r"^    \S", lines[i]):
                i += 1
            if not marked:
                kept.append(f"# {MARKER}\n")
                marked = True
            continue
        # script 条目块：- match: 后跟 name: <provider>
        if (re.match(r"^\s+- match:", line) and i + 1 < len(lines)
                and re.match(rf"^\s+name: {re.escape(provider)}\s*$", lines[i + 1])):
            n += 1
            i += 2
            while i < len(lines) and re.match(r"^\s+(type|argument|timeout):", lines[i]):
                i += 1
            continue
        kept.append(line)
        i += 1
    return kept, n


VERSIONED_RE = re.compile(r"^(.+?)[._-]v(\d+(?:\.\d+)*)(\.js)$")


def version_tuple(s):
    return tuple(int(x) for x in s.split("."))


def check_version_upgrades(refs, token, summary):
    """版本化文件名跟新版。只前移已在追最新版的引用（见模块说明第 4 条）。"""
    # 同一 (repo, 目录, 前缀) 当前引用的最高版本
    groups = {}
    for url, (repo, branch, path) in refs.items():
        base = os.path.basename(path)
        m = VERSIONED_RE.match(base)
        if m:
            key = (repo, branch, os.path.dirname(path), m.group(1))
            groups.setdefault(key, []).append((version_tuple(m.group(2)), url, path))
    for (repo, branch, dirpath, prefix), items in sorted(groups.items()):
        cur_max = max(v for v, _, _ in items)
        api = (f"https://api.github.com/repos/{repo}/contents/"
               f"{urllib.parse.quote(dirpath)}?ref={branch}")
        status, data = http_get(api, token=token)
        if status != 200:
            summary["notes"].append(
                f"无法确认 {repo}/{dirpath} 版本化脚本是否有新版（目录查询 HTTP {status or '网络异常'}），次日重试")
            continue
        try:
            entries = json.loads(data.decode("utf-8"))
        except Exception:  # noqa: BLE001
            continue
        best = None
        for e in entries:
            m = VERSIONED_RE.match(e.get("name", ""))
            if m and m.group(1) == prefix:
                v = version_tuple(m.group(2))
                if v > cur_max and (best is None or v > best[0]):
                    best = (v, e["name"])
        if not best:
            continue
        new_path = f"{dirpath}/{best[1]}" if dirpath else best[1]
        status, data, _via = fetch_url(raw_url(repo, branch, new_path),
                                       repo, branch, new_path)
        hits = compliance_hits(repo, new_path, data) if status == 200 else []
        if status != 200 or hits:
            summary["notes"].append(
                f"无法确认/不跟随 {repo}/{new_path} 新版（实拉状态 {status}，"
                f"合规命中 {hits or '无'}），保旧版次日重试")
            continue
        for v, url, _path in items:
            if v != cur_max:
                summary["notes"].append(
                    f"{url} 为故意滞后引用（当前最高 v{'.'.join(map(str, cur_max))}），不擅自拉齐")
                continue
            new_url = url.rsplit("/", 1)[0] + "/" + best[1]
            changed = 0
            for rel in MODULE_FILES:
                full = os.path.join(ROOT, rel)
                text = open(full, encoding="utf-8").read()
                if url in text:
                    changed += text.count(url)
                    with open(full, "w", encoding="utf-8") as fh:
                        fh.write(text.replace(url, new_url))
            summary["upgraded"].append(
                {"from": url, "to": new_url, "refs": changed})
            summary["notes"].append(
                f"版本化脚本自动升级：{url} → {new_url}（{changed} 处引用）")
            summary["changed"] = True


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    manifest = {u["repo"]: u for u in
                json.load(open(MANIFEST, encoding="utf-8"))["upstreams"]}
    summary = {"changed": False, "failed": False, "checked": 0, "ok": 0,
               "removed_dead": [], "removed_compliance": [], "upgraded": [],
               "inconclusive": [], "notes": []}
    refs = inventory()
    summary["checked"] = len(refs)

    # 1) 登记对账：未登记/分支不符硬失败，不擅自跟随
    problems = []
    for url, (repo, branch, _path) in sorted(refs.items()):
        meta = manifest.get(repo)
        if meta is None:
            problems.append(f"未登记上游 {repo}（{url}），请登记进 scripts/upstreams.json")
        elif meta.get("branch") != branch:
            problems.append(
                f"{repo} 引用分支 {branch} 与登记分支 {meta.get('branch')} 不符（{url}）")
    if problems:
        summary["failed"] = True
        summary["notes"].extend(problems)
        json.dump(summary, open(SUMMARY_OUT, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("\n".join(problems))
        return 3

    # 2) 逐条实拉验活 + 合规扫描（并发，顺序汇总）
    def probe(item):
        url, (repo, branch, path) = item
        status, data, via = fetch_url(url, repo, branch, path)
        hits = compliance_hits(repo, path, data) if status == 200 else []
        return url, repo, branch, path, status, via, hits

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(probe, sorted(refs.items())))

    live_refs = {}
    for url, repo, branch, path, status, via, hits in results:
        if status == 404:
            n = remove_url(url, "失效")
            summary["removed_dead"].append({"url": url, "refs_removed": n})
            summary["notes"].append(
                f"自动剔除失效上游引用（{via}）：{url}（八平台共剔 {n} 处）")
            summary["changed"] = True
        elif hits:
            n = remove_url(url, "合规")
            summary["removed_compliance"].append(
                {"url": url, "hits": hits, "refs_removed": n})
            summary["notes"].append(
                f"自动剔除合规命中上游脚本（{'/'.join(hits)}，解锁/伪VIP/去水印不收）："
                f"{url}（八平台共剔 {n} 处）")
            summary["changed"] = True
        elif status == 200:
            summary["ok"] += 1
            live_refs[url] = (repo, branch, path)
        else:
            summary["inconclusive"].append({"url": url, "via": via})
            summary["notes"].append(
                f"无法确认上游引用存活（{via}，不剔除、次日重试）：{url}")
            live_refs[url] = (repo, branch, path)

    # 3) 版本化文件名跟新版（只查仍存活的引用）
    check_version_upgrades(live_refs, token, summary)

    json.dump(summary, open(SUMMARY_OUT, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"模块上游同步：清点 {summary['checked']} 条外部引用，存活合规 "
          f"{summary['ok']} 条，剔除失效 {len(summary['removed_dead'])} 条、"
          f"合规 {len(summary['removed_compliance'])} 条，版本升级 "
          f"{len(summary['upgraded'])} 条，无法确认 {len(summary['inconclusive'])} 条")
    for note in summary["notes"]:
        print(" -", note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
