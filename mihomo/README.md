# mihomo / Clash 家族包

## 这是什么

这一家都用同一个内核（mihomo，原 Clash.Meta），所以一份文件全家通用：

- **文件 1**：`FlClash_override.js` —— FlClash 覆写脚本（v3.9，已落实两条硬规矩与 2026-12-08 新默认口径）。入口约定是 `main(config)`：**FlClash 专用**；另外 **Clash Verge Rev、Mihomo Party 的 JS 扩展脚本吃的是同一套约定，这份脚本在它们里也原样能跑**（已实跑验证，见下面各自的小节）。
- **文件 1c**：`ClashMi_override.js` —— **Clash Mi 专用版**（2026-12-16 新增）：与 FlClash 版同一套全功能逻辑。用法：先导入自己的订阅，核心设置→覆写→右上角 +→添加配置链接→选 JS 粘贴链接 `https://testingcf.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/ClashMi_override.js`，覆写方式改「内置-覆写」，配置里选上覆写后重开连接。只用当前配置节点、不混池子。
- **文件 1b**：`Bettbox_override.js` —— **Bettbox 专用版**。Bettbox 不认 FlClash 那份脚本的写法，所以单独出了一份：内容（分组/规则/默认口径/两条硬规矩）与 FlClash 版逐项一致，形式按 Bettbox 的约定写，已在 Bettbox 的脚本引擎里实测可跑。**Bettbox 只能用这份，别拿 FlClash 那份去导。**
- **文件 2**：`mihomo-universal.yaml` —— 把 v3.9 的全部分组、规则、DNS、网速设置翻译成的通用配置，**下面这些 APP 都能用**：
  - **FlClash**（安卓/电脑）：优先用文件 1；也可以用文件 2。
  - **Clash Verge Rev**（电脑 Windows/Mac/Linux）
  - **Mihomo Party**（电脑 Windows/Mac/Linux）
  - **ClashMeta**（安卓，ClashMeta for Android）
  - **OpenClash**（路由器，OpenWrt）：整份当配置导入；另有覆写模块版，见 [openclash/](../openclash/README.md)
  - **Stash**（苹果，付费）：**不要用这份**，用按 Stash 方言裁剪过的专用版，见 [stash/](../stash/README.md)
- **文件 2b**：`mihomo-mrs.yaml` —— 通用 YAML 的 **mrs 二进制规则版**（2026-12-12 新增）：分组/默认/顺位/兜底/DNS 与文件 2 逐项一致，唯一差别是 GEOSITE/GEOIP 规则换成 MetaCubeX 官方 `meta-rules-dat` 的 `.mrs` 二进制 rule-providers（27 个，加载更快、占内存更小、不用下载 geodata 库；去广告 classical 文本集照旧，mrs 只支持 domain/ipcidr 两类行为）。由 `scripts/gen_mrs.py` 从文件 2 机械生成、每日自动更新同轮重生成，钉版每日跟随上游 meta 分支。**新版 mihomo 内核的 APP（Clash Verge Rev / Mihomo Party / 新版 FlClash）优先用这份；老内核不认 mrs 的用文件 2。**
- **仓库链接**（cdn 域名；FlClash 脚本另保留 gcore 在用链接。把 `cdn` 换成 `gcore` 是同一份文件的备用域名，哪个能打开用哪个）：
  - FlClash 脚本：`https://gcore.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js` ／ `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js`
  - Bettbox 脚本：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/Bettbox_override.js`
  - 通用 YAML：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml`
  - mrs 二进制版 YAML：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-mrs.yaml`
- **有什么用**：
  - 分流：不同网站/App 自动走不同地区的节点（AI 走美国、YouTube 默认跟 🚀 节点选择、国内直连）。
  - 去广告：ACL4SSR 维护的广告规则集（和 FlClash 版同源）+ 秋风去广告规则集，按域名拦，不用装证书。
  - 网速优化：和 FlClash 版完全同一套（加密 DNS 分流解析、fake-ip、嗅探、TCP 并发等，细目见下面）。

## 怎么用（按 APP 分开看）

### 通用第一步：把配置里的订阅链接换成你的
`mihomo-universal.yaml` 顶部 `proxy-providers` 里的 `sub` 是占位链接（`https://example.com/把这里换成你的订阅链接`）。先用记事本/编辑器把这行换成你自己的订阅链接再导入。不换的话一个节点都没有。

