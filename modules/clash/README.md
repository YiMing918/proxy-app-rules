# Clash（蓝猫）净化模块

Clash（ProjectClash，iOS/iPad/Mac 免费）支持直接安装 Surge 格式模块（官方兼容性文档核实：规则/重写/本地映射/脚本/MITM hostname 均可，[Proxy]/[Proxy Group] 段会跳过——本模块没有这两段）。

## 链接
https://testingcf.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/modules/clash/YM-AdClean.sgmodule
备用：把 testingcf 换成 cdn 或 gcore，同一份文件。

## 装法
1. 首页点左上角配置名进「配置中心」→「模块」→「添加模块」→ 粘贴上面链接 → 添加（默认开启）。
2. 证书：模块页点「安装证书」，到系统设置→通用→VPN与设备管理装 Clash Module Certificate，再到设置→通用→关于本机→证书信任设置打开完全信任。不装证书只有规则层去广告，脚本净化不生效。
3. 主配置分流用 mihomo/FlClash_override.js 覆写脚本套现有订阅（配置页→覆写脚本选它），或整份 mihomo 通用 YAML 换订阅导入。

## 内容
176 个 App + 广告联盟，与 Surge 版同源同条目（Rule 974/URL Rewrite 245/Body Rewrite 30/Map Local 370/Script 205/Header Rewrite 32/MITM 467）。原作者与合规取舍见模块文件头。真机逐 App 净化效果待验；模块详情「已跳过」里若有条目，截图反馈。
