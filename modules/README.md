# YM 模块集（modules/）

主配置管「分流」；这一层管「净化」——去广告、去开屏、App 内容净化，靠各 App 自己的模块/插件/重写机制实现。每个平台一份文件，按该平台的真实格式写，逐个验过（见文末验证记录）。

## 我们的成品（每平台一份合集）

| 平台 | 文件 | 格式 | 永久链接（cdn） | 验证 |
|---|---|---|---|---|
| Surge | [surge/YM-AdClean.sgmodule](surge/YM-AdClean.sgmodule) | .sgmodule | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/surge/YM-AdClean.sgmodule` | 语法自检＋引用可达 |
| Loon | [loon/YM-AdClean.plugin](loon/YM-AdClean.plugin) | .plugin | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/loon/YM-AdClean.plugin` | 同上 |
| Quantumult X | [quantumultx/YM-AdClean.conf](quantumultx/YM-AdClean.conf) | rewrite .conf | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean.conf` | 同上 |
| Shadowrocket | [shadowrocket/YM-AdClean.sgmodule](shadowrocket/YM-AdClean.sgmodule) | .sgmodule（小火箭吃 Surge 格式，已核实） | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/shadowrocket/YM-AdClean.sgmodule` | 同上 |
| Clash（蓝猫） | [clash/YM-AdClean.sgmodule](clash/YM-AdClean.sgmodule) | .sgmodule（Clash 兼容 Surge 模块格式，官方文档核实） | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/clash/YM-AdClean.sgmodule` | 语法自检，真机待验 |
| Stash | [stash/YM-AdClean.stoverride](stash/YM-AdClean.stoverride) | .stoverride | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/stash/YM-AdClean.stoverride` | YAML 真解析＋结构核对 |
| FlClash（0.9.6+，安卓/桌面） | [flclash/YM-AdClean.sgmodule](flclash/YM-AdClean.sgmodule) | .sgmodule（Concord 内核原生吃 Surge/Loon/QX/Stash 模块，官方站核实） | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/flclash/YM-AdClean.sgmodule` | 语法自检，真机未验；安卓未 Root 证书限制见 flclash/README.md |
| Egern | [egern/YM-AdClean.sgmodule](egern/YM-AdClean.sgmodule) | .sgmodule（Egern 吃 Surge 格式模块） | `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/egern/YM-AdClean.sgmodule` | 语法自检，真机未验 |

统一用 cdn 永久链接；不要用 gcore 镜像（缓存清不掉、容易拉到旧版）。

**内容（上表链接为 738 款默认版，详见文末 738 节；核心 176 可选版八份一致，176 App 覆盖一致、实现强度个别平台有差异见文件头）**：核心版 176 个 App + 广告联盟的去广告/去开屏条目——广告联盟、Bilibili、贴吧、知乎、起点、腾讯新闻、YouTube、游戏时光、快手、淘宝、天猫、美团、美团外卖、淘宝闪购（饿了么）、京东、京东外卖、拼多多、闲鱼、大众点评、山姆、盒马、大麦、飞猪、高德地图、百度、百度地图、滴滴出行、12306、菜鸟裹裹、顺丰、微博/轻享版、小红书、微信公众号、微信读书、腾讯视频、爱奇艺、优酷、芒果TV、湖南卫视、QQ音乐、网易云音乐、携程、红果短剧、特来电、瑞幸咖啡、彩云天气、一汽大众、Pinterest、小蚁摄像机、包子漫画、Talkatone、浩辰CAD看图王、Discord自动翻译、豆瓣、虎扑、懂车帝、汽车之家、58同城、贝壳找房、去哪儿旅行、同程旅行、猫眼、淘票票、咪咕视频、喜马拉雅、蜻蜓FM、猫耳FM、番茄小说、七猫小说、快看漫画、皮皮虾、最右、Soul、斗鱼、虎牙直播、全民K歌、美图秀秀、WPS、有道词典、作业帮、央视频、得物、唯品会、苏宁易购、当当、Keep、IT之家、什么值得买、酷安、雪球、酷狗音乐、酷我音乐、AcFun、网易新闻、澎湃新闻、界面新闻、财联社、华尔街见闻、虎嗅、一点资讯、ZAKER、人民日报、哔哩哔哩漫画、腾讯体育、央视影音、PP视频、Twitch、Reddit、X/Twitter、亚马逊、LOFTER、脉脉、少数派、懂球帝、TapTap、京东金融、京东健康、转转、网易严选、小米商城、华为商城、叮咚买菜、永辉生活、肯德基、麦当劳、必胜客、曹操出行、嘀嗒出行、首汽约车、途虎养车、易车、马蜂窝、途牛、艺龙旅行、华住会、途家民宿、航旅纵横、飞常准、高铁管家、中国国航、南方航空、厦门航空、QQ浏览器、搜狗输入法、百度输入法、讯飞输入法、墨迹天气、中国天气、滴答清单、钉钉、腾讯地图、车来了、丰巢、中通快递、百度翻译、东方财富、天天基金、富途牛牛、中国移动、中国联通、中国电信、百词斩、粉笔、猿辅导、学习通、知网、金山词霸、丁香医生、美柚、薄荷健康、米家、萤石云视频、下厨房、爱回收、前程无忧、猎聘、小米有品。每平台 pattern 约 805–844 条（Surge/小火箭/Clash/FlClash/Egern 834、Loon 832、QX 844、Stash 805，含规则/重写/本地响应/脚本，2026-12-30 check.py 实数），MITM hostname 465 个（QX 508 个，含规则域名登记）。
**原作者（分 App）**：Bilibili＝kokoryh（Sparkle）；知乎/起点/广告联盟/快手/美团/美团外卖/百度/百度地图/QQ音乐/爱奇艺/优酷/芒果TV/湖南卫视/小红书/闲鱼（信息流脚本 ishowshu）/12306（脚本 kokoryh）/菜鸟/顺丰/滴滴/微信公众号/网易云（仅规则）＝奶思/fmz200（wool_scripts）；微博/京东（含京东外卖）/拼多多/腾讯视频/淘宝闪购/高德＝Hey-sayiwanna（Surge-Modules）；淘宝/天猫/大众点评/山姆/大麦/盒马/飞猪＝杏九 xingjiu29；YouTube/微信读书＝Maasea（sgmodule）；贴吧/腾讯新闻/游戏时光＝app2smile（2026-03-04 后未更新、全网无活跃替代，暂保留，接口一改可能失效）。来源仓：https://github.com/kokoryh/Sparkle 、https://github.com/fmz200/wool_scripts 、https://github.com/Hey-sayiwanna/Surge-Modules 、https://github.com/xingjiu29 、https://github.com/Maasea/sgmodule 、https://github.com/app2smile/rules（贴吧/腾讯新闻/游戏时光）；脚本运行时从各作者仓加载，作者更新自动跟随；酷安 URL 重定向脚本为 VenenoSix24（Ivy-Script），哔哩哔哩漫画/叮咚买菜/途虎养车/马蜂窝/中国国航脚本为 zirawell（R-Store）。YM 只做整理合并、缺失平台的格式转换与出处标注。**换源取舍（如实写）**：app2smile 仓 2026-03-04 后未更新，原 8 个 App 全部靠它一家；2026-12-15 起 5 个换活跃源、3 个（贴吧/腾讯新闻/游戏时光）全网无活跃替代保留原脚本并在健康检查登记已知停更。B站 Sparkle 未整包收：伪造大会员条目（account/mine、myinfo 的 vip 改写）一律剔除、json 脚本匹配范围避开这两个接口，空降助手默认关（不向第三方 bsb.prts.cc 发请求，QX 版无法传参、该条为上游默认开，文件头已明写），CDN 改写关。广告联盟改规则型：fmz200 腾讯广告在其 Surge/小火箭/Stash 版只有 MITM 名单、Loon 版条目全被注释，只有 QX 版是活跃规则清单，五平台按 QX 清单转写。起点用 fmz200 奶思无脚本规则（其 QX 版残留的 app2smile 脚本行已剔除）。知乎补了原模块漏写的 page-info/zhstatic 两个 MITM 域名，重复规则去重。
**使用前提**：这类净化要解密 HTTPS，必须在 App 里开 MITM 并信任证书；不开证书只有规则层去广告（主配置里已有）。每平台的点击级步骤在各自目录的 README 里。

## mihomo / sing-box 为什么没有模块文件（如实说明）

- **sing-box 内核没有模块/插件机制**（官方文档核实：配置只有 inbound/outbound/route/dns 等固定区块，无 script/plugin 字段，也没有 MITM 重写运行时）。去开屏、App 净化这类模块在 sing-box 上无等价实现，不是没人写，是内核不给口子。它能做的只有域名级拦截，已在主配置的规则集里（category-ads-all＋秋风）。
- **mihomo（Bettbox/Clash Verge Rev/Clash Party（原 Mihomo Party）/Clash Meta 等）**的等价物是 JS 覆写，本仓已有 FlClash/Bettbox 两份覆写在 [mihomo/](../mihomo/)；去广告在覆写里是规则集层（ACL4SSR＋秋风），做不了 App 内的脚本净化。Bettbox 最新 1.20.6（2026-12-24）官网核实只有覆写脚本、无 MITM 模块口子，说明见 [bettbox/README.md](bettbox/README.md)。
- **FlClash 例外**：0.9.6（2026-12-15）换 Concord 内核后原生支持 MITM 模块（Surge/Loon/QX/Stash 格式），已补 [flclash/](flclash/README.md) 核心+扩展双包；Egern 同样吃 Surge 模块，已补 [egern/](egern/README.md)。

## 大佬模块全景（调研结论，2026-12-08；只认作者官方仓）

| 平台 | 代表作（原作者） | 类别强项 | 我们收没收 |
|---|---|---|---|
| Quantumult X | blackmatrix7/ios_rule_script 的 rewrite/QuantumultX（Advertising 全家桶） | 规则型去广告＋重写，覆盖最全 | 未整包收：其 Advertising 与主配置规则集重复；作 README 推荐备选 |
| Quantumult X | KOP-XIAO/QuantumultX（resource-parser.js 资源解析器） | 订阅资源解析基础设施 | 已在主配置里用（钉版跟随中） |
| Loon 等五平台 | fmz200/wool_scripts（奶思 split 单 App 模块） | 去广告聚合 | **已收 176 App 主力单 App 条目**（2026-12-15 换源、12-16 两轮扩容）；blockAds 整包已合规清洗作 **738 款默认版**（2027-01-01 改默认，见文末节），核心176保留可选 |
| Loon/Surge/QX/Stash | app2smile/rules（单 App 深度去广告） | 单 App 脚本净化 | **部分保留**：2026-03-04 后停更，2026-12-15 起只剩贴吧/腾讯新闻/游戏时光三条（无活跃替代），其余换活跃源 |
| Surge | Maasea/sgmodule（YouTube.Enhance） | YouTube 增强 | **已收 YouTube 条目**（2026-12-15 换源，五平台同步）；仓最后推送 2026-12-21，watch 探活 |
| 全 iOS 端 | blackmatrix7/ios_rule_script 的 rule/（分流规则全集） | 分流＋去广告规则源 | ⚠️ 已归档（2026-10-27）：分流已换 QuixoticHeart，仅圈X默认关 AllInOne 与可选链接保留钉版防死链 |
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
- 2026-12-15 扩容构建（8 App → 41 App + 广告联盟）：全网对照 fmz200（约 730 款合集/单 App 拆分）、Hey-sayiwanna、杏九 xingjiu29、Maasea、墨鱼、ZenmoFeiShi、Biliverse、可莉（闭源不可审计未收）后选源——fmz200 拆分五平台原生打底，微博/京东/拼多多/腾讯视频/淘宝闪购/高德用 Hey 专项（适配新版 App），淘宝/天猫/大众点评/山姆/大麦/盒马/飞猪用杏九，微信读书用 Maasea。合规剔除：网易云脚本整段（伪 VIP 在脚本内）只留规则/本地响应；小红书去水印/下载触发接口全剔（脚本本体含该逻辑、触发行删后不会执行到，上游改触发范围需复查）；QQ音乐 2 行畸形域名修好；百度整域静态 CDN 规则剔除防误杀；美团外卖补上原文件漏写的 wmapi.meituan.com hostname。验证：五份 pattern 全部单反斜杠且逐条正则可编译；38 个样本 URL（每 App 至少一条真实接口形态）在五份文件里逐个真匹配通过；56 个正常域名误杀自测零命中（淘宝/京东/美团/百度/微博等主域名不被 REJECT 规则拦）；37 个脚本 URL 实测全 200 并扫过会员解锁关键词（除小红书脚本本体外无伪 VIP 逻辑）；Stash YAML 真解析、script 与 provider 一一对应；脚本名/tag 重名已改唯一。
- **未收与原因**：抖音/今日头条（信息流与正常内容共用通道、MITM 被禁，无可靠合规方案，只靠主配置规则层拦广告 SDK 域名）；微信朋友圈（无稳定模块，只收公众号）；支付宝/BOSS直聘/智联/得到/探探/陌陌（全网无可信现维护条目）；饿了么旧版条目被淘宝闪购（Hey）替代不叠加；可莉 Loon 插件中心（闭源加密、无法审计剔解锁行，Loon 用户可自行去装）；墨鱼/ZenmoFeiShi 的会员解锁类、fmz200 unlock 目录一律不收。
- **未验**：真机导入未验——需在小火箭/Loon 等更新模块后逐 App 看去广告是否真生效；Hey/杏九在 QX/Stash/小火箭为 YM 转写（参数取默认值、本地空响应 reject-dict 近似、Stash 未转 Header 改写），这三平台个别 App 可能弱于 Surge/Loon 原生版；Loon 版腾讯视频脚本为作者 v1.21（Surge 版 v1.31，作者 Loon 版滞后，已补 rdelivery 一条）；465 个 MITM 域名全开的耗电/风控未真机观察，不用的 App 建议删对应段。

## 2026-12-16 全网对照扩容（53 → 92 App）

对照同类（2026-12-16 实查）：fmz200/wool_scripts 去广告合集约 730 款 App/小程序（split 单 App 728 份、五平台原生，GPL-3.0，活跃）；LOWERTOP/ShadowRule 规则文件 5229 个（blackmatrix7 续作，分流为主）；可莉 luestr/ProxyResource + hub.kelee.one 插件中心（闭源不可审计，未收）；Maasea/sgmodule（YouTube 增强，已收）；limbopro/Adblock4limbo（网页去广告/内容农场，MIT，已登记 watch、未整包收）；Johnshall/Shadowrocket-ADBlock-Rules-Forever（小火箭规则层，主配置已覆盖）。差距如实说：我们 92 App 对 fmz200 约 730 款，仍差约 638 款——长尾小众 App/银行/小程序未收，整包收会带来 700+ MITM 域名与误杀，不做。

本轮从 fmz200 合集按主流 App 补 40 个：豆瓣、虎扑、懂车帝、汽车之家、58同城、贝壳找房、去哪儿旅行、同程旅行、猫眼、淘票票、咪咕视频、喜马拉雅、蜻蜓FM、猫耳FM、番茄小说、七猫小说、快看漫画、皮皮虾、最右、Soul、斗鱼、虎牙直播、全民K歌、美图秀秀、WPS、有道词典、作业帮、央视频、得物、唯品会、苏宁易购、当当、Keep、IT之家、什么值得买、酷安、雪球、酷狗音乐、酷我音乐、AcFun。六平台同步（Surge/小火箭/Loon/QX/Stash/Clash），MITM hostname 196 → 328。合规剔除：酷我脚本含伪 VIP（bought_vip）整段不收、只留规则/重写；解锁/去水印类条目未收。Loon 新语法已转旧语法兼容 3.3.5。未真机逐 App 验证。

## 2026-12-16 扩容二（92 → 176 App）

再从 fmz200 合集按主流 App 补 84 个：网易新闻、澎湃新闻、界面新闻、财联社、华尔街见闻、虎嗅、一点资讯、ZAKER、人民日报、哔哩哔哩漫画、腾讯体育、央视影音、PP视频、Twitch、Reddit、X/Twitter、亚马逊、LOFTER、脉脉、少数派、懂球帝、TapTap、京东金融、京东健康、转转、网易严选、小米商城、华为商城、叮咚买菜、永辉生活、肯德基、麦当劳、必胜客、曹操出行、嘀嗒出行、首汽约车、途虎养车、易车、马蜂窝、途牛、艺龙旅行、华住会、途家民宿、航旅纵横、飞常准、高铁管家、中国国航、南方航空、厦门航空、QQ浏览器、搜狗输入法、百度输入法、讯飞输入法、墨迹天气、中国天气、滴答清单、钉钉、腾讯地图、车来了、丰巢、中通快递、百度翻译、东方财富、天天基金、富途牛牛、中国移动、中国联通、中国电信、百词斩、粉笔、猿辅导、学习通、知网、金山词霸、丁香医生、美柚、薄荷健康、米家、萤石云视频、下厨房、爱回收、前程无忧、猎聘、小米有品。六平台同步（Surge/小火箭/Loon/QX/Stash/Clash），MITM hostname 328 → 467（QX 372 → 510）。源＝奶思/fmz200 split 五平台原生；其中哔哩哔哩漫画/叮咚买菜/途虎养车/马蜂窝/中国国航的脚本作者为 zirawell（R-Store），已逐个审计无解锁/伪 VIP/去水印逻辑；小米商城脚本 myBlockAds.js 的伪 VIP 行在上游为注释状态且触发范围只限小米开屏接口。合规剔除：前程无忧脚本含 isVip=true 伪 VIP、只留规则/重写；百度输入法脚本上游已 404、只留规则/重写；Spotify（破解脚本）、UC浏览器/快递100/汽水音乐（单 App 条目 70–160 条、平台间严重不齐）未收；36氪/四川航空在 fmz200 里只有被注释的条目（空覆盖）未计入，改收一点资讯/ZAKER。fmz 原文件 3 处畸形 hostname（51Job/丰巢/首汽约车）已修。Loon 新语法（request/response if … then reject_dict/script）已全转旧语法兼容 3.3.5。check.py 的 pattern 计数正则此前漏数 Loon 带 (?i) 的脚本行，本轮一并修好（修前误报六平台差 131、实差 48）。

差距如实说：我们 176 App 对 fmz200 约 730 款，仍差约 554 款——长尾小众 App/银行/小程序/地方服务未收，整包收会带来上千 MITM 域名与误杀，不做；后续按主流程度分批补。未真机逐 App 验证，467 个 MITM 域名全开的耗电/风控未真机观察，不用的 App 建议删对应段。

## 自动化（2026-12-16 全自动审计补齐）

- **每日同步**：`scripts/module_sync.py` 在每天 06:40 的 auto-update 轮次里、发布前自检之前跑——清点八平台全部外部脚本/规则引用（当前 61 条、16 个上游仓）逐条对 `scripts/upstreams.json` 登记表（未登记/分支不符判失败不发布，`check.py` 同口径守登记全覆盖），逐条实拉验活并做合规扫描。
- **失效剔除**：确认 404（原通道与 raw 都 404）的引用自动从八平台剔除（Stash 连 provider 与 script 条目一起剔），留标记注释并开 issue 留痕；网络抖动无法确认的不剔除、留痕次日重试，防误剔。
- **合规剔除**：脚本内容命中解锁付费/伪 VIP/去水印/RevenueCat 解锁等强信号自动剔除并留痕——上游后加也不许无声跟随。唯一登记豁免：小红书脚本本体含去水印逻辑但触发行已全剔（自检守触发行不回潮），只豁免该项。
- **版本化跟新版**：WeiboPure.v28.js 这类版本化文件名每日查上游目录，同前缀更高版本实拉 200 且合规干净才前移引用；故意滞后的引用（Loon 版腾讯视频 v1.21）不擅自拉齐。
- **差在哪（如实）**：转写进仓的规则/重写本体（pattern/hostname）仍是静态快照，上游改了接口形态不会自动转写跟进，只能靠脚本层更新与失效剔除兜底；新 App/新同类源发现仍靠人工对照收录（738 款默认版覆盖长尾，核心176可选，逐App真机未验）；真机逐 App 生效未验。
## 738 款默认版（2026-12-29 建扩展包，2027-01-01 改默认）

**738 款为默认版**（默认文件与 Extended 同内容；核心176保留 YM-AdClean-Core176.* 可选）。原作者奶思/fmz200合集，YM合规清洗（伪VIP/解锁/去水印触发/网易云脚本剔除，Loon剔16行/QX剔12行），Loon/QX原生清洗，Surge/小火箭/Clash/Stash由QX版机械转写（规则2693/重写1437/脚本257/MITM域名1055）。生成脚本 `scripts/gen_extended.py` 可重跑跟上游。MITM域名多、耗电与误杀风险高于核心176可选版；逐App真机未验。

| 平台 | 扩展包链接 |
|---|---|
| Surge | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/surge/YM-AdClean-Extended.sgmodule |
| Loon | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/loon/YM-AdClean-Extended.plugin |
| Quantumult X | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean-Extended.conf |
| Shadowrocket | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/shadowrocket/YM-AdClean-Extended.sgmodule |
| Clash（蓝猫） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/clash/YM-AdClean-Extended.sgmodule |
| Stash | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/stash/YM-AdClean-Extended.stoverride |
