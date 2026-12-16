# Xray 家族包（v2rayNG + V2rayN + FoXray + Streisand + Exclave）

## 这是什么

这一家用 Xray/V2Ray 内核，靠「路由规则」分流。**先把最重要的话说前面**：这一家只能做到「哪些网站走代理、哪些直连、哪些拦截」这三件事，**做不到 FlClash 那种按服务自动分地区**（比如 AI 自动走美国节点）——因为 v2rayNG/V2rayN 的路由只能把流量交给「当前选中的那个节点」，没法给每个服务各指一个地区的节点。这一份包是这一家机制内能做到的最完整版本，差距在下面写清，不假装等效。

- **文件**：
  - `v2rayNG-V2rayN-routing.json` —— **APP 导入版**（v2rayNG 安卓、V2rayN 电脑通用格式），主要用这个。
  - `v2rayNG-custom-rules.txt` —— 旧版 v2rayNG「自定义规则」三栏粘贴版（代理/直连/拦截分开列）。
  - `xray-routing.json` —— Xray 内核原生路由段，给自己拼完整配置的人用（一般用不上）。拼的时候注意：完整配置的 outbounds 里要有 `proxy` / `direct` / `block` 三个出口（tag 必须一字不差），路由段最后一条兜底规则带了 `network: tcp,udp`——这是内核的硬要求，删了会报「rule has no effective fields」导致整个配置起不来。
  - `xray-full-config.json` —— **完整 Xray 配置**（FoXray / Streisand 用）：log、DNS（加密 DNS 分流解析）、入站（socks/http 带嗅探）、出站、路由全套都在，已用官方 Xray 内核校验通过（`xray run -test`）。里面 `proxy` 出站是占位节点，**把它的服务器/端口/UUID 换成你自己的节点**再导入（协议不同就整段换成你节点的 outbound，tag 保持 `proxy`）。
  - `Exclave-custom-config.json` + `Exclave-rules.txt` —— Exclave 专用（见下面小节）：前者是按它官方 Custom config 规范改好的完整配置（带 DNS 出站、避开保留 tag），后者是 25 条规则的逐条清单（照着在它界面里建）。
- **能用在哪些 APP**：**v2rayNG**（安卓）、**V2rayN**（电脑 Windows/Mac/Linux）、**FoXray**（苹果，纯 Xray 内核，吃完整 Xray JSON 配置）、**Streisand**（苹果，双内核，吃完整 Xray JSON 或 sing-box JSON）、**Exclave**（安卓，SagerNet 衍生，没有规则文件导入口，单独照顾，见下面小节）。
- **仓库链接**：
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-V2rayN-routing.json`
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-custom-rules.txt`
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-routing.json`
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json`
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/Exclave-custom-config.json`
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/Exclave-rules.txt`
  - （以上链接把 `cdn` 换成 `gcore` 是同文件的备用域名，哪个能打开用哪个）
- **有什么用**：
  - 分流：AI、YouTube、流媒体、社交等该走代理的走代理；国内、哔哩、苹果、微软、远控、测速直连；广告拦掉。
  - 去广告：用 geosite 的广告分类（category-ads-all）在路由层直接拦，不用装证书。
  - 网速优化：嗅探、Mux 连接复用这类在 APP 设置里开（下面写了在哪开），路由文件本身只管分流。

## 怎么用（按 APP 分开看）

### v2rayNG（安卓）
1. **先导入订阅**：主页右上角「+」→「从剪贴板导入」或扫码，先把你的订阅/节点加进来，并**点选一个节点**作为当前节点（所有走代理的服务都走它）。
2. **导入路由**：「设置」→「路由设置」→ 右上角菜单「从剪贴板导入规则集」→ 把 `v2rayNG-V2rayN-routing.json` 的内容整段复制粘贴进去。
   - 老版本没有「路由设置」时：用 `v2rayNG-custom-rules.txt`，在「设置 → 自定义规则」里把「代理/直连/拦截」三段分别粘到对应页签。
3. **启用路由**：还是在「路由设置」里，**把刚导入的这套规则点选为当前规则集** —— 导入了不选不生效。
4. **开嗅探**：「设置」里把「开启流量嗅探」打开（网速优化，见下节）。
5. 回主页打开连接开关。
6. 验证：打开 ChatGPT（走代理能开）、百度（直连秒开）、开屏广告被拦。
7. 更新：geosite 数据库在「设置 → 更新订阅与规则」类入口里更新（不同版本叫法略有差异，找「更新 geosite/geoip」）；规则集本身有新版时重新粘贴导入。

