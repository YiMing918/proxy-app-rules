# Egern 净化模块

Egern 原生支持 Surge 格式模块（.sgmodule）和 MITM 脚本重写。

## 链接（cdn 永久）

- 738 款默认版（默认装这个，已装刷新即升级）：https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/egern/YM-AdClean.sgmodule
- 扩展包约 730 款（可选，与核心二选一或叠加）：https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/egern/YM-AdClean-Extended.sgmodule

## 怎么装

1. Egern → 模块 → 右上角＋ → 粘贴上面链接导入 → 启用。
2. 设置 → MitM → 生成 Egern 自己的 CA → 安装描述文件 → 系统设置 → 通用 → 关于本机 → 证书信任设置，打开完全信任。别拿 Surge 等别的 App 的证书凑，MitM 会静默失效。
3. 冷启动 Bilibili/知乎看开屏和信息流广告判断生效。真机逐 App 未验。

分流配置在第一片：egern/Egern.yaml，两片都装才完整。
