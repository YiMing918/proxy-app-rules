# YM 模块集（modules/）

主配置管「分流」；这一层管「净化」——去广告、去开屏、App 内容净化，靠各 App 自己的模块/插件/重写机制实现。每个平台一份文件，按该平台的真实格式写，逐个验过（见文末验证记录）。

## 我们的成品（每平台一份合集）

| 平台 | 文件 | 格式 | 永久链接（cdn / gcore 同一份） | 验证 |
|---|---|---|---|---|
| Surge | [surge/YM-AdClean.sgmodule](surge/YM-AdClean.sgmodule) | .sgmodule | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/surge/YM-AdClean.sgmodule` | 语法自检＋引用可达 |
| Loon | [loon/YM-AdClean.plugin](loon/YM-AdClean.plugin) | .plugin | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/loon/YM-AdClean.plugin` | 同上 |
| Quantumult X | [quantumultx/YM-AdClean.conf](quantumultx/YM-AdClean.conf) | rewrite .conf | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean.conf` | 同上 |
| Shadowrocket | [shadowrocket/YM-AdClean.sgmodule](shadowrocket/YM-AdClean.sgmodule) | .sgmodule（小火箭吃 Surge 格式，已核实） | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/shadowrocket/YM-AdClean.sgmodule` | 同上 |
| Stash | [stash/YM-AdClean.stoverride](stash/YM-AdClean.stoverride) | .stoverride | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/stash/YM-AdClean.stoverride` | YAML 真解析＋结构核对 |

备用域名把链接里的 `cdn.jsdelivr.net` 换成 `gcore.jsdelivr.net` 即可，同一份文件。

**内容（五份一致）**：8 个 App 的去广告/去开屏脚本条目（每平台 10 条）——广告联盟（穿山甲/优量汇/快手联盟）、Bilibili、贴吧、知乎、起点、腾讯新闻、YouTube、游戏时光。
**原作者：app2smile**（全部脚本与原始单 App 模块），来源仓 https://github.com/app2smile/rules ；脚本运行时从作者仓加载，作者更新自动跟随。YM 只做整理合并、缺失平台的格式转换与出处标注，未改脚本与匹配规则——每份文件头与各平台 README 都按标注规格写清了原作者、来源、链接、用法。
**使用前提**：这类净化要解密 HTTPS，必须在 App 里开 MITM 并信任证书；不开证书只有规则层去广告（主配置里已有）。每平台的点击级步骤在各自目录的 README 里。

## mihomo / sing-box 为什么没有模块文件（如实说明）

- **sing-box 内核没有模块/插件机制**（官方文档核实：配置只有 inbound/outbound/route/dns 等固定区块，无 script/plugin 字段，也没有 MITM 重写运行时）。去开屏、App 净化这类模块在 sing-box 上无等价实现，不是没人写，是内核不给口子。它能做的只有域名级拦截，已在主配置的规则集里（category-ads-all＋秋风）。
- **mihomo（FlClash/Bettbox/Clash Verge Rev 等）**的等价物是 JS 覆写，本仓已有 FlClash/Bettbox 两份覆写在 [mihomo/](../mihomo/)；去广告在覆写里是规则集层（ACL4SSR＋秋风），同样做不了 App 内的脚本净化（那是 iOS 端 MITM 生态独有的）。

## 大佬模块全景（调研结论，2026-12-08；只认作者官方仓）

| 平台 | 代表作（原作者） | 类别强项 | 我们收没收 |
|---|---|---|---|
| Quantumult X | blackmatrix7/ios_rule_script 的 rewrite/QuantumultX（Advertising 全家桶） | 规则型去广告＋重写，覆盖最全 | 未整包收：其 Advertising 与主配置规则集重复；作 README 推荐备选 |
| Quantumult X | KOP-XIAO/QuantumultX（resource-parser.js 资源解析器） | 订阅资源解析基础设施 | 已在主配置里用（钉版跟随中） |
| Loon | fmz200/wool_scripts 的 blockAds.plugin（约 730 款 App/小程序，8500+ 行） | 去广告聚合天花板 | 未整包收：体量巨大且与主配置规则大量重叠；作 README 推荐备选 |
| Loon/Surge/QX/Stash | app2smile/rules（单 App 深度去广告：B站/贴吧/知乎/起点等） | 单 App 脚本净化 | **已收**：整理成五平台合集（见上表） |
| Surge | Maasea/sgmodule（YouTube.Enhance、Bilibili.Helper 等） | YouTube/B站增强 | 未收：偏功能增强且与 app2smile 的 B站条目重叠 |
| 全 iOS 端 | blackmatrix7/ios_rule_script 的 rule/（分流规则全集） | 分流＋去广告规则源 | 主配置已在引用（钉版跟随中） |
| Stash | app2smile 的 .stoverride 单 App 版 | 同上 | **已收**（B站/贴吧为作者原版条目，其余 YM 转换） |
| Shadowrocket | blackmatrix7 的 rewrite/Shadowrocket（直接放 .sgmodule） | 证明小火箭吃 Surge 格式模块 | 格式依据来源 |
| mihomo 规则层 | MetaCubeX/meta-rules-dat（.mrs/.srs 双线，日更） | geosite/geoip 数据 | 主配置生态内 |
| mihomo 规则层 | privacy-protection-tools/anti-AD、Cats-Team/AdRules | 中文区广告＋跟踪＋HTTPDNS/PCDN | 未收：与现有 ACL4SSR＋秋风组合重叠，全上会误杀叠加 |
| 隐私 | SukkaW/Surge 的 anti-tracking 层 | 隐私去跟踪、DNS 防污染 | 未收成模块：属规则层，与主配置的隐私口径重叠 |
| 基础设施 | chavyleung/scripts（BoxJs）、Peng-YM/Sub-Store | 脚本面板/订阅管理 | 非净化模块，不收 |

更全的调研细节（mihomo 四种覆写形态、sing-box 无模块机制的证据、各源格式与活跃度）在本次任务报告里；本表只留结论。

## 2026-12-15 Loon 生态借鉴（Peng-YM/Loon-Gallery、Tartarus2014/Loon-Script、Sub-Store）

- **已借**：B站 PCDN 拦截规则（Tartarus2014 仓 Bilibili_Anti_PCDN，无脚本）已进五平台模块；其 AI.lsr 对照补漏的 AI 域名已进全家族主配置 AI 组。
- **未借**：Loon-Gallery 是插件索引站（2024-12 后未更新），只作发现渠道不作依赖；Sub-Store 是订阅转换工具（本仓只出规则不转订阅，README 推荐用户自装）；墨鱼系微博/菜鸟、Unlock/签到/TikTok 地区解锁类按规矩不收；京东/美团/网易云去广告脚本作者与适配版本待真机验证，暂不整包收，列备选。

## 未收：破解性质（一行带过，按规矩不做不收）

- ddgksf2013（墨鱼）系、deezertidal/QuantumultX-Rewrite 等仓里的会员/VIP 解锁、RevenueCat 解锁类重写，及 Orz-3 的 TikTok 地区解锁类重写——原作者见各仓，性质＝破解会员/解锁，**未收录、未引用**。

## 验证记录（2026-12-08 本次构建）

- 五份文件逐个自检：脚本条目各 10 条；全部正则可编译；每条脚本的域名都在该文件的 MITM hostname 名单内（游戏时光为 http 明文，豁免）。
- 全部上游引用实测可达：10 个脚本文件＋2 个规则集（贴吧/知乎）均返回 200（体积 292B–107KB 不等，是真文件不是空壳）。
- Stash 版过 YAML 真解析：10 条脚本与 10 个 script-providers 一一对应。
- **未验**：真机导入未验（无 iOS 真机在手边）——格式与条目均逐字对齐作者原版文件，真机上若某个 App 版本变了接口，对应条目可能失效，回上游原版对照即可。