### FlClash（安卓/电脑）—— 用 JS 覆写（推荐）
1. 导入订阅：主页「配置」→ 右下角「+」→「从 URL 导入」粘贴订阅链接。
2. 导入覆写：主页「工具」→「覆写」→「+」→ 选 JS 文件导入 `FlClash_override.js`（或粘贴它的链接）。
3. **启用覆写**：回到「配置」页，点你的订阅配置右上角「⋮」→「覆写」→ 勾选刚导入的这份 JS —— **不勾选不生效**。
4. 回到主页打开总开关即可。验证：进「代理组」能看到 🤖 AI服务等分组、默认线路和下表一致。
5. 更新：订阅在配置页下拉刷新；覆写脚本本身不会自动更新，有新版时重新导入 JS 文件再勾选一次。

### Bettbox（安卓）—— 用专用 JS 覆写
1. 先导入订阅：主页「配置」→「+」→「从 URL 导入」粘贴你自己的订阅链接。
2. 导入脚本：进「覆写脚本」页 → 从文件导入 `Bettbox_override.js`（上面链接先下到手机；**不要粘贴 YAML、不要导 FlClash 那份**）。
3. **指定脚本**：到右上角设置里的「按配置指定脚本」，给你的订阅配置选上这份脚本 —— 不指定不生效。注意别给配置开 Bettbox 自带的「托管模式」，那是它自己的另一套分组系统，和本脚本不是一回事、不要同时开。
   脚本首行带 `const Compatible_With_Bettbox = { ruleOptionsEnable: true };` 声明（2026-12-15 按 Bettbox 官方约定补）：启用 Bettbox 内置图形化开关与本脚本联动，导入后能在界面里用开关调分流选项，不用改脚本。
4. 回主页打开开关。验证：进「代理组」能看到 🤖 AI服务等分组、默认线路和下表一致。
5. 更新：脚本有新版时重新下载文件再导入一次（链接不变）。

### Clash Verge Rev（电脑）—— 备选：用 YAML（⚠️需换订阅链接）
1. 左侧「订阅」→ 顶部输入框粘贴**你自己的订阅链接**先导入一份订阅（保证有节点），或直接导入 `mihomo-universal.yaml`（已换好订阅链接的话）。
2. 导入 YAML：「订阅」页 →「新建」→ 类型选 Local（本地）→ 选 `mihomo-universal.yaml` 文件。
3. **点一下这份配置的卡片把它设为当前配置** —— 不点选不生效。
4. 左侧「代理」页能看到全部分组；打开「Tun 模式」开关（设置页）可以让全电脑流量都走分流。
5. 更新：订阅页对卡片点刷新图标；本地文件改了要重新导入。

### Clash Verge Rev（电脑）—— 推荐：用 JS 扩展脚本（套现有订阅，不用换）
给现有订阅套规则就用文件 1 的脚本，这是推荐路线。左侧「订阅」→ 全局扩展脚本（或目标订阅右键的「扩展脚本」）→ 粘贴 `FlClash_override.js` 内容保存即可，入口约定同款、原样能跑（已实跑验证）。注意端口、模式、TUN 这些是 Verge 自己接管的，在它的设置界面里改，脚本/YAML 里写了也会被覆盖。

### Mihomo Party（电脑）—— 备选：用 YAML（⚠️需换订阅链接）
1. 左侧「订阅」→ 右上角「+」→ 可以粘贴订阅链接先加节点。
2. 再用「+」→「导入本地文件」选 `mihomo-universal.yaml`。
3. **在订阅列表里点这份配置切换为当前配置** —— 不切换不生效。
4. 「代理组」页确认分组和默认线路；需要全局接管时打开 TUN。
5. 更新：订阅卡片上点更新；本地配置重新导入。

### Mihomo Party（电脑）—— 推荐：用 JS 覆写（套现有订阅，不用换）
左侧「覆写」页新建 JS 覆写、粘贴 `FlClash_override.js`（或用链接导入），再到「订阅管理」里目标订阅的「编辑信息」勾上这个覆写（或在覆写卡上开全局启用）。入口约定与 FlClash 一字不差，原样能跑（已实跑验证）。

