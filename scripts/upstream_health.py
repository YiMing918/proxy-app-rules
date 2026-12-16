#!/usr/bin/env python3
"""上游健康检查（每周一轮，2026-12-15 新增）：

1. 登记表 scripts/upstreams.json 全部上游（pin / branch-ref / watch）：
   仓库是否还在（404）、是否已归档、登记分支是否还在、最后推送是否
   超过 180 天没更新。watch 模式只探活报警，绝不自动跟随/替换引用。
2. 配置内外部 URL 死链检查：扫全部配置文件（不含 scripts/.github 与
   README）里的 https 链接，jsDelivr / raw / github 链接逐条验活；
   占位链接（example.com）、测速地址（generate_204）、加密 DNS 端点
   不是文件链接，跳过并在摘要里写明跳过数，不假装验过。

已知风险（摘要单列、不重复开 issue）：
- blackmatrix7/ios_rule_script 已于 2026-10-27 归档，分流规则已于
  2026-12-15 换 QuixoticHeart/rule-set，只剩圈X默认关重写与可选链接。
- app2smile/rules 已知停更（最后推送 2026-03-04）：净化模块 5 个 App
  已换活跃源，只剩贴吧/腾讯新闻/游戏时光无替代保留原脚本，登记
  KNOWN_STALE 后不再因「长期未更新」每周误报；但仓库 404/新归档/
  登记分支消失/脚本死链仍照常判失败报警。
其余新归档/404/长期未更新/死链判失败（退出码 3），工作流开 issue 去重留痕。
摘要 JSON 写到 $SUMMARY_OUT（默认 upstream-health-summary.json）。
"""
import concurrent.futures
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "scripts", "upstreams.json")
SUMMARY_OUT = os.environ.get(
    "SUMMARY_OUT", os.path.join(ROOT, "upstream-health-summary.json"))
STALE_DAYS = 180
KNOWN_ARCHIVED = {"blackmatrix7/ios_rule_script"}
KNOWN_STALE = {"app2smile/rules"}  # 已知停更、无替代保留（见上），只豁免长期未更新一项
# 非 ASCII 处截断：中文注释紧贴链接（…yaml（⚠️需换订阅））不吞进 URL，
# 否则 ascii 编码报错被误判死链（2026-12-16 issue #18 七条假死链）
URL_RE = re.compile(r"https://[^\s\"'\)\],\}#`<>\u0080-\uffff]+")
SKIP_HOSTS = ("example.com", "www.gstatic.com", "dns.alidns.com", "doh.pub",
              "dns.google", "dns.cloudflare.com", "cloudflare-dns.com",
              "img.shields.io")


def http_status(url, token=None, tries=3):
    last = ""
    for attempt in range(tries):
        try:
            headers = {"User-Agent": "proxy-app-rules-health"}
            if token:
                headers["Authorization"] = f"Bearer {token}"
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp:
                # 只读一小段确认可达，不把大规则集全拉下来
                resp.read(1024)
                return resp.status, ""
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code == 404:
                return 404, last
        except Exception as e:  # noqa: BLE001
            last = str(e)
        time.sleep(2 * (attempt + 1))
    return 0, last


def api_get(path, token):
    headers = {"User-Agent": "proxy-app-rules-health",
               "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, {}
    except Exception as e:  # noqa: BLE001
        return 0, {"error": str(e)}


def check_upstreams(token):
    manifest = json.load(open(MANIFEST, encoding="utf-8"))["upstreams"]
    problems, known, rows = [], [], []
    now = datetime.datetime.now(datetime.timezone.utc)
    for u in manifest:
        repo, branch, mode = u["repo"], u.get("branch"), u.get("mode")
        status, meta = api_get(f"/repos/{repo}", token)
        if status != 200:
            problems.append(f"{repo}（{mode}）仓库不可达：HTTP {status or meta.get('error')}")
            rows.append({"repo": repo, "mode": mode, "status": status})
            continue
        pushed = meta.get("pushed_at", "")
        age_days = None
        if pushed:
            dt = datetime.datetime.strptime(pushed, "%Y-%m-%dT%H:%M:%SZ")
            dt = dt.replace(tzinfo=datetime.timezone.utc)
            age_days = (now - dt).days
        row = {"repo": repo, "mode": mode, "branch": branch,
               "archived": bool(meta.get("archived")), "pushed_at": pushed,
               "age_days": age_days}
        rows.append(row)
        if meta.get("archived"):
            msg = f"{repo}（{mode}）已归档，最后推送 {pushed}"
            (known if repo in KNOWN_ARCHIVED else problems).append(msg)
        if age_days is not None and age_days > STALE_DAYS and repo not in KNOWN_ARCHIVED:
            msg = f"{repo}（{mode}）已 {age_days} 天未推送（最后 {pushed}），疑似停更"
            (known if repo in KNOWN_STALE else problems).append(
                msg + "（已知停更、无替代保留，已登记不重复报警）" if repo in KNOWN_STALE else msg)
        if branch:
            bstatus, _ = api_get(f"/repos/{repo}/branches/{branch}", token)
            row["branch_status"] = bstatus
            if bstatus != 200:
                problems.append(f"{repo} 登记分支 {branch} 不可达：HTTP {bstatus}")
    return problems, known, rows


def check_config_urls():
    urls, skipped = set(), 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", ".github", "scripts"}]
        for name in filenames:
            if name == "README.md":
                continue
            full = os.path.join(dirpath, name)
            try:
                text = open(full, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            for url in URL_RE.findall(text):
                url = url.rstrip(".,;")
                host = re.sub(r"^https://([^/]+)/.*$", r"\1", url)
                if host in SKIP_HOSTS or "把这里换成" in url or "你的" in url \
                        or url.endswith("/main/") or url.endswith("/master/") \
                        or "\\" in url or "(?:" in url or ".*" in url:
                    # 模块 pattern 里的接口正则（…get\\?(?:…）不是可拉取的
                    # 文件链接，GET 必 404，跳过不误报死链（2026-12-16）
                    skipped += 1
                    continue
                urls.add(url)
    def probe(url):
        status, note = http_status(url, tries=2)
        if status == 200:
            return None
        # jsDelivr 限流会回 403：用 raw 兜底判文件是否真实存在（同 check.py 口径）
        m = re.match(r"https://(?:cdn|gcore|fastly|testingcf)\.jsdelivr\.net/gh/([^/]+/[^/]+)@([^/]+)/(.+)", url)
        if m:
            raw = f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}/{m.group(3)}"
            rstatus, _ = http_status(raw, tries=2)
            if rstatus == 200:
                return None
            note = f"{note}；raw 兜底 HTTP {rstatus}"
        return f"{url} → {note or ('HTTP ' + str(status))}"

    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        bad = [b for b in pool.map(probe, sorted(urls)) if b]
    return bad, len(urls), skipped


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    problems, known, rows = check_upstreams(token)
    bad_urls, url_count, skipped = check_config_urls()
    problems.extend(f"配置外链死链：{b}" for b in bad_urls)
    summary = {"problems": problems, "known_risks": known, "upstreams": rows,
               "config_urls_checked": url_count, "config_urls_skipped": skipped}
    with open(SUMMARY_OUT, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print(f"上游 {len(rows)} 个（pin/branch-ref/watch 全查），"
          f"配置外链验活 {url_count} 条（跳过占位/测速/DNS {skipped} 处）")
    for k in known:
        print(f"已知风险（已登记、不重复报警）：{k}")
    if problems:
        print("健康检查发现问题：")
        for p in problems:
            print(" -", p)
        return 3
    print("健康检查全部通过（已知归档/已知停更风险除外，见上）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
