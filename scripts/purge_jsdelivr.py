#!/usr/bin/env python3
"""发布/推送后 purge jsDelivr 并回读比对（全自动，无人工）。

为什么需要：@main 是分支引用，jsDelivr 分支缓存 TTL 12 小时
（s-maxage=43200）。不 purge，用户在最长 12 小时内拉到的还是旧版
（2026-12-15 实测：手动 purge 前 Loon 的 CDN 仍是旧版）。

做法：对每个变更的用户面文件
  1. GET https://purge.jsdelivr.net/gh/<repo>@main/<path> 清缓存；
  2. 回读 https://cdn.jsdelivr.net/... 与 https://fastly.jsdelivr.net/...
     两家可 purge 的提供商，逐字节（sha256）与本地文件比对；
  3. 对不上就退避重试（purge+回读整轮），多轮仍对不上退出码 1，
     由工作流开 issue 留痕，次日自动同步轮次会再次 purge 自愈。

gcore.jsdelivr.net 只报状态不判失败：purge 接口只清 Cloudflare（CF）
与 Fastly（FY）两家（回执 providers 只有 CF/FY），gcore 不在 purge
覆盖内，其 @main 缓存最长 12 小时才自然过期（2026-12-15 实测：
purge 回执 finished 后 cdn/fastly 已是新版、gcore 仍是旧版）。
拿它判失败只会让每轮发布假红、且重试也修不好，所以只如实打印
gcore 是否已跟上，不假装它被 purge 过。

只 purge 用户面文件：.github/、scripts/ 等仓内文件不经 CDN 分发给
用户，跳过。清单为空（例如只改了 workflow）时，自动回退到最近一
次改动用户面文件的提交所改的文件再 purge+回读——这样无变化轮次
也能把上次没清干净的 CDN 自愈掉，而不是安静跳过。
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# 可被 purge 接口清掉、必须回读一致的两家
HARD_HOSTS = ("cdn.jsdelivr.net", "fastly.jsdelivr.net")
# purge 覆盖不到、只报状态的一家（见模块说明）
WARN_HOSTS = ("gcore.jsdelivr.net",)

EXCLUDE_PREFIXES = (".github/", "scripts/")
EXCLUDE_FILES = {
    ".gitignore",
    ".heartbeat",
    "LICENSE",
    "update-summary.json",
    "module-summary.json",
    "purge-summary.json",
    "check.log",
    "changed-files.txt",
    "issue-body.md",
}
# 回退查找「最近一次用户面提交」时认的路径
USER_PATHS = [
    "egern", "loon", "mihomo", "modules", "openclash", "quantumultx",
    "shadowrocket", "sing-box", "stash", "surfboard", "surge", "xray",
    "README.md", "使用说明.md",
]

UA = {"User-Agent": "proxy-app-rules-purge-jsdelivr"}


def is_user_file(path):
    return (
        path
        and not path.startswith(EXCLUDE_PREFIXES)
        and path not in EXCLUDE_FILES
    )


def fallback_files():
    """最近一次改动用户面文件的提交所改的文件（清单为空时自愈用）。"""
    try:
        # 最近 5 次用户面提交的文件并集：只回退最近一次时，更早一轮
        # 没清干净的文件（如限流期间的模块六平台）永远等不到再 purge，
        # 只能等 12 小时 TTL（2026-12-16 限流实证）
        shas = subprocess.run(
            ["git", "log", "-5", "--format=%H", "--"] + USER_PATHS,
            capture_output=True, text=True, timeout=60,
        ).stdout.split()
        if not shas:
            return []
        files = []
        for sha in shas:
            out = subprocess.run(
                ["git", "-c", "core.quotepath=false", "diff-tree",
                 "--no-commit-id", "--name-only", "-r", sha],
                capture_output=True, text=True, timeout=60,
            ).stdout
            for p in out.splitlines():
                p = p.strip()
                if is_user_file(p) and p not in files:
                    files.append(p)
        if files:
            print(f"清单无用户面文件，回退 purge 最近 {len(shas)} 次用户面提交"
                  f"的 {len(files)} 个文件（自愈此前没清干净的 CDN）")
        return files
    except Exception as e:  # noqa: BLE001 - 回退失败不该卡死发布
        print(f"回退查找最近用户面提交失败（跳过）：{e}")
        return []


def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception:
        # urllib 偶发 IncompleteRead（连接被中途掐断）时用 curl 兜底再拉
        # 一次，免得网络抖动被误判成 CDN 没跟上；curl 也失败才真抛错
        out = subprocess.run(
            ["curl", "-sS", "-L", "--max-time", str(timeout),
             "-A", UA["User-Agent"], "-w", "\n%{http_code}", url],
            capture_output=True, timeout=timeout + 10)
        body, _, code = out.stdout.rpartition(b"\n")
        if out.returncode != 0 or not code.isdigit():
            raise
        return int(code), body


def purge_one(repo, branch, path):
    quoted = urllib.parse.quote(path)
    url = f"https://purge.jsdelivr.net/gh/{repo}@{branch}/{quoted}"
    status, body = http_get(url)
    info = {}
    try:
        info = json.loads(body)
    except Exception:  # noqa: BLE001
        pass
    entry = (info.get("paths") or {}).get(f"/gh/{repo}@{branch}/{path}") or {}
    return (status, info.get("status"), entry.get("throttled"),
            entry.get("providers"), entry.get("throttlingReset"))


def fetch_sha(host, repo, branch, path):
    quoted = urllib.parse.quote(path)
    url = f"https://{host}/gh/{repo}@{branch}/{quoted}"
    status, body = http_get(url)
    return status, hashlib.sha256(body).hexdigest(), len(body)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*", help="变更文件路径")
    ap.add_argument("--files-from", help="每行一个变更文件路径的清单文件")
    ap.add_argument("--repo", default=os.environ.get(
        "GITHUB_REPOSITORY", "YiMing918/proxy-app-rules"))
    ap.add_argument("--branch", default="main")
    ap.add_argument("--attempts", type=int, default=10,
                    help="purge+回读整轮重试次数（2026-12-16 起 10 轮、退避拉长到约 10 分钟："
                         "Fastly 传播实测可滞后十几分钟，6 轮约 3 分钟常假红开 issue）")
    args = ap.parse_args()

    files = list(args.files)
    if args.files_from and os.path.exists(args.files_from):
        with open(args.files_from, encoding="utf-8") as fh:
            files += [line.strip() for line in fh if line.strip()]
    # 去重保序，只留用户面文件
    seen = set()
    files = [f for f in files
             if is_user_file(f) and not (f in seen or seen.add(f))]
    if not files:
        files = fallback_files()
    if not files:
        print("没有需要 purge 的用户面文件，结束。")
        return 0

    # 本地期望值：文件存在比 sha256；已删除则期望 CDN 返回 404
    expected = {}
    for path in files:
        if os.path.isfile(path):
            with open(path, "rb") as fh:
                data = fh.read()
            expected[path] = (hashlib.sha256(data).hexdigest(), len(data))
        else:
            expected[path] = (None, 0)
            print(f"{path}：本地已删除，期望 CDN 回读 404")

    pending = list(files)
    throttled_paths = set()  # 被 purge 接口限流的路径下一轮只回读、不再 purge  hammer
    throttled_reset_max = 0  # 限流重置秒数（2026-12-16 实测 throttled=true/reset=2256：
    # 连推+多轮 purge 把接口打进限流，继续 hammer 只会延长，须停手等重置）
    delays = [5, 10, 20, 40, 60, 90, 120, 120, 120]
    for attempt in range(1, args.attempts + 1):
        still = []
        for path in pending:
            if path in throttled_paths:
                print(f"[第{attempt}轮] {path} 上轮 purge 被限流，本轮只回读等传播")
                throttled_paths.discard(path)
            else:
                try:
                    status, pstatus, throttled, providers, reset = purge_one(
                        args.repo, args.branch, path)
                    print(f"[第{attempt}轮] purge {path}：HTTP {status} "
                          f"status={pstatus} throttled={throttled} "
                          f"throttlingReset={reset} providers={providers}")
                    if throttled:
                        throttled_paths.add(path)
                        if reset:
                            throttled_reset_max = max(throttled_reset_max, reset)
                except Exception as e:  # noqa: BLE001
                    print(f"[第{attempt}轮] purge {path} 异常：{e}")
            exp_sha, exp_len = expected[path]
            ok = True
            for host in HARD_HOSTS:
                try:
                    code, sha, length = fetch_sha(
                        host, args.repo, args.branch, path)
                except Exception as e:  # noqa: BLE001
                    print(f"  回读 {host} 异常：{e}")
                    ok = False
                    continue
                if exp_sha is None:
                    match = code == 404
                    print(f"  回读 {host}：HTTP {code}，"
                          f"{'已是 404，一致' if match else '仍能拉到旧文件，不一致'}")
                else:
                    match = code == 200 and sha == exp_sha
                    print(f"  回读 {host}：HTTP {code} {length} 字节 "
                          f"sha256={sha[:12]}… 本地 {exp_len} 字节 "
                          f"sha256={exp_sha[:12]}… "
                          f"{'逐字节一致' if match else '不一致（CDN 仍是旧版）'}")
                ok = ok and match
            if not ok:
                still.append(path)
        pending = still
        if not pending:
            break
        if throttled_reset_max > 180:
            print(f"purge 接口限流中（throttlingReset 最高 {throttled_reset_max} 秒），"
                  "停手不再 hammer，等限流重置后由下轮推送/每日同步自愈")
            break
        if attempt < args.attempts:
            wait = delays[min(attempt - 1, len(delays) - 1)]
            print(f"还有 {len(pending)} 个文件 CDN 未跟上，{wait} 秒后重试…")
            time.sleep(wait)

    # gcore 只报状态（purge 覆盖不到，见模块说明）
    for path in files:
        exp_sha, exp_len = expected[path]
        for host in WARN_HOSTS:
            try:
                code, sha, length = fetch_sha(host, args.repo, args.branch, path)
                if exp_sha is None:
                    state = "已是 404" if code == 404 else f"HTTP {code} 仍有旧文件"
                elif code == 200 and sha == exp_sha:
                    state = "已跟上新版"
                else:
                    state = (f"仍是旧版（HTTP {code} {length} 字节，"
                             f"本地 {exp_len} 字节；purge 清不到 gcore，"
                             f"最长 12 小时自然过期）")
                print(f"状态报告 {host} {path}：{state}")
            except Exception as e:  # noqa: BLE001
                print(f"状态报告 {host} {path}：回读异常 {e}")

    with open("purge-summary.json", "w", encoding="utf-8") as fh:
        json.dump({"files": files, "pending": pending,
                   "attempts": args.attempts,
                   "throttled_reset_max": throttled_reset_max},
                  fh, ensure_ascii=False, indent=1)
    if pending:
        print(f"::error::jsDelivr purge 后回读仍不一致：{pending}"
              + (f"（purge 接口限流，throttlingReset 最高 {throttled_reset_max} 秒，"
                 "等重置后自动重试）" if throttled_reset_max > 180 else ""))
        return 1
    print(f"jsDelivr purge 完成：{len(files)} 个文件在 "
          f"{'、'.join(HARD_HOSTS)} 上已回读逐字节一致。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
