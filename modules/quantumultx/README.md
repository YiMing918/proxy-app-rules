# Quantumult X 重写：YM 净化模块（去广告合集）

## 标注三样

- **原作者**：Bilibili＝kokoryh（Sparkle）；知乎/起点/广告联盟（腾讯广告+快手）＝奶思/fmz200（wool_scripts）；YouTube＝Maasea（sgmodule）；贴吧/腾讯新闻/游戏时光＝app2smile（该仓 2026-03-04 后未更新、全网无活跃替代，暂保留原脚本，App 接口一改可能失效且没人修）
- **去哪里拿**：来源仓：https://github.com/kokoryh/Sparkle 、https://github.com/fmz200/wool_scripts 、https://github.com/Maasea/sgmodule 、https://github.com/app2smile/rules（贴吧/腾讯新闻/游戏时光）；我们仓的合并版永久链接：
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean.conf`
  - 备用：`https://gcore.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean.conf`
- **怎么用**：见下面步骤。本文件由 YM 按各作者原版条目整理合并（取舍见 modules/README.md 换源记录：B站伪造会员条目剔除、空降助手关、广告联盟按 fmz200 QX 活跃清单转写）。

## 装（两种任选）

**法一（推荐，自动更新）**：编辑你的 QX 配置，在 `[rewrite_remote]` 段加一行：
```
https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean.conf, tag=YM净化模块, update-interval=86400, opt-parser=false, enabled=true
```
文件第一行的 `hostname = …` 会被 QX 当作这组重写的 MitM 名单自动并入（QX 远程重写的既定格式，与作者原版同写法）。

**法二（本地粘贴）**：把本文件里 `hostname =` 那一行贴进你配置的 `[mitm]` 段，其余重写行贴进 `[rewrite_local]` 段。

然后：QX → 设置 → MitM → 生成并信任证书。**不装证书，脚本类去广告一条都不会生效。**

**成功标志**：打开 Bilibili/知乎，冷启动没有开屏广告、信息流里没有广告卡片。

## 里面有什么

广告联盟（穿山甲/快手联盟接口＋腾讯广告，规则型无脚本）、Bilibili（开屏/推荐/动态/播放页/直播）、贴吧（开屏/列表/详情/悬浮）、知乎（开屏/悬浮框/推荐/回答列表）、起点（开屏/导读/弹窗，规则型无脚本）、腾讯新闻（开屏/列表/专题）、YouTube（首页/播放页推荐等）、游戏时光（开屏）。脚本运行时从各作者仓加载、作者更新自动跟随；起点/广告联盟为规则型无脚本。

## hostname 说明

文件开头 `hostname =` 共 55 个域名（含 B站 PCDN 五个通配），即各 App 的接口域名。游戏时光那条是 http 明文接口，不在名单里、也不需要。贴吧的域名级广告拦截在本仓主配置 `QuantumultX.conf` 的规则集里已有，本文件只补脚本净化，两边别互相删。

## 常见坑

- **起点去广告时好时坏**：原作者提醒，QX 要全程开着代理用起点，中途关过容易失效；真失效了删掉起点重装（原作者原话）。
- **腾讯新闻/游戏时光开屏还在**：开屏广告有本地缓存，重装一次 App 才清得掉。
- **某个 App 更新后广告回来了**：脚本在作者仓里实时加载，作者更新后自动跟随。


## 证书信任精确步骤（iOS）

1. 在 App 里生成 MitM 证书并安装描述文件（设置 → 已下载描述文件 → 安装）。
2. 设置 → 通用 → 关于本机 → 证书信任设置 → 打开该证书的完全信任开关。
3. 回 App 打开 MitM / HTTPS 解密开关，确认 hostname 名单里有本模块的域名。
4. 风险提醒：信任自签 CA 后，名单内域名的 HTTPS 内容会被 App 解密处理；不用时在证书信任设置里关掉并删除描述文件。证书过期后脚本会失效，需重新生成安装。