### ClashMeta（安卓）—— 用 YAML
1. 主页「配置」→ 右下角「+」→「从文件导入」选 `mihomo-universal.yaml`（先换好订阅链接）。
2. **在配置列表里点选这份配置** —— 不点选不生效。
3. 回主页打开开关；点「代理」能看到分组。
4. 注意：ClashMeta 维护较少，新版 mihomo 的个别字段它可能不认；能导入能用即可，报错时优先换 FlClash。
5. 更新：配置列表里对这份配置点「更新」（URL 导入时）或重新导入文件。

### Stash（苹果）—— 用专用版（不在本文件夹）
Stash 的内核不是 mihomo，通用 YAML 里的系统层字段和 DNS 写法它不认。已单独出按它方言裁剪的专用版：`stash/Stash.yaml`，步骤见 [stash/README.md](../stash/README.md)。
5. 更新：配置页对它点更新（链接导入时）。

### OpenClash（路由器）—— 整份 YAML 或覆写模块
整份 `mihomo-universal.yaml` 当配置导入即可（步骤在本文件夹下方常见问题前还有简版）；想叠加到现有订阅上，用覆写模块版。两种路线的完整步骤与坑见 [openclash/README.md](../openclash/README.md)。

### 要不要装证书（MITM）
这一家全都不用装证书：分流和去广告都是按域名/规则集拦的，不解密流量。

### 怎么验证已经生效
1. 对应 APP 的代理组页面里能看到 🤖 AI服务、📺 YouTube 等分组，默认线路和下表一致。
2. 打开 ChatGPT 能用（走美国组）、打开国内网站速度正常（直连）。
3. 开屏广告多的 App 里广告被跳过；或在 APP 的连接日志里看到广告域名走了「🛑 广告拦截」。

### 常见问题
- **导入失败**：多半是 YAML 被记事本改坏了格式（缩进/全角符号）。别手动改内容，只改那一行订阅链接；还不行就重新下载原文件。
- **规则不生效**：先查配置有没有被设为「当前配置」；再查模式是不是「规则」模式（全局模式会绕过分流）。
- **一个节点都没有**：订阅链接没换或写错，检查 `proxy-providers` 那一行。
- **节点不进组（地区组空的）**：分组按节点名地区词认人（香港/🇭🇰/HK 都认）；节点名不带地区信息的，去「👋 手动选择」直接挑。

## 分组默认表（与 FlClash v3.9 策略一致，手动入口安排有差异）

> **2026-12-08 默认口径（站长定，全家族统一）**：AI 主用与顺位头都是 🇺🇸 美国；YouTube / 流媒体 / 社交 主用 = 🚀 节点选择、顺位头 = 🇯🇵 日本；Google / Telegram / 游戏 主用与顺位头都是 🚀 节点选择；GitHub / 测速 默认 = 🚀 节点选择；支付 / 加密货币 默认 = 🇺🇸 美国。这些都只是预置默认，客户端里手动改选后以你的选择为准。

| 分组 | 默认走哪条线 | 说明 |
|---|---|---|
| 🚀 节点选择 | ♻️ 自动选择 | 总开关，平时不用动 |
| 🤖 AI服务 | 🇺🇸 美国 | ChatGPT、Claude 等 |
| 📺 YouTube | 🚀 节点选择 | |
| 🔍 Google服务 | 🚀 节点选择 | |
| 🔔 FCM推送 | 🛡️ 故障转移 | 坏了自动换下一个 |
| ✈️ Telegram | 🚀 节点选择 | |
| 🎬 流媒体 | 🚀 节点选择 | Netflix、Disney+、HBO、Spotify、Emby |
| 🎮 游戏平台 | 🚀 节点选择 | Steam 等（Steam 下载本身直连） |
| 🐙 GitHub | 🚀 节点选择 | |
| 📱 社交媒体 | 🚀 节点选择 | X、Facebook、Instagram、TikTok |
| 💰 支付平台 | 🇺🇸 美国 | PayPal 等（以账号注册地为准） |
| ₿ 加密货币 | 🇺🇸 美国 | |
| ⏩ 测速 | 🚀 节点选择 | |
| 📺 哔哩哔哩 | 直连 | |
| 🍎 苹果服务 | 直连 | |
| Ⓜ️ 微软服务 | 直连 | |
| 🖥️ 远控工具 | 直连 | TeamViewer、AnyDesk、ToDesk |
| 🛑 广告拦截 / 🍃 应用净化 | 拒绝（REJECT） | 临时放行就把分组改成 DIRECT |
| 🐟 漏网之鱼 | 跟「🚀 节点选择」一样 | 没被认领的流量 |

