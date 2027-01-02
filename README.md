# 代理 APP 规则 · 插件 · 模块

**一套分流规则，全平台代理 APP 通用。** 分组默认、去广告、网速优化全部预置好——按你的 APP 挑一份文件导入，再导入你自己的节点订阅，就能用。不用懂规则语法，不用自己拼配置。

![覆盖 APP](https://img.shields.io/badge/覆盖_APP-39-blue)（计数口径：按软件去重 38 个，sing-box 安卓/苹果两端分开算 39；跨平台同一软件只算一次，合并行如 Throne/NekoRay、PassWall/SSR-Plus 拆开算） ![家族](https://img.shields.io/badge/家族-11-green) ![规则来源](https://img.shields.io/badge/规则来源-官方_+_知名维护源-orange)

> 本仓库只提供**配置文件**，不提供任何节点、订阅或账号。节点请用你自己的订阅。

> 📖 **第一次用先看[详细使用说明](使用说明.md)**：哪个软件用哪条链接、净化模块在哪装、每个分组干什么默认走哪、证书怎么开、怎么看生效、测速为什么数不一样，全中文写清，照着做不用问人。

## 直接用（打开就能用，分两片）

> 👀 **一眼看是不是最新**：每个配置/脚本/模块文件头前几行都有「★ YM版本 日期 · 指纹 xxxxxxxx」，日期=该文件内容最后更新日。指纹和[版本清单 VERSIONS.md](VERSIONS.md)里同名文件一致 = 你手里就是最新版；不一致就对它点重新获取/更新（链接不用换）。JSON/ZIP 格式不能加注释，只在清单里标日期+指纹。现行实数（2027-01-01）：55 个文件头盖戳＋20 个 JSON/ZIP 只进清单＝清单共 75 个用户面文件（早期 52/72 是盖戳上线当轮数，已过时；清单头部每轮自动写现行数，以清单为准）。

本仓库只给规则配置、不含节点：**先导入你自己的节点订阅，再导下面配置并点选启用**（导入了不点选等于没生效）。链接全是 cdn 永久链接（`cdn.jsdelivr.net/gh/...@main/...`），更新不用换链接，在 APP 里对它点重新获取/更新即可；不要用 gcore 镜像。第一次用先看[详细使用说明](使用说明.md)，一键导入可用[导入索引页](https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/导入索引.html)（搜 APP 名一键导入或复制直链，真机一键未逐家验）。

### 第一片：分流规则（管国内直连 / 国外走哪个节点组）

#### 安卓

| 软件 | 干啥用 | 链接（cdn 永久，复制粘贴） | 在哪导入 |
|---|---|---|---|
| FlClash | 覆写脚本：套你现有订阅加全套分组分流，不用换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js | FlClash→覆写→通过 URL 导入粘贴；更新在覆写页点「通过URL重新获取」 |
| Bettbox | 专用覆写脚本：同上，Bettbox 专用写法，别和 FlClash 版混用 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/Bettbox_override.js | Bettbox→自用分流/覆写→从 URL 导入粘贴（步骤见 mihomo/README.md Bettbox 小节） |
| Clash Meta for Android / Clash Plus | 整份 mihomo 配置 ⚠️需换成你的订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml | APP→配置→从 URL 导入；导入前把占位订阅换成你的，或用填空生成页 |
| Surfboard | Surfboard 专用整份配置（勿用 Surge 版） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/surfboard/Surfboard.conf | Surfboard→配置→从 URL 下载粘贴 |
| sing-box 官方端 SFA / Hiddify | 整份 sing-box 配置 ⚠️需换节点；Hiddify 须开 Enable Full Config | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | APP→配置→从 URL 导入，换上你的节点 |
| NekoBox | 专用变体配置 ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/nekobox-config.json | NekoBox→自定义配置→导入，换上你的节点 |
| Karing | 备份包整包导入：18 分流组+8 地区自动组，不用手动建组；更新须重导备份包 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/YM-Karing.backup.zip | Karing→备份/恢复→导入备份包 |
| v2rayNG / AnXray | 路由规则：国内直连、国外走节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-V2rayN-routing.json | APP→路由设置→导入规则粘贴/选文件 |
| Exclave | 规则备份整包（30 条，未真机验） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/YM-Exclave-rules-backup.json | Exclave→规则→导入备份；失败用 xray/README.md 逐条清单 |
| Happ | 整份 Xray 配置 ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json | Happ→配置→从 URL 导入，换上你的节点 |

#### 苹果（iOS / iPadOS / Mac）

| 软件 | 干啥用 | 链接（cdn 永久，复制粘贴） | 在哪导入 |
|---|---|---|---|
| Clash 蓝猫（iOS/Mac） | 覆写脚本套现有订阅分流；净化模块见下面第二片 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js | 蓝猫→配置页→覆写脚本→从 URL 导入粘贴 |
| Shadowrocket 小火箭 | 整份配置：分组分流+去广告规则 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/shadowrocket/Shadowrocket.conf | 小火箭→配置→右上角＋→从 URL 下载粘贴，再点选启用 |
| Loon | 整份配置：分组分流+预置秋风去广告插件 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/loon/Loon.conf | Loon→配置→从 URL 导入粘贴，再点选启用 |
| Quantumult X 圈X | 整份配置：分组分流+去广告分流/重写 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/quantumultx/QuantumultX.conf | 圈X→设置→配置文件→下载→粘贴链接（别在订阅页加） |
| Surge（iOS/Mac） | 整份配置：分组分流+规则 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/surge/Surge.conf | Surge→配置→从 URL 安装粘贴 |
| Stash | 专用整份配置 ⚠️需换订阅（勿用 mihomo 通用版） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/stash/Stash.yaml | Stash→配置→从 URL 导入，换上你的订阅 |
| Egern | 整份配置：分组规则同 Surge 口径 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/egern/Egern.yaml | Egern→配置→从 URL 导入粘贴 |
| Anywhere | 模块 .amod（降级覆盖：无分组/测速/顺位，逐集手动指派节点，真机未验） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/anywhere/YM-Anywhere.amod | Anywhere→模块→导入粘贴，逐集手动指派 |
| Karing | 备份包整包导入，更新须重导 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/YM-Karing.backup.zip | Karing→备份/恢复→导入备份包 |
| sing-box 官方端 SFI / Hiddify | 整份 sing-box 配置 ⚠️需换节点；Hiddify 须开 Enable Full Config | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | APP→配置→从 URL 导入，换上你的节点 |
| Streisand / FoXray / Happ / V2Box | 整份 Xray 配置 ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json | APP→配置→从 URL 导入，换上你的节点 |
| Loon / Shadowrocket（Mac） | 同 iOS 版配置 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/loon/Loon.conf | 同 iOS；小火箭 Mac 用 shadowrocket/Shadowrocket.conf 同法导入 |

#### 电脑

| 软件 | 干啥用 | 链接（cdn 永久，复制粘贴） | 在哪导入 |
|---|---|---|---|
| FlClash / Clash Verge Rev / Clash Party（原 Mihomo Party） | 覆写脚本套现有订阅（推荐，不用换订阅） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js | APP→覆写/脚本→从 URL 导入粘贴 |
| GUI.for.Clash / ClashX Meta | 整份 mihomo 配置 ⚠️需换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml | APP→配置→从 URL 导入，换上你的订阅 |
| sing-box 官方端 / GUI.for.SingBox / Hiddify | 整份 sing-box 配置 ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | APP→配置→从 URL 导入，换上你的节点 |
| V2rayN | 路由规则 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-V2rayN-routing.json | V2rayN→路由设置→导入规则 |
| Throne / NekoRay / v2rayA | 整份 Xray 配置 ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json | APP→配置→从 URL 导入，换上你的节点 |
| Karing | 备份包整包导入，更新须重导 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/YM-Karing.backup.zip | Karing→备份/恢复→导入备份包 |

#### 软路由

| 软件 | 干啥用 | 链接（cdn 永久，复制粘贴） | 在哪导入 |
|---|---|---|---|
| OpenClash | 覆写模块叠加现有订阅（推荐，不用换） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/openclash/openclash-rules-module.yaml | OpenClash→覆写设置→添加模块粘贴链接 |
| Nikki（mihomo 内核） | 整份 mihomo 配置 ⚠️需换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml | 配置→从 URL 导入，换上你的订阅 |
| HomeProxy（sing-box 内核） | 整份 sing-box 配置 ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | 配置→从 URL 导入，换上你的节点 |
| PassWall / SSR-Plus | 无整份文件：订阅照常加，模式选「大陆白名单/绕过大陆」 | — | 路由器后台模式里选，不用导文件 |

> ⚠️需换＝文件里是占位订阅/占位节点，导入前换成你的；不想手改用[填空生成页](https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/填空生成.html)粘链接本地生成（不上传）。老版 v2rayNG 三栏粘贴版：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-custom-rules.txt` ；mihomo 二进制规则版：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-mrs.yaml` 。
>
> **CDN 缓存提醒**：刚更新的版本最长可能滞后约 12 小时才在 CDN 上生效。急用最新版把链接里 `cdn.jsdelivr.net/gh/` 换成 `raw.githubusercontent.com/`、去掉 `@main` 改成 `/main/` 重新导入；日常用永久链接即可。

### 第二片：去广告模块 / 扩展 / 插件（管 App 开屏和信息流广告净化）

分流管「走哪条路」，这一片管「App 里广告干不干净」，两片都要装才完整。**下面 8 个软件有净化模块**（FlClash 0.9.6+、Egern 为 2026-12-30 补齐）（**738 款默认版默认装这个**，2027-01-01 YM 定；核心 176 可选版文件 YM-AdClean-Core176.*，MITM 域名少更省电。738 版 MITM 域名多更耗电误杀风险高，逐 App 真机未验）。**不装并信任 MitM 证书，脚本类去广告一条都不生效**（证书装法：APP 里生成证书→装描述文件→系统设置→通用→关于本机→证书信任设置打开完全信任→回 APP 开 MitM 开关）。成功标志：冷启动 Bilibili/知乎没有开屏广告、信息流没有广告卡片。模块详情与原作者见 [modules/README.md](modules/README.md)。

| 软件 | 形式 | 默认版链接（738 款，默认装这个；已装的刷新即升级不用重导） | 同内容 Extended 链接（738 款） | 在哪装 |
|---|---|---|---|---|
| Surge | 模块 .sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/surge/YM-AdClean.sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/surge/YM-AdClean-Extended.sgmodule | Surge→模块→安装新模块→粘贴链接→启用；再装 MitM 证书并信任 |
| Loon | 插件 .plugin | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/loon/YM-AdClean.plugin | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/loon/YM-AdClean-Extended.plugin | Loon→配置→插件→右上角＋→粘贴链接→保存启用；再装 MitM 证书并信任。738默认版需 Loon 3.5.1 (978)+，老版本用核心176可选版 YM-AdClean-Core176.plugin（3.3.5+） |
| Quantumult X 圈X | 重写 .conf | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean.conf | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean-Extended.conf | 编辑配置在 [rewrite_remote] 段加一行：链接, tag=YM净化模块, update-interval=86400, opt-parser=false, enabled=true；再生成并信任 MitM 证书 |
| Shadowrocket 小火箭 | 模块 .sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/shadowrocket/YM-AdClean.sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/shadowrocket/YM-AdClean-Extended.sgmodule | 小火箭→配置→模块→右上角＋→粘贴链接→保存启用；再装 MitM 证书并信任 |
| Clash 蓝猫 | 模块 .sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/clash/YM-AdClean.sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/clash/YM-AdClean-Extended.sgmodule | 蓝猫首页点配置名进配置中心→模块→添加模块→粘贴链接；模块页点安装证书并到系统设置信任 |
| Stash | 覆写 .stoverride | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/stash/YM-AdClean.stoverride | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/stash/YM-AdClean-Extended.stoverride | Stash→设置→覆写→添加覆写文件→粘贴链接→下载启用；再装 MitM 证书并信任 |
| FlClash（安卓/Windows/Mac/Linux，须 0.9.6+） | 模块 .sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/flclash/YM-AdClean.sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/flclash/YM-AdClean-Extended.sgmodule | 先启动代理→工具→MITM→模块→添加粘贴链接启用；工具→MITM→证书生成 CA 安装信任。安卓未 Root 多数 App 不认用户证书、脚本净化可能不生效，桌面端可用，见 modules/flclash/README.md |
| Egern | 模块 .sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/egern/YM-AdClean.sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/egern/YM-AdClean-Extended.sgmodule | Egern→模块→＋→粘贴链接导入启用；设置→MitM 生成自己的 CA 并信任（别用别的 App 证书） |

**没有净化模块的软件**（Bettbox、Clash Meta、Clash Verge Rev、Clash Party（原 Mihomo Party）、Surfboard、sing-box、NekoBox、Hiddify、Karing、v2rayNG、Exclave、Happ、OpenClash 等，2026-12-30 逐个查官网核实）：这些软件没有 MITM 逐 App 模块/插件机制（Bettbox 最新 1.20.6 只有覆写脚本、Surfboard 官方明写安卓不支持 MITM），靠第一片分流配置里的去广告规则集（秋风完整版等）拦广告域名，没有第二片可装，别去别处找来路不明的模块往里塞。Anywhere 的 .amod 本身就是它的模块形式，链接在第一片苹果表里。想要逐 App 净化：安卓/桌面用 FlClash 0.9.6+，iPhone 用上面 8 家里的苹果软件。

## 📦 全家总表（平台 / APP / 文件 / 一键链接）

导入方式分四类，表里逐行标：**A 一条链接**（粘贴导入即用）｜**B 覆写脚本**（套在你现有订阅上，不用换订阅）｜**C 备份/规则集导入**（整包导入）｜**D ⚠️需换**（文件里是占位订阅/占位节点，导入前要换成你的——不想手改就用[填空生成页](https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/%E5%A1%AB%E7%A9%BA%E7%94%9F%E6%88%90.html)，粘链接本地生成好文件再导入，不上传）。

链接都是 jsDelivr 镜像（cdn 永久链接），手机直连可达；不要用 gcore 镜像（缓存清不掉、容易拉到旧版）。cdn 打不开时改用 GitHub 原始地址（`raw.githubusercontent.com/YiMing918/proxy-app-rules/main/...`）。

### 安卓

| APP | 用哪个文件 | 一键链接 | 详细说明 |
|---|---|---|---|
| FlClash | mihomo/FlClash_override.js（覆写脚本） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js | [mihomo/README.md](mihomo/README.md) |
| Bettbox | mihomo/Bettbox_override.js（专用覆写脚本） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/Bettbox_override.js | [mihomo/README.md](mihomo/README.md) |
| Clash Meta for Android | mihomo/mihomo-universal.yaml D ⚠️需换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml | [mihomo/README.md](mihomo/README.md) |
| Surfboard | surfboard/Surfboard.conf（专用版，勿再用 Surge 版） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/surfboard/Surfboard.conf | [surfboard/README.md](surfboard/README.md) |
| sing-box 官方端（SFA） | sing-box/sing-box-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | [sing-box/README.md](sing-box/README.md) |
| NekoBox | sing-box/nekobox-config.json（专用变体，走自定义配置） D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/nekobox-config.json | [sing-box/README.md](sing-box/README.md) |
| Hiddify | sing-box/sing-box-config.json（须开 Enable Full Config）D ⚠️需换节点 | 同 SFA | [sing-box/README.md](sing-box/README.md) |
| Karing | C 备份包 karing/YM-Karing.backup.zip（18 分流组+8 地区自动组整包导入，不用手动建组） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/YM-Karing.backup.zip | [karing/README.md](karing/README.md) |
| v2rayNG | xray/v2rayNG-V2rayN-routing.json | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-V2rayN-routing.json | [xray/README.md](xray/README.md) |
| Exclave | C 规则备份 xray/YM-Exclave-rules-backup.json（30 条整包导入，未真机验，失败用逐条清单）或整份 xray/Exclave-custom-config.json（D ⚠️需换节点，可用填空页生成） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/YM-Exclave-rules-backup.json | [xray/README.md](xray/README.md) |
| Clash Plus | mihomo/mihomo-universal.yaml D ⚠️需换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml | [mihomo/README.md](mihomo/README.md) |
| Happ | xray/xray-full-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json | [xray/README.md](xray/README.md) |
| AnXray | xray/v2rayNG-V2rayN-routing.json | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-V2rayN-routing.json | [xray/README.md](xray/README.md) |

### 苹果（iOS / iPadOS）

| APP | 用哪个文件 | 一键链接 | 详细说明 |
|---|---|---|---|
| Clash（蓝猫，iOS/Mac） | B 覆写脚本 mihomo/FlClash_override.js（套现有订阅）+ 净化模块 modules/clash/YM-AdClean.sgmodule | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js | [modules/clash/README.md](modules/clash/README.md) |
| Shadowrocket（小火箭） | shadowrocket/Shadowrocket.conf | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/shadowrocket/Shadowrocket.conf | [shadowrocket/README.md](shadowrocket/README.md) |
| Loon | loon/Loon.conf | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/loon/Loon.conf | [loon/README.md](loon/README.md) |
| Quantumult X（圈 X） | quantumultx/QuantumultX.conf | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/quantumultx/QuantumultX.conf | [quantumultx/README.md](quantumultx/README.md) |
| Surge | surge/Surge.conf | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/surge/Surge.conf | [surge/README.md](surge/README.md) |
| Stash | stash/Stash.yaml（专用版，勿用 mihomo 通用版）D ⚠️需换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/stash/Stash.yaml | [stash/README.md](stash/README.md) |
| Streisand | xray/xray-full-config.json（完整 Xray 配置） D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json | [xray/README.md](xray/README.md) |
| FoXray | xray/xray-full-config.json（完整 Xray 配置） D ⚠️需换节点 | 同 Streisand | [xray/README.md](xray/README.md) |
| sing-box 官方端（SFI） | sing-box/sing-box-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | [sing-box/README.md](sing-box/README.md) |
| Hiddify | sing-box/sing-box-config.json（须开 Enable Full Config）D ⚠️需换节点 | 同 SFI | [sing-box/README.md](sing-box/README.md) |
| Karing | C 备份包 karing/YM-Karing.backup.zip（18 分流组+8 地区自动组整包导入，不用手动建组） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/YM-Karing.backup.zip | [karing/README.md](karing/README.md) |
| Anywhere | C 模块 anywhere/YM-Anywhere.amod（降级覆盖：无分组/测速/顺位，导入后逐集手动指派节点，见 anywhere/README；真机未验） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/anywhere/YM-Anywhere.amod | [anywhere/README.md](anywhere/README.md) |
| Egern | egern/Egern.yaml | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/egern/Egern.yaml | [egern/README.md](egern/README.md) |
| Happ / V2Box | xray/xray-full-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json | [xray/README.md](xray/README.md) |

### 电脑

| APP | 用哪个文件 | 一键链接 | 详细说明 |
|---|---|---|---|
| FlClash | mihomo/FlClash_override.js（覆写脚本） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js | [mihomo/README.md](mihomo/README.md) |
| Clash Verge Rev | B 覆写脚本 mihomo/FlClash_override.js（推荐，套现有订阅不用换；整份 YAML 为备选 D ⚠️需换订阅） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js | [mihomo/README.md](mihomo/README.md) |
| Clash Party（原 Mihomo Party） | B 覆写脚本 mihomo/FlClash_override.js（推荐，套现有订阅不用换；整份 YAML 为备选 D ⚠️需换订阅） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/FlClash_override.js | [mihomo/README.md](mihomo/README.md) |
| sing-box 官方端 | sing-box/sing-box-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | [sing-box/README.md](sing-box/README.md) |
| V2rayN | xray/v2rayNG-V2rayN-routing.json | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-V2rayN-routing.json | [xray/README.md](xray/README.md) |
| Hiddify | sing-box/sing-box-config.json（须开 Enable Full Config）D ⚠️需换节点 | 同上 | [sing-box/README.md](sing-box/README.md) |
| Karing | C 备份包 karing/YM-Karing.backup.zip（18 分流组+8 地区自动组整包导入，不用手动建组） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/YM-Karing.backup.zip | [karing/README.md](karing/README.md) |
| Surge（Mac） | surge/Surge.conf | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/surge/Surge.conf | [surge/README.md](surge/README.md) |
| GUI.for.SingBox | sing-box/sing-box-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | [sing-box/README.md](sing-box/README.md) |
| GUI.for.Clash | mihomo/mihomo-universal.yaml D ⚠️需换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml | [mihomo/README.md](mihomo/README.md) |
| Throne / NekoRay | xray/xray-full-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json | [xray/README.md](xray/README.md) |
| v2rayA | xray/xray-full-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/xray-full-config.json | [xray/README.md](xray/README.md) |
| ClashX Meta（Mac） | mihomo/mihomo-universal.yaml D ⚠️需换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml | [mihomo/README.md](mihomo/README.md) |
| Loon / Shadowrocket（Mac） | loon/Loon.conf / shadowrocket/Shadowrocket.conf | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/loon/Loon.conf | [loon/README.md](loon/README.md) |

### 软路由

| APP | 用哪个文件 | 一键链接 | 详细说明 |
|---|---|---|---|
| OpenClash | B 覆写模块 openclash/openclash-rules-module.yaml（推荐，叠加现有订阅不用换；OpenClash 没有 JS 覆写，整份 YAML 为备选 D ⚠️需换订阅） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/openclash/openclash-rules-module.yaml | [openclash/README.md](openclash/README.md) |
| Nikki（mihomo 内核） | mihomo/mihomo-universal.yaml D ⚠️需换订阅 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml | [mihomo/README.md](mihomo/README.md) |
| HomeProxy（sing-box 内核） | sing-box/sing-box-config.json D ⚠️需换节点 | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/sing-box/sing-box-config.json | [sing-box/README.md](sing-box/README.md) |
| PassWall / SSR-Plus | 无整份文件：订阅照常加，模式选「大陆白名单/绕过大陆」，与全套国内直连口径一致 | — | 本行说明 |

老版 v2rayNG 还有一份三栏粘贴版：`xray/v2rayNG-custom-rules.txt`（链接：https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/xray/v2rayNG-custom-rules.txt ）。

## 📁 文件夹地图

| 文件夹 | 是什么 |
|---|---|
| [mihomo/](mihomo/README.md) | FlClash 覆写脚本（永久链接）+ Bettbox 专用脚本 + mihomo 通用 YAML + mrs 二进制规则版 YAML，Clash 系全家共用 |
| [sing-box/](sing-box/README.md) | sing-box 主配置（SFA/SFI/Hiddify）+ NekoBox 专用变体 |
| [karing/](karing/README.md) | Karing 逐组规则集链接（12 份 JSON，每日机械生成）+ 建组步骤 |
| [stash/](stash/README.md) | Stash 专用配置（按 Stash 方言裁剪，勿用 mihomo 通用版） |
| [openclash/](openclash/README.md) | OpenClash 覆写模块（整份 YAML 当配置是推荐路线） |
| [surge/](surge/README.md) | Surge 配置 |
| [surfboard/](surfboard/README.md) | Surfboard 专用配置（2026-12-15 新增，由 Surge 版机械生成：http 测速、include-all-proxies、删 MITM 段） |
| [shadowrocket/](shadowrocket/README.md) | 小火箭完整配置 |
| [loon/](loon/README.md) | Loon 完整配置（预置秋风去广告插件） |
| [quantumultx/](quantumultx/README.md) | 圈 X 完整配置（预置去广告分流 + 重写） |
| [xray/](xray/README.md) | v2rayNG / V2rayN 路由 + 完整 Xray 配置（FoXray/Streisand）+ Exclave 两件套 |
| [anywhere/](anywhere/README.md) | Anywhere 模块 .amod + 逐集 .arrs（降级覆盖，无分组/测速/顺位，手动指派） |
| [egern/](egern/README.md) | Egern 完整配置（2026-12-12 新增家族）：分组/规则与 Surge 逐项一致，规则集引 Surge 格式 .list，每日自动更新同轮机械重生成 |
| [modules/](modules/README.md) | **YM 模块集（净化层）**：Surge/Loon/Quantumult X/Shadowrocket/Stash/Clash/FlClash/Egern 八平台各一份去广告合集模块（默认 738 款、核心 176 可选，App 开屏/信息流广告净化，原作者 kokoryh/fmz200/Hey-sayiwanna/xingjiu29/Maasea/app2smile 等分 App 标注，YM 整理）；主配置管分流、模块管净化，需开 MITM 证书 |

**秋风去广告三档可选**：默认完整版（广告+隐私+不受欢迎 1031 条，秋风 1.8.0）不动；另有纯广告（698）、广告+隐私（933，保留更新/推送）、广告+不受欢迎（796，保留统计）三档，Loon/圈X 配置内已预置 enabled=false 行切换，其余家族换法见各 README/配置注释。只许一份开着。

## 📏 四条硬规矩（全套统一）

**规矩一：默认地区没节点，会自动顺位，不会让组空着。**
每个用途组的第一顺位只是「默认」，不是唯一。比如某个组默认指向的地区在你的订阅里一个节点都没有时，组不会失效——组里备着一条「顺位兜底链」可以走：链首按各组口径定（见下面默认总表），后面接韩国 → 其余各地区（不含香港、台湾）→ 🚀 节点选择（压尾兜底）。链上哪个地区有节点就用哪个，只要订阅里还有任何节点，这个组就有得用。2026-12-22 站长定：全部 13 个业务组默认都走各自的「·顺位」链，不再默认走 🚀 节点选择/♻️ 自动选择（见规矩四）。
**但这只是默认行为，没有锁死**：点开任何用途组，所有地区组都列全了，随时能自己改选任何地区组或具体节点，改完立即生效。

**规矩二：家宽节点只许手动，绝不自动。**
名字里带「家宽 / 住宅 / 家庭宽带 / Residential」的节点，只出现在「🏠 家宽节点」这一个组里（纯手动选）。所有自动组——自动选择、故障转移、负载均衡、每一个地区组——都把它们剔干净了。原因：免费家宽上一秒能用、下一秒超时，混进自动组会把测速和自动切换全带乱。需要家宽时自己去家宽组里点开用。

**规矩三：兜底只有两个去向——国内直连、国外走总开关。**
国内的网站和软件（国内域名集、GEOIP CN、私有地址）一律走本地网络直连；国外的只要没被任何分组明确接住，走「🐟 漏网之鱼」组，2026-12-22 起漏网之鱼默认走「🐟 漏网之鱼·顺位」（新加坡→日本→美国→韩国→其余地区→🚀 节点选择压尾），地区全挂才落到节点选择兜底。

**规矩四：自动选择不挑香港、台湾，港台只许手动选（2026-12-22）。**
「♻️ 自动选择 / 🛡️ 故障转移 / ⚖️ 负载均衡」三个全局自动组的节点池子，把名字带香港、台湾（含 🇭🇰/🇹🇼、HKG、TPE、台北、Hong Kong、Taiwan 等）的节点全部排除。原因说白了：港台节点离得近、测速延迟最低，自动选择老是挑中它们，但那是假低延迟——测速只测一个小请求通不通，真用起来 TikTok 封香港出口直接无网络，电报流量落到兜底的香港组就一直刷新。延迟好看、业务不通，不如不让自动组挑。**香港、台湾地区组本身保留**，节点一个不少，想用港台时自己点「🇭🇰 香港 / 🇹🇼 台湾」组或「👋 手动选择」手动选，照样能用；各用途组的顺位链里也已去掉港台（2026-12-22 站长定「全部默认顺位都不走香港台湾除非我自己选」），只有手动选才走港台。**全部业务组默认顺位**：13 个业务组（AI/YouTube/Google/FCM/Telegram/流媒体/游戏/GitHub/社交/支付/加密货币/测速/漏网之鱼）默认都走各自「·顺位」fallback 链，不再默认走 🚀 节点选择/♻️ 自动选择。原因：2026-12-22 真机实测，Loon 自动选择停在日本节点时 TikTok 通、电报一直刷新，手动把电报组选日本、选美国地区组都通，只有自动不行——全局自动池选中的个别节点连不上电报数据中心，而测速只测一个小请求（generate_204）、测不出这种问题；地区组选的节点没问题。电报数据中心在新加坡，所以电报顺位链新加坡打头。♻️ 自动选择组本身定义不变（类型/筛选/测速间隔/tolerance 全保持原样），只是不再是业务组的默认出口，手动仍可选、顺位链尾压 🚀 节点选择兜底。支付平台地区敏感，顺位链只排美国→加拿大→英国→德国→节点选择，不乱跳地区；美国组全挂顺位到别国时出口地区会变，敏感支付建议手动选「🇺🇸 美国」组。直连/拒绝类组（哔哩哔哩/苹果/微软/远控直连、广告/净化拒绝）保持不变。测速档不变。
**怎么刷新**：软件里对配置点一次「更新 / 重新下载」即可，链接不变（Loon 更新时关掉「全覆盖更新」，不然节点和证书被覆盖；Karing 没有顺位链机制，须重新导入备份包，各组默认改走顺位链首的地区自动组）。**刷新后要手动点一次**：手动选择跨刷新保留，刷新不会自动把你以前选的改掉，所以每个业务组要点开选一次带「·顺位」的那项（没有一键办法），按重要顺序：✈️ Telegram、📱 社交媒体、🤖 AI服务、📺 YouTube、🎬 流媒体、🔍 Google服务、🐙 GitHub、🎮 游戏平台、🔔 FCM推送、💰 支付平台、₿ 加密货币、⏩ 测速、🐟 漏网之鱼。不点的话停在以前手动选的地区/节点上，也能用，只是不走新默认。**成功标志**：电报组选中「✈️ Telegram·顺位」后电报不再一直刷新、TikTok 能刷、自动选择当前节点不是港台，就是生效。想手动选地区：点开对应业务组，选「🇭🇰 香港 / 🇹🇼 台湾 / 🇯🇵 日本」等地区组即可，手动选择永远盖过默认。

> 四条规矩在各家族的落地程度不一样（有的家族机制上做不到满格），差异如实写在下面「各家族出入」和各家族 README 里，不假装等效。FlClash/Bettbox 覆写脚本规矩全部对齐：全部业务组默认顺位链、家宽只在手动组、漏网之鱼默认顺位；其余家族逐项对账见各家族 README 末尾。

## 🚀 网速与几千节点优化（2026-12-22）

几千个节点一起开着，卡和失败多半不是规则错，是测速池子太大：全局自动组要逐个测，失败节点等超时、空地区组全红、延迟最低的港台又是假低延迟。现行优化（基本模式、测速间隔档不变；分组默认 2026-12-22 改全部顺位，见规矩四）：

- **自动组排除港台**：见规矩四，自动选择不再落香港/台湾假低延迟出口。
- **容差 tolerance=50 毫秒**（苹果六家族由 20 改 50，与 Clash 系一致）：新节点只快几毫秒不频繁切换，防抖动、防假低延迟来回跳；真快 50 毫秒以上才换。
- **测速超时 3 秒**：失败节点快速跳过，不拖住整轮测速；测速地址统一必应图标小请求（2027-01-01 同类审计：generate_204 路径易被机场劫持测出假活，已全家族换非 204 地址，120 分钟档不变），只测连通和延迟，不测吞吐——延迟低不等于下载快，真机验证看视频/下载实际速度，慢就手动换地区组。
- **DNS**：国内 DoH（阿里/腾讯）+ 国外 DoH 分开解析防污染，fake-ip + 兼容名单，DNS 劫持拉回本地解析，广告域名 DNS 层拒绝；国内直连不绕节点，Cloudflare 整段直连。
- **UDP/QUIC**：节点不支持 UDP 时拒绝而不是假装通（防电报语音、游戏一直转圈）；禁 STUN 防 WebRTC 泄露。IPv6 默认关（节点池以 IPv4 为主，开 IPv6 易出现有地址无路由的假通）。
- **远程规则集**：核心域名（GitHub/TikTok/电报/AI 等）已本地化，远程集下载失败也不落兜底；jsdelivr 直连，开着 VPN 也能更新配置。规则集数量已按家族精简，本地规则压远程集前匹配。
- **几千节点怎么用才不卡**：只开自己订阅的开关，免费大池子订阅关掉或只在需要时开——池子越大测速越久、额度烧得越快；空地区组显示 Failed 是该地区没节点，不拖业务，顺位链会自动跳过走下一个地区。真机验证：刷新配置后看自动选择当前节点（非港台）、TikTok 能刷、电报不转圈、国内 App 秒开、日志里国内域名 DIRECT，就是生效。

## 🎛️ 分组默认总表（全套统一，2026-12-22 全部默认顺位口径）

> 2026-12-22 站长定：全部 13 个业务组默认走各自「·顺位」链，顺位链不含香港、台湾，链尾压 🚀 节点选择兜底；手动选项保留全部（含港台、节点选择、自动选择、各地区），只有自己手动选才走港台。链的完整顺序：核心地区（下表）→ 韩国 → 马来西亚/泰国/越南/印尼/菲律宾/印度/澳大利亚/加拿大/英国/德国/法国/荷兰/俄罗斯/土耳其/巴西 → 🚀 节点选择（支付平台除外，只排美国→加拿大→英国→德国→节点选择，防地区乱跳）。这些都只是默认值，在客户端手动改选后以你的选择为准，不锁死。

| 分组 | 默认走哪条线 | 说明 |
|---|---|---|
| 🚀 节点选择 | ♻️ 自动选择 | 总开关，平时不用动 |
| 🤖 AI服务 | 🤖 AI服务·顺位（美国→新加坡→日本） | ChatGPT、Claude 等；国内 AI 直连不变 |
| 📺 YouTube | 📺 YouTube·顺位（日本→新加坡→美国） | |
| 🔍 Google服务 | 🔍 Google服务·顺位（新加坡→日本→美国） | 新加坡离得近且谷歌服务全 |
| 🔔 FCM推送 | 🔔 FCM推送·顺位（新加坡→日本→美国） | 安卓推送通道，坏了自动顺位下一个地区 |
| ✈️ Telegram | ✈️ Telegram·顺位（新加坡→美国→日本） | 电报数据中心在新加坡；自动池个别节点连不上电报、测速测不出（2026-12-22 真机实测） |
| 🎬 流媒体 | 🎬 流媒体·顺位（日本→新加坡→美国） | Netflix、Disney+、HBO、Spotify、Emby |
| 🎮 游戏平台 | 🎮 游戏平台·顺位（日本→新加坡→美国） | Steam 等（Steam 下载本身直连） |
| 🐙 GitHub | 🐙 GitHub·顺位（美国→日本→新加坡） | |
| 📱 社交媒体 | 📱 社交媒体·顺位（日本→美国→新加坡） | X、Facebook、Instagram、TikTok |
| 💰 支付平台 | 💰 支付平台·顺位（美国→加拿大→英国→德国→节点选择） | PayPal 等（以账号注册地为准）；地区敏感，链不乱跳，敏感支付手动选美国组 |
| ₿ 加密货币 | ₿ 加密货币·顺位（美国→新加坡→日本） | |
| ⏩ 测速 | ⏩ 测速·顺位（新加坡→日本→美国） | 想测直连速度可手动改选直连 |
| 📺 哔哩哔哩 | 直连 | |
| 🍎 苹果服务 | 直连 | |
| Ⓜ️ 微软服务 | 直连 | |
| 🖥️ 远控工具 | 直连 | TeamViewer、AnyDesk、ToDesk |
| 🛑 广告拦截 / 🍃 应用净化 | 拒绝（REJECT） | 想临时放行广告就把分组改成 DIRECT |
| 🐟 漏网之鱼 | 🐟 漏网之鱼·顺位（新加坡→日本→美国） | 没被任何规则认领的国外流量；国内先直连 |

测速间隔（2026-12-31 站长定，全家族统一 120 分钟 + 故障/负载停测，逐软件逐分组详细表、为什么这么定、好处代价、改回 5 分钟的方法见[使用说明第六节](使用说明.md#六测速说明每个软件每个分组多久测一次为什么)）：自动选择/地区/benchmark 组 7200 秒（120 分钟），13 个顺位 fallback 组 **顺位 fallback 600 秒（10 分钟）**（2027-01-02 真机卡泰国修复：结果有效期太长卡错地区，顺位只测地区代表不烧额度），容差 50 毫秒（Clash 远区 100 毫秒）；🛡️ 故障转移、⚖️ 负载均衡停自动测速——mihomo/OpenClash/FlClash/Bettbox 写 interval=0 停自动测速（官方停测开关），Egern 故障转移 interval=0 停自动健康检查、负载均衡官方无 interval 字段不写（无停测开关），Surge/小火箭/Loon/Surfboard/Stash 官方没给停测开关、写 0 有被当默认值的风险，拉到 604800 秒（7 天）近乎停测（Surfboard 负载均衡本无间隔参数）；圈X 9 组 benchmark 全 7200 秒（120 分钟），无故障/负载组；sing-box 自动/地区 10 组 120m（120 分钟）+ 13 个顺位 urltest 组 10m（10 分钟）；Karing 自动选择 7200 秒（120 分钟），**Karing 须重新导入备份包才生效**（整份覆盖、无刷新）；Xray 系与 PassWall/SSR-Plus 没有自动测速。基本模式、分组、成员、默认全不动，只改测速节奏。

## ⚖️ 各家族出入（如实说明）

| 家族 | 规矩一（顺位兜底） | 规矩二（家宽手动） | 其他主要出入 |
|---|---|---|---|
| FlClash 覆写脚本 v3.10 | ✅ fallback 顺位链作默认第一位，组内仍可手动任选 | ✅ 家宽只在 🏠 家宽节点与 👋 手动选择两个手动组 | 地区识别最全；倍率按节点名数字精确算 |
| mihomo 通用 YAML | ✅ fallback 顺位链 | ✅ 全部自动组剔除家宽 | 与 JS 的差别：倍率靠正则近似 |
| sing-box | ⚠️ 半自动：默认组排第一顺位，但某组为空时选择器不会自己跳，要手动切一次 | ✅ 家宽不进任何自动组 | 不按节点名分地区：每地区组要把占位节点换成你的真实节点（见家族 README） |
| Surge | ✅ fallback 顺位链 | ✅ | — |
| Surfboard | ✅ fallback 顺位链（专用版，与 Surge 逐组一致） | ✅ | 不支持模块/脚本/MITM；测速 URL 必须 http、地区组靠 include-all-proxies+filter，专用版已适配（见 surfboard/README.md） |
| Shadowrocket | ✅ fallback 顺位链 | ✅ | 地区组不能在组内逐个挑节点（语法限制），去手动选择里挑 |
| Loon | ✅ fallback 顺位链 | ✅ | DNS 不按国内外分流（统一国内加密 DNS） |
| Quantumult X | ✅ available 顺位链 | ✅ | 故障转移没有检查间隔参数（连接失败即时顺延） |
| Stash | ✅ fallback 顺位链 | ✅ 静态正则剔除家宽（全家宽动态兜底做不到，同通用 YAML） | 专用方言版，勿用 mihomo 通用版；官方未列 empty-fallback/expected-status，空组按官方说明走 DIRECT；pre-matching 只许 REJECT 直达、与广告组可切 DIRECT 冲突，未启用（见 stash/README.md） |
| OpenClash | ✅ fallback 顺位链（同 YAML） | ✅ 静态正则剔除家宽（全家宽动态兜底做不到） | 整份通用 YAML 导入为推荐路线，覆写模块为备选 |
| Egern | ✅ fallback 顺位链（与 Surge 逐组一致，机械生成） | ✅ | iOS 独占，真导入需真机实测（未验）；规则集引 Surge 格式 .list |
| Xray（v2rayNG 等） | ❌ 没有「组」的概念：所有走代理的服务共用你当前选中的一个节点 | ➖ 天然满足（没有任何自动组），但也没有家宽分组 | 按服务分地区、自动测速、故障转移这三样机制上做不到；直连类与广告类与全套一致 |

## 🔄 更新与维护

- 配置里引用的规则集（分流/去广告）都是**远程引用**：APP 会按配置里写的周期（一般每天）自己去来源站拉新，不用你管。
- 本仓库里**钉住的引用版本会自动跟随上游**：每天 06:40（北京时间）自动检查一轮，把各配置文件里以提交号钉住的上游规则引用（ACL4SSR、秋风去广告、QuixoticHeart、SagerNet 等）前移到其登记分支的最新版。自动同步只动引用版本，**分组、结构、命名、规则取舍一律不动**，且发布前要过自检（分组逐组对账、引用文件逐个验活、格式抽查）；某个上游坏了（文件没了/条目骤降/格式变）自动跳过保旧钉版、其余照常发布并开 issue，次日自动重试，上游修好自动跟上；自检不过不发布。上游清单与同步脚本在 `scripts/` 里。
- **净化模块上游每日自动同步**（2026-12-16 新增）：模块脚本运行时直连作者仓分支，作者更新自动跟随；每天 06:40 同轮清点八平台全部外部脚本引用对登记表、逐条实拉验活并做合规扫描——确认失效（404）或命中解锁/伪 VIP/去水印的引用自动剔除、版本化文件名（如 WeiboPure.v28.js）自动跟新版，剔除/升级/无法确认都开 issue 留痕，次日自动重试。未登记的上游仓一律不跟随、判失败不发布。
- **上游健康每周自动检查**（2026-12-15 新增）：每周一 07:17 查登记表全部上游（在用源 + watch 观察源）是否归档、404、登记分支消失、超过 180 天未更新，并验配置内外部 URL 死链；发现问题自动开 issue 去重留痕，恢复后自动关闭。watch 观察源只报警、**不自动替换**配置引用——新同类源先报警、人工确认后才收（模块在用脚本的存废/版本由上一条每日同步处置）。
- 除引用版本外，本仓库的文件有更新时：在 APP 里对这份配置点一次「更新 / 重新导入」即可；FlClash 覆写脚本点一次「通过URL重新获取」。
- 本仓库的每份配置都经过对应内核或结构校验才发布（mihomo / sing-box / Xray 官方内核实测，其余做分组引用闭环核对）。

- **软件新版兼容核对（2026-12-30 逐个查官网/商店/官方发布页）**：Surge 6.1.0（Smart 组更稳、Linked Profiles 可选同步段、[IP Rewrite] reflect 已移除——本仓配置没用 reflect，不用改）；Quantumult X 1.9.1（1.9.0 起原生 Hysteria 2/mieru，reflected_routes 已移除——本仓没用，不用改）；Loon 3.5.2（核心包旧语法仍兼容，扩展包需 3.5.1 (978)+）；Shadowrocket 2.2.94（TLS 强制指纹/Chrome 155 指纹为软件内开关，配置不用改）；Stash 5.1.2（新增 smart 策略组，本仓基本模式不变、不启用）；Karing 1.2.29、sing-box 1.14.12（iOS/tvOS 商店版拒绝 tun.loopback_address——本仓配置没写该字段）、mihomo v1.19.36、Clash Verge Rev v2.6.0、Clash Party v2.0.6（原 Mihomo Party 改名，覆写用法不变）、Clash Meta for Android v2.11.39、Surfboard 2.38.2（仍不支持 VLESS 与 MITM，专用版口径不变）、v2rayNG 稳定版 2.3.15（2.4.9 为预发布、新增 MASQUE，路由规则文件不用改）、Hiddify 5.9.15、Anywhere 3.0（需 iOS 18+）。以上均为版本兼容结论，真机逐软件导入未验。

## 📚 规则来源与致谢

规则版权归各原作者，本仓库只是把它们按统一分组编排进各 APP 的配置。

| 来源 | 用在哪 | 最近更新 |
|---|---|---|
| [ACL4SSR](https://github.com/ACL4SSR/ACL4SSR) | mihomo 家族去广告四件套 | 2026-12（持续更新） |
| [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script) | Surge / 小火箭 / Loon / 圈 X 的分流规则与分应用脚本 | ⚠️ **2026-10-27 已归档**：分流规则已于 2026-12-15 换 QuixoticHeart/rule-set；仅剩圈 X 默认关的 AllInOne 重写与可选模块链接还引它（钉版防死链） |
| [SagerNet sing-geosite / sing-geoip](https://github.com/SagerNet/sing-geosite) | sing-box 官方规则集 | 官方持续发布 |
| [TG-Twilight/AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule)（秋风去广告） | 全家族的广告补强层 | 2026-12（持续更新） |
| [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) | Xray 家族的 geosite 分类 | 持续更新 |
| [Loyalsoldier/geoip](https://github.com/Loyalsoldier/geoip) | Loon 的 GeoIP 数据库 | 2026-12（持续更新） |
| [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) | mihomo mrs 版的二进制分类规则集（27 个 .mrs） | 官方每日构建（2026-12-12 登记跟随） |
| [KOP-XIAO/QuantumultX](https://github.com/KOP-XIAO/QuantumultX) | 圈 X 的分流规则 | 持续更新 |
| [app2smile/rules](https://github.com/app2smile/rules) | modules/ 净化模块贴吧/腾讯新闻/游戏时光三条保留脚本（运行时直连作者仓 master） | ⚠️ 已知停更（最后推送 2026-03-04，无活跃替代保留，健康检查登记不重复报警） |
| [kokoryh/Sparkle](https://github.com/kokoryh/Sparkle) / [fmz200/wool_scripts](https://github.com/fmz200/wool_scripts) / [Maasea/sgmodule](https://github.com/Maasea/sgmodule) | modules/ 净化模块 B站 / 知乎·起点·广告联盟 / YouTube 脚本与规则（运行时直连作者仓） | 2026-12-15 换源换入，watch 探活 |
| [Orz-3/QuantumultX](https://github.com/Orz-3/QuantumultX) | 圈 X README 里的可选重写推荐链接 | 持续更新 |

### 每类规则的上游（逐类登记，自动跟随清单在 scripts/upstreams.json）

| 规则类 | 上游 | 用在哪些家族 |
|---|---|---|
| 去广告（域名层） | ACL4SSR 四件套 + 秋风 AWAvenue | mihomo（含 mrs 版） |
| 去广告（域名层） | QuixoticHeart adrules | Surge / Egern / 小火箭 / Loon / 圈 X |
| AI / YouTube / Google / Telegram / 流媒体 / 社交 / 支付 / 加密货币 / 游戏 / GitHub | QuixoticHeart 对应分类规则集 | Surge / Egern / 小火箭 / Loon / 圈 X |
| 同上分类（域名+IP） | SagerNet sing-geosite / sing-geoip（.srs 二进制） | sing-box |
| 同上分类（域名+IP） | MetaCubeX meta-rules-dat（.mrs 二进制） | mihomo mrs 版 |
| 同上分类 | v2fly domain-list-community（geosite 分类） | Xray |
| 国内直连 | QuixoticHeart cn / SagerNet geosite-cn+geoip-cn / MetaCubeX cn.mrs / Loyalsoldier GeoIP | 各家族对应形态 |
| 应用净化脚本 | fmz200（176 App 主力单 App 条目）+ kokoryh（B站/12306）+ Hey-sayiwanna（微博/京东/拼多多/腾讯视频/淘宝闪购/高德）+ xingjiu29（淘宝/天猫/大众点评/山姆/大麦/盒马/飞猪）+ Maasea（YouTube/微信读书）+ ishowshu（闲鱼）+ VenenoSix24（酷安重定向）+ app2smile（贴吧/腾讯新闻/游戏时光，已知停更保留） | modules/ 八平台 |

## 🌐 生态清单（大佬规则 / 模块全量表，2026-12-15 整理）

收录口径：只收免费、正规、长期维护的规则与净化脚本；**破解会员类一律不收、不给链接**，
下表对这类只标作者与去处（去作者自己的仓/社区找），装不装自己决定、风险自担。
「watch」= 已登记进 `scripts/upstreams.json` 每周探活报警，只观察不自动跟随；
「在用」= 配置里实际引用、每日自动同步钉版。

| 来源（原作者） | 用途 | 我们收没收 | 为啥 |
|---|---|---|---|
| blackmatrix7（ios_rule_script） | iOS 分流规则 + 分应用脚本 | ⚠️ 已退役（已归档） | 2026-12-15 分流规则换 QuixoticHeart；仅 AllInOne 重写（默认关）与可选模块链接保留 |
| ACL4SSR | Clash 去广告四件套 + 规则碎片 | ✅ 在用 | mihomo 家族去广告主力，持续更新 |
| Loyalsoldier | GeoIP 增强库（多格式） | ✅ 在用 | Loon GeoIP 数据库，官方级持续发布 |
| MetaCubeX | mihomo 内核 + meta-rules-dat 二进制规则集 | ✅ 在用 | mrs 版规则集来源，官方每日构建 |
| SagerNet | sing-box 官方 geosite/geoip 规则集 | ✅ 在用 | sing-box 家族官方源 |
| 秋风（TG-Twilight/AWAvenue） | 去广告规则（多平台） | ✅ 在用 | 全家族广告补强层，持续更新 |
| KOP-XIAO | Quantumult X 分流规则 | ✅ 在用 | 圈 X 家族规则来源 |
| app2smile | 开屏/信息流广告净化脚本 | ⚠️ 部分保留（已停更） | 2026-03-04 后未更新；2026-12-15 起只剩贴吧/腾讯新闻/游戏时光三条无替代保留，其余换活跃源 |
| kokoryh（Sparkle） | Bilibili 净化脚本 | ✅ 在用 | 2026-12-15 换入 modules/（现八平台）；伪造大会员条目与空降助手未收，watch 探活 |
| QuixoticHeart（rule-set） | 多平台定制规则集（Surge/Loon/小火箭/圈X/Egern 原生集） | ✅ 在用 | 2026-12-15 换源落地：ruleset 分支每日构建、pin 自动跟随、坏版自动跳过保旧版；无 Telegram/Emby/TeamViewer 集，Telegram 改显式域名+网段 |
| DustinWin（ruleset_geodata） | Clash/mihomo/sing-box ruleset 与 geodata | 👀 watch | 分类/geo 备选，与现行源重叠，先观察 |
| Sukka（SukkaW/Surge） | Surge/mihomo/sing-box 规则片段与规则集 | 👀 watch | 口碑好的分类备选，与现行源重叠，先观察 |
| Cats-Team（AdRules） | 中文区广告/追踪/HTTPDNS/PCDN 拦截表 | 👀 watch | 去广告补强候选；与 ACL4SSR+秋风重叠度待评估 |
| Aethersailor | OpenClash 自定义规则 | ❌ 未收 | OpenClash 已有通用 YAML + 覆写模块两条路，再叠一套会打架 |
| fmz200（wool_scripts） | Loon/Surge/圈X/小火箭/Egern 配置与去广告合集 | ✅ 在用（单 App 条目）+ watch | 2026-12-15 起知乎/起点/广告联盟条目进 modules/（现八平台）；整包已合规清洗作默认版（738 款，见文末扩展包节；破解会员类条目剔除），watch 探活 |
| 墨鱼（ddgksf2013 等） | iOS 脚本/重写合集 | ❌ 未收 | 以破解会员/签到类为主，与本仓口径不符；去作者仓/社区自取，不给链接 |
| Tartarus | Surge 模块/脚本 | ❌ 未收 | 含破解会员类；净化层已有现行一套，不叠第二套 |
| Maasea（sgmodule） | Surge 模块集 | ✅ 在用（YouTube 条目）+ watch | 2026-12-15 起 YouTube.Enhance 进 modules/（现八平台）；最后推送 2026-12-21，watch 探活 |
| limbopro（Adblock4limbo） | 毒奶去网页广告用户脚本 | 👀 watch | 网页净化候选；与现有净化层重叠，先观察 |
| Kelee | Loon/Surge 插件资源站 | ❌ 未收 | 聚合站含破解会员类；只作情报参考，不进配置、不给链接 |
| Sub-Store（sub-store-org） | 订阅管理器（圈X/Loon/Surge/Stash/Egern/小火箭） | 🛠️ 工具（见下节） | 不是规则源，是管订阅的工具；已登记 watch 探活 |
| Script-Hub（Script-Hub-Org） | 重写/脚本格式转换工具 | 🛠️ 工具（见下节） | 把别家模块转成自己 APP 格式的工具；已登记 watch 探活 |
| BoxJs（chavyleung） | 脚本变量/订阅管理面板 | 🛠️ 工具（见下节） | 管脚本参数的面板；本仓核心模块带参数默认值、APP 内可改，暂不需要 |
| Ordiluna（mingforge/ios-rules） | 11客户端1772分流服务+762去广告条目聚合站 | 👀 watch | 2026-12-28对照：Anywhere .arrs转换法与净化多源最新胜出可借，整仓573MB/底子blackmatrix7冻结/项目新0星不整包收；已登记watch探活 |
| SynlenceRule（SynlenceLab） | blackmatrix7 继承维护的纯净规则集，约1829个活跃服务、8平台 | 👀 watch | 2026-12-30对照新发现：每日从活跃上游重建去重、仅内容变化才提交；与 QuixoticHeart 定位重叠，先观察不换源 |
| VPSDance（ai-proxy-rules） | AI 服务分流规则集，标称200+ AI 服务、9客户端格式 | 👀 watch | 2027-01-01逐家复核部分跟随：全球115家/202域名进AI组（含2027-01-01补的Adaption Labs）、国内44家/143域名直连，全部软件家族同步，AI覆盖约34家→约190家（算式：旧约34＋新增115＋44＝193个服务条目，扣海螺/MiniMax、阿里语音/阿里、腾讯语音/腾讯等同品牌重复计后约190家，不写假精确数；域名实数国外273＋国内164＝437）；不整包自动跟随，国内直连逐条核 |
| fly-rule（hoobnn） | 聚合 MetaCubeX+Sukka+Aethersailor，Surge/mihomo 双端 | 👀 watch | 2026-12-30对照新发现：geosite 1800+类，与现行源重叠，先观察 |
| yfamily（deezertidal/yfamilys.com） | iOS五件套约270模块一键直装站 | ❌ 未收 | 大头解锁会员+机场邀请码+巨魔IPA、无LICENSE，与本仓口径不符；只借一键直装UX/强度分档思路，不进配置、不给链接 |
| [LOWERTOP](https://github.com/LOWERTOP/Shadowrocket-First)（Shadowrocket-First / ShadowStore） | 小火箭原创配色 30 套 + 本仓/社区模块规则收集 + 资源中心索引 | 👀 推荐链接（不镜像） | 配色、一键安装 scheme、ShadowStore 只在《使用说明》第九节给原仓链接；净化层已有本仓八平台版不叠装，其解锁/破解类条目不收 |

### Sub-Store / Script-Hub / BoxJs 怎么用（工具节）

- **Sub-Store**：订阅管理器。适合「多个订阅要合并、改名、按地区过滤、转格式再喂给 APP」的人：
  在支持的 APP（圈X/Loon/Surge/Stash/Egern/小火箭）里按其官方文档装模块后，本地打开它的面板，
  把你的订阅链接加进去做合并/过滤，生成的新订阅链接再填回 APP。本仓配置不依赖它——
  节点订阅原样填进各家族配置就能用；只有订阅本身需要加工时才需要它。订阅链接含你的账号信息，
  只在自己设备上用，别把生成链接发给别人。
- **Script-Hub**：重写/脚本转换器。适合「看到一个别家平台的模块、想转成自己 APP 能装的格式」：
  按其官方文档装好后，把原模块链接喂给它转换，再把转换结果装进自己的 APP。
  转换不改变脚本内容本身，来源不可信的模块转完一样不可信；破解会员类本仓不提供链接。
- **BoxJs**：脚本参数面板。适合「装了带可调参数的脚本、想在图形界面改参数」：
  本仓 modules/ 核心净化模块带参数默认值、在各 APP 模块页可改，装不装 BoxJs 都不影响本仓配置。

## 🤖 自动化程度（如实标注）

| 事项 | 状态 | 说明 |
|---|---|---|
| 在用上游钉版同步 | ✅ 已自动 | 每天 06:40 前移钉版、重生成 Egern/mrs/Surfboard、发布前自检（分组/调优/登记逐项对账）、失败开 issue 不发布 |
| 扩展包/Anywhere 重生成 | ✅ 已自动 | 每天 06:40 同轮：扩展包拉 fmz200 上游合规清洗重生成（失败保旧版），Anywhere 由小火箭现行规则机械转换 |
| 净化模块上游同步（738 默认/176 核心） | ✅ 已自动 | 每天 06:40 清点外部脚本引用对登记表、实拉验活、合规扫描（解锁/伪VIP/去水印命中自动剔除）、确认 404 自动剔除、版本化文件名自动跟新版；剔除/升级/无法确认开 issue 留痕 |
| 上游归档/404/停更/死链报警 | ✅ 已自动 | 每周一健康检查，含 watch 观察源；异常开 issue 去重，恢复自动关 |
| 发布后 CDN purge | ✅ 已自动 | 推送/auto-update 发布后 purge jsDelivr（cdn/fastly）并回读逐字节比对，退避重试约 10 分钟；过期排队轮次自动跳过防假红；仍不一致开 issue、次日自愈。gcore purge 清不到、最长 12 小时自然过期，只报状态 |
| 新同类源发现 | ⚠️ 半自动 | watch 名单靠人工登记、健康检查只报警；新源是否收需人工确认后才动配置（blackmatrix7→QuixoticHeart 已于 2026-12-15 换完） |
| 配置真机验证 | ❌ 做不到 | Actions 里只能做语法/结构/对账校验；各 APP 真机导入与播放效果靠站长手机实测，未验项在各家族 README 标注 |
| 客户端内更新 | ⚠️ 半自动 | 远程规则集 APP 自己拉新；配置文件本身有新版时需在 APP 里点一次更新/重新导入（FlClash/Bettbox 脚本同理） |

## ⚠️ 安全提醒

- 插件、模块、重写是**别人写的代码**，装了能改你 APP 里的内容。本仓库只列长期维护的知名源（见各家族 README 的清单），**别装来路不明的插件/模块**。
- 本仓库所有配置都**不用装证书**就能用核心功能（分流 + 域名去广告）；只有装「改内容」的重写类插件时才需要装证书，装不装自己决定。
- 配置里不会有任何节点、账号或密钥；你的订阅链接只填在你自己的 APP 里，别发给别人。

## 免责

本仓库仅为个人自用的配置整理，不提供任何代理服务、节点或订阅，不保证适用于所有网络环境；使用第三方规则/插件的风险由使用者自行承担。

## 738 款默认版（2026-12-29 建扩展包，2027-01-01 改默认）

**738 款为默认版**（默认文件 YM-AdClean.* 与 Extended 同内容；核心176保留 YM-AdClean-Core176.* 可选，省电低误杀）。原作者奶思/fmz200合集，YM合规清洗（伪VIP/解锁/去水印触发/网易云脚本剔除，Loon剔16行/QX剔12行），Loon/QX原生清洗，Surge/小火箭/Clash/Stash/FlClash/Egern由QX版机械转写（规则2693/重写1437/脚本257/MITM域名1055）。生成脚本 `scripts/gen_extended.py` 已挂每日 06:40 管线自动重生成跟上游（拉不到保旧版不挡发布）；Anywhere 模块同轮由 `scripts/gen_anywhere.py` 从小火箭现行规则机械重生成。MITM域名多、耗电与误杀风险高于核心176可选版；逐App真机未验。**Loon 版738默认版是上游新语法，需 Loon 3.5.1 (978) 及以上，老版本装不了请用核心176可选版（旧语法，3.3.5 可用）。**

| 平台 | 扩展包链接 |
|---|---|
| Surge | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/surge/YM-AdClean-Extended.sgmodule |
| Loon | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/loon/YM-AdClean-Extended.plugin |
| Quantumult X | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean-Extended.conf |
| Shadowrocket | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/shadowrocket/YM-AdClean-Extended.sgmodule |
| Clash（蓝猫） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/clash/YM-AdClean-Extended.sgmodule |
| Stash | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/stash/YM-AdClean-Extended.stoverride |
| FlClash（0.9.6+） | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/flclash/YM-AdClean-Extended.sgmodule |
| Egern | https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/egern/YM-AdClean-Extended.sgmodule |
