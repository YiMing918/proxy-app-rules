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

**内容（五份一致）**：8 个 App 的去广告/去开屏条目——广告联盟（穿山甲/快手联盟接口＋腾讯广告，规则型无脚本）、Bilibili（开屏/推荐/动态/播放页/直播）、贴吧（开屏/列表/详情/悬浮）、知乎（开屏/悬浮框/推荐/回答列表）、起点（开屏/导读/弹窗，规则型无脚本）、腾讯新闻（开屏/列表/专题）、YouTube（首页/播放页推荐等）、游戏时光（开屏）。每平台 22 条脚本条目（QX 19 条，YouTube 请求脚本在 QX 改 reject-dict、B站 grpc 本地响应 QX 无等价写法）＋规则/重写/本地空响应若干。
**原作者（2026-12-15 换源后分 App）**：Bilibili＝kokoryh（Sparkle）；知乎/起点/广告联盟（腾讯广告+快手）＝奶思/fmz200（wool_scripts）；YouTube＝Maasea（sgmodule）；贴吧/腾讯新闻/游戏时光＝app2smile（该仓 2026-03-04 后未更新、全网无活跃替代，暂保留原脚本，App 接口一改可能失效且没人修）。来源仓：https://github.com/kokoryh/Sparkle 、https://github.com/fmz200/wool_scripts 、https://github.com/Maasea/sgmodule 、https://github.com/app2smile/rules（贴吧/腾讯新闻/游戏时光）；脚本运行时从各作者仓加载，作者更新自动跟随。YM 只做整理合并、缺失平台的格式转换与出处标注——每份文件头与各平台 README 都按标注规格写清了原作者、来源、链接、用法。
**换源取舍（如实写）**：app2smile 仓 2026-03-04 后未更新，原 8 个 App 全部靠它一家；2026-12-15 起 5 个换活跃源、3 个（贴吧/腾讯新闻/游戏时光）全网无活跃替代保留原脚本并在健康检查登记已知停更。B站 Sparkle 未整包收：伪造大会员条目（account/mine、myinfo 的 vip 改写）一律剔除、json 脚本匹配范围避开这两个接口，空降助手默认关（不向第三方 bsb.prts.cc 发请求，QX 版无法传参、该条为上游默认开，文件头已明写），CDN 改写关。广告联盟改规则型：fmz200 腾讯广告在其 Surge/小火箭/Stash 版只有 MITM 名单、Loon 版条目全被注释，只有 QX 版是活跃规则清单，五平台按 QX 清单转写。起点用 fmz200 奶思无脚本规则（其 QX 版残留的 app2smile 脚本行已剔除）。知乎补了原模块漏写的 page-info/zhstatic 两个 MITM 域名，重复规则去重。
**使用前提**：这类净化要解密 HTTPS，必须在 App 里开 MITM 并信任证书；不开证书只有规则层去广告（主配置里已有）。每平台的点击级步骤在各自目录的 README 里。

## mihomo / sing-box 为什么没有模块文件（如实说明）

- **sing-box 内核没有模块/插件机制**（官方文档核实：配置只有 inbound/outbound/route/dns 等固定区块，无 script/plugin 字段，也没有 MITM 重写运行时）。去开屏、App 净化这类模块在 sing-box 上无等价实现，不是没人写，是内核不给口子。它能做的只有域名级拦截，已在主配置的规则集里（category-ads-all＋秋风）。
- **mihomo（FlClash/Bettbox/Clash Verge Rev 等）**的等价物是 JS 覆写，本仓已有 FlClash/Bettbox 两份覆写在 [mihomo/](../mihomo/)；去广告在覆写里是规则集层（ACL4SSR＋秋风），同样做不了 App 内的脚本净化（那是 iOS 端 MITM 生态独有的）。

## 大佬模块全景（调研结论，2026-12-08；只认作者官方仓）

| 平台 | 代表作（原作者） | 类别强项 | 我们收没收 |
|---|---|---|---|
| Quantumult X | blackmatrix7/ios_rule_script 的 rewrite/QuantumultX（Advertising 全家桶） | 规则型去广告＋重写，覆盖最全 | 未整包收：其 Advertising 与主配置规则集重复；作 README 推荐备选 |
| Quantumult X | KOP-XIAO/QuantumultX（resource-parser.js 资源解析器） | 订阅资源解析基础设施 | 已在主配置里用（钉版跟随中） |
| Loon 等五平台 | fmz200/wool_scripts（奶思 split 单 App 模块） | 去广告聚合 | **已收知乎/起点/广告联盟单 App 条目**（2026-12-15 换源）；blockAds 整包未收：体量巨大且与主配置规则大量重叠，作备选 |
| Loon/Surge/QX/Stash | app2smile/rules（单 App 深度去广告） | 单 App 脚本净化 | **部分保留**：2026-03-04 后停更，2026-12-15 起只剩贴吧/腾讯新闻/游戏时光三条（无活跃替代），其余换活跃源 |
| Surge | Maasea/sgmodule（YouTube.Enhance） | YouTube 增强 | **已收 YouTube 条目**（2026-12-15 换源，五平台同步）；仓最后推送 2026-07-19 偏旧，watch 探活 |
| 全 iOS 端 | blackmatrix7/ios_rule_script 的 rule/（分流规则全集） | 分流＋去广告规则源 | 主配置已在引用（钉版跟随中） |
| 全 iOS 端 | kokoryh/Sparkle（Bilibili json/protobuf 脚本） | B站净化 | **已收净化核心条目**（2026-12-15 换源；伪造大会员/空降助手/CDN 改写未收） |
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

## 验证记录

- 2026-12-08 初版构建：五份文件逐个自检，脚本条目各 10 条、正则可编译、上游引用实测 200、Stash YAML 真解析。
- 2026-12-15 换源构建：五份文件 pattern 全部单反斜杠且逐条正则可编译（Surge/小火箭各 87 条、Loon 97 条、QX 90 条、Stash 92 条）；13 个样本 URL（B站信息流/开屏/protobuf、知乎推荐/悬浮、起点开屏、贴吧同步、腾讯新闻、YouTube browse、游戏时光、穿山甲 get_ads、优量汇 gdt_mview、快手 ad 接口）在五份文件里逐个真匹配通过；全部脚本 URL 实测 200（Sparkle 2 个、fmz200 zhihu.js、Maasea 2 个、app2smile 保留 4 个＋贴吧规则集）；Stash 版 YAML 真解析（rules 19、url-rewrite 63、body-rewrite 8、script 22、providers 9 一一对应）；文件内无伪造会员条目、无未替换的参数占位符。
- **未验**：真机导入未验——换源后需在小火箭/Loon 等更新模块，看各 App 去广告是否真生效（尤其 B站/知乎/YouTube 脚本与起点/广告联盟规则型条目）；格式与条目对齐各作者原版，真机上若某个 App 版本变了接口，对应条目可能失效，回上游原版对照即可。