地区组共 21 个 + 🌍 其他，每个都是「自动测速组 + 本组全部节点」两层，和 FlClash 版一模一样：测速间隔 600 秒、懒测速（只测在用的组）、容差 50 毫秒（省额度设计，**不要改小间隔**）。

## 两条硬规矩（全套包统一，写在分组表这里）

**规矩一：默认地区没节点，会自动顺位，不会让组空着。**
每个用途组的第一顺位只是「默认」，不是唯一。比如 YouTube 现在默认跟「🚀 节点选择」走；组里还备着一条「📺 YouTube·顺位」兜底链组（fallback 组）随时可改选，顺序是：日本 → 香港 → 新加坡 → 美国 → 台湾 → 韩国 → 其他各地区 → ♻️ 自动选择（压尾）。链上哪个地区有节点就用哪个，只要订阅里还有任何节点，这个组就有得用。其他用途组同理：链首按各组新口径定（AI/支付/加密货币=美国，YouTube/流媒体/社交=日本，Google/Telegram/游戏=🚀 节点选择），后面按统一顺序补位，最后压自动选择。
**但这只是默认行为，没有锁死**：每个用途组仍是手动可选组，所有地区组都列全了，随时能自己改选任何地区组或具体节点——和 v3.7 的形态一样（select 组带默认第一顺位），没有做成不可改的纯自动组。

**规矩二：家宽节点只许手动，绝不自动。**
名字里带「家宽 / 住宅 / 家庭宽带 / Residential」的节点，只出现在「🏠 家宽节点」这一个组里（纯手动选）。所有自动组——♻️ 自动选择、🛡️ 故障转移、⚖️ 负载均衡、每一个地区组——都把它们剔干净了，连「👋 手动选择」里都不放（故意的，不是漏了）。
原因：免费家宽上一秒能用、下一秒超时，太不稳定，混进自动组会把测速和自动切换全带乱。需要家宽时，自己去「🏠 家宽节点」里点开用。
**要说清的一点**：同文件夹里的 JS 覆写脚本已升 v3.7、同样照办这一条——家宽只在「🏠 家宽节点」和「👋 手动选择」两个纯手动组里出现（YAML 版只放 🏠 一个，是两边各自的手动入口安排）；所有自动组都剔干净这一点，两边完全一致。

## 网速优化做了什么（与 FlClash 版同一套）

- **DNS 分开解析**：国外域名走 Cloudflare + Google 的加密 DNS（DoH），国内域名走阿里 + 腾讯的加密 DNS——解析又快又防污染，CDN 还能就近定位。
- **fake-ip 模式**：域名先给假 IP、连接时才真解析，省掉大量解析等待；微软检测、游戏联机等域名在排除名单里返回真实 IP，不会被弄坏。
- **嗅探打开**（sniffer）：App 直接连 IP 时也能认出域名，分流命中更准。
- **TCP 并发连接**（tcp-concurrent）：同一个域名多个 IP 时同时连，哪个先通走哪个，连通更快。
- **测速容差 50 毫秒 + 懒测速 + 600 秒间隔**：不频繁跳线、不烧额度（站长定死的节奏）。

## 附带/推荐的规则集（已写进 YAML，自动更新）

| 叫什么 | 干什么用 | 要装证书吗 | 来源 |
|---|---|---|---|
| ACL4SSR 规则四件套（UnBan/BanAD/BanProgramAD/BanEasyList） | 白名单防误杀 + 广告拦截 + 应用广告净化，和 FlClash 版同源 | 不用 | https://github.com/ACL4SSR/ACL4SSR |
| MetaCubeX meta-rules-dat（.mrs 二进制集，仅文件 2b） | AI/YouTube/Google/Telegram/流媒体/社交/支付/加密货币/国内等分类域名与 IP 段，官方每日构建 | 不用 | https://github.com/MetaCubeX/meta-rules-dat |
| 秋风去广告（AWAvenue）Clash 版规则集 | 在四件套之外再补一层 App 广告拦截 | 不用 | https://cdn.jsdelivr.net/gh/TG-Twilight/AWAvenue-Ads-Rule@b70d71b65b83/Filters/AWAvenue-Ads-Rule-Clash-Classical.yaml |

提醒：规则集是远程引用的公开名单，**只用上面这种长期维护的知名源，别乱加来路不明的规则链接**。

