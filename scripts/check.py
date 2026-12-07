#!/usr/bin/env python3
"""发布前自检（与 git HEAD 对比，即上一轮已发布状态）：

1. 逐组对账：每个结构化配置文件的分组集合（用途分组/地区分组/选择器）
   与上轮逐组一致——分组只许内容跟上游同步，分组本身增减任何一个都判失败；
2. 钉版外零改动：把所有 @<12位提交号> 抹掉后，每个改过的文件与上轮逐字一致
   （保证自动同步只动了引用版本，没碰结构、命名、规则取舍）；
3. 可解析：sing-box JSON 能解析、mihomo YAML 能解析（有 PyYAML 时）、
   覆写 JS 过 node --check（有 node 时）；
4. 可达性：仓内全部钉版远程引用（含 Loyalsoldier @release 分支引用）在
   jsDelivr 上返回 200，覆写脚本引用到的文件一个都不能缺。

任一项失败：退出码 3，工作流不提交、开 issue 留痕。
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIN_RE = re.compile(r"@[0-9a-f]{12}")
REF_RE = re.compile(r"https://(?:cdn|fastly)\.jsdelivr\.net/gh/[^\s\"'\)\],\}#]+")
FAILURES = []


def git_show(path):
    out = subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT,
                         capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


def read_work(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return None
    with open(full, encoding="utf-8") as fh:
        return fh.read()


def changed_files():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                         capture_output=True, text=True)
    files = []
    for line in out.stdout.splitlines():
        if line.strip():
            files.append(line[3:].strip())
    return files


# ---------- 分组提取（按家族格式） ----------
def groups_mihomo_yaml(text):
    groups, in_section = [], False
    for line in text.splitlines():
        if re.match(r"^proxy-groups:\s*$", line):
            in_section = True
            continue
        if in_section:
            if line and not line.startswith((" ", "-")):
                break
            m = re.match(r"^\s*-\s*\{?\s*name:\s*\"?([^\"',}]+?)\"?\s*[,}]", line)
            if m:
                groups.append(m.group(1).strip())
    return groups


def groups_singbox(text):
    doc = json.loads(text)
    groups = [ob.get("tag") for ob in doc.get("outbounds", [])
              if ob.get("type") in ("selector", "urltest") and ob.get("tag")]
    return groups


def groups_conf_surge_style(text):
    groups, in_section = [], False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("["):
            in_section = s.lower() == "[proxy group]"
            continue
        if in_section and s and not s.startswith(("#", ";", "//")):
            name = s.split("=", 1)[0].strip()
            if name:
                groups.append(name)
    return groups


def groups_conf_qx(text):
    groups, in_section = [], False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("["):
            in_section = s.lower() == "[policy]"
            continue
        if in_section and s and not s.startswith(("#", ";", "//")):
            m = re.match(r"^(?:static|available|url-latency-benchmark|dest-hash|round-robin)\s*=\s*([^,]+)", s)
            if m:
                groups.append(m.group(1).strip())
    return groups


GROUP_EXTRACTORS = {
    "mihomo/mihomo-universal.yaml": groups_mihomo_yaml,
    "sing-box/sing-box-config.json": groups_singbox,
    "surge/Surge.conf": groups_conf_surge_style,
    "loon/Loon.conf": groups_conf_surge_style,
    "shadowrocket/Shadowrocket.conf": groups_conf_surge_style,
    "quantumultx/QuantumultX.conf": groups_conf_qx,
}


def check_groups():
    for path, extractor in GROUP_EXTRACTORS.items():
        old, new = git_show(path), read_work(path)
        if old is None or new is None:
            FAILURES.append(f"{path} 缺失（上轮或本轮）")
            continue
        try:
            old_set, new_set = set(extractor(old)), set(extractor(new))
        except Exception as e:  # noqa: BLE001
            FAILURES.append(f"{path} 分组提取失败：{e}")
            continue
        if old_set != new_set:
            FAILURES.append(
                f"{path} 分组集合变了：新增 {sorted(new_set - old_set)}，消失 {sorted(old_set - new_set)}")
        else:
            print(f"分组对账 OK：{path} 共 {len(new_set)} 组，与上轮逐组一致")


def check_pin_only_diff(files):
    for path in files:
        if path.startswith(("scripts/", ".github/")) or path == "update-summary.json":
            continue
        old, new = git_show(path), read_work(path)
        if old is None or new is None:
            FAILURES.append(f"{path} 新增或被删（自动同步不许增删文件）")
            continue
        if PIN_RE.sub("@PIN", old) != PIN_RE.sub("@PIN", new):
            FAILURES.append(f"{path} 除钉版外还有其他改动")
        else:
            print(f"钉版外零改动 OK：{path}")


def check_parseable():
    try:
        json.loads(read_work("sing-box/sing-box-config.json"))
        print("可解析 OK：sing-box/sing-box-config.json")
    except Exception as e:  # noqa: BLE001
        FAILURES.append(f"sing-box 配置解析失败：{e}")
    try:
        import yaml  # noqa: F401
        yaml.safe_load(read_work("mihomo/mihomo-universal.yaml"))
        print("可解析 OK：mihomo/mihomo-universal.yaml")
    except ImportError:
        print("可解析：无 PyYAML，跳过 YAML 解析（钉版外零改动已保证结构不变）")
    except Exception as e:  # noqa: BLE001
        FAILURES.append(f"mihomo YAML 解析失败：{e}")
    node = subprocess.run(["which", "node"], capture_output=True, text=True).stdout.strip()
    if node:
        r = subprocess.run([node, "--check", os.path.join(ROOT, "mihomo/FlClash_override.js")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            FAILURES.append(f"覆写 JS 语法检查失败：{r.stderr[:300]}")
        else:
            print("可解析 OK：mihomo/FlClash_override.js（node --check）")


def check_reachable():
    urls = set()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", ".github"}]
        for name in filenames:
            try:
                with open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                    urls.update(REF_RE.findall(fh.read()))
            except (UnicodeDecodeError, OSError):
                continue
    bad = []
    for url in sorted(urls):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "proxy-app-rules-check"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status != 200:
                    bad.append(f"{url} → HTTP {resp.status}")
        except Exception as e:  # noqa: BLE001
            bad.append(f"{url} → {e}")
    if bad:
        FAILURES.append("远程引用不可达：\n  - " + "\n  - ".join(bad))
    else:
        print(f"可达性 OK：全部 {len(urls)} 条远程引用返回 200")


def main():
    files = changed_files()
    print("本轮改动文件：", files if files else "（无）")
    check_groups()
    check_pin_only_diff(files)
    check_parseable()
    check_reachable()
    if FAILURES:
        print("\n自检失败：")
        for f in FAILURES:
            print(" -", f)
        return 3
    print("\n自检全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
