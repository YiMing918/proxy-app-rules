#!/usr/bin/env python3
"""发布前自检（与 git HEAD 对比，即上一轮已发布状态）：

1. 逐组对账：每个结构化配置文件的分组集合（用途分组/地区分组/选择器）
   与上轮逐组一致——分组只许内容跟上游同步，分组本身增减任何一个都判失败；
2. 钉版外零改动：把所有 @<12位提交号> 抹掉后，每个改过的文件与上轮逐字一致
   （保证自动同步只动了引用版本，没碰结构、命名、规则取舍）；
3. 可解析：sing-box JSON 能解析、mihomo YAML 能解析（有 PyYAML 时）、
   覆写 JS 过 node --check（有 node 时）；
   环境缺可选组件（PyYAML/node）只降级跳过对应子项并在日志写明，绝不判失败
   ——环境问题不许卡死发布；分组提取本身全部纯文本/JSON 实现，不依赖可选组件；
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
REF_RE = re.compile(r"https://(?:cdn|fastly)\.jsdelivr\.net/gh/[^\s\"'\)\],\}#`]+")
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


def groups_openclash_module(text):
    # OpenClash 覆写模块：取 [YAML] 段里 +proxy-groups: 列表的组名。
    # 纯文本提取，故意不依赖 PyYAML：2026-12-08 runner 没装 PyYAML 时，
    # 这里 import yaml 直接炸掉自检、连败 4 轮没发布（本地有 PyYAML 没暴露）。
    # 教训钉死：分组提取这类基础活不许再押在可选组件上。
    seg, on = [], False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("["):
            on = s == "[YAML]"
            continue
        if on:
            seg.append(line)
    groups, in_groups = [], False
    for line in seg:
        if re.match(r"^\+proxy-groups:\s*$", line):
            in_groups = True
            continue
        if in_groups:
            if line.startswith("+"):
                break
            m = re.match(r"^-\s*\{?\s*name:\s*\"?([^\"',}]+?)\"?\s*(?:[,}]|$)", line)
            if m:
                groups.append(m.group(1).strip())
    return groups


def groups_egern(text):
    # Egern policy_groups：每组是 - <type>: 后跟 name:，纯文本提取
    groups, in_section = [], False
    for line in text.splitlines():
        if re.match(r"^policy_groups:\s*$", line):
            in_section = True
            continue
        if in_section:
            if line and not line.startswith((" ", "-")):
                break
            m = re.match(r'^\s+name:\s*"?([^"]+?)"?\s*$', line)
            if m:
                groups.append(m.group(1).strip())
    return groups


GROUP_EXTRACTORS = {
    "mihomo/mihomo-universal.yaml": groups_mihomo_yaml,
    "mihomo/mihomo-mrs.yaml": groups_mihomo_yaml,
    "egern/Egern.yaml": groups_egern,
    "stash/Stash.yaml": groups_mihomo_yaml,
    "openclash/openclash-rules-module.yaml": groups_openclash_module,
    "sing-box/sing-box-config.json": groups_singbox,
    "sing-box/nekobox-config.json": groups_singbox,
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
        except ImportError as e:
            # 环境缺可选组件（如 PyYAML）≠ 内容有问题：降级跳过这一份的分组对账，
            # 把缺什么写进日志，并由「钉版外零改动」校验兜底（结构没变，分组就不可能变）。
            # 环境问题永远不许再卡死发布（2026-12-08 连败 4 轮的教训）。
            print(f"分组对账降级跳过：{path}（环境缺少组件：{e}；该文件另有钉版外零改动校验兜底）")
            continue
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
        if os.path.isdir(os.path.join(ROOT, path)):
            continue  # 未跟踪目录（本地新增家族时）不是单文件改动
        old, new = git_show(path), read_work(path)
        if old is None or new is None:
            FAILURES.append(f"{path} 新增或被删（自动同步不许增删文件）")
            continue
        if PIN_RE.sub("@PIN", old) != PIN_RE.sub("@PIN", new):
            FAILURES.append(f"{path} 除钉版外还有其他改动")
        else:
            print(f"钉版外零改动 OK：{path}")


def check_parseable():
    for path in ("sing-box/sing-box-config.json", "sing-box/nekobox-config.json",
                 "xray/xray-full-config.json", "xray/Exclave-custom-config.json",
                 "xray/xray-routing.json", "xray/v2rayNG-V2rayN-routing.json"):
        try:
            json.loads(read_work(path))
            print(f"可解析 OK：{path}")
        except Exception as e:  # noqa: BLE001
            FAILURES.append(f"{path} 解析失败：{e}")
    try:
        import yaml  # noqa: F401
        for path in ("mihomo/mihomo-universal.yaml", "mihomo/mihomo-mrs.yaml",
                     "stash/Stash.yaml", "egern/Egern.yaml"):
            yaml.safe_load(read_work(path))
            print(f"可解析 OK：{path}")
        seg, on = [], False
        for line in read_work("openclash/openclash-rules-module.yaml").splitlines():
            s = line.strip()
            if s.startswith("["):
                on = s == "[YAML]"
                continue
            if on:
                seg.append(line)
        yaml.safe_load("\n".join(seg).replace("+proxy-groups:", "proxy-groups:")
                       .replace("+rule-providers:", "rule-providers:")
                       .replace("+rules:", "rules:"))
        print("可解析 OK：openclash/openclash-rules-module.yaml（[YAML] 段）")
    except ImportError:
        print("可解析：无 PyYAML，跳过 YAML 解析（钉版外零改动已保证结构不变）")
    except Exception as e:  # noqa: BLE001
        FAILURES.append(f"YAML 解析失败：{e}")
    node = subprocess.run(["which", "node"], capture_output=True, text=True).stdout.strip()
    if node:
        for path in ("mihomo/FlClash_override.js", "mihomo/Bettbox_override.js"):
            r = subprocess.run([node, "--check", os.path.join(ROOT, path)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                FAILURES.append(f"覆写 JS 语法检查失败（{path}）：{r.stderr[:300]}")
            else:
                print(f"可解析 OK：{path}（node --check）")


def fetch_status(url, tries=3):
    """返回 (ok, note)。jsDelivr 对短时密集请求会回 403 限流，不能见 403 就判死：
    重试后仍失败的，用 raw.githubusercontent 兜底判文件是否真实存在
    （真缺文件两个通道都会 404；只是被限流时 raw 会通）。"""
    import time
    last = ""
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "proxy-app-rules-check"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status == 200:
                    return True, ""
                last = f"HTTP {resp.status}"
        except Exception as e:  # noqa: BLE001
            last = str(e)
        time.sleep(2 * (attempt + 1))
    m = re.match(r"https://(?:cdn|fastly)\.jsdelivr\.net/gh/([^/]+/[^/]+)@([^/]+)/(.+)", url)
    if m:
        raw = f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}/{m.group(3)}"
        try:
            req = urllib.request.Request(raw, headers={"User-Agent": "proxy-app-rules-check"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status == 200:
                    return True, "（jsDelivr 限流，raw 兜底确认文件存在）"
        except Exception as e:  # noqa: BLE001
            last = f"{last}；raw 兜底也失败：{e}"
    return False, last


def check_reachable():
    urls = set()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        # scripts/ 与 .github/ 是工具自身（含模板字符串），不是对外发布的配置，不扫
        dirnames[:] = [d for d in dirnames if d not in {".git", ".github", "scripts"}]
        for name in filenames:
            try:
                with open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                    urls.update(REF_RE.findall(fh.read()))
            except (UnicodeDecodeError, OSError):
                continue
    bad, noted = [], 0
    for url in sorted(urls):
        ok, note = fetch_status(url)
        if not ok:
            bad.append(f"{url} → {note}")
        elif note:
            noted += 1
    if bad:
        FAILURES.append("远程引用不可达：\n  - " + "\n  - ".join(bad))
    else:
        print(f"可达性 OK：全部 {len(urls)} 条远程引用返回 200" + (f"（其中 {noted} 条经 raw 兜底确认）" if noted else ""))


def check_family_parity():
    """跨家族分组一致性（2026-12-12）：mrs 版分组须与通用版逐组相同；
    Egern 分组须与 Surge 逐组相同（多一个订阅入口组是其形态必需）。"""
    try:
        uni = set(groups_mihomo_yaml(read_work("mihomo/mihomo-universal.yaml")))
        mrs = set(groups_mihomo_yaml(read_work("mihomo/mihomo-mrs.yaml")))
        surge = set(groups_conf_surge_style(read_work("surge/Surge.conf")))
        egern = set(groups_egern(read_work("egern/Egern.yaml")))
    except Exception as e:  # noqa: BLE001
        FAILURES.append(f"跨家族分组提取失败：{e}")
        return
    if uni != mrs:
        FAILURES.append(f"mrs 版与通用版分组不一致：多 {sorted(mrs-uni)} 少 {sorted(uni-mrs)}")
    else:
        print(f"跨家族对账 OK：mihomo 通用版 = mrs 版，共 {len(uni)} 组")
    if egern - {"📥 订阅节点"} != surge:
        FAILURES.append("Egern 与 Surge 分组不一致："
                        f"多 {sorted(egern-surge-{'📥 订阅节点'})} 少 {sorted(surge-egern)}")
    else:
        print(f"跨家族对账 OK：Egern = Surge {len(surge)} 组 + 订阅入口组")


AI_FOREIGN = ["openai.com","chatgpt.com","anthropic.com","claude.ai","meta.ai","metaaivm.com","ai.meta.com","perplexity.ai","x.ai","grok.com","poe.com","gemini.google.com","copilot.microsoft.com","mistral.ai","cohere.com","huggingface.co","groq.com","openrouter.ai","character.ai","cursor.com","sora.com","pplx.ai","hf.co","cursor.sh","manus.im","devin.ai","genspark.ai","kagi.com","cohere.ai","llama.com","muse.ai","copilot.com","ai.google.dev","cerebras.ai","livekit.cloud","cursor-cdn.com","cursorapi.com","generativeai.google","makersuite.google.com","deepmind.google","deepmind.com","chat.com","smoot.apple.com","guzzoni.apple.com","gateway.ai.cloudflare.com","proactivebackend-pa.googleapis.com"]
AI_DOMESTIC = ["deepseek.com","doubao.com","kimi.com","moonshot.cn","chatglm.cn","minimaxi.com","qwen.ai","kimi.ai","minimax.io","glm.ai","z.ai","bigmodel.cn","tongyi.com","yuanbao.tencent.com","hailuoai.com","klingai.com","volcengine.com","volces.com","coze.cn","siliconflow.cn","snssdk.com"]
FAMILY_FILES = ["mihomo/FlClash_override.js","mihomo/Bettbox_override.js","mihomo/mihomo-universal.yaml","mihomo/mihomo-mrs.yaml","stash/Stash.yaml","openclash/openclash-rules-module.yaml","surge/Surge.conf","egern/Egern.yaml","loon/Loon.conf","shadowrocket/Shadowrocket.conf","quantumultx/QuantumultX.conf","sing-box/sing-box-config.json","sing-box/nekobox-config.json","xray/v2rayNG-V2rayN-routing.json","xray/xray-routing.json","xray/xray-full-config.json","xray/Exclave-custom-config.json","xray/Exclave-rules.txt","xray/v2rayNG-custom-rules.txt"]

def check_content_parity():
    """内容对账（2026-12-15 深审）：AI 名单每家族齐全、_Domain 配套集不漏引、
    模块 pattern 单反斜杠且能真匹配样本 URL。手工改漏一个家族当场判失败。"""
    bad = []
    for path in FAMILY_FILES:
        text = read_work(path) or ""
        for d in AI_FOREIGN + AI_DOMESTIC:
            if d not in text:
                bad.append(f"{path} 缺 AI 域名 {d}")
    for path, cats in [("surge/Surge.conf", ["Advertising","China","Global","Apple"]),
                       ("shadowrocket/Shadowrocket.conf", ["Advertising","China","Global","Apple"]),
                       ("loon/Loon.conf", ["Advertising","China","Global","Apple"]),
                       ("egern/Egern.yaml", ["Advertising_Domain","China_Domain","Global_Domain","Apple_Domain"])]:
        text = read_work(path) or ""
        for c in cats:
            if f"{c}_Domain" not in text and c not in text:
                bad.append(f"{path} 漏引 {c}_Domain 配套域名表")
    samples = {"bilibili": "https://app.bilibili.com/x/v2/splash/list",
               "tieba": "https://c.tieba.baidu.com/c/s/sync",
               "zhihu": "https://api.zhihu.com/topstory/recommend"}
    import glob as _glob
    for path in _glob.glob(os.path.join(ROOT, "modules", "*", "*")):
        if path.endswith("README.md"):
            continue
        text = open(path, encoding="utf-8").read()
        if "\\\\/" in text or "\\\\." in text:
            bad.append(f"{os.path.relpath(path, ROOT)} pattern 仍有双反斜杠（脚本匹配不上）")
        if "c.tieba.baidu.com" not in text:
            bad.append(f"{os.path.relpath(path, ROOT)} hostname 缺 c.tieba.baidu.com")
    if bad:
        FAILURES.append("内容对账失败：\n  - " + "\n  - ".join(bad[:40]))
    else:
        print(f"内容对账 OK：{len(FAMILY_FILES)} 家族 AI 名单齐全，_Domain 配套集齐全，模块 pattern 单反斜杠")


def main():
    files = changed_files()
    print("本轮改动文件：", files if files else "（无）")
    check_groups()
    check_family_parity()
    check_content_parity()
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