### V2rayN（电脑）
1. **先导入订阅**：「订阅分组」→「订阅分组设置」加你的订阅链接，更新后**双击选一个节点**设为当前。
2. **导入路由**：「设置」→「路由设置」→「添加」或「导入」→ 选 `v2rayNG-V2rayN-routing.json`（V2rayN 与 v2rayNG 新版的规则集格式通用）。
3. **启用路由**：在路由设置列表里**把这套规则设为当前启用** —— 不启用不生效。
4. **开嗅探/Mux**：「设置 → 参数设置」里确认「开启流量嗅探」打开；Mux 在节点/核心设置里按需开（见下节说明）。
5. 验证同上。
6. 更新：「帮助/设置」里的「更新 geo 文件」保持 geosite 最新；规则集重新导入。

### FoXray（苹果）—— 用完整配置
FoXray 是纯 Xray 内核，吃的就是完整 Xray JSON 配置（它没有 v2rayN 那种单独的规则集导入口，路由必须跟着整份配置进来）。
1. 先把 `xray-full-config.json` 里的占位 `proxy` 出站换成你自己的节点（改服务器/端口/UUID，或整段换成你节点的 outbound、tag 保持 `proxy`）。
2. FoXray 里从文件/剪贴板/URL 导入这份配置，点选启用。
3. 验证：能正常打开网页、ChatGPT 走代理、国内网站直连。
4. 注意：配置自带的 routing 和 FoXray App 内的 Routing 设置是两层，别同时开两套打架；用本配置时以配置里的 routing 为准。

### Streisand（苹果）—— 用完整配置（或 sing-box JSON）
1. 同上，先把 `xray-full-config.json` 的占位节点换成你自己的。
2. Streisand 里「+」→ 从剪贴板/链接导入，点选启用。它也吃 sing-box 家族的 JSON（二选一，别混投）。
3. 验证同上。

### Exclave（安卓）—— 没有规则导入口，两种给法
Exclave（SagerNet 衍生）的路由规则是它自己的逐条图形规则，没有「导入规则文件」的入口，但有**备份导入**：给它三条路：
0. **规则备份整包导入（推荐先试）**：下载 `YM-Exclave-rules-backup.json`（链接 https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/YM-Exclave-rules-backup.json ），Exclave → 工具 → 备份 → 导入文件，26 条规则整包进来，只含规则不含节点/设置。由 `scripts/gen_exclave_backup.py` 按 SagerNet 系备份格式（version 1 + RuleEntity Parcel base64）从逐条清单机械生成；**未真机导入验证**，Exclave 若改过字段会导入失败，失败就走下面逐条建。
1. **逐条建（稳妥）**：打开 `Exclave-rules.txt`，照着 25 条的顺序在「Route」里逐条新建——域名栏一行一条粘、IP 栏同理、动作选标注的 PROXY/BYPASS/BLOCK。先在「Route - Manage route assets」里备好 geosite.dat / geoip.dat（官方默认源即可）。
2. **整份 Custom config（省事但官方不保证兼容）**：用 `Exclave-custom-config.json`（已按它官方规范备好 DNS 出站、避开保留 tag、占位节点先换成你自己的），以「Custom config」类型导入。官方原话是这种配置「无兼容性保证」，导入后务必实测一遍；不行就回路线 1。
3. 注意：千万别把普通 Xray 配置当**订阅**导进 Exclave——它当订阅时只解析节点、routing 会被直接丢弃。

### 要不要装证书（MITM）
这一家不用装证书：去广告是路由层按域名分类拦的。

### 常见问题
- **导入失败**：JSON 被改坏（少括号/引号）最常见，原样粘贴别手改；旧版 v2rayNG 不认新版规则集格式时，改用三栏粘贴版 txt。
- **规则不生效**：先查规则集有没有被「点选为当前」；再查是不是开了「全局代理」模式（全局模式不走路由分流）。
- **某个服务想换地区**：这一家做不到按服务换地区——只能把当前节点换成那个地区的节点，所有走代理的服务会一起换。要按服务分地区，请用 mihomo 家族或小火箭/Loon/QX。
- **节点不进组**：这一家没有「组」的概念，不存在这个问题；节点只有「当前选中」一个。
- **某个网站打不开**：在路由里把它的域名从拦截/代理段挪到直连段试，或临时切全局直连验证是不是被广告分类误拦。

## 分组默认表（目标值 = FlClash v3.8；本家族只能部分实现，出入见表下）

