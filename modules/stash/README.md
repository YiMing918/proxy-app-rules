# Stash 覆写：YM 净化模块（去广告合集）

## 标注三样

- **原作者**：app2smile（全部脚本与原始单 App 覆写）
- **去哪里拿**：来源仓 https://github.com/app2smile/rules （Stash 原版在其 `module/` 目录的 `.stoverride` 文件，目前只有 Bilibili、贴吧两个）；我们仓的合并版永久链接：
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/stash/YM-AdClean.stoverride`
  - 备用：`https://gcore.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/stash/YM-AdClean.stoverride`
- **怎么用**：见下面步骤。Bilibili/贴吧用作者的 Stash 原版条目；其余六个（广告联盟/知乎/起点/腾讯新闻/YouTube/游戏时光）作者没出 Stash 版，由 YM 按 Stash 覆写格式从作者 Surge/Loon 版逐条转换，匹配规则与脚本地址一字未改。

## 装（三步）

1. Stash →「设置」→「覆写」→「添加覆写文件」→ 粘贴上面的链接 → 下载。
2. 在覆写列表里启用「YM 净化模块」。
3. 装证书：「设置」→「MitM」→ 生成证书 → 装描述文件并到系统设置里信任。**不装证书，脚本类去广告一条都不会生效。**

**成功标志**：打开 Bilibili/知乎，冷启动没有开屏广告、信息流里没有广告卡片。

## 里面有什么（10 条脚本）

广告联盟（穿山甲/优量汇/快手联盟）、Bilibili（开屏/推荐/动态/播放页）、贴吧（开屏/列表/详情/悬浮）、知乎（开屏/悬浮框/推荐）、起点（开屏/导读/弹窗）、腾讯新闻（开屏/列表/专题）、YouTube（首页/播放页推荐，非贴片广告）、游戏时光（开屏）。脚本由 Stash 按文件里的 `script-providers` 从作者仓每天自动拉新。

## hostname 说明

文件里 `http.mitm` 共 14 个域名（各 App 的接口域名）。游戏时光那条是 http 明文接口，不在名单里、也不需要。

## 常见坑

- **腾讯新闻/游戏时光开屏还在**：开屏广告有本地缓存，重装一次 App 才清得掉（原作者原话）。
- **覆写不生效**：先查覆写开关有没有开、证书有没有信任；再查脚本提供者有没有拉取成功（覆写详情里能看到每个 provider 的状态）。
- **某个 App 更新后广告回来了**：脚本在作者仓里，provider 每天自动拉新，作者更新后自动跟随。


## 证书信任精确步骤（iOS）

1. 在 App 里生成 MitM 证书并安装描述文件（设置 → 已下载描述文件 → 安装）。
2. 设置 → 通用 → 关于本机 → 证书信任设置 → 打开该证书的完全信任开关。
3. 回 App 打开 MitM / HTTPS 解密开关，确认 hostname 名单里有本模块的域名。
4. 风险提醒：信任自签 CA 后，名单内域名的 HTTPS 内容会被 App 解密处理；不用时在证书信任设置里关掉并删除描述文件。证书过期后脚本会失效，需重新生成安装。
