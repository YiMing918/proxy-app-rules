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
   jsDelivr 上返回 200，覆写脚本引用到的文件一个都不能缺；
5. 调优与登记对账（2026-12-15）：empty-fallback / expected-status /
   远区 tolerance / 故障转移与 iOS 顺位 interval / Bettbox GUI 开关声明 /
   Surfboard 专用版形态 / upstreams.json watch 登记与防误跟随，逐项数清，
   手工改漏一个家族当场判失败；
6. 净化模块对账（2026-12-16 扩容二 176 App）：八平台 App 清单齐全、desc 计数一致、
   pattern 条目数同量级、hostname 数对齐、合规剔除（网易云伪 VIP 脚本/小红书
   去水印触发行）不回潮、占位符不残留、Surge 脚本名不重名；
7. 模块上游登记全覆盖（2026-12-16）：八平台模块里每条外部脚本/规则引用
   的上游仓必须在 upstreams.json 登记（watch/branch-ref）且分支一致，
   未登记即失败——每日 module_sync.py 据此实拉验活/合规扫描/失效剔除/
   版本化文件名跟新版，登记漏一个就等于那条引用没人管。

任一项失败：退出码 3，工作流不提交、开 issue 留痕。
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIN_RE = re.compile(r"@[0-9a-f]{12}")
REF_RE = re.compile(r"https://(?:cdn|fastly|testingcf|gcore)\.jsdelivr\.net/gh/"
                    r"[^\s\"'\)\],\}#`\u0080-\uffff]+")  # 中文标点/汉字紧贴链接时不吞进 URL（2026-12-16 误判不可达）
FAILURES = []
STAMP_RE = re.compile(r"^.*★ YM版本 \d{4}-\d{2}-\d{2} · 指纹 [0-9a-f]{8}.*$", re.M)


def strip_stamp_lines(text):
    """版本戳行是登记内自动改动（stamp_versions.py），钉版比对时抹掉。"""
    return "\n".join(l for l in text.splitlines() if "★ YM版本" not in l)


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
            m = re.match(r"^(?:static|available|url-latency-benchmark|dest-hash|round-robin|ssid)\s*=\s*([^,]+)", s)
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
    "surfboard/Surfboard.conf": groups_conf_surge_style,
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
        # 2026-12-22 稀有地区自动子组转手动（空组 Failed/大池子重复测），
        # 这 16 个自动子组消失是批准过的结构收窄，不算分组漂移。
        rare_auto = {g + "自动" for g in (
            "🇲🇾 马来西亚", "🇹🇭 泰国", "🇻🇳 越南", "🇮🇩 印尼", "🇵🇭 菲律宾",
            "🇮🇳 印度", "🇦🇺 澳大利亚", "🇨🇦 加拿大", "🇫🇷 法国", "🇳🇱 荷兰",
            "🇷🇺 俄罗斯", "🇹🇷 土耳其", "🇧🇷 巴西", "🌍 其他", "💰 低倍率",
            "⭐ 优选IP")}
        # 2026-12-22 YM 定全部默认顺位：新增 4 个顺位组是批准过的结构新增
        new_chains = {"🔔 FCM推送·顺位", "🐙 GitHub·顺位", "⏩ 测速·顺位", "🐟 漏网之鱼·顺位"}
        if (old_set - new_set) - rare_auto or (new_set - old_set) - new_chains:
            FAILURES.append(
                f"{path} 分组集合变了：新增 {sorted(new_set - old_set - new_chains)}，消失 {sorted(old_set - new_set - rare_auto)}")
        else:
            print(f"分组对账 OK：{path} 共 {len(new_set)} 组，与上轮逐组一致")


def check_pin_only_diff(files):
    for path in files:
        if path.startswith(("scripts/", ".github/")) or path in (
                "update-summary.json", "module-summary.json", "VERSIONS.md",
                "purge-summary.json", "gen.log", "check.log"):
            continue
        if path.endswith((".zip", ".png", ".jpg", ".jpeg", ".gif", ".ico")):
            # 二进制生成件（Karing 备份包 zip 每轮重打包字节必变）：
            # 内容由 gen 脚本从已对账的源配置生成，文本逐字比对不适用，
            # 且 git_show 文本解码会直接崩（2026-12-16 issue #19）
            print(f"二进制生成件自动发布（豁免钉版外零改动）：{path}")
            continue
        if path.startswith("modules/") and os.path.exists(
                os.path.join(ROOT, "module-summary.json")):
            # module_sync 本轮剔除失效/违规引用或前移版本化文件名：
            # 它只动外部引用条目（脚本内口径），且随后有模块六平台对账兜底
            print(f"模块上游同步改动（module_sync 口径内）：{path}")
            continue
        if path in ("egern/Egern.yaml", "surfboard/Surfboard.conf",
                    "mihomo/mihomo-mrs.yaml",
                    "xray/YM-Exclave-rules-backup.json",
                    "anywhere/YM-Anywhere.amod",
                    "anywhere/conversion-report.json") \
                or path.startswith(("karing/rulesets/", "anywhere/rulesets/")):
            # 机械生成件（Egern/mrs/Surfboard/Karing/Anywhere 规则集/Exclave 备份，
            # 2026-12-16 补齐后两类，此前漏豁免卡死发布）：源配置已过
            # 钉版外零改动+分组对账，生成器输出
            # 自动发布（生成器改版/源结构变化同轮跟上，不卡发布等人）
            print(f"生成件自动发布（豁免钉版外零改动）：{path}")
            continue
        if os.path.isdir(os.path.join(ROOT, path)):
            continue  # 未跟踪目录（本地新增家族时）不是单文件改动
        old, new = git_show(path), read_work(path)
        if old is None or new is None:
            FAILURES.append(f"{path} 新增或被删（自动同步不许增删文件）")
            continue
        if PIN_RE.sub("@PIN", strip_cf_lines(strip_stamp_lines(old))) == \
                PIN_RE.sub("@PIN", strip_cf_lines(strip_stamp_lines(new))):
            print(f"钉版外零改动 OK：{path}")
        elif cf_only_diff(old, new):
            print(f"Cloudflare 段同步改动（sync_cloudflare 口径内）：{path}")
        else:
            FAILURES.append(f"{path} 除钉版外还有其他改动")


CF_LINE_RE = re.compile(
    r"cloudflare-direct|Cloudflare|IP-ASN|ip-asn|\"asn\"|ip_cidr|\"ip\":|"
    r"IP-CIDR6?,|ip6?-cidr,|\"remarks\": \"Cloudflare|"
    r"^\s*\"(?:\d+\.\d+\.\d+\.\d+/\d+|[0-9a-f]*:[0-9a-f:]+/\d+)\",?$|"
    r"^\s*(?:\{|\},?|\[|\],?|\"type\": \"field\",|"
    r"\"outboundTag\": \"direct\",|\"outbound\": \"direct\")\s*$|"
    r"^\s*(?:\d+\.\d+\.\d+\.\d+/\d+|[0-9a-f]*:[0-9a-f:]+/\d+)\s*$|"
    r"^\s*IP：\s*(?:\d+\.\d+\.\d+\.\d+/\d+|[0-9a-f]*:[0-9a-f:]+/\d+)\s*$|"
    r"^\d+\.\d+ Cloudflare|官方 15 个 IPv4|域名类规则优先匹配")


def cf_only_diff(old, new):
    """改动行是否全部属于 CF 直连块（每日官方段更新的登记内改动）。"""
    import difflib
    changed = [ln[2:] for ln in difflib.ndiff(
        PIN_RE.sub("@PIN", old).splitlines(),
        PIN_RE.sub("@PIN", new).splitlines())
        if ln[:2] in ("- ", "+ ")]
    return bool(changed) and all(CF_LINE_RE.search(ln) for ln in changed)


def strip_cf_lines(text):
    """抹掉 Cloudflare 直连标记块/段行：每日 sync_cloudflare.py 更新官方段
    是登记在案的自动改动，不算钉版外乱改（段本身由 check_cloudflare_direct
    逐家族对账兜底）。"""
    out, in_block = [], False
    for ln in text.splitlines():
        if "cloudflare-direct >>>" in ln:
            in_block = True
            continue
        if "<<< cloudflare-direct" in ln:
            in_block = False
            continue
        if in_block or "Cloudflare 全段直连" in ln:
            continue
        if re.search(r'"(?:\d+\.\d+\.\d+\.\d+/\d+|[0-9a-f]*:[0-9a-f:]+/\d+)",?$',
                     ln.strip()):
            continue  # JSON ip 数组里的纯 CIDR 行（CF 条目）
        out.append(ln)
    return "\n".join(out)


def check_cloudflare_direct():
    """Cloudflare 全段直连防回潮（2026-12-21 真机 SSL 绕圈事故）：
    每家族必须含官方全部 IPv4+IPv6 段、支持 IP-ASN 的必须有 13335 一条、
    CF 块必须在域名规则之后兜底之前、且不带 no-resolve（带了等于没加）。"""
    store_path = os.path.join(ROOT, "scripts", "cloudflare_ips.json")
    if not os.path.exists(store_path):
        FAILURES.append("缺 scripts/cloudflare_ips.json（CF 官方段留底）")
        return
    store = json.load(open(store_path, encoding="utf-8"))
    cidrs = store["ipv4"] + store["ipv6"]
    asn_files = {"loon/Loon.conf", "surge/Surge.conf",
                 "shadowrocket/Shadowrocket.conf", "quantumultx/QuantumultX.conf",
                 "egern/Egern.yaml", "stash/Stash.yaml",
                 "mihomo/mihomo-universal.yaml", "mihomo/mihomo-mrs.yaml",
                 "openclash/openclash-rules-module.yaml",
                 "mihomo/FlClash_override.js", "mihomo/Bettbox_override.js"}
    bad = []
    for path in FAMILY_FILES + ["karing/rulesets/cloudflare.json"]:
        text = read_work(path) or ""
        missing = [c for c in cidrs if c not in text]
        if missing:
            bad.append(f"{path} 缺 CF 段 {missing[:3]} 等 {len(missing)} 段")
        if path in asn_files and "13335" not in text:
            bad.append(f"{path} 缺 IP-ASN,13335 直连")
        for ln in text.splitlines():
            if any(c in ln for c in cidrs) and "no-resolve" in ln:
                bad.append(f"{path} CF 段带 no-resolve（域名请求会跳过）：{ln.strip()[:80]}")
        # 位置：CF 首段须在 AI 域名之后、兜底（FINAL/MATCH/final/漏网）之前
        pos_cf = min((text.find(c) for c in cidrs if c in text), default=-1)
        pos_ai = text.find("openai.com")
        # v2rayNG 三栏清单按栏粘贴、文件内顺序不代表优先级，位置不查
        if path != "xray/v2rayNG-custom-rules.txt" and \
                pos_cf >= 0 and pos_ai >= 0 and pos_cf < pos_ai:
            bad.append(f"{path} CF 直连排在 AI 域名规则之前（会抢 AI 流量）")
    # 第二层（2027-01-01 真机）：CF 自有域名本地域名直连防远程名单送节点
    for path in FAMILY_FILES + ["karing/rulesets/cloudflare.json",
                                "anywhere/rulesets/direct.arrs"]:
        text = read_work(path) or ""
        for d in ("cloudflare.com", "pages.dev", "workers.dev"):
            forms = (f"DOMAIN-SUFFIX,{d},DIRECT", f"host-suffix, {d}, direct",
                     f'"domain:{d}"', f"domain:{d}", f"2, {d}",
                     f'match: "{d}"', f'"{d}",', f'"{d}"')
            hit = [ln for ln in text.splitlines()
                   if not ln.strip().startswith(("#", "//"))
                   and any(f in ln for f in forms)
                   and "gateway" not in ln and "speed." not in ln]
            if not hit:
                bad.append(f"{path} 缺 CF 自有域名直连 {d}")
        if path not in ("loon/Loon.conf", "quantumultx/QuantumultX.conf",
                        "xray/v2rayNG-custom-rules.txt",
                        "karing/rulesets/cloudflare.json",
                        "anywhere/rulesets/direct.arrs"):
            pos_dom = text.find("cloudflare.com,DIRECT")
            if pos_dom < 0: pos_dom = text.find('"cloudflare.com"')
            if pos_dom < 0: pos_dom = text.find("domain:cloudflare.com")
            markers = ("/proxy.list,🚀", "GEOSITE,geolocation-!cn,🚀",
                       "RULE-SET,geosite-geolocation-not-cn,🚀",
                       '"geosite:geolocation-!cn"', "geosite:geolocation-!cn\n",
                       'proxy.yaml"\n      policy: "🚀')
            pos_gen = min((text.find(m) for m in markers if text.find(m) >= 0),
                          default=-1)
            m_sb = re.search(r'"geosite-geolocation-not-cn"\s*\],\s*'
                             r'"outbound": "🚀', text)
            if m_sb and (pos_gen < 0 or m_sb.start() < pos_gen):
                pos_gen = m_sb.start()
            if pos_dom < 0 or pos_gen < 0:
                bad.append(f"{path} CF 域名直连/通用名单定位失败（格式变了，对账失效）")
            elif pos_dom > pos_gen:
                bad.append(f"{path} CF 域名直连排在通用国外名单之后（压不过远程名单）")
            for exc in ("gateway.ai.cloudflare.com", "speed.cloudflare.com"):
                if 0 <= pos_dom < text.find(exc):
                    bad.append(f"{path} CF 域名直连排在 {exc} 例外之前（会吞例外）")
        if path not in ("karing/rulesets/cloudflare.json",
                        "anywhere/rulesets/direct.arrs") and \
                "gateway.ai.cloudflare.com" not in text:
            bad.append(f"{path} 缺 gateway.ai.cloudflare.com AI 例外")
    if bad:
        FAILURES.append("Cloudflare 全段直连对账失败：\n  - " + "\n  - ".join(bad[:30]))
    else:
        print(f"Cloudflare 全段直连 OK：{len(FAMILY_FILES) + 1} 家族全含官方 "
              f"{len(store['ipv4'])} 段 IPv4 + {len(store['ipv6'])} 段 IPv6，"
              f"IP-ASN 家族齐全、无 no-resolve、位置在域名规则之后；"
              f"CF 自有域名本地域名直连全家族齐全且压通用国外名单、例外在位")


