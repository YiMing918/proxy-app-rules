# Quantumult X 重写：YM 净化模块（去广告合集）

## 标注三样

- **原作者**：Bilibili＝kokoryh（Sparkle）；知乎/起点/广告联盟/快手/美团/美团外卖/百度/百度地图/QQ音乐/爱奇艺/优酷/芒果TV/湖南卫视/小红书/闲鱼（信息流脚本 ishowshu）/12306（脚本 kokoryh）/菜鸟/顺丰/滴滴/微信公众号/网易云（仅规则）＝奶思/fmz200（wool_scripts）；微博/京东（含京东外卖）/拼多多/腾讯视频/淘宝闪购/高德＝Hey-sayiwanna（Surge-Modules）；淘宝/天猫/大众点评/山姆/大麦/盒马/飞猪＝杏九 xingjiu29；YouTube/微信读书＝Maasea（sgmodule）；贴吧/腾讯新闻/游戏时光＝app2smile（2026-03-04 后未更新、全网无活跃替代，暂保留，接口一改可能失效）
- **去哪里拿**：来源仓：https://github.com/kokoryh/Sparkle 、https://github.com/fmz200/wool_scripts 、https://github.com/Hey-sayiwanna/Surge-Modules 、https://github.com/xingjiu29 、https://github.com/Maasea/sgmodule 、https://github.com/app2smile/rules（贴吧/腾讯新闻/游戏时光）；我们仓的合并版永久链接：
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean.conf`
  - 备用：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/quantumultx/YM-AdClean.conf`
- **怎么用**：见下面步骤。本文件由 YM 按各作者原版条目整理合并（取舍见 modules/README.md：破解会员/伪 VIP/去水印行已剔，网易云只留规则）。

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

176 个 App + 广告联盟：广告联盟、Bilibili、贴吧、知乎、起点、腾讯新闻、YouTube、游戏时光、快手、淘宝、天猫、美团、美团外卖、淘宝闪购（饿了么）、京东、京东外卖、拼多多、闲鱼、大众点评、山姆、盒马、大麦、飞猪、高德地图、百度、百度地图、滴滴出行、12306、菜鸟裹裹、顺丰、微博/轻享版、小红书、微信公众号、微信读书、腾讯视频、爱奇艺、优酷、芒果TV、湖南卫视、QQ音乐、网易云音乐、携程、红果短剧、特来电、瑞幸咖啡、彩云天气、一汽大众、Pinterest、小蚁摄像机、包子漫画、Talkatone、浩辰CAD看图王、Discord自动翻译、豆瓣、虎扑、懂车帝、汽车之家、58同城、贝壳找房、去哪儿旅行、同程旅行、猫眼、淘票票、咪咕视频、喜马拉雅、蜻蜓FM、猫耳FM、番茄小说、七猫小说、快看漫画、皮皮虾、最右、Soul、斗鱼、虎牙直播、全民K歌、美图秀秀、WPS、有道词典、作业帮、央视频、得物、唯品会、苏宁易购、当当、Keep、IT之家、什么值得买、酷安、雪球、酷狗音乐、酷我音乐、AcFun、网易新闻、澎湃新闻、界面新闻、财联社、华尔街见闻、虎嗅、一点资讯、ZAKER、人民日报、哔哩哔哩漫画、腾讯体育、央视影音、PP视频、Twitch、Reddit、X/Twitter、亚马逊、LOFTER、脉脉、少数派、懂球帝、TapTap、京东金融、京东健康、转转、网易严选、小米商城、华为商城、叮咚买菜、永辉生活、肯德基、麦当劳、必胜客、曹操出行、嘀嗒出行、首汽约车、途虎养车、易车、马蜂窝、途牛、艺龙旅行、华住会、途家民宿、航旅纵横、飞常准、高铁管家、中国国航、南方航空、厦门航空、QQ浏览器、搜狗输入法、百度输入法、讯飞输入法、墨迹天气、中国天气、滴答清单、钉钉、腾讯地图、车来了、丰巢、中通快递、百度翻译、东方财富、天天基金、富途牛牛、中国移动、中国联通、中国电信、百词斩、粉笔、猿辅导、学习通、知网、金山词霸、丁香医生、美柚、薄荷健康、米家、萤石云视频、下厨房、爱回收、前程无忧、猎聘、小米有品。脚本运行时从各作者仓加载、作者更新自动跟随；规则型条目（广告联盟/起点/美团/湖南卫视/网易云等）无脚本。Hey/杏九缺原生格式的平台由 YM 转写、参数取作者默认值；QX/Stash 本地空响应多为 reject-dict 近似、Stash 未转 Header 改写，个别 App 效果可能弱于 Surge/Loon/小火箭，未真机验。京东/微博/淘宝闪购/拼多多等带 DOMAIN-SUFFIX … DIRECT 规则（作者设计，保证接口直连可解密），会覆盖你对这些域名的分流选择。

## hostname 说明

文件开头 `hostname =` 共 510 个域名（含 B站 PCDN 五个通配），即各 App 的接口域名。游戏时光那条是 http 明文接口，不在名单里、也不需要。贴吧的域名级广告拦截在本仓主配置 `QuantumultX.conf` 的规则集里已有，本文件只补脚本净化，两边别互相删。

## 常见坑

- **起点去广告时好时坏**：原作者提醒，QX 要全程开着代理用起点，中途关过容易失效；真失效了删掉起点重装（原作者原话）。
- **腾讯新闻/游戏时光开屏还在**：开屏广告有本地缓存，重装一次 App 才清得掉。
- **某个 App 更新后广告回来了**：脚本在作者仓里实时加载，作者更新后自动跟随。


## 证书信任精确步骤（iOS）

1. 在 App 里生成 MitM 证书并安装描述文件（设置 → 已下载描述文件 → 安装）。
2. 设置 → 通用 → 关于本机 → 证书信任设置 → 打开该证书的完全信任开关。
3. 回 App 打开 MitM / HTTPS 解密开关，确认 hostname 名单里有本模块的域名。
4. 风险提醒：信任自签 CA 后，名单内域名的 HTTPS 内容会被 App 解密处理；不用时在证书信任设置里关掉并删除描述文件。证书过期后脚本会失效，需重新生成安装。
