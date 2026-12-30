# Karing 分流配置（安卓 / 苹果 / 电脑 / 电视）

## ⚡ 现成导入（不用手动建组）

备份包已配好 **18 个分流组 + 8 个地区自动组**（美国/日本/香港/新加坡/德国/韩国/英国/加拿大自动挑最快），AI/支付/加密货币自动走美国，国内直连，广告拦截。

**一键导入**（手机点开，Karing 会弹导入确认）：
`karing://restore-backup?url=https%3A%2F%2Fcdn.jsdelivr.net%2Fgh%2FYiMing918%2Fproxy-app-rules%40main%2Fkaring%2FYM-Karing.backup.zip`

**手动导入**：下载 [YM-Karing.backup.zip](https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/YM-Karing.backup.zip)，Karing → 设置 → 备份与同步 → 导入/导出 → 导入，选这个文件，开关全开点确定。

⚠️ **导入会覆盖现有配置**（备份机制就是整份覆盖）：导入后把你的节点订阅链接重新添加一次（添加配置 → 粘订阅链接），分流组和地区自动组都在，不用再建。主页运行模式选「规则」，国家与地区选「中国」，断开重连生效。用「分流规则探测」验：chatgpt.com 命中 AI 组、baidu.com 直连。

> 备份包不含任何节点/订阅，只有分流组、地区自动组和规则集链接。
>
> **测速间隔（2026-12-31 站长定）**：备份包 auto_select 间隔 7200 秒（120 分钟）。Karing 是备份包整份覆盖、没有刷新一说——**更新必须重新导入备份包**（导入后重新添加订阅链接），只等它自己拉规则集不会换测速间隔。
>
> **验证标注（2026-12-16）**：备份包由 `scripts/gen_karing_backup.py` 按 Karing 官方预置分流结构机械生成，包内 4 个 JSON 已逐个解析校验、18 组与 8 地区自动组计数对账通过、9 份规则集链接实测 200；**真机导入未验**（站长 iPhone 导入确认后更新此标注）。导入失败就用下面逐组建的老办法，规则集链接与分组口径完全一致。

---

Karing 是 sing-box 内核，但它**不执行完整配置里的分流**：导什么格式都只取节点，
分流走它 App 内的「分流规则组」。所以本仓给 Karing 的不是一份配置文件，
而是**逐组规则集链接**——照下面建组，就是和全套一样的分组模式：
国内直连、国外走节点选择、AI 走美国、YouTube/Google/Telegram/流媒体/社交/游戏/GitHub/测速走节点选择、
支付/加密货币走美国、广告拦截。Karing 没有模块/插件机制，去广告靠规则拦截，没有脚本净化。

## 先做三步

1. 在 Karing 里添加你自己的节点订阅（本仓不提供节点）。
2. 设置 → 分流 → 国家与地区选「中国」（自动启用 cn 直连规则）。
3. 主页运行模式选「规则」，当前选择选你的节点/自动选择。

## 逐组建分流组（顺序就是优先级，从上往下建）

入口：设置 → 分流 → 分流规则 → 右上角编辑（铅笔）→ 自定义分流组 → 新建。
每组填组名、把规则集链接粘到「规则集（远程）/ SRS URL」一栏保存；
回到分流规则页，给每组设动作。建完断开重连生效，
用「分流规则探测」输域名验证（chatgpt.com 应命中 AI 组、baidu.com 应直连）。

| 顺序 | 组名 | 规则集链接（复制粘贴） | 动作设为 |
|---|---|---|---|
| 1 | 🛑 广告拦截 | Karing 内置规则集里勾 BanAD / category-ads-all（不用粘链接） | 拦截 |
| 2 | 🇨🇳 国内直连 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/cn-direct.json | 直连 |
| 3 | 🤖 AI服务 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/ai.json | 选一个美国节点（或含美国节点的代理组） |
| 4 | 📺 YouTube | 内置规则集勾 geosite-youtube | 当前选择 |
| 5 | 🔍 Google服务 | 内置规则集勾 geosite-google | 当前选择 |
| 6 | ✈️ Telegram | 内置规则集勾 geosite-telegram | 当前选择 |
| 7 | 🎬 流媒体 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/streaming.json ，再在内置里勾 geosite-netflix / disney / hbo / spotify | 当前选择 |
| 8 | 📱 社交媒体 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/social.json ，再勾 geosite-twitter / facebook / instagram / tiktok | 当前选择 |
| 9 | 🎮 游戏平台 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/games.json ，再勾 geosite-steam | 当前选择 |
| 10 | 🐙 GitHub | 内置规则集勾 geosite-github | 当前选择 |
| 11 | 💰 支付平台 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/payment.json ，再勾 geosite-paypal | 选一个美国节点 |
| 12 | ₿ 加密货币 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/crypto.json ，再勾 geosite-category-cryptocurrency | 选一个美国节点 |
| 13 | ⏩ 测速 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/speedtest.json | 当前选择 |
| 14 | 🖥️ 远控工具 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/remote.json | 直连 |
| 15 | 📺 哔哩哔哩 / 🍎 苹果 / Ⓜ️ 微软 | 内置规则集勾 geosite-bilibili / apple / microsoft（三组或合并一组） | 直连 |

没被任何组接住的流量：Karing 按主页「当前选择」走，等于全套的
「国外走 🚀 节点选择」兜底；国内流量已被第 2 组和 cn 内置规则直连。

## 说明与边界（如实写）

- 上面 9 份 JSON 规则集由 `scripts/gen_karing.py` 从 sing-box 主配置机械生成，
  每日自动更新同轮重生成，链接永远不变，Karing 会自己拉新版。
- 国内 AI（微信/豆包/抖音/DeepSeek/Kimi/通义等）在 cn-direct 组里直连；
  全球 AI（含 Meta AI）在 ai 组走美国，与全套口径一致。
- 手动逐组建时 AI/支付/加密货币要自己指一个美国节点；**用上面备份包导入则不用**——包里带 8 个地区自动组（按节点名正则筛地区、自动挑最快），AI/支付/加密货币已指向美国自动组。顺位兜底链 Karing 机制上做不到，美国组没节点时手动改选，这是机制上限。
- 没有净化模块：开屏/信息流广告只能靠第 1 组规则拦截，脚本净化用小火箭/Loon。
- 规则集文件都很小（几 KB），手机内存无压力；别往 Karing 里塞 3MB 以上的 SRS 大表。
