# Egern 家族包（2026-12-12 新增）

## 这是什么

- **哪个 APP**：Egern（iOS / iPadOS 代理工具，App Store 可下）。
- **文件**：`Egern.yaml` —— 一份完整配置，含分流分组、去广告规则、DNS 设置。
- **一键链接**：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/egern/Egern.yaml`
- **口径**：分组/默认/顺位链/地区识别/规则顺序/兜底与 Surge 家族逐项一致（由 `scripts/gen_egern.py` 从 `surge/Surge.conf` 机械生成，每日自动更新同轮重生成，不会和 Surge 版漂移）。规则集引 QuixoticHeart Egern 原生 `.yaml`，上游与钉版同 Surge（QuixoticHeart，Egern 引原生 .yaml），每日自动跟随。

## 怎么用

1. 先把 `Egern.yaml` 里「📥 订阅节点」组的 `urls` 换成你自己的订阅链接（文件里是占位地址，不换没有节点）。可以在 Egern 里导入后再改，也可以下载文件改好再导入。
2. Egern →「配置（Profiles）」→ 导入 → 粘贴上面的一键链接（或选改好的文件）。
3. 导入后**点选这份配置启用** —— 不点选不生效。
4. 打开 VPN 开关，分组里能测出延迟即生效；🤖 AI服务 默认勾「🇺🇸 美国」、🐟 漏网之鱼 默认跟「🚀 节点选择」。

## 分组默认（与全套统一，2026-12-08 口径）

AI 主用美国；YouTube / 流媒体 / 社交 主用 🚀 节点选择、顺位头日本；Google / Telegram / 游戏 主用 🚀 节点选择；GitHub / 测速 默认 🚀 节点选择；支付 / 加密货币 默认美国；哔哩哔哩 / 苹果 / 微软 / 远控 直连；广告拦截 REJECT；国内直连、国外没被分组接住的一律走 🚀 节点选择（🐟 漏网之鱼默认首位）。默认值可手动改选，改完以你的选择为准。

## 与 Surge 家族的出入（如实说明）

| 项 | Egern 落地 |
|---|---|
| 地区/自动组筛节点 | Surge 用 `policy-regex-filter`；Egern 等价写法是订阅组 + `flatten: true` + `filter` 正则，正则原文照搬 |
| 私有地址直连 | Surge 用内置 `RULE-SET,LAN`；Egern 无 LAN 内置集，改用 4 条 `ip_cidr`（192.168/10/172.16/127）等价落地，排在规则最前 |
| DNS | Surge 是统一国内加密 DNS；Egern 支持按域名转发，本版 `.cn` 走国内加密、其余走国外加密（与 mihomo 家族同口径，比 Surge 版更细） |
| 去广告 | 与 Surge 版同为 QuixoticHeart adrules 一层；mihomo 家族的 ACL4SSR 四件套+秋风补强层在 Surge/Egern 形态下没有对应件，不假装等效 |
| 懒测速 | Egern 的 auto_test 没有懒测速参数，全量定时测速（interval=7200 秒（120 分钟）、tolerance=50 毫秒，2026-12-31 站长定自动/地区 120 分钟、顺位 fallback 600 秒（10 分钟）、故障转移 interval=0 停自动健康检查、负载均衡官方无 interval 字段不写），节点额度紧的留意 |
| 模块/净化 | Egern 官方支持 Surge 模块，`modules/` 里的 Surge 净化模块可按 Surge 的装法在 Egern「工具 → 模块」添加（需 MITM 证书）；本配置本体不用装证书 |

## 验证边界

本文件经 YAML 真解析 + 生成器引用闭环自检（组内引用、规则策略、兜底压尾逐项核对）+ 每日自检的跨家族分组对账（Egern 与 Surge 同为 64 组）。Egern 是 iOS 独占 App、没有桌面内核可跑，真导入需在 iPhone/iPad 上实测——这一步没做，不冒充已验。