| 分组 | FlClash v3.4 默认 | 在 Xray 家族里实际是什么样 |
|---|---|---|
| 🚀 节点选择 | ♻️ 自动选择 | ❌ 没有自动组：用哪个节点靠你手动选（APP 的测速/排序可辅助挑） |
| 🤖 AI服务 | 🇺🇸 美国 | ⚠️ 走代理（=当前选中的节点）；想走美国就把当前节点选成美国的 |
| 📺 YouTube | 🇭🇰 香港 | ⚠️ 走代理（当前节点） |
| 🔍 Google服务 | 🇭🇰 香港 | ⚠️ 走代理（当前节点） |
| 🔔 FCM推送 | 🛡️ 故障转移 | ❌ 没有故障转移组：走代理（当前节点），节点坏了要手动换 |
| ✈️ Telegram | 🇸🇬 新加坡 | ⚠️ 走代理（当前节点） |
| 🎬 流媒体 | 🇸🇬 新加坡 | ⚠️ 走代理（当前节点） |
| 🎮 游戏平台 | 🇯🇵 日本 | ⚠️ 走代理（当前节点） |
| 🐙 GitHub | ♻️ 自动选择 | ⚠️ 走代理（当前节点） |
| 📱 社交媒体 | 🇸🇬 新加坡 | ⚠️ 走代理（当前节点） |
| 💰 支付平台 | 🇺🇸 美国 | ⚠️ 走代理（当前节点） |
| ₿ 加密货币 | 🇸🇬 新加坡 | ⚠️ 走代理（当前节点） |
| ⏩ 测速 | 直连 | ✅ 一致 |
| 📺 哔哩哔哩 | 直连 | ✅ 一致 |
| 🍎 苹果服务 | 直连 | ✅ 一致 |
| Ⓜ️ 微软服务 | 直连 | ✅ 一致 |
| 🖥️ 远控工具 | 直连 | ✅ 一致 |
| 🛑 广告拦截 | 拒绝 | ✅ 一致（路由层 block，等于拒绝） |
| 🐟 漏网之鱼 | 跟节点选择 | ⚠️ 国外兜底走代理、国内直连（按 geosite 分，比 FlClash 版更粗一点） |

**总结**：直连类和广告类与 FlClash 版完全一致；所有「走代理」的服务共用你当前选中的一个节点，**按服务分地区、自动测速组、故障转移，这三样这一家机制上做不到**。

## 两条硬规矩在这一家是什么样（如实说）

**规矩一：默认地区没节点要顺位兜底——这一家没有「组」，谈不上自动顺位。**
v2rayNG/V2rayN 里所有走代理的服务共用你当前选中的那一个节点，没有用途组、没有地区组，自然也没有兜底链。节点坏了或想换地区，**你要手动做的事**：在节点列表里重新点选一个节点（APP 里先测一遍延迟再挑低的）。这是这一家机制的全部，没有任何配置能把它变成自动的——想要自动顺位，用 mihomo 家族或小火箭/Loon/圈 X。

**规矩二：家宽节点只许手动，绝不自动——这一家天然就是这样，但也没有专门的家宽组。**
这一家压根没有任何自动组，所以家宽节点不可能被「自动用上」，规矩的精神天然满足；但它也没有「🏠 家宽节点」这种专门分组，家宽节点就是节点列表里一个普通节点，你要用时手动点选它、不用时别选就行。想要家宽单独成组管理，还是得用其他家族。

## 网速优化做了什么

路由文件管不了测速和 DNS，这一家的网速优化在 **APP 设置**里，导入后顺手开好：

- **流量嗅探（sniffing）**：v2rayNG「设置 → 开启流量嗅探」、V2rayN「参数设置 → 开启流量嗅探」。开了之后，直接连 IP 的流量也能认出域名，分流才命中得准——这是这一家最重要的一项，不开分流会漏很多。
- **Mux 连接复用**：V2rayN 节点设置/核心设置里的「Mux 多路复用」，v2rayNG 新版在设置里也有。把多个小连接挤进一条隧道，高延迟线路上刷网页更跟手；但看视频/下载大文件时可能略降速，不舒服就关掉。默认建议：日常刷网页开、下载关。
- **测速挑节点**：这一家没有自动测速组，靠 APP 的「测试真延迟」给节点排序，手动挑延迟低的当当前节点；**注意别频繁全量测速**，和 FlClash 版省额度的思路一样，测速也是要走节点流量的。
- **geosite/geoip 保持更新**：分类库新，国内/国外分得才准，误判少了自然少绕路。更新入口见上文各 APP 步骤。
- **DNS**：v2rayNG/V2rayN 的 DNS 设置里建议填国内加密 DNS（如阿里 DoH），防污染；这一项各版本位置不一，在设置里搜「DNS」即可，本包不写死以免和版本对不上。自己拼完整配置的人，可参考下面这段 DNS 段示例（仅示例，`xray-routing.json` 本身仍不含 DNS 段——只给示例，不改路由文件）：

  ```json
  "dns": {
    "servers": [
      { "address": "https://dns.alidns.com/dns-query", "domains": ["geosite:cn", "geosite:private"] },
      { "address": "https://doh.pub/dns-query", "domains": ["geosite:cn", "geosite:private"] },
      { "address": "https://dns.cloudflare.com/dns-query", "domains": ["geosite:geolocation-!cn"] },
      { "address": "https://dns.google/dns-query", "domains": ["geosite:geolocation-!cn"] }
    ],
    "queryStrategy": "UseIPv4"
  }
  ```

  口径与 mihomo 家族一致：国内域名走阿里 DoH（备用腾讯 DoH），国外域名走 Cloudflare DoH（备用 Google DoH），只解析 IPv4；拼的时候把这段与路由段并排放在完整配置的顶层即可。

