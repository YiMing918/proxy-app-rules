# FlClash 净化模块

FlClash 从 **0.9.6（2026-12-15，换 Concord 内核）**起原生支持 MITM 模块，Surge/Loon/Quantumult X/Stash 格式模块直接导入（官方站 concord-net.github.io/FlClash 明写）。0.9.5 及更早是 mihomo 内核、没有模块功能，先更新到 0.9.7 或更新。

## 链接（cdn 永久）

- 738 款默认版（默认装这个，已装刷新即升级）：https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/flclash/YM-AdClean.sgmodule
- 扩展包约 730 款（与上面 738 默认版同内容、同一文件两条链接，装一条即可，不要叠加）：https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/flclash/YM-AdClean-Extended.sgmodule
- 核心 176 款可选版（MITM 域名少、更省电误杀少，想轻量装这个，与 738 二选一不要叠加）：https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/flclash/YM-AdClean-Core176.sgmodule

## 怎么装

1. 先启动 FlClash 代理（加/改模块需要内核运行中）。
2. 工具 → MITM → 模块 → 添加/导入 → 粘贴上面链接 → 保存启用。含脚本的模块会弹风险确认，确认后启用。
3. 工具 → MITM → 证书 → 生成 CA → 按提示安装并信任。**不装不信任证书，脚本类去广告一条都不生效**，只剩规则层拦域名。
4. 冷启动 Bilibili/知乎看开屏和信息流广告还在不在，判断生效。

## 安卓大实话

安卓 7 起多数 App 默认不信任用户安装的 CA。未 Root 的安卓上，脚本净化可能对很多 App 不生效，个别 App 还会连不上；桌面端（Windows/Mac/Linux）装好信任基本可用。安卓想真净化要 Root 把 CA 写进系统证书库（风险自担），或者只用分流配置里的规则层去广告。真机逐 App 未验。

分流配置在第一片：mihomo/FlClash_override.js 覆写脚本，两片都装才完整。
