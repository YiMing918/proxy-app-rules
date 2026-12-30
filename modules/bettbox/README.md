# Bettbox 去广告说明（没有插件模块，如实写）

查官网结论（2026-12-30）：Bettbox 最新版 1.20.6（2026-12-24，appshubcc/Bettbox）跑 mihomo 内核，官方功能只有外置 JavaScript **覆写脚本**（改配置、联动图形开关），**没有 MITM/HTTPS 解密、没有 Surge/Loon 式插件模块口子**。所以逐 App 脚本净化（去开屏、改信息流）在 Bettbox 上做不出来，不是没人写，是软件不给口子，别往里塞来路不明的 .sgmodule/.plugin，塞了也不认。

## Bettbox 能做的去广告（已经在分流里）

用第一片 Bettbox 专用覆写脚本，里面带秋风等去广告规则集，域名级拦广告：

https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/Bettbox_override.js

导入：Bettbox → 自用分流/覆写 → 从 URL 导入粘贴，套现有订阅不用换。

## 想要逐 App 净化怎么办

- 安卓/桌面换 **FlClash 0.9.6+**（Concord 内核原生吃模块），装 modules/flclash/ 的净化模块；安卓未 Root 证书限制见该目录 README。
- iPhone 用小火箭/Loon/圈X/Surge/Stash/Egern/Clash 蓝猫，模块链接在仓库 README 第二片。
