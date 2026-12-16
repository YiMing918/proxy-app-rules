# OpenClash 家族包（OpenWrt 软路由）

## 这是什么

OpenClash 的内核就是 mihomo，所以有两条路，**推荐第一条**：

- **路线一（推荐，覆写模块）**：`openclash/openclash-rules-module.yaml` —— 叠加到你现有订阅上，不用换订阅链接（OpenClash 没有 FlClash 那种 JS 覆写，覆写模块就是它的等价路线）。给「已经在用自己订阅、不想换整份配置，只想叠加本仓的分组+规则」的用户。它是 OpenClash 覆写模块的 `[YAML]` 段：用 `+proxy-groups` / `+rule-providers` / `+rules` 把 83 个分组、5 个规则集、54 条规则合并进你现有的订阅配置里（分组用 `include-all` 收节点，不挑订阅）。
- **路线二（备选，整份配置 ⚠️需换订阅）**：整份 `mihomo/mihomo-universal.yaml` 当配置导入，先把里面订阅链接换成你的（或用填空生成页生成）。和电脑/手机上的 mihomo 家族同一份文件，已用官方 mihomo 内核校验通过。

- **仓库链接**（两个域名是同一份文件，哪个能打开用哪个）：
  - 通用版：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/mihomo/mihomo-universal.yaml`（备用域名把 `cdn` 换成 `gcore`）
  - 模块版：`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/openclash/openclash-rules-module.yaml`（备用域名把 `cdn` 换成 `gcore`）

- **去广告 / 网速优化**：两条路都是 mihomo 家族同一套——ACL4SSR 四件套 + 秋风去广告规则集、加密 DNS 分流、fake-ip、嗅探、TCP 并发，全在。注意 LuCI「覆写设置」里勾的 DNS/端口/TUN 会在启动时盖掉配置里的同名字段，以 LuCI 为准，别两边打架。

## 怎么用

### 路线二：整份配置（备选，⚠️需换订阅）
1. 电脑上先把 `mihomo-universal.yaml` 里 `proxy-providers` 的订阅链接换成你自己的。
2. 路由器后台进 OpenClash →「配置管理」→ 上传这份 YAML → **在配置列表里点「启用」** —— 不启用不生效。
3. 「运行状态」显示运行中后，全家设备自动走分流。
4. 注意：OpenClash 自带的覆写/规则设置不要再叠加，避免和这份配置打架。

### 路线一：覆写模块（推荐，叠加到现有订阅上）
1. 把 `openclash-rules-module.yaml` 放进 OpenClash 的覆写模块目录（或在覆写模块编辑里把 `[YAML]` 段内容粘进去）。**千万别把这段 YAML 粘进 `openclash_custom_overwrite.sh`**——那个文件是当 Shell 脚本执行的，粘了必坏（官方讨论区特别提醒过）。
2. 在 LuCI 里给你的订阅配置选用这个覆写模块，重启 OpenClash。
3. 验证：打开 OpenClash 的运行配置/面板，能看到 🤖 AI服务 等分组且里面有你的节点，就是合并成功了。

### 验证生效了
1. 家里任意设备打开 ChatGPT 能用（走美国组）、YouTube 能播、国内网站直连正常。
2. 开屏广告多的 App 里广告被跳过。

## 出入与坑（如实说明）
- **Emoji 组名风险**：官方讨论区提醒，带中文/Emoji 的策略组名经覆写模块处理时，在个别环境会被编码损坏。路线一遇到分组名乱码或合并失败，改走路线二（整份配置已实测校验，不受影响）。
- **LuCI 接管项**：DNS、端口、TUN 等在 LuCI 覆写设置里勾了的，以 LuCI 为准，配置文件里写同名字段可能被盖掉。
- **JS 覆写脚本用不了**：OpenClash 没有 FlClash 那种 `main(config)` 的 JS 覆写，它的覆写就是上面这套 YAML 模块 / Shell+Ruby，别把 `FlClash_override.js` 往它这儿导。

## 与 FlClash 基准版逐项对账（v3.7 功能清单，默认口径为 2026-12-08 新口径）

基准 = `mihomo/FlClash_override.js` 的完整功能清单，共 20 项。✓ = 有；◐ = 部分有 / 等价形式 / 有差距（差距写在说明里）；✗ = 机制上落不了（原因写明）。不许整块含糊——逐项如下：

| # | 基准项 | 本家族 | 说明 |
|---|---|---|---|
| 1 主组六件 | ✓ | 两条路线都有（内容同 mihomo YAML） |
| 2 地区组 21+其他两级结构 | ✓ | 同 YAML |
| 3 属性组 | ✓ | 同 YAML |
| 4 服务组 18 个 | ✓ | 同 YAML |
| 5 顺位链 9 条 | ✓ | 同 YAML |
| 6 默认口径（2026-12-08 新口径） | ✓ | 已同步 |
| 7 家宽规矩 | ◐ | 同 YAML：静态剔除，全家宽动态兜底做不到 |
| 8 分流规则 196 条 | ✓ | 同 YAML |
| 9 去广告 ACL4SSR 四件套 | ✓ | 同 YAML 的 rule-providers |
| 10 去广告 秋风 AWAvenue | ✓ | 同 YAML |
| 11 内置广告分类 + 广告双组可切换 | ✓ | 同 YAML |
| 12 DNS 加密+分流解析 | ◐ | 路线二（整份 YAML）✓ 全有；路线一（覆写模块）✗——模块只带分组/规则集/规则，DNS 归底层订阅配置与 LuCI 覆写设置管，模块里写不了 |
| 13 fake-ip + 兼容名单 | ◐ | 路线二 ✓；路线一 ✗（同第 12 项，归底层配置） |
| 14 嗅探 | ◐ | 路线二 ✓；路线一 ✗（归底层配置） |
| 15 TCP 并发 + unified-delay + 客户端指纹 | ◐ | 路线二 ✓；路线一 ✗（归底层配置） |
| 16 profile 持久化 | ◐ | 路线二 ✓；路线一 ✗（归底层配置） |
| 17 测速节奏 | ✓ | 分组参数（地址/间隔/容差/lazy）随组定义带入，两条路线都在 |
| 18 订阅信息条目过滤 | ◐ | 同 YAML：信息条目落「🌍 其他」组 |
| 19 链式前置组保留 | ✗ | 静态配置/模块都没有这个机制 |
| 20 兜底口径（国内直连、未被接住的国外走 🚀 节点选择） | ✓ | 同 mihomo YAML（两条路线的漏网之鱼默认都是 🚀 节点选择） |