def check_regex_captures():
    """正则捕获组防超限（2026-12-30 Bettbox 真机 JS Script Error:
    too many captures）：地区识别扩全城市码后美国组一条正则 267 个
    捕获组超 QuickJS 上限。过滤正则只做 test，捕获组必须用非捕获
    (?:...)；JS 里不许 (?-i:) 修饰写法（旧引擎不认）。全家族过滤行
    单行捕获组上限 8（JS 倍率/出口码取组各 1 个）。"""
    files = ["mihomo/Bettbox_override.js", "mihomo/FlClash_override.js",
             "mihomo/mihomo-universal.yaml", "mihomo/mihomo-mrs.yaml",
             "stash/Stash.yaml", "openclash/openclash-rules-module.yaml",
             "surge/Surge.conf", "surfboard/Surfboard.conf",
             "shadowrocket/Shadowrocket.conf",
             "quantumultx/QuantumultX.conf", "loon/Loon.conf",
             "egern/Egern.yaml"]
    bad = []
    for path in files:
        text = read_work(path) or ""
        if path.endswith(".js") and "(?-i:" in text:
            bad.append(f"{path} 含 (?-i:) JS 旧引擎不认")
        for ln in text.splitlines():
            if not any(k in ln for k in ("filter", "FilterKey", "re: /", "Re = /")):
                continue
            caps = len(re.findall(r"(?<!\\)\((?!\?)", ln))
            # JS 行含函数括号，过滤正则本身捕获组另算上限放宽到 8
            if caps > 8:
                bad.append(f"{path} 过滤行捕获组 {caps} 超上限: {ln.strip()[:60]}")
    if bad:
        FAILURES.append("正则捕获组对账失败：\n  - " + "\n  - ".join(bad[:20]))
    else:
        print("正则捕获组 OK：12 家族过滤正则全非捕获组，JS 无 (?-i:)")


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
            req = urllib.request.Request(urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%-._~"), headers={"User-Agent": "proxy-app-rules-check"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status == 200:
                    return True, ""
                last = f"HTTP {resp.status}"
        except Exception as e:  # noqa: BLE001
            last = str(e)
        time.sleep(2 * (attempt + 1))
    m = re.match(r"https://(?:cdn|fastly|testingcf|gcore)\.jsdelivr\.net/gh/([^/]+/[^/]+)@([^/]+)/(.+)", url)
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
                    urls.update(u.rstrip(".,;:") for u in REF_RE.findall(fh.read()))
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
    Surge/Egern 都有「📥 订阅节点」占位组、须逐组相同；Surfboard 在 App
    里加订阅、不带占位组，除它外须与 Surge 逐组相同。"""
    try:
        uni = set(groups_mihomo_yaml(read_work("mihomo/mihomo-universal.yaml")))
        mrs = set(groups_mihomo_yaml(read_work("mihomo/mihomo-mrs.yaml")))
        surge = set(groups_conf_surge_style(read_work("surge/Surge.conf")))
        surfboard = set(groups_conf_surge_style(read_work("surfboard/Surfboard.conf")))
        egern = set(groups_egern(read_work("egern/Egern.yaml")))
    except Exception as e:  # noqa: BLE001
        FAILURES.append(f"跨家族分组提取失败：{e}")
        return
    if uni != mrs:
        FAILURES.append(f"mrs 版与通用版分组不一致：多 {sorted(mrs-uni)} 少 {sorted(uni-mrs)}")
    else:
        print(f"跨家族对账 OK：mihomo 通用版 = mrs 版，共 {len(uni)} 组")
    if surfboard != surge - {"📥 订阅节点"}:
        FAILURES.append("Surfboard 与 Surge 分组不一致："
                        f"多 {sorted(surfboard-surge)} 少 {sorted(surge-{'📥 订阅节点'}-surfboard)}")
    else:
        print(f"跨家族对账 OK：Surfboard = Surge {len(surge)} 组 - 订阅占位组")
    if egern != surge:
        FAILURES.append("Egern 与 Surge 分组不一致："
                        f"多 {sorted(egern-surge)} 少 {sorted(surge-egern)}")
    else:
        print(f"跨家族对账 OK：Egern = Surge，共 {len(surge)} 组（含订阅占位组）")


AI_FOREIGN = ["openai.com","chatgpt.com","anthropic.com","claude.ai","meta.ai","metaaivm.com","ai.meta.com","perplexity.ai","x.ai","grok.com","poe.com","gemini.google.com","copilot.microsoft.com","mistral.ai","cohere.com","huggingface.co","groq.com","openrouter.ai","character.ai","cursor.com","sora.com","pplx.ai","hf.co","cursor.sh","manus.im","devin.ai","genspark.ai","kagi.com","cohere.ai","llama.com","muse.ai","copilot.com","ai.google.dev","cerebras.ai","livekit.cloud","cursor-cdn.com","cursorapi.com","generativeai.google","makersuite.google.com","deepmind.google","deepmind.com","chat.com","smoot.apple.com","guzzoni.apple.com","gateway.ai.cloudflare.com","proactivebackend-pa.googleapis.com","bard.google.com","gemini.google","gemini.gstatic.com","ai.studio","alkalimakersuite-pa.clients6.google.com","alkalicore-pa.clients6.google.com","webchannel-alkalimakersuite-pa.clients6.google.com","geminiweb-pa.clients6.google.com","appsgenaiserver-pa.clients6.google.com","appsgenaiserver-pa.googleapis.com","geller-pa.googleapis.com","robinfrontend-pa.googleapis.com","notebooklm-pa.googleapis.com","assistant.google.com","aiplatform.googleapis.com","geminiweb-pa.clients.google.com","aicode.googleapis.com","antigravity.google","claude.com","oaiusercontent.com","githubcopilot.com","imagine.meta.com","perplexity.com","flow.google","notebook.google","302.ai","firefly.adobe.io","api.inferera.com","aihubmix.com","aws-language-servers.us-east-1.amazonaws.com","aws-toolkit-language-servers.amazonaws.com","client-telemetry.us-east-1.amazonaws.com","codewhisperer.us-east-1.amazonaws.com","cognito-identity.us-east-1.amazonaws.com","idetoolkits-hostedfiles.amazonaws.com","idetoolkits.amazonwebservices.com","q-developer-integration.us-east-1.api.aws","augmentcode.com","bfl.ai","bolt.new","bytegate-sg.byteintlapi.com","cici.com","ciciai.com","ciciaicdn.com","coze.com","dola.com","marscode.com","trae-api-sg.mchost.guru","trae.ai","traecdn.ai","ark.ap-southeast.bytepluses.com","ark-acg-ap-southeast-1.tos-ap-southeast-1.volces.com","ark-content-generation-ap-southeast-1.tos-ap-southeast-1.volces.com","ark-content-generation-v2-ap-southeast-1.tos-ap-southeast-1.volces.com","cartesia.ai","chutes.ai","civitai.com","cline.bot","coderabbit.ai","continue.dev","d-id-animations-prod.s3.us-west-2.amazonaws.com","d-id-clips-prod.s3.us-west-2.amazonaws.com","d-id-public-bucket.s3.us-west-2.amazonaws.com","d-id-talks-prod.s3.us-west-2.amazonaws.com","d-id.com","deepgram.com","deepinfra.com","descript.com","duck.ai","elevenlabs.com","elevenlabs.io","elevenlabsusercontent.com","elevenmusic.io","factory.ai","fal.ai","fal.media","fal.run","falrun.com","fireworks.ai","fish.audio","gamma.app","grammarly.com","h2o.ai","heygen.ai","heygen.com","images.higgs.ai","higgsfield.ai","ideogram.ai","inflection.ai","pi.ai","invideo.io","jasper.ai","grazie.ai","grazie.aws.intellij.net","jetbrains.ai","kie.ai","kieai.redpandaai.co","static.aiquickdraw.com","tempfile.aiquickdraw.com","tempfile.redpandaai.co","kilo.ai","kilo.codes","kiro.dev","krea.ai","langchain.com","leonardo.ai","arena.ai","lmarena.ai","lmstudio.ai","lovable.dev","ltx.io","ltx.studio","cdn-luma.com","lumalabs.ai","midjourney.com","murf.ai","novelai.net","novita.ai","build.nvidia.com","integrate.api.nvidia.com","ollama.com","openart.ai","opencode.ai","opus.pro","otter.ai","phind.com","pika.art","pixverse.ai","qoder.com","replicate.com","replicate.delivery","replicateassets.com","repl.co","repl.it","replit.app","replit.com","replit.dev","runway.com","runwayml.com","dnznrvs05pmza.cloudfront.net","runway-static-assets.s3.amazonaws.com","seaart.ai","seaart.me","skyreels.ai","ampcode.com","ampworkers.com","cody.dev","sourcegraph.com","speechify.ai","speechify.com","us-central1-speechifymobile.cloudfunctions.net","stability.ai","stableaudio.com","suno.ai","suno.com","synthesia.io","tabnine.com","together.ai","together.xyz","tripo3d.ai","udio.com","v0.app","v0.dev","ai-gateway.vercel.sh","viggle.ai","voyageai.com","codeium.com","codeiumdata.com","windsurf.build","windsurf.com","you.com","zed.dev","anythingllm.com","creatify.ai","crewai.com","dify.ai","hedra.com","arpeggi-prod-public.s3.us-west-2.amazonaws.com","arpeggi.io","kits.ai","kitsstorage.com","magnific.ai","magnific.com","mureka.ai","notegpt.io","notegpt.jp","rask.ai","recraft.ai","rh-hk-canvas-files.xiaoyaoyou.com","rh-hk-images.xiaoyaoyou.com","runninghub.ai","tapnow.ai","tapnow.plus","aigc.s3.amazonaws.com","topview.ai","topviewai.app","typecast.ai","vidnoz.com","vidu.com","vidu.studio","cdn.wanxai.com","wan.video","wavespeed.ai","youmind.ai","youmind.com","youmind.site","sider.ai","clawhub.com","www.clawhub.com","clawhub.ai","openclaw.ai","hermes-agent.nousresearch.com","diabrowser.com","diabrowser.engineering","artificialanalysis.ai","acestudio.ai","tdacestudio.com","aiva.ai","akool.com","clipdrop.co","comfy.org","comfyci.org","context7.com","lovart.ai","flora.ai","florafauna.ai","adaptionlabs.ai","mask-api.fe.apple-dns.net","mask-api.icloud.com","mask-t.apple-dns.net","mask.apple-dns.net","apple-relay.apple.com","apple-relay.cloudflare.com","apple-relay.fastly-edge.com","apple-relay.mask.apple-dns.net","cp4.cloudflare.com","gspe1-ssl.ls.apple.com","api-siri-prod.apple.com","smp-device-content.apple.com","issuer.apple.com","ropes.apple.com","mask-api.fe2.apple-dns.net","mask.icloud.com","mask-h2.icloud.com","app.apple.com","apple-carry-relay.cloudflare.com","apple-relay.akamaized.net"]
AI_DOMESTIC = ["deepseek.com","doubao.com","kimi.com","moonshot.cn","chatglm.cn","minimaxi.com","qwen.ai","kimi.ai","minimax.io","glm.ai","z.ai","bigmodel.cn","tongyi.com","yuanbao.tencent.com","hailuoai.com","klingai.com","volcengine.com","volces.com","coze.cn","siliconflow.cn","snssdk.com","nls-gateway-cn-beijing.aliyuncs.com","nls-gateway-cn-shanghai.aliyuncs.com","nls-gateway-cn-shenzhen.aliyuncs.com","nls-meta.cn-shanghai.aliyuncs.com","ernie.baidu.com","qianfan.baidubce.com","wenxin.baidu.com","yiyan.baidu.com","aip.baidubce.com","tsn.baidu.com","baichuan-ai.com","codebuddy.ai","codebuddy.cn","workbuddy.ai","workbuddy.cn","workbuddy.host","api.modelarts-maas.com","agent.xfyun.cn","maas-api.cn-huabei-1.xf-yun.com","maas-coding-api.cn-huabei-1.xf-yun.com","maas-token-api-lac.xf-yun.com","maas-token-api.cn-huabei-1.xf-yun.com","maas.xfyun.cn","spark-api-open.xf-yun.com","spark-api.xf-yun.com","spark-openapi-n.cn-huabei-1.xf-yun.com","xingchen-api.xf-yun.com","xinghuo.xfyun.cn","console.xfyun.cn","sso.xfyun.cn","avatarcdn.xfyousheng.com","openstorage.xfyousheng.com","peiyin.xunfei.cn","static-openstorage.xfyousheng.com","api-dx.xf-yun.com","cbm01.cn-huabei-1.xf-yun.com","tts-api.xfyun.cn","avatar-hci.xfyousheng.com","cn-huabei-1.xf-yun.com","opentrain.xfyousheng.com","jimeng.jianying.com","frontier.jianying.com","lf3-lv-buz.vlabstatic.com","p11-artist-safe-sign.byteimg.com","p11-dreamina-safe-sign.byteimg.com","p11-seeyou-cn.byteimg.com","p26-artist-safe-sign.byteimg.com","p26-dreamina-safe-sign.byteimg.com","p26-dreamina-sign.byteimg.com","p3-artist-safe-sign.byteimg.com","p3-dreamina-safe-sign.byteimg.com","p3-dreamina-sign.byteimg.com","p9-dreamina-sign.byteimg.com","v3-artist.vlabvod.com","v6-artist.vlabvod.com","liblib.art","liblib.tv","libtv.com","liblibai-online.liblib.cloud","liblibai-web-static.liblib.cloud","longcat.ai","longcat.chat","longcat.com","metaso.cn","api-inference.modelscope.ai","modelscope.cn","modelscope.com","sensenova.cn","stepfun.ai","stepfun.com","tiangong.cn","miaibox.com","mimo.mi.com","xiaoaiassist.com","xiaomimimo.com","ai.youdao.com","openapi.youdao.com","qanything.ai","qanything.youdao.com","tokenplan.youdao.com","aicloud-fe.ydstatic.com","dui.ai","duiopen.com","askdiandian.com","diandianlife.top","dumate.cn","miaoda.cn","appmiaoda.com","mcpworld.bdstatic.com","mcpworld.com","ai.zhaomi.cn","qcdn.zhaomi.cn","qncdn-file.zhaomi.cn","namiso.com","tianyin.163.com","nie.res.netease.com","nos.netease.com","tianyin.nos-jd.163yun.com","vodkgeyttp9c.vod.126.net","ppio.cn","ppio.com","rwkv.cn","rwkv.com","tabbit.ai","tabbit.com","tts.tencentcloudapi.com","vrs.tencentcloudapi.com","tts.cloud.tencent.com","hivoice.cn","unisound.com","yunzhisheng.cn","haimian.com","haimianyinyue.com","moyin.com","tc-nj-backend-ms-pub-cdn.mobvoi.com","rh-canvas-files.xiaoyaoyou.com","rh-canvas-static.xiaoyaoyou.com","rh-images.xiaoyaoyou.com","runninghub.cn","tapnow.top","vidu.cn","vidu.zone","cdn.wanx.aliyuncs.com","wanx.biz.aliyun.com","wanxiang.aliyun.com","mureka.cn","aorizon.cn","happyhorse.cn","happyshrimp.cn","happywan.cn","sleeplesshorizon.cn","seko-resource.sensetime.com","seko.sensetime.com","dwg-aigc-paas.oss-cn-hangzhou.aliyuncs.com","senseavatar.sensetime.com","senseavatar.ai","senseavatar.com","shunjingai.oss-cn-chengdu.aliyuncs.com","shunjing.xin","updream.bilibili.com","updream.cn","butterflyai.cn","hailuoai.video"]
FAMILY_FILES = ["mihomo/FlClash_override.js","mihomo/Bettbox_override.js","mihomo/mihomo-universal.yaml","mihomo/mihomo-mrs.yaml","stash/Stash.yaml","openclash/openclash-rules-module.yaml","surge/Surge.conf","surfboard/Surfboard.conf","egern/Egern.yaml","loon/Loon.conf","shadowrocket/Shadowrocket.conf","quantumultx/QuantumultX.conf","sing-box/sing-box-config.json","sing-box/nekobox-config.json","xray/v2rayNG-V2rayN-routing.json","xray/xray-routing.json","xray/xray-full-config.json","xray/Exclave-custom-config.json","xray/Exclave-rules.txt","xray/v2rayNG-custom-rules.txt"]

def check_content_parity():
    """内容对账（2026-12-15 深审）：AI 名单每家族齐全、_Domain 配套集不漏引、
    模块 pattern 单反斜杠且能真匹配样本 URL。手工改漏一个家族当场判失败。"""
    bad = []
    for path in FAMILY_FILES:
        text = read_work(path) or ""
        for d in AI_FOREIGN + AI_DOMESTIC:
            if d not in text:
                bad.append(f"{path} 缺 AI 域名 {d}")
    # QuixoticHeart 规则集对账（2026-12-15 换源）：六家族必引核心集，
    # Telegram 无 QH 集、改显式域名，逐家族查 telegram.org 在位
    qh_core = ["adrules", "ai", "youtube", "google", "cn", "proxy", "apple"]
    for path, plat, ext in [("surge/Surge.conf", "surge", "list"),
                            ("surfboard/Surfboard.conf", "surge", "list"),
                            ("shadowrocket/Shadowrocket.conf", "shadowrocket", "list"),
                            ("loon/Loon.conf", "loon", "list"),
                            ("quantumultx/QuantumultX.conf", "quantumultx", "list"),
                            ("egern/Egern.yaml", "egern", "yaml")]:
        text = read_work(path) or ""
        for c in qh_core:
            if f"QuixoticHeart/rule-set@" not in text or f"/{plat}/{c}.{ext}" not in text:
                bad.append(f"{path} 漏引 QuixoticHeart {plat}/{c}.{ext}")
        if "telegram.org" not in text:
            bad.append(f"{path} 缺 Telegram 显式域名（QH 无 telegram 集）")
        for tg in ("fragment.com", "95.161.64.0/20", "185.76.151.0/24", "91.105.192.0/23",
                   "api.imem.app", "api.swiftgram.app", "139.59.210.98/32",
                   "196.55.216.167/32", "2001:67c:4e8::/48", "2001:b28:f23c::/47",
                   "2001:b28:f23f::/48", "2a0a:f280::/29"):
            if tg not in text:
                bad.append(f"{path} 缺 Telegram 补齐条目 {tg}（2026-12-22 电报刷新）")
        # blackmatrix7 只许 Telegram 集冗余（2026-12-22 YM 定，QH 无 telegram 集）
        for bm in re.findall(r"blackmatrix7/ios_rule_script@[^\s\"']+", text):
            if "Telegram" not in bm and "AllInOne" not in bm:
                bad.append(f"{path} 仍引 blackmatrix7 非 Telegram 分流规则（已换源）：{bm}")
    # TikTok 功能域名防误杀（2026-12-16 真机 log 被广告集拦）：20 家族
    # 都必须带 log/tnc tiktokv 白名单，漏一个家族判失败
    for path in FAMILY_FILES:
        if "tiktokv" not in (read_work(path) or ""):
            bad.append(f"{path} 缺 TikTok log/tnc 防误杀白名单（tiktokv）")
    # TestFlight/App Store 接口防白屏（2026-12-28 真机）：接口域名+下载 CDN
    # 20 家族齐全，漏一个判失败（接口走节点、CDN 直连，见各文件注释）
    for path in FAMILY_FILES:
        text = read_work(path) or ""
        for d in ("testflight.apple.com", "itunes.apple.com", "apps.apple.com",
                  "appstoreconnect.apple.com", "mzstatic.com", "cdn-apple.com"):
            if d not in text:
                bad.append(f"{path} 缺 Apple 商店域名 {d}")
    samples = {"bilibili": "https://app.bilibili.com/x/v2/splash/list",
               "tieba": "https://c.tieba.baidu.com/c/s/sync",
               "zhihu": "https://api.zhihu.com/topstory/recommend"}
    import glob as _glob
    for path in _glob.glob(os.path.join(ROOT, "modules", "*", "*")):
        # modules/scripts/ 是自有脚本本体（无 hostname 段），不是模块文件，不查 hostname
        if path.endswith("README.md") or os.path.basename(os.path.dirname(path)) == "scripts":
            continue
        text = open(path, encoding="utf-8").read()
        if "\\\\/" in text or "\\\\." in text:
            bad.append(f"{os.path.relpath(path, ROOT)} pattern 仍有双反斜杠（脚本匹配不上）")
        if "Extended" not in path and "c.tieba.baidu.com" not in text:
            bad.append(f"{os.path.relpath(path, ROOT)} hostname 缺 c.tieba.baidu.com")
    if bad:
        FAILURES.append("内容对账失败：\n  - " + "\n  - ".join(bad[:40]))
    else:
        print(f"内容对账 OK：{len(FAMILY_FILES)} 家族 AI 名单齐全，QuixoticHeart 核心集+Telegram 显式域名齐全，模块 pattern 单反斜杠")


FAR_REGIONS = ["印度", "澳大利亚", "美国", "加拿大", "英国", "德国", "法国",
               "荷兰", "俄罗斯", "土耳其", "巴西", "其他"]
WATCH_REPOS = ["DustinWin/ruleset_geodata",
               "Cats-Team/AdRules", "fmz200/wool_scripts", "Maasea/sgmodule",
               "kokoryh/Sparkle", "kokoryh/Script", "ishowshu/qx",
               "Hey-sayiwanna/Surge-Modules",
               "xingjiu29/Taobao", "xingjiu29/Tmall", "xingjiu29/Dianping",
               "xingjiu29/SamsClub", "xingjiu29/Damai", "xingjiu29/Freshippo",
               "xingjiu29/Fliggy",
               "limbopro/Adblock4limbo", "SukkaW/Surge", "VenenoSix24/Ivy-Script", "zirawell/R-Store",
               "sub-store-org/Sub-Store", "Script-Hub-Org/Script-Hub",
               "LOWERTOP/ShadowRule", "luestr/ProxyResource", "mingforge/ios-rules",
               "SynlenceLab/SynlenceRule", "VPSDance/ai-proxy-rules", "hoobnn/fly-rule"]


def check_tuning_parity():
    """分组调优对账（2026-12-15）：逐家族数清，手工改漏当场失败。

    口径：mihomo 通用/mrs/OpenClash 的 use/filter 组 empty-fallback: REJECT
    共 54 组、顺位 fallback expected-status: 200 共 13 组（OpenClash 无
    provider，provider health-check 只在通用/mrs 各 1 处）；Stash 官方
    文档未列 empty-fallback/expected-status，故 Stash 两项必须为 0；
    iOS 六家族（Loon/Surge/小火箭/圈X/Egern/Surfboard）测速
    （2026-12-31 站长定 120 分钟 + 故障/负载停测；2027-01-02 真机顺位卡泰国
    修复：顺位 fallback 结果有效期 7200 秒太长、一次误判卡错地区 2 小时，
    顺位只测地区代表故改 600 秒）：自动+核心8区 9 组 interval=7200、
    顺位 13 组 interval=600、故障转移/负载均衡停测（Egern 故障转移 interval=0、
    负载均衡官方无 interval 字段不写，
    Surge/小火箭/Loon/Surfboard interval=604800 近乎停测，Surfboard 负载
    无 interval；圈X 只有 9 组 benchmark 全 7200）；
    tolerance=50 各 25 组；其余家族远区 tolerance=100（mihomo/Stash/
    OpenClash 各 12 组，sing-box 只有 4 个远区组）；Bettbox 首行 GUI
    开关声明必须在。"""
    bad = []

    def count(path, needle):
        return (read_work(path) or "").count(needle)

    def count_groups(path, needle):
        # 只数分组段（头注释里提到字段名不算数）
        text = read_work(path) or ""
        for marker in ("proxy-groups:", "+proxy-groups:", "[Proxy Group]", "[policy]"):
            if marker in text:
                text = text.split(marker, 1)[1]
                break
        return text.count(needle)

    def expect(path, needle, want, label):
        got = count_groups(path, needle)
        if got != want:
            bad.append(f"{path} {label} 应 {want} 处、实 {got} 处（{needle}）")

    for path in ("mihomo/mihomo-universal.yaml", "mihomo/mihomo-mrs.yaml",
                 "openclash/openclash-rules-module.yaml"):
        expect(path, "empty-fallback: REJECT", 54, "empty-fallback")
        # 顺位 9 处 + 头注释里可能提到 1 处，按组行形态数
        got = len(re.findall(r"·顺位.*expected-status: 200", read_work(path) or ""))
        if path.startswith("openclash"):
            # OpenClash 块式写法：数「·顺位」组块内含 expected-status 的组数
            seg = (read_work(path) or "").split("+proxy-groups:", 1)[-1] \
                .split("+rule-providers:", 1)[0]
            blocks = re.split(r"(?m)^- name: ", seg)
            got = sum(1 for b in blocks[1:]
                      if b.splitlines()[0].endswith("·顺位")
                      and "expected-status: 200" in b)
        if got != 13:
            bad.append(f"{path} 顺位 expected-status 应 13 组、实 {got} 组")
    for path in ("mihomo/mihomo-universal.yaml", "mihomo/mihomo-mrs.yaml"):
        # provider health-check 的 timeout/expected-status（组内 timeout 不带此形态）
        if not re.search(r"health-check:\n(?:.*\n)*?\s+timeout: 3000\n\s+expected-status: 200",
                         read_work(path) or ""):
            bad.append(f"{path} provider health-check 缺 timeout: 3000 + expected-status: 200")
    expect("stash/Stash.yaml", "empty-fallback", 0, "Stash 不写 empty-fallback")
    got = len(re.findall(r"·顺位.*expected-status", read_work("stash/Stash.yaml") or ""))
    if got != 0:
        bad.append(f"stash/Stash.yaml 顺位不应写 expected-status（官方未列），实 {got} 处")
    for path, needle in [
            ("mihomo/mihomo-universal.yaml", "tolerance: 100"),
            ("mihomo/mihomo-mrs.yaml", "tolerance: 100"),
            ("stash/Stash.yaml", "tolerance: 100"),
            ("openclash/openclash-rules-module.yaml", "tolerance: 100")]:
        expect(path, needle, 12, "远区 tolerance=100")
    # 测速分档（2026-12-31 站长定 7200；2027-01-02 顺位 fallback 改 600 防卡错地区）：
    # 自动+核心8区 9 组 7200、顺位 13 组 600，
    # 故障/负载停测（Egern 故障 interval=0×1 且无 604800 残留、负载均衡无 interval
    # 字段、Surge/小火箭/Loon interval=604800×2、
    # Surfboard 故障 604800×1 负载无参数）；圈X benchmark 7200×9；
    # 稀有地区/其他/低倍率/优选IP 手动 select（空组不再 Failed、不重复测大池子）；
    # Clash/mihomo/OpenClash 7200×25+600×13 + 故障/负载 interval=0×2，
    # Stash 7200×25+600×13 + 故障/负载 604800×2；sing-box 120m×10+10m×13；
    # Karing auto_select 7200
    for path, tol, ivs in [
            ("surge/Surge.conf", "tolerance=50",
             [("interval=7200", 9), ("interval=600", 13), ("interval=604800", 2)]),
            ("surfboard/Surfboard.conf", "tolerance=50",
             [("interval=7200", 9), ("interval=600", 13), ("interval=604800", 1)]),
            ("shadowrocket/Shadowrocket.conf", "tolerance=50",
             [("interval=7200", 9), ("interval=600", 13), ("interval=604800", 2)]),
            ("loon/Loon.conf", "tolerance = 50",
             [("interval = 7200", 9), ("interval = 600", 13), ("interval = 604800", 2)]),
            ("quantumultx/QuantumultX.conf", "tolerance=50",
             [("check-interval=7200", 9)]),
            ("egern/Egern.yaml", "tolerance: 50",
             [("interval: 7200", 9), ("interval: 600", 13), ("interval: 0", 1),
              ("interval: 604800", 0)])]:
        expect(path, tol, 9, "六家族 tolerance=50")
        for iv, niv in ivs:
            expect(path, iv, niv, f"六家族 {iv}")
    # Egern load_balance 官方无 interval/timeout 字段，生成器不许再塞
    egern_text = read_work("egern/Egern.yaml") or ""
    for block in re.findall(r"(?ms)^  - load_balance:\n(.*?)(?=^  - |\Z)",
                            egern_text):
        if "interval:" in block or "timeout:" in block:
            bad.append("egern/Egern.yaml load_balance 组含官方未列的 "
                       "interval/timeout 字段")
    for path in ("sing-box/sing-box-config.json", "sing-box/nekobox-config.json"):
        expect(path, '"tolerance": 100', 4, "远区 tolerance=100")
        expect(path, '"interval": "120m"', 10, "sing-box 自动/地区测速 120m")
        expect(path, '"interval": "10m"', 13, "sing-box 顺位测速 10m")
    for path in ("mihomo/mihomo-universal.yaml", "mihomo/mihomo-mrs.yaml",
                 "openclash/openclash-rules-module.yaml"):
        expect(path, "interval: 7200", 25, "Clash 自动/地区测速 7200")
        expect(path, "interval: 600", 13, "Clash 顺位 fallback 600")
        expect(path, "interval: 0", 2, "Clash 故障/负载停测 interval=0")
    expect("stash/Stash.yaml", "interval: 7200", 25, "Stash 自动/地区测速 7200")
    expect("stash/Stash.yaml", "interval: 600", 13, "Stash 顺位 fallback 600")
    expect("stash/Stash.yaml", "interval: 604800", 2, "Stash 故障/负载近乎停测 604800")
    if '"interval": 7200' not in (read_work("scripts/karing_setting_template.json") or ""):
        bad.append("scripts/karing_setting_template.json Karing auto_select 应 7200 秒（120 分钟）")
    for path in ("mihomo/FlClash_override.js", "mihomo/Bettbox_override.js"):
        text = read_work(path) or ""
        for needle in ("FAR_REGIONS", '"expected-status": 200'):
            if needle not in text:
                bad.append(f"{path} 缺调优标记 {needle}")
        if not re.search(r"FALLBACK.*?interval: 0.*?max-failed-times\W+2", text, re.S):
            bad.append(f"{path} 故障转移应 interval: 0（停测）+ max-failed-times: 2")
        if not re.search(r"LB.*?interval: 0", text, re.S):
            bad.append(f"{path} 负载均衡应 interval: 0（停测）")
        if not re.search(r"·顺位.*?interval: 600.*?expected-status", text, re.S):
            bad.append(f"{path} 顺位链应 interval: 600 + expected-status: 200")
    bett = (read_work("mihomo/Bettbox_override.js") or "").splitlines()
    if not bett or bett[0].strip() != "const Compatible_With_Bettbox = { ruleOptionsEnable: true };":
        bad.append("mihomo/Bettbox_override.js 首行缺 Bettbox GUI 开关声明 Compatible_With_Bettbox")
    # Surfboard 形态：无 MITM 段、测速 http、地区组 include-all-proxies
    surf = read_work("surfboard/Surfboard.conf") or ""
    if "\n[MITM]" in surf or "url=https://" in surf or "\nRULE-SET,LAN" in surf:
        bad.append("surfboard/Surfboard.conf 含 Surfboard 不认的 [MITM]/https 测速/RULE-SET,LAN")
    if surf.count("include-all-proxies=true") < 31:
        bad.append("surfboard/Surfboard.conf include-all-proxies 组数不足（地区组会空）")
    # Surge 形态（2026-12-16 真机空组修复）：正则只过滤来源成员，30 个正则组
    # 必须 include-other-group 引用订阅占位组，且占位组 policy-path 在位，
    # 否则导入后代理 0、地区组全空。
    surge_conf = read_work("surge/Surge.conf") or ""
    if surge_conf.count('include-other-group="📥 订阅节点"') < 30:
        bad.append("surge/Surge.conf 正则组未全引用订阅占位组（地区组会空）")
    if "📥 订阅节点 = select,policy-path=https://example.com/把这里换成你的订阅链接" not in surge_conf:
        bad.append("surge/Surge.conf 缺订阅占位组 policy-path 占位链接")
    # Loon [General] 四项（2026-12-16 大佬配置对照补）：防 WebRTC 泄露/
    # DNS 劫持防绕过/域名拒绝走 DNS 层/拒绝回 NXDOMAIN 不重试。
    loon_conf = read_work("loon/Loon.conf") or ""
    for needle in ("disable-stun = true", "hijack-dns = *:53",
                   "domain-reject-mode = DNS", "dns-reject-mode = NXDOMAIN"):
        if needle not in loon_conf:
            bad.append(f"loon/Loon.conf [General] 缺 {needle}")
    # Loon 内置净化插件必须走 cdn 域名（testingcf 缓存停在 53 旧版且带
    # 3.5.1 版本门槛，3.3.5 真机报版本过旧，2026-12-16 实测）。
    if "https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/loon/YM-AdClean.plugin" not in loon_conf:
        bad.append("loon/Loon.conf 内置净化插件链接不是 cdn 新版链接")
    if "testingcf.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/loon/YM-AdClean-Core176.plugin" in loon_conf:
        bad.append("loon/Loon.conf 内置净化插件仍走 testingcf 旧缓存")
    # 文档数字防漂移（2026-12-17）：使用说明第六节/README 的测速间隔
    # 必须与配置现行分档一致，改间隔忘了改文档当场失败。
    doc = read_work("使用说明.md") or ""
    for needle in ("7200 秒 = 120 分钟", "interval=0（停自动测速）",
                   "604800 秒 = 7 天", "interval=120m = 120 分钟", "顺位 fallback 600 秒 = 10 分钟",
                   "重新导入备份包", "没有自动测速"):
        if needle not in doc:
            bad.append(f"使用说明.md 测速说明缺现行数字「{needle}」（文档与配置漂移）")
    readme = read_work("README.md") or ""
    for needle in ("7200 秒（120 分钟）", "interval=0 停自动测速",
                   "604800 秒（7 天）", "120m（120 分钟", "顺位 fallback 600 秒（10 分钟）",
                   "Karing 须重新导入备份包"):
        if needle not in readme:
            bad.append(f"README.md 测速摘要缺现行数字「{needle}」（文档与配置漂移）")
    # 分组顺序（2026-12-18 YM 定）：主组在上、顺位紧跟其下，全家族一致
    for path in ("surge/Surge.conf","loon/Loon.conf","shadowrocket/Shadowrocket.conf",
                 "surfboard/Surfboard.conf","quantumultx/QuantumultX.conf","egern/Egern.yaml",
                 "mihomo/mihomo-universal.yaml","mihomo/mihomo-mrs.yaml","stash/Stash.yaml",
                 "openclash/openclash-rules-module.yaml"):
        text = read_work(path) or ""
        for main in ("🤖 AI服务","📺 YouTube","🔍 Google服务","🔔 FCM推送","✈️ Telegram","🎬 流媒体",
                     "🎮 游戏平台","🐙 GitHub","📱 社交媒体","💰 支付平台","₿ 加密货币",
                     "⏩ 测速","🐟 漏网之鱼"):
            # 定义处：主组定义须在顺位定义之前（引用处不算，用定义形态找）
            pats_main = [main+" = select", main+" = fallback", 'name: "'+main+'"', "- name: "+main, "static = "+main+","]
            pats_shun = [main+"·顺位 = ", 'name: "'+main+'·顺位"', "- name: "+main+"·顺位", "available = "+main+"·顺位,", "static = "+main+"·顺位,"]
            pm = min([text.find(x) for x in pats_main if text.find(x)>=0], default=-1)
            ps = min([text.find(x) for x in pats_shun if text.find(x)>=0], default=-1)
            if pm<0 or ps<0 or pm>ps:
                bad.append(f"{path} 分组顺序应主组在上顺位紧跟：{main}")
    # 社交默认（2026-12-21 YM 定）：主用日本、顺位美国；jsdelivr 直连防配置更新依赖坏节点
    for path in ("surge/Surge.conf","loon/Loon.conf","shadowrocket/Shadowrocket.conf",
                 "surfboard/Surfboard.conf","quantumultx/QuantumultX.conf","egern/Egern.yaml",
                 "mihomo/mihomo-universal.yaml","mihomo/mihomo-mrs.yaml","stash/Stash.yaml",
                 "openclash/openclash-rules-module.yaml"):
        text = read_work(path) or ""
        if "📱 社交媒体" in text and "顺位" not in text.split("📱 社交媒体",1)[1][:80]:
            bad.append(f"{path} 社交主用默认应日本")
        if "jsdelivr.net,🐙 GitHub" in text or "jsdelivr.net, 🐙 GitHub" in text:
            bad.append(f"{path} jsdelivr 应直连（配置更新不依赖节点）")
        if "github.com" not in text or "tiktokcdn.com" not in text:
            bad.append(f"{path} 缺 GitHub/TikTok 本地规则（远程集失败落兜底）")
    # 分组默认与顺位链（2027-01-02 YM 定）：主用第一、顺位第二；链全长写死无港台
    _us, _jp, _sg, _kr = "🇺🇸 美国", "🇯🇵 日本", "🇸🇬 新加坡", "🇰🇷 韩国"
    _my, _th, _ca, _uk, _de, _main = "🇲🇾 马来西亚", "🇹🇭 泰国", "🇨🇦 加拿大", "🇬🇧 英国", "🇩🇪 德国", "🚀 节点选择"
    _spec = {
        "🤖 AI服务": (_us, [_us, _jp, _sg, _kr, _my, _th, _main]),
        "📺 YouTube": (_jp, [_jp, _sg, _us, _kr, _main]),
        "🔍 Google服务": (_main, [_jp, _sg, _us, _kr, _main]),
        "🎬 流媒体": (_main, [_jp, _sg, _us, _kr, _main]),
        "🎮 游戏平台": (_main, [_jp, _sg, _us, _kr, _main]),
        "🐙 GitHub": (_main, [_jp, _sg, _us, _kr, _main]),
        "📱 社交媒体": (_jp, [_jp, _sg, _us, _kr, _main]),
        "💰 支付平台": (_us, [_us, _ca, _uk, _de, _main]),
        "₿ 加密货币": (_us, [_us, _ca, _uk, _de, _main]),
        "⏩ 测速": (_main, [_main]),
    }
    def _members(text, name):
        for line in text.split("\n"):
            if line.startswith(name + " = select,"):
                return line[len(name + " = select,"):].split(",")
            if line.startswith(name + " = fallback,"):
                return [x for x in line[len(name + " = fallback,"):].split(",") if "=" not in x]
            if line.startswith("static = " + name + ", "):
                return [x.strip() for x in line[len("static = " + name + ", "):].split(",")]
            if line.startswith("available = " + name + ", "):
                return [x.strip() for x in line[len("available = " + name + ", "):].split(",")]
            m = re.match(r'\s*- \{name: "' + re.escape(name) + r'", type: (?:select|fallback), proxies: \[(.*?)\]', line)
            if m:
                return re.findall(r'"([^"]+)"', m.group(1))
        # block yaml（openclash/egern）：name 行后 proxies:/policies: 下的 - 项
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if line.strip() in ("- name: " + name, 'name: "' + name + '"'):
                out = []
                for nxt in lines[i + 1:i + 60]:
                    mm = re.match(r'\s+- "?([^"]+?)"?\s*$', nxt)
                    if mm and nxt.strip() not in ("proxies:", "policies:"):
                        out.append(mm.group(1))
                    elif out:
                        break
                if out:
                    return out
        return None
    for path in ("surge/Surge.conf", "loon/Loon.conf", "shadowrocket/Shadowrocket.conf",
                 "surfboard/Surfboard.conf", "quantumultx/QuantumultX.conf", "egern/Egern.yaml",
                 "mihomo/mihomo-universal.yaml", "mihomo/mihomo-mrs.yaml", "stash/Stash.yaml",
                 "openclash/openclash-rules-module.yaml"):
        text = read_work(path) or ""
        for grp, (dflt, chain) in _spec.items():
            mem = _members(text, grp)
            if not mem or mem[:2] != [dflt, grp + "·顺位"]:
                bad.append(f"{path} {grp} 默认应 {dflt} 第一、顺位第二，实为 {mem[:2] if mem else None}")
            ch = _members(text, grp + "·顺位")
            if ch != chain:
                bad.append(f"{path} {grp}·顺位 链应 {'→'.join(chain)}，实为 {ch}")
    for path in ("sing-box/sing-box-config.json", "sing-box/nekobox-config.json"):
        try:
            data = json.loads(read_work(path) or "{}")
        except Exception:
            bad.append(f"{path} JSON 解析失败（分组门禁）")
            continue
        tags = {o.get("tag") for o in data.get("outbounds", [])}
        for o in data.get("outbounds", []):
            tag = o.get("tag")
            if tag in _spec:
                dflt, chain = _spec[tag]
                if o.get("default") != dflt or o.get("outbounds", [])[:2] != [dflt, tag + "·顺位"]:
                    bad.append(f"{path} {tag} 默认应 {dflt}")
            elif tag and tag.endswith("·顺位") and tag[:-3] in _spec:
                want = [c for c in _spec[tag[:-3]][1] if c in tags]
                if o.get("outbounds") != want:
                    bad.append(f"{path} {tag} 链应 {want}，实为 {o.get('outbounds')}")
    for path in ("mihomo/FlClash_override.js", "mihomo/Bettbox_override.js"):
        text = read_work(path) or ""
        for needle in ('"🤖 AI服务":   ["🇺🇸 美国", "🇯🇵 日本", "🇸🇬 新加坡", "🇰🇷 韩国", "🇲🇾 马来西亚", "🇹🇭 泰国"]',
                       '"🐙 GitHub":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"]',
                       '"₿ 加密货币":   ["🇺🇸 美国", "🇨🇦 加拿大", "🇬🇧 英国", "🇩🇪 德国"]',
                       '"⏩ 测速":   []', "NO_TAIL"):
            if needle not in text:
                bad.append(f"{path} 顺位链定义缺 {needle}")
    if bad:
        FAILURES.append("调优对账失败：\n  - " + "\n  - ".join(bad[:40]))
    else:
        print("调优对账 OK：empty-fallback/expected-status/全家族测速7200/顺位600+故障负载停测+tolerance=50/"
              "其余远区 tolerance/Bettbox 声明/Surfboard 形态逐家族数清")


def check_registry():
    """登记表对账：watch 源齐全（含净化在用源 fmz200/Maasea/kokoryh）、模式合法、watch 不被配置钉版误跟随、
    blackmatrix7 已换源标注、QuixoticHeart pin 登记。"""
    bad = []
    try:
        manifest = json.load(open(os.path.join(ROOT, "scripts", "upstreams.json"),
                                  encoding="utf-8"))["upstreams"]
    except Exception as e:  # noqa: BLE001
        FAILURES.append(f"scripts/upstreams.json 解析失败：{e}")
        return
    by_repo = {u.get("repo"): u for u in manifest}
    if len(by_repo) != len(manifest):
        bad.append("upstreams.json 有重复 repo 登记")
    for u in manifest:
        if u.get("mode") not in ("pin", "branch-ref", "watch"):
            bad.append(f"{u.get('repo')} mode 不合法：{u.get('mode')}")
        if not u.get("branch"):
            bad.append(f"{u.get('repo')} 缺 branch 登记")
    for repo in WATCH_REPOS:
        if by_repo.get(repo, {}).get("mode") != "watch":
            bad.append(f"watch 源 {repo} 未按 watch 模式登记")
    bm = by_repo.get("blackmatrix7/ios_rule_script", {})
    if "归档" not in (bm.get("note") or "") or "换 QuixoticHeart" not in (bm.get("note") or ""):
        bad.append("blackmatrix7 登记未标注归档与已换 QuixoticHeart")
    qh = by_repo.get("QuixoticHeart/rule-set", {})
    if qh.get("mode") != "pin" or qh.get("branch") != "ruleset":
        bad.append("QuixoticHeart/rule-set 未按 pin/ruleset 登记（换源后须自动跟随）")
    # watch 仓不许出现在配置钉版引用里（出现即误跟随风险）
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", ".github", "scripts"}]
        for name in filenames:
            if name == "README.md":
                continue
            try:
                text = open(os.path.join(dirpath, name), encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            for repo in WATCH_REPOS:
                if re.search(r"gh/" + re.escape(repo) + r"@[0-9a-f]{12}/", text):
                    bad.append(f"{os.path.relpath(os.path.join(dirpath, name), ROOT)} "
                               f"钉版引用了 watch 源 {repo}（watch 只报警不跟随）")
    # 模块外部引用登记全覆盖：八平台每条外部脚本/规则 URL 的仓+分支必须登记
    ext_re = re.compile(
        r"https://(?:raw\.githubusercontent\.com/([^/]+/[^/]+)/(?:refs/heads/)?([^/]+)/"
        r"|github\.com/([^/]+/[^/]+)/raw/([^/]+)/"
        r"|(?:cdn|fastly|testingcf|gcore)\.jsdelivr\.net/gh/([^/]+/[^/]+)@([^/]+)/)")
    seen_ext = set()
    for rel in ("modules/surge/YM-AdClean-Core176.sgmodule",
                "modules/shadowrocket/YM-AdClean-Core176.sgmodule",
                "modules/clash/YM-AdClean-Core176.sgmodule",
                "modules/loon/YM-AdClean-Core176.plugin",
                "modules/quantumultx/YM-AdClean-Core176.conf",
                "modules/stash/YM-AdClean-Core176.stoverride",
                "modules/flclash/YM-AdClean-Core176.sgmodule",
                "modules/egern/YM-AdClean-Core176.sgmodule"):
        text = read_work(rel) or ""
        for m in ext_re.finditer(text):
            repo = m.group(1) or m.group(3) or m.group(5)
            branch = m.group(2) or m.group(4) or m.group(6)
            if repo == "YiMing918/proxy-app-rules":
                continue
            seen_ext.add(repo)
            meta = by_repo.get(repo)
            if meta is None:
                bad.append(f"{rel} 外部引用上游 {repo} 未登记（module_sync 管不到它）")
            elif meta.get("mode") not in ("watch", "branch-ref"):
                bad.append(f"{rel} 外部引用上游 {repo} 模式应为 watch/branch-ref，实为 {meta.get('mode')}")
            elif meta.get("branch") != branch:
                bad.append(f"{rel} 外部引用 {repo} 分支 {branch} 与登记 {meta.get('branch')} 不符")
    if bad:
        FAILURES.append("登记表对账失败：\n  - " + "\n  - ".join(bad[:40]))
    else:
        print(f"登记表对账 OK：{len(manifest)} 个上游，watch {len(WATCH_REPOS)} 源齐全且未被误跟随；"
              f"模块外部引用 {len(seen_ext)} 个上游仓全部登记且分支一致")


MODULE_FILES = {
    "surge": "modules/surge/YM-AdClean-Core176.sgmodule",
    "shadowrocket": "modules/shadowrocket/YM-AdClean-Core176.sgmodule",
    "loon": "modules/loon/YM-AdClean-Core176.plugin",
    "quantumultx": "modules/quantumultx/YM-AdClean-Core176.conf",
    "stash": "modules/stash/YM-AdClean-Core176.stoverride",
    "clash": "modules/clash/YM-AdClean-Core176.sgmodule",
    "flclash": "modules/flclash/YM-AdClean-Core176.sgmodule",
    "egern": "modules/egern/YM-AdClean-Core176.sgmodule",
}
# 176 App + 广告联盟（2026-12-16 扩容二）：每平台文件头 desc 与段落标注都必须齐全
MODULE_APPS = ["广告联盟", "Bilibili", "贴吧", "知乎", "起点", "腾讯新闻", "YouTube",
               "游戏时光", "快手", "淘宝", "天猫", "美团", "美团外卖", "淘宝闪购",
               "京东", "京东外卖", "拼多多", "闲鱼", "大众点评", "山姆", "盒马",
               "大麦", "飞猪", "高德", "百度", "百度地图", "滴滴", "12306", "菜鸟",
               "顺丰", "微博", "小红书", "微信公众号", "微信读书", "腾讯视频",
               "爱奇艺", "优酷", "芒果TV", "湖南卫视", "QQ音乐", "网易云",
               "携程", "红果短剧", "特来电", "瑞幸咖啡", "彩云天气", "一汽大众",
               "Pinterest", "小蚁摄像机", "包子漫画", "Talkatone", "浩辰CAD看图王", "Discord",
               "豆瓣", "虎扑", "懂车帝", "汽车之家", "58同城", "贝壳找房", "去哪儿旅行", "同程旅行", "猫眼", "淘票票", "咪咕视频", "喜马拉雅", "蜻蜓FM", "猫耳FM", "番茄小说", "七猫小说", "快看漫画", "皮皮虾", "最右", "Soul", "斗鱼", "虎牙直播", "全民K歌", "美图秀秀", "WPS", "有道词典", "作业帮", "央视频", "得物", "唯品会", "苏宁易购", "当当", "Keep", "IT之家", "什么值得买", "酷安", "雪球", "酷狗音乐", "酷我音乐", "AcFun", "网易新闻", "澎湃新闻", "界面新闻", "财联社", "华尔街见闻", "虎嗅", "一点资讯", "ZAKER", "人民日报", "哔哩哔哩漫画", "腾讯体育", "央视影音", "PP视频", "Twitch", "Reddit", "X/Twitter", "亚马逊", "LOFTER", "脉脉", "少数派", "懂球帝", "TapTap", "京东金融", "京东健康", "转转", "网易严选", "小米商城", "华为商城", "叮咚买菜", "永辉生活", "肯德基", "麦当劳", "必胜客", "曹操出行", "嘀嗒出行", "首汽约车", "途虎养车", "易车", "马蜂窝", "途牛", "艺龙旅行", "华住会", "途家民宿", "航旅纵横", "飞常准", "高铁管家", "中国国航", "南方航空", "厦门航空", "QQ浏览器", "搜狗输入法", "百度输入法", "讯飞输入法", "墨迹天气", "中国天气", "滴答清单", "钉钉", "腾讯地图", "车来了", "丰巢", "中通快递", "百度翻译", "东方财富", "天天基金", "富途牛牛", "中国移动", "中国联通", "中国电信", "百词斩", "粉笔", "猿辅导", "学习通", "知网", "金山词霸", "丁香医生", "美柚", "薄荷健康", "米家", "萤石云视频", "下厨房", "爱回收", "前程无忧", "猎聘", "小米有品"]


def check_modules_parity():
    for _p in ('modules/surge/YM-AdClean-Core176.sgmodule', 'modules/shadowrocket/YM-AdClean-Core176.sgmodule',
               'modules/stash/YM-AdClean-Core176.stoverride', 'modules/quantumultx/YM-AdClean-Core176.conf'):
        _t = read_work(_p) or ''
        if 'request if' in _t or 'reject_dict(' in _t:
            FAILURES.append(_p + ' 误植 Loon 新语法（request if/reject_dict）')
    """净化模块八平台对账（2026-12-16 扩容）：App 数/条目对齐，手工改漏一平台当场失败。"""
    bad = []
    texts = {}
    for plat, path in MODULE_FILES.items():
        text = read_work(path)
        if text is None:
            bad.append(f"{path} 缺失")
            continue
        texts[plat] = text
        if "176 个 App" not in text:
            bad.append(f"{path} desc 未标 176 个 App（扩容计数对不上）")
        for app in MODULE_APPS:
            if app not in text:
                bad.append(f"{path} 缺 App 条目 {app}")
        if "\\\\/" in text or "\\\\." in text:
            bad.append(f"{path} pattern 仍有双反斜杠")
        if plat in ("shadowrocket", "quantumultx", "stash") and "{{{" in text:
            bad.append(f"{path} 残留 Surge 参数占位 {{{{{{（该平台无参数机制）")
        # 合规剔除不回潮：网易云伪 VIP 脚本、小红书去水印触发接口
        # IPv6 规则不回潮：FlClash MITM 在 IPv6 关闭时因 IP-CIDR6 整模块报错
        # （2026-12-18 真机 initial rule provider mitm error: IPv6 is disabled），
        # 两条 /128 单地址 REJECT 已全平台剔除，IPv4 对应规则保留。
        if re.search(r"(?m)^\s*-?\s*(?:IP-CIDR6|IP6-CIDR),", text):
            bad.append(f"{path} 含 IP-CIDR6/IP6-CIDR 规则（FlClash IPv6 关闭时整模块报错，禁止回潮）")
        if "wyy.js" in text:
            bad.append(f"{path} 网易云脚本 wyy.js 回潮（伪 VIP 在脚本内，只许规则）")
        for ln in text.splitlines():
            s = ln.strip()
            if s.startswith(("#", "//")):
                continue
            if re.search(r"bought_vip\s*[:=]|解锁.{0,12}(会员|VIP|付费)|去水印|无水印下载", s) \
                    and not re.search(r"不解锁|未解锁|禁止|不收|未收|不做", s):
                bad.append(f"{path} 合规强信号回潮（解锁/伪VIP/去水印不收）：{s[:80]}")
                break
        for ln in text.splitlines():
            if ln.strip().startswith("#"):
                continue
            if "xiaohongshu" in ln and any(t in ln for t in
                    ("imagefeed", "live_photo", "videofeed", "comment\\/list")):
                bad.append(f"{path} 小红书去水印/下载触发行回潮：{ln.strip()[:80]}")
                break
    # 738默认版（2027-01-01 YM定）：默认文件必须标738款且与Extended同内容
    for _plat,_path in MODULE_FILES.items():
        _def=_path.replace("YM-AdClean-Core176.","YM-AdClean.")
        _ext=_path.replace("YM-AdClean-Core176.","YM-AdClean-Extended.")
        _dt=read_work(_def) or ""; _et=read_work(_ext) or ""
        if "738款" not in _dt: bad.append(f"{_def} 未标738款默认版")
        if _dt!=_et: bad.append(f"{_def} 与Extended内容不一致（738默认同步漏一平台）")
    # pattern 条目数同量级（八平台格式不同不强求相等，差太多=漏转一整段）
    counts = {}
    for plat, text in texts.items():
        counts[plat] = len(re.findall(
            r"(?:^\s*-?\s*(?:\(\?i\))?\^https?|pattern=(?:\(\?i\))?\^https?|~=\s*/\^https?|"
            r"match:\s*\^https?|^http-(?:request|response)\s+(?:\(\?i\))?\^https?)",
            text, re.M))
    if counts and max(counts.values()) - min(counts.values()) > 80:
        bad.append(f"模块 pattern 条目数八平台差太多：{counts}")
    # hostname 数对齐（QX 含规则域名登记，允许多；其余七平台必须相等）
    hosts = {}
    for plat, text in texts.items():
        m = re.search(r"^hostname = (?:%APPEND% )?(.+)$", text, re.M)
        if m:
            hosts[plat] = len([h for h in m.group(1).split(",") if h.strip()])
    if "stash" in texts:
        hosts["stash"] = len(re.findall(r"^\s+- '[^']+'$", texts["stash"], re.M))
    core = [hosts.get(p) for p in ("surge", "shadowrocket", "loon", "stash", "clash", "flclash", "egern")]
    if len(set(core)) != 1:
        bad.append(f"模块 hostname 数七平台不一致：{hosts}")
    if hosts.get("quantumultx", 0) < (core[0] or 0):
        bad.append(f"QX hostname 数少于其余平台：{hosts}")
    # hostname 条目格式（FlClash/Concord 严格解析）：条目内不许空格/粘连
    # hostname=，防 U+0020 unsupported character（2026-12-18 实证两处粘连）
    for plat, text in texts.items():
        m = re.search(r"^hostname = (?:%APPEND% )?(.+)$", text, re.M)
        entries = [h.strip() for h in m.group(1).split(",")] if m else []
        if plat == "stash":
            entries = re.findall(r"^\\s+- '([^']+)'$", text, re.M)
        for h in entries:
            if not re.fullmatch(r"-?[*?A-Za-z0-9._-]+(?::\\d+)?|<\\S+>", h):
                bad.append(f"{plat} hostname 条目畸形：{h[:80]}")
    # Surge 格式五平台脚本名不重名（重名会互相覆盖）
    for plat in ("surge", "shadowrocket", "clash", "flclash", "egern"):
        names = re.findall(r"^([^=\n#]+)=\s*type=http-", texts.get(plat, ""), re.M)
        dup = sorted({n.strip() for n in names if names.count(n) > 1})
        if dup:
            bad.append(f"{plat} 脚本重名：{dup}")
    if bad:
        FAILURES.append("净化模块对账失败：\n  - " + "\n  - ".join(bad[:40]))
    else:
        print(f"净化模块对账 OK：核心176可选版八平台齐全（738为默认版），pattern 条目 {counts}，"
              f"hostname {hosts}，合规剔除未回潮")


def check_default_chain():
    """分组默认（2027-01-02 YM 定）：10 组主用第一、顺位第二，其余 3 组默认顺位，
    顺位链不含香港/台湾地区组、手动组保留港台；电报顺位链首新加坡
    （自动池个别节点连不上电报 DC 且 gstatic 测速测不出，地区组实测可用）。
    ♻️自动选择组定义本身不动，只不再是业务组默认出口。"""
    biz = ["🤖 AI服务", "📺 YouTube", "🔍 Google服务", "🔔 FCM推送",
           "✈️ Telegram", "🎬 流媒体", "🎮 游戏平台", "🐙 GitHub",
           "📱 社交媒体", "💰 支付平台", "₿ 加密货币", "⏩ 测速", "🐟 漏网之鱼"]
    dflt = {"🤖 AI服务": "🇺🇸 美国", "📺 YouTube": "🇯🇵 日本", "🔍 Google服务": "🚀 节点选择",
            "🎬 流媒体": "🚀 节点选择", "🎮 游戏平台": "🚀 节点选择", "🐙 GitHub": "🚀 节点选择",
            "📱 社交媒体": "🇯🇵 日本", "💰 支付平台": "🇺🇸 美国", "₿ 加密货币": "🇺🇸 美国",
            "⏩ 测速": "🚀 节点选择"}
    def want(name):
        return dflt.get(name, name + "·顺位")
    bad = []
    ini_files = ["loon/Loon.conf", "surge/Surge.conf",
                 "shadowrocket/Shadowrocket.conf", "surfboard/Surfboard.conf"]
    for path in ini_files:
        lines = (read_work(path) or "").splitlines()
        for name in biz:
            main = [l for l in lines if l.startswith(name + " = select,")]
            chain = [l for l in lines if l.startswith(name + "·顺位 = fallback,")]
            if len(main) != 1 or len(chain) != 1:
                bad.append(f"{path} {name} 主组/顺位组应各 1、实 {len(main)}/{len(chain)}")
                continue
            if not main[0].split("= select,", 1)[1].startswith(want(name) + "," + name + "·顺位,") and name in dflt:
                bad.append(f"{path} {name} 默认应走{want(name)}、顺位第二")
            elif name not in dflt and not main[0].split("= select,", 1)[1].startswith(name + "·顺位,"):
                bad.append(f"{path} {name} 默认应走{name}·顺位")
            if "🇭🇰 香港" not in main[0] or "🇹🇼 台湾" not in main[0]:
                bad.append(f"{path} {name} 手动选项应保留港台")
            if "🇭🇰 香港" in chain[0] or "🇹🇼 台湾" in chain[0]:
                bad.append(f"{path} {name}·顺位链不应含港台")
        tg = [l for l in lines if l.startswith("✈️ Telegram·顺位 = fallback,")]
        if tg and "🇸🇬 新加坡,🇺🇸 美国,🇯🇵 日本" not in tg[0]:
            # Surge/Surfboard 顺位行 opts 在成员之前
            if "🇸🇬 新加坡" not in tg[0].split("🇺🇸 美国")[0]:
                bad.append(f"{path} 电报顺位链首应新加坡→美国→日本")
    qx = (read_work("quantumultx/QuantumultX.conf") or "").splitlines()
    for name in biz:
        main = [l for l in qx if l.startswith("static = " + name + ",")]
        chain = [l for l in qx if l.startswith("available = " + name + "·顺位,") or l.startswith("static = " + name + "·顺位,")]
        if len(main) != 1 or len(chain) != 1:
            bad.append(f"quantumultx {name} 主组/顺位组应各 1、实 {len(main)}/{len(chain)}")
            continue
        if want(name) not in main[0].split(",", 2)[1]:
            bad.append(f"quantumultx {name} 默认应走{want(name)}")
        if "🇭🇰 香港" in chain[0] or "🇹🇼 台湾" in chain[0]:
            bad.append(f"quantumultx {name}·顺位链不应含港台")
    # 策略引用合法性全量门禁（2027-01-02 真机：available 顺位链引用地区
    # static 组报「该类型策略不可引用其它策略」拒启）。圈X 矩阵：只有
    # static/ssid 可嵌套引用其它策略组；available/round-robin/
    # url-latency-benchmark/dest-hash 只能套节点（显式节点名或
    # server-tag-regex 筛选），候选里出现任一策略组名即非法。
    # available/round-robin 显式候选须 >=2（单候选真机语法错误）。
    _pol, _in_pol = {}, False
    for l in qx:
        s = l.strip()
        if s.startswith("["):
            _in_pol = s.lower() == "[policy]"
            continue
        if not _in_pol or not s or s.startswith(("#", ";", "//")):
            continue
        m = re.match(r"^(static|available|url-latency-benchmark|dest-hash|"
                     r"round-robin|ssid)\s*=\s*([^,]+)(?:,(.*))?$", s)
        if not m:
            bad.append(f"quantumultx [policy] 行无法解析: {s[:60]}")
            continue
        if m.group(2).strip() in _pol:
            bad.append(f"quantumultx 策略组重名: {m.group(2).strip()}")
        _pol[m.group(2).strip()] = (m.group(1), m.group(3) or "")
    for _name, (_type, _rest) in _pol.items():
        _head = re.split(r",\s*(?:server-tag-regex|resource-tag-regex|"
                         r"img-url|check-interval|tolerance|alive-checking)=",
                         _rest)[0]
        _cands = [c.strip() for c in _head.split(",") if c.strip()]
        if _type == "ssid":
            _cands = [c.rsplit(":", 1)[-1].strip() for c in _cands]
        if _type not in ("static", "ssid"):
            for c in _cands:
                if c in _pol:
                    bad.append(f"quantumultx {_type} 组「{_name}」不可引用"
                               f"策略组「{c}」（该类型只能套节点）")
        if _type in ("available", "round-robin") and \
                "server-tag-regex=" not in _rest and len(_cands) < 2:
            bad.append(f"quantumultx {_type} 单候选语法错误: {_name}")
        if _name.endswith("·顺位") and _type != "static":
            bad.append(f"quantumultx 顺位组「{_name}」须为 static"
                       f"（available 不可引用地区组），实为 {_type}")
    # host-wildcard 总量门禁（2027-01-02 真机：上游 adrules 379 条通配
    # 超圈X <100 上限拒启）：本地 + 自有瘦身版 adrules.list + ai.list
    # 已知 1 条，合计须 <=90 留余量；配置不许直引上游 adrules
    qx_wc = sum(1 for l in qx if l.lower().startswith("host-wildcard"))
    ad = read_work("quantumultx/adrules.list") or ""
    ad_wc = sum(1 for l in ad.splitlines()
                if l.lower().startswith("host-wildcard"))
    if qx_wc + ad_wc + 1 > 90:
        bad.append(f"quantumultx host-wildcard 合计 {qx_wc + ad_wc + 1} "
                   f"（本地 {qx_wc} + adrules {ad_wc} + ai 1）超 90 门禁")
    if "QuixoticHeart/rule-set@" in "\n".join(qx) and \
            any("QuixoticHeart" in l and "adrules" in l for l in qx):
        bad.append("quantumultx 不许直引上游 adrules（通配超限，用自有瘦身版）")
    for path in ("mihomo/mihomo-universal.yaml", "mihomo/mihomo-mrs.yaml",
                 "stash/Stash.yaml"):
        lines = (read_work(path) or "").splitlines()
        for name in biz:
            main = [l for l in lines if f'{{name: "{name}", type: select,' in l]
            chain = [l for l in lines if f'{{name: "{name}·顺位", type: fallback,' in l]
            if len(main) != 1 or len(chain) != 1:
                bad.append(f"{path} {name} 主组/顺位组应各 1、实 {len(main)}/{len(chain)}")
                continue
            if f'proxies: ["{want(name)}"' not in main[0]:
                bad.append(f"{path} {name} 默认应走{want(name)}")
            if '"🇭🇰 香港"' in chain[0] or '"🇹🇼 台湾"' in chain[0]:
                bad.append(f"{path} {name}·顺位链不应含港台")
    oc = read_work("openclash/openclash-rules-module.yaml") or ""
    for name in biz:
        m = re.search(r"^- name: " + re.escape(name) + r"\n  type: select\n  proxies:\n  - (.+)$",
                      oc, re.M)
        if not m or m.group(1).strip() != want(name):
            bad.append(f"openclash {name} 默认应走{want(name)}")
        m = re.search(r"^- name: " + re.escape(name) + r"·顺位\n  type: fallback\n  proxies:\n((?:  - .+\n)+)",
                      oc, re.M)
        if not m or "🇭🇰 香港" in m.group(1) or "🇹🇼 台湾" in m.group(1):
            bad.append(f"openclash {name}·顺位链不应含港台")
    for path in ("sing-box/sing-box-config.json", "sing-box/nekobox-config.json"):
        try:
            doc = json.loads(read_work(path) or "{}")
        except Exception:
            continue
        obs = {o.get("tag"): o for o in doc.get("outbounds", [])}
        for name in biz:
            o = obs.get(name) or {}
            if o.get("default") != want(name):
                bad.append(f"{path} {name} default 应{want(name)}")
            chain = (obs.get(name + "·顺位") or {}).get("outbounds", [])
            if "🇭🇰 香港" in chain or "🇹🇼 台湾" in chain:
                bad.append(f"{path} {name}·顺位链不应含港台")
    for path in ("mihomo/Bettbox_override.js", "mihomo/FlClash_override.js"):
        text = read_work(path) or ""
        for name in biz:
            if f'"{name}":' not in text and name != "🐟 漏网之鱼":
                bad.append(f"{path} chainDefs 缺 {name}")
        if "🇭🇰 香港" in text.split("chainDefs", 1)[1].split("};", 1)[0] or \
           "🇹🇼 台湾" in text.split("chainDefs", 1)[1].split("};", 1)[0]:
            bad.append(f"{path} chainDefs 顺位链不应含港台")
    if bad:
        FAILURES.append("全部默认顺位对账失败：\n  - " + "\n  - ".join(bad[:40]))
    else:
        print("分组默认对账 OK：10 组主用第一顺位第二、3 组默认顺位、顺位链无港台、手动保留港台")


def check_auto_no_hktw():
    """全局自动组排除港台（2026-12-22）：自动选择/故障转移/负载均衡的
    筛选必须含香港+台湾排除词，地区组与手动选择保留港台；社交组
    不许有空字符串成员。手工改漏一个家族当场判失败。"""
    bad = []
    conf_files = ["surge/Surge.conf", "surfboard/Surfboard.conf",
                  "shadowrocket/Shadowrocket.conf", "quantumultx/QuantumultX.conf",
                  "egern/Egern.yaml", "mihomo/mihomo-universal.yaml",
                  "mihomo/mihomo-mrs.yaml", "stash/Stash.yaml",
                  "openclash/openclash-rules-module.yaml"]
    for path in conf_files:
        lines = (read_work(path) or "").splitlines()
        hits = [l for l in lines if "Home IP" in l and "香港" in l and "台湾" in l
                and ("filter" in l or "server-tag-regex" in l)]
        if len(hits) < 3:
            bad.append(f"{path} 全局自动组排除港台应 3 组、实 {len(hits)} 组")
        if '", "",' in (read_work(path) or ""):
            bad.append(f"{path} 分组 proxies 含空字符串成员")
    loon = read_work("loon/Loon.conf") or ""
    if "自动节点筛选" not in loon or loon.count(",自动节点筛选") != 3:
        bad.append("loon/Loon.conf 自动节点筛选应被自动/故障/负载 3 组引用")
    if "👋 手动选择 = select,全部节点筛选" not in loon:
        bad.append("loon/Loon.conf 手动选择应保留全部节点筛选（含港台）")
    for path in ("sing-box/sing-box-config.json", "sing-box/nekobox-config.json"):
        text = read_work(path) or ""
        seg = text[text.find("♻️ 自动选择"):text.find("👋 手动选择")]
        if "香港·示例" in seg or "台湾·示例" in seg:
            bad.append(f"{path} 自动选择仍含港台示例节点")
    for path in ("mihomo/Bettbox_override.js", "mihomo/FlClash_override.js"):
        if "globalAutoPool" not in (read_work(path) or ""):
            bad.append(f"{path} 缺 globalAutoPool（全局自动组排除港台）")
    if bad:
        FAILURES.append("自动组排除港台对账失败：\n  - " + "\n  - ".join(bad))
    else:
        print("自动组排除港台 OK：9 家族筛选 3 组齐全，Loon 自动节点筛选，sing-box/覆写 JS 同步")


def check_region_exit_priority():
    """地区识别出口码优先（2026-12-23 YM 截图规律）：节点名
    机房码-国家码-大洲-城市（如 LAX-US/FRA-DE/CDG-DE/LAX-CN），
    第二个码是出口国家、冲突时以它为准；CN 出口不进地区/AI 组，
    HKG-CN/TPE-CN 例外仍算港/台（手动保留、自动顺位排除）；
    只有城市码/中文/英文/国旗时按那些认。逐类断言，改漏判失败。"""
    text = read_work("shadowrocket/Shadowrocket.conf") or ""
    labels = {"US": "🇺🇸 美国", "DE": "🇩🇪 德国", "NL": "🇳🇱 荷兰",
              "HK": "🇭🇰 香港", "TW": "🇹🇼 台湾", "JP": "🇯🇵 日本",
              "SG": "🇸🇬 新加坡", "GB": "🇬🇧 英国", "FR": "🇫🇷 法国",
              "AUTO": "♻️ 自动选择", "OTHER": "🌍 其他"}
    pats = {}
    bad = []
    for key, label in labels.items():
        lines = [l for l in text.splitlines() if l.startswith(label + " =")]
        if not lines or "policy-regex-filter=" not in lines[0]:
            bad.append(f"缺 {label} 过滤行")
            continue
        try:
            pats[key] = re.compile(lines[0].split("policy-regex-filter=", 1)[1])
        except re.error as e:
            bad.append(f"{label} 正则不可编译：{e}")
    cases = [
        # 截图样本：CN 出口不进机房所在地区组、不进自动池，落其他
        ("SJC-CN-North America-San Jose", {"OTHER"}),
        ("LAX-CN-North America-Los Angeles", {"OTHER"}),
        ("FRA-CN-Europe-Frankfurt", {"OTHER"}),
        ("AMS-CN-Europe-Amsterdam", {"OTHER"}),
        ("LHR-CN-Europe-London", {"OTHER"}),
        ("SIN-CN-Asia-Singapore", {"OTHER"}),
        # 出口码与机房一致
        ("LAX-US-North_America", {"US", "AUTO"}),
        ("FRA-DE-Europe-Frankfurt", {"DE", "AUTO"}),
        ("AMS-NL-Europe-Amsterdam", {"NL", "AUTO"}),
        ("NRT-JP-Asia-Tokyo", {"JP", "AUTO"}),
        ("KIX-JP-Asia-Osaka", {"JP", "AUTO"}),
        ("SIN-SG-Asia-Singapore", {"SG", "AUTO"}),
        # 出口码与机房冲突：以出口为准
        ("CDG-DE-Europe-Frankfurt", {"DE", "AUTO"}),
        ("ARN-EE-Europe-Stockholm", {"AUTO", "OTHER"}),
        # 港台 CN 出口例外：算港/台，自动池排除
        ("HKG-CN-Asia-Hong Kong", {"HK"}),
        ("TPE-CN-Asia-Taipei", {"TW"}),
        # 无出口码：城市码/英文/中文/国旗
        ("SJC San Jose 01", {"US", "AUTO"}),
        ("🇺🇸 美国洛杉矶01", {"US", "AUTO"}),
        ("新加坡01", {"SG", "AUTO"}),
        ("香港01", {"HK"}),
        ("台湾台北01", {"TW"}),
        ("MAN-UK-Manchester", {"GB", "AUTO"}),
        # 防误匹配：普通词里的 US 不算美国
        ("BUSINESS-USA-node", {"AUTO", "OTHER"}),
    ]
    for name, want in cases:
        got = {k for k, p in pats.items() if p.search(name)}
        if got != want:
            bad.append(f"{name} 归组 {sorted(got)} != 期望 {sorted(want)}")
    if bad:
        FAILURES.append("地区出口码优先断言失败：\n  - " + "\n  - ".join(bad))
    else:
        print(f"地区出口码优先 OK：{len(cases)} 类样本逐个归组正确"
              "（CN 出口不进地区/AI、HKG-CN 算香港、港台不进自动池）")


def check_anywhere_index():
    """Anywhere降级覆盖+导入索引页防漂移（2026-12-29）。"""
    bad=[]
    for path in ("anywhere/YM-Anywhere.amod","anywhere/README.md","导入索引.html","scripts/gen_anywhere.py"):
        if read_work(path) is None: bad.append(f"{path} 缺失")
    amod=read_work("anywhere/YM-Anywhere.amod") or ""
    for kw in ("openai","anthropic","meta.ai"):
        if kw not in amod: bad.append(f"Anywhere模块缺AI核心域名 {kw}")
    idx=read_work("导入索引.html") or ""
    if "gcore" in idx or "testingcf" in idx: bad.append("导入索引含gcore/testingcf链接")
    for path in ("modules/surge/YM-AdClean-Extended.sgmodule","modules/loon/YM-AdClean-Extended.plugin","modules/quantumultx/YM-AdClean-Extended.conf","modules/shadowrocket/YM-AdClean-Extended.sgmodule","modules/stash/YM-AdClean-Extended.stoverride","modules/clash/YM-AdClean-Extended.sgmodule","modules/flclash/YM-AdClean-Extended.sgmodule","modules/egern/YM-AdClean-Extended.sgmodule"):
        txt=read_work(path)
        if txt is None: bad.append(f"{path} 缺失")
        elif any(x in txt for x in ("wyy.js","supervip","bought_vip","imagefeed")): bad.append(f"{path} 合规剔除回潮")
        # Surge 格式扩展包不许带 IP-CIDR6：FlClash IPv6 关闭时整模块报错（核心包同规矩）
        if txt and path.endswith(".sgmodule") and re.search(r"(?m)^\s*-?\s*(?:IP-CIDR6|IP6-CIDR),", txt):
            bad.append(f"{path} 含 IP-CIDR6/IP6-CIDR 规则（FlClash IPv6 关闭时整模块报错，禁止回潮）")
    if bad: FAILURES.append("Anywhere/索引对账失败：\n  - "+"\n  - ".join(bad))
    else: print("Anywhere/索引对账 OK：模块+说明+索引页齐全，AI核心域名在，链接全cdn")


def check_version_stamps():
    """版本戳（2027-01-01 YM定一眼识别最新）：用户面文件头前8行须有
    ★ YM版本 日期·指纹 且指纹与内容对得上；VERSIONS.md 清单齐全。"""
    import glob as _glob
    import hashlib
    bad = []
    globs = ["surge/*.conf", "shadowrocket/*.conf", "loon/*.conf",
             "quantumultx/*.conf", "surfboard/*.conf", "egern/*.yaml",
             "stash/*.yaml", "mihomo/*.yaml", "mihomo/*.js",
             "openclash/*.yaml", "modules/**/*.sgmodule",
             "modules/**/*.plugin", "modules/**/*.conf",
             "modules/**/*.stoverride", "modules/scripts/*.js",
             "anywhere/*.amod", "anywhere/rulesets/*.arrs", "xray/*.txt"]
    files = sorted({os.path.relpath(f, ROOT) for g in globs
                    for f in _glob.glob(os.path.join(ROOT, g), recursive=True)})
    manifest = read_work("VERSIONS.md") or ""
    if not manifest:
        bad.append("VERSIONS.md 缺失（版本清单没生成）")
    for rel in files:
        text = read_work(rel) or ""
        head = "\n".join(text.splitlines()[:8])
        m = re.search(r"★ YM版本 (\d{4}-\d{2}-\d{2}) · 指纹 ([0-9a-f]{8})", head)
        if not m:
            bad.append(f"{rel} 文件头缺版本戳")
            continue
        body = "\n".join(l for l in text.splitlines() if "★ YM版本" not in l)
        fp = hashlib.sha256(body.encode("utf-8")).hexdigest()[:8]
        if fp != m.group(2):
            bad.append(f"{rel} 版本戳指纹对不上（戳{m.group(2)}≠内容{fp}，漏盖戳）")
        if rel not in manifest:
            bad.append(f"{rel} 未进 VERSIONS.md 清单")
    if bad:
        FAILURES.append("版本戳对账失败：\n  - " + "\n  - ".join(bad[:40]))
    else:
        print(f"版本戳对账 OK：{len(files)} 个用户面文件头戳齐全、指纹全对、清单齐全")



def check_regression_gates():
    """2027-01-01 真机故障回归门禁（YM定：同类垃圾情况不许再出现）：
    测速204假活/fallback无max-timeout/CF域名被远程截走/YouTube无本地
    兜底/旧注释176/testingcf残留/本地重复规则/关键域名命中路径模拟。"""
    bad = []
    cfg_files = [f for f in FAMILY_FILES if not f.startswith("xray/")] + \
        ["egern/Egern.yaml", "surfboard/Surfboard.conf"]
    for path in sorted(set(cfg_files)):
        text = read_work(path) or ""
        if "generate_204" in text:
            bad.append(f"{path} 含 generate_204 测速地址（假活门禁）")
        if "testingcf.jsdelivr.net" in text:
            bad.append(f"{path} 含 testingcf 残留（统一 cdn）")
        if "176 App" in text or "兼容 Loon 3.3.5 旧语法" in text:
            bad.append(f"{path} 含旧注释 176/3.3.5（现行738默认版）")
        # YouTube 本地兜底
        if "googlevideo.com" not in text:
            bad.append(f"{path} 缺 YouTube 本地兜底 googlevideo.com")
        # 本地重复 DOMAIN-SUFFIX 规则
        seen = {}
        for ln in text.splitlines():
            m = re.search(r"DOMAIN-SUFFIX,([a-z0-9.-]+),([^,\"\]]+)", ln)
            if m and not ln.strip().startswith(("#", "//")):
                k = (m.group(1), m.group(2).strip())
                seen[k] = seen.get(k, 0) + 1
        dups = [k for k, v in seen.items() if v > 1]
        if dups:
            bad.append(f"{path} 本地重复规则 {dups[:5]}")
    # Loon fallback 必须 max-timeout；General 官方写法
    loon = read_work("loon/Loon.conf") or ""
    for ln in loon.splitlines():
        if " = fallback," in ln and "max-timeout = 2000" not in ln:
            bad.append(f"loon fallback 无 max-timeout：{ln[:40]}")
    if "ip-mode = v4-only" not in loon or "ipv6-vif = off" not in loon:
        bad.append("loon General 未对齐官方 v4-only/ipv6-vif=off")
    # sing-box urltest 必须显式 url（缺省回落 generate_204 假活）
    for path in ("sing-box/sing-box-config.json", "sing-box/nekobox-config.json"):
        doc = json.loads(read_work(path) or "{}")
        for o in doc.get("outbounds", []):
            if o.get("type") == "urltest" and "bing.com" not in o.get("url", ""):
                bad.append(f"{path} urltest {o.get('tag')} 未显式非204测速url")
    # 圈X server_check_url/network_check_url 格式硬要求（2027-01-02 真机实锤）：
    # 必须紧贴等号且 plain http://，https 或等号带空格整份配置被拒导入
    qx_general = read_work("quantumultx/QuantumultX.conf") or ""
    for key in ("server_check_url", "network_check_url"):
        if len(re.findall(rf"^{key}\s*=", qx_general, re.M)) != 1 or \
                not re.search(rf"^{key}=http://[^\s]+$", qx_general, re.M):
            bad.append(f"quantumultx {key} 格式错误（须 {key}=http://... 紧贴等号）")
    # 圈X host-suffix 重复
    qx = read_work("quantumultx/QuantumultX.conf") or ""
    seen = {}
    for ln in qx.splitlines():
        m = re.match(r"host-suffix,\s*([a-z0-9.-]+),\s*(.+)", ln.strip())
        if m:
            seen[m.group(1)] = seen.get(m.group(1), 0) + 1
    dups = [k for k, v in seen.items() if v > 1]
    if dups:
        bad.append(f"quantumultx host-suffix 重复 {dups[:5]}")
    # 筛选隔离口径文档在位（配置无法绑未知别名，靠文档+手动关坏订阅）
    readme = read_work("loon/README.md") or ""
    if "先隔离坏订阅" not in readme:
        bad.append("loon/README 缺筛选隔离坏订阅口径")
    # 关键域名命中路径模拟（本地规则顺序，Loon/Surge/mihomo 三代表）
    samples = [("dash.cloudflare.com", "DIRECT"), ("www.youtube.com", "📺 YouTube"),
               ("github.com", "🐙 GitHub"), ("chatgpt.com", "🤖 AI服务"),
               ("speed.cloudflare.com", "⏩ 测速"),
               ("gateway.ai.cloudflare.com", "🤖 AI服务")]
    for path in ("loon/Loon.conf", "surge/Surge.conf",
                 "mihomo/mihomo-universal.yaml"):
        text = read_work(path) or ""
        rules = []
        for ln in text.splitlines():
            m = re.search(r"DOMAIN-SUFFIX,([a-z0-9.-]+),([^,\"\]]+)", ln)
            if m and not ln.strip().startswith(("#", "//")):
                rules.append((m.group(1), m.group(2).strip()))
        for dom, want in samples:
            hit = next((pol for suf, pol in rules
                        if dom == suf or dom.endswith("." + suf)), None)
            if hit != want:
                bad.append(f"{path} 模拟命中 {dom}→{hit}，期望 {want}")
    if bad:
        FAILURES.append("回归门禁失败：\n  - " + "\n  - ".join(bad[:30]))
    else:
        print("回归门禁 OK：无204测速/testingcf/旧注释/重复规则，"
              "fallback max-timeout齐，YouTube兜底齐，关键域名模拟命中全对")


def main():
    files = changed_files()
    print("本轮改动文件：", files if files else "（无）")
    check_groups()
    check_family_parity()
    check_content_parity()
    check_cloudflare_direct()
    check_regression_gates()
    check_tuning_parity()
    check_auto_no_hktw()
    check_region_exit_priority()
    check_default_chain()
    check_registry()
    check_modules_parity()
    check_anywhere_index()
    check_version_stamps()
    check_pin_only_diff(files)
    check_regex_captures()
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