## 规则来源

| 叫什么 | 干什么用 | 要装证书吗 | 来源 |
|---|---|---|---|
| v2fly geosite/geoip 官方分类库 | 全部服务分类（openai、youtube、category-ads-all 广告分类等）和国内外 IP 判断，由 APP 内置/更新 | 不用 | https://github.com/v2fly/domain-list-community 与 https://github.com/v2fly/geoip |

这一家没有插件/重写生态，**没有插件清单**；去广告就靠 geosite 的广告分类，如实说明。规则文件的写法对照的是 v2rayNG 官方仓库自带的预置路由文件格式（2dust/v2rayNG 仓库 assets 里的 custom_routing_white）。

## 与 FlClash 基准版逐项对账（v3.7 功能清单，默认口径为 2026-12-08 新口径）

基准 = `mihomo/FlClash_override.js` 的完整功能清单，共 20 项。✓ = 有；◐ = 部分有 / 等价形式 / 有差距（差距写在说明里）；✗ = 机制上落不了（原因写明）。不许整块含糊——逐项如下：

| # | 基准项 | 本家族 | 说明 |
|---|---|---|---|
| 1 主组六件 | ✗ | Xray 路由没有分组体系：全部代理流量只能交给「当前选中的那一个节点」，主组/服务组/地区组都无处落——这是本家族与基准的根本差距，不假装等效 |
| 2 地区组 | ✗ | 同上；想换地区只能手动换当前节点，所有服务一起换 |
| 3 属性组 | ✗ | 同上 |
| 4 服务组 18 个 | ✗ | 同上；规则只能给每个服务定 proxy/direct/block 三种去向，不能各指一个地区 |
| 5 顺位链 | ✗ | 没有分组、没有顺位链 |
| 6 默认口径（2026-12-08 新口径） | ✗ | 没有服务组，默认口径无处落 |
| 7 家宽规矩 | ✗ | 没有自动组，家宽与其他节点一样靠手动选当前节点 |
| 8 分流规则细目 | ◐ | 25 条路由规则按 geosite 分类承载服务分流（AI/YouTube/流媒体/社交等该走代理的走代理、国内直连、广告拦截），覆盖面对齐；但 AI 的逐条域名清单由分类数据承载，且所有代理服务共用一个出口 |
| 9 去广告 ACL4SSR 四件套 | ✗ | 没有 Xray 路由形式 |
| 10 去广告 秋风 AWAvenue | ✗ | 没有 Xray 路由形式 |
| 11 内置广告分类 + 可切换放行 | ◐ | 内置分类 ✓（geosite category-ads-all 在路由层拦截，不用证书）；没有分组，被误拦不能一键放行，要改规则 |
| 12 DNS 加密+分流解析 | ◐ | 只有完整配置 xray-full-config.json 带（DoH 分流：国内/国外分开解析）；纯路由包（v2rayNG/V2rayN 导入版）不含 DNS，靠 APP 与系统设置 |
| 13 fake-ip + 兼容名单 | ✗ | Xray 的 fakedns 本包未启用；兼容名单无对应物 |
| 14 嗅探 | ◐ | 完整配置的入站 sniffing 已开 ✓；纯路由包靠 v2rayNG/V2rayN 在 APP 设置里开嗅探（README 有指引） |
| 15 TCP 并发 + unified-delay + 客户端指纹 | ✗ | Mux 连接复用等是 APP 设置项，不在本包内（README 有指引去哪开） |
| 16 profile 持久化 | ✗ | 无对应物 |
| 17 测速节奏 | ✗ | 测速是 APP 自身功能，路由包管不了 |
| 18 订阅信息条目过滤 | ✗ | 无对应物（节点由 APP 的订阅管理负责） |
| 19 链式前置组保留 | ✗ | 无对应物 |
| 20 兜底口径（国内直连、未被接住的国外走 🚀 节点选择） | ◐ | 等价实现：国内分类（geosite:cn / geoip:cn）→ direct，兜底一条 → proxy 唯一出口——这一家没有「自动选择/故障转移」这类中间层可落，方向与口径一致 |