## 与 FlClash 版的差别

- 本家族就是源头，策略一致，手动入口安排有差异；差别只在形式：FlClash 用 JS 覆写（导入订阅后运行时生成），YAML 版是把结果写死成配置文件。（版本号：以实际 JS 覆写脚本 v3.7 为准；YAML 文件头注释写的是“由 v3.6 移植”。）
- YAML 版里订阅是一个 `proxy-providers` 入口：**多条订阅**的站长把 YAML 里那段按注释再复制几份即可（FlClash JS 版是给每个订阅自动套）。
- ClashMeta 年久失修，个别新字段可能不认（见上文）；Stash 用 stash/ 专用版，OpenClash 注意 LuCI 接管项（见 openclash/）。

## 与 FlClash 基准版逐项对账（v3.7 功能清单，默认口径为 2026-12-08 新口径）

基准 = `mihomo/FlClash_override.js` 的完整功能清单，共 19 项。✓ = 有；◐ = 部分有 / 等价形式 / 有差距（差距写在说明里）；✗ = 机制上落不了（原因写明）。不许整块含糊——逐项如下：

| # | 基准项 | 本家族 | 说明 |
|---|---|---|---|
| 1 主组六件（节点选择/自动选择/故障转移/负载均衡/手动选择/漏网之鱼） | ✓ | JS、YAML、Bettbox 三份全有 |
| 2 地区组 21+其他（手动组+自动子组两级、按节点名通用识别） | ✓ | 三份全有；识别正则同源（含三字母机场代码边界） |
| 3 属性组（家宽/低倍率/高倍率/优选IP） | ✓ | 三份全有 |
| 4 服务组 18 个 | ✓ | 三份全有 |
| 5 顺位链 9 条（默认地区没节点自动顺位、链尾压自动选择） | ✓ | 三份全有 |
| 6 默认口径（2026-12-08 新口径） | ✓ | 三份已同步；只是默认值、不锁死 |
| 7 家宽规矩（自动组全剔除、全家宽订阅有兜底） | ◐ | JS ✓（动态剔除+全家宽压家宽组兜底）；YAML 是静态正则剔除，全家宽订阅时自动组会为空、需手动改选家宽组——静态配置做不到动态兜底 |
| 8 分流规则 54 条（骨架顺序+服务细目） | ✓ | YAML 与 JS 逐条一致 |
| 9 去广告 ACL4SSR 四件套（UnBan/BanAD/BanProgramAD/BanEasyList） | ✓ | 三份全有，钉版引用、每日更新 |
| 10 去广告 秋风 AWAvenue | ✓ | 三份全有 |
| 11 内置广告分类 category-ads-all + 广告双组可切换放行 | ✓ | 三份全有 |
| 12 DNS 加密+分流解析（DoH 双套/nameserver-policy/respect-rules） | ✓ | 三份全有 |
| 13 fake-ip + 兼容名单（时间同步/STUN/游戏联机等豁免） | ✓ | 三份全有 |
| 14 嗅探 sniffer（HTTP/TLS/QUIC） | ✓ | JS/YAML 有；Bettbox 由其内核同源支持 |
| 15 TCP 并发 + unified-delay + 客户端指纹 chrome | ✓ | JS/YAML 有 |
| 16 profile 持久化（记住选择 + fake-ip 映射） | ✓ | JS/YAML 有 |
| 17 测速节奏（gstatic/600 秒/容差 50/超时 5 秒/失败 3 次/lazy 懒测） | ✓ | 三份全有 |
| 18 订阅信息条目过滤（剩余流量/到期/官网等不进组） | ◐ | JS ✓（生成前先剔除）；YAML 无前置过滤——信息条目识别不到地区，会落进「🌍 其他」组，地区组不受影响 |
| 19 链式前置组保留（dialer-proxy 引用的原始组不删） | ◐ | JS ✓；YAML ✗——静态配置没有这个机制，订阅自带的链式前置组不会被保留，链式节点请在订阅原配置上用 JS 覆写 |
| 20 兜底口径（国内直连、未被接住的国外走 🚀 节点选择） | ✓ | 国内段 GEOSITE/GEOIP CN → DIRECT；MATCH → 🐟 漏网之鱼且该组默认首位 = 🚀 节点选择（v3.9 起改，JS 真跑实测；改前默认落 ♻️ 自动选择，不符合此口径） |
