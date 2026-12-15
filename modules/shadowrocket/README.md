# Shadowrocket 模块：YM 净化模块（去广告合集）

## 标注三样

- **原作者**：app2smile（全部脚本与原始单 App 模块；该作者未出小火箭专版）
- **去哪里拿**：来源仓 https://github.com/app2smile/rules （原版在其 `module/` 目录的 `.sgmodule` 文件）；我们仓的移植版永久链接：
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/shadowrocket/YM-AdClean.sgmodule`
  - 备用：`https://gcore.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/shadowrocket/YM-AdClean.sgmodule`
- **怎么用**：见下面步骤。小火箭吃的是 Surge 格式模块（blackmatrix7 的小火箭目录同样直接放 `.sgmodule`，已核实），本文件由 YM 从作者 Surge 版整理移植，匹配规则与脚本地址一字未改；贴吧/知乎的 RULE-SET 域名拦截行没带进来（小火箭模块对远程规则集支持不稳），那部分在本仓主配置 `Shadowrocket.conf` 的规则里已有。

## 装（三步）

1. 小火箭 →「配置」→「模块」→ 右上角「＋」→ 粘贴上面的链接 → 保存。
2. 在模块列表里启用「YM 净化模块」。
3. 装证书：「设置」→「MitM」→ 生成证书 → 装描述文件并到系统设置里信任。**不装证书，脚本类去广告一条都不会生效。**

**成功标志**：打开 Bilibili/知乎，冷启动没有开屏广告、信息流里没有广告卡片。

## 里面有什么（10 条脚本）

广告联盟（穿山甲/优量汇/快手联盟）、Bilibili（开屏/推荐/动态/播放页）、贴吧（开屏/列表/详情/悬浮）、知乎（开屏/悬浮框/推荐）、起点（开屏/导读/弹窗）、腾讯新闻（开屏/列表/专题）、YouTube（首页/播放页推荐，非贴片广告）、游戏时光（开屏）。

## hostname 说明

模块自带 `[MITM] hostname = %APPEND% …` 共 14 个域名（各 App 的接口域名），`%APPEND%` 是往你现有 MitM 名单后面追加、不覆盖。游戏时光那条是 http 明文接口，不在名单里、也不需要。

## 常见坑

- **腾讯新闻/游戏时光开屏还在**：开屏广告有本地缓存，重装一次 App 才清得掉（原作者原话）。
- **某个 App 更新后广告回来了**：脚本在作者仓里实时加载，作者更新后自动跟随；空窗期去来源仓看单 App 原版是否已更新。
- **导入报错**：确认粘贴的是 `.sgmodule` 的完整链接、中间没断行；还不行就换备用域名那条。


## 证书信任精确步骤（iOS）

1. 在 App 里生成 MitM 证书并安装描述文件（设置 → 已下载描述文件 → 安装）。
2. 设置 → 通用 → 关于本机 → 证书信任设置 → 打开该证书的完全信任开关。
3. 回 App 打开 MitM / HTTPS 解密开关，确认 hostname 名单里有本模块的域名。
4. 风险提醒：信任自签 CA 后，名单内域名的 HTTPS 内容会被 App 解密处理；不用时在证书信任设置里关掉并删除描述文件。证书过期后脚本会失效，需重新生成安装。
