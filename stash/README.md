# Stash 家族包（iOS）

## 这是什么

- **文件**：`Stash.yaml` —— Stash 专用完整配置。它不是把 mihomo 通用 YAML 原样搬过来：Stash 的内核是自研的、不是 mihomo，按 Stash 官方 Wiki 的字段集把通用版裁剪过——删掉了 Stash 不认的系统层字段（端口、TUN、嗅探、profile 等），DNS 按 Stash 的写法重写（`default-nameserver` / `nameserver` / `nameserver-policy`，Fake-IP 是 Stash 内置行为、不用写）。分组（含 2026-12-08 新默认口径）、规则、规则集与 mihomo 通用版逐项一致。
- **仓库链接**（两个域名是同一份文件，哪个能打开用哪个）：
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/stash/Stash.yaml`
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/stash/Stash.yaml`
- **有什么用**：
  - 分流：不同网站/App 自动走不同出口（AI 走美国、YouTube 默认跟总开关、国内直连）。
  - 去广告：和 mihomo 家族同一套——ACL4SSR 四件套（UnBan / BanAD / BanProgramAD / BanEasyList）+ 秋风 AWAvenue，以 Stash 认的 `rule-providers`（classical + text/yaml）形式引用，全在。
  - 网速优化：加密 DNS 分流解析在（DoH + 按 geosite 分策略）；Fake-IP 是 Stash 内置的；mihomo 的嗅探、TCP 并发这类字段 Stash 没有对应物，**这一块在 Stash 上落不了**，靠 Stash 自己的网络栈，不假装有。

## 怎么用

### 第一步：把配置里的订阅链接换成你的
`Stash.yaml` 里 `proxy-providers` 的 `sub` 是占位链接（`https://example.com/把这里换成你的订阅链接`）。先把这一行换成你自己的订阅链接再导入。不换的话一个节点都没有。

### 第二步：导入
1. 打开 Stash →「设置」→「配置」→「添加配置」。
2. 选「从 URL 下载」粘贴上面的仓库链接（已换好订阅链接的要用文件导入：先把改好的文件存到手机，再选「从文件导入」）。
3. **在配置列表里点选这份配置，设为当前配置** —— 不点选不生效。
4. 回主页打开开关。

### 第三步：验证生效了
1. 「策略组」里能看到 🤖 AI服务、📺 YouTube 等分组，默认选中与主 README 的默认总表一致。
2. 打开 ChatGPT 能用（走美国组）、YouTube 能播、国内网站直连正常。
3. 开屏广告多的 App 里广告被跳过；或在 Stash 的日志里看到广告域名走了「🛑 广告拦截」。

### 更新
远程规则集 Stash 会按 `interval` 自己更新；配置文件本身有新版时重新导入覆盖。

## 与 mihomo 通用版的出入（如实说明）

| 项目 | 通用版（mihomo） | 本文件（Stash） |
|---|---|---|
| 系统层字段 | 端口/TUN/嗅探/指纹等 | 全部删除（Stash 不认，写了也无效） |
| DNS | mihomo 写法（enhanced-mode 等） | Stash 写法重写，分流策略一致 |
| Fake-IP | 配置里写明 | Stash 内置行为，不用写 |
| 嗅探/TCP 并发 | 有 | **无对应物，落不了** |
| 分组/规则/规则集 | — | 逐项一致，含新默认口径与两条硬规矩 |
| empty-fallback / expected-status | mihomo 有（空组 REJECT、顺位验 204） | **不写**：Stash 官方代理组文档未列这两个字段，空组按官方说明走 DIRECT；写了也未必认，不假装有 |
| 测速调优 | 远区 tolerance=100、自动/地区 interval=7200（120 分钟）、顺位 fallback interval=600（10 分钟）、故障/负载 interval=604800（7 天近乎停测，2026-12-31 站长定） | 同左 |
| pre-matching | mihomo 无此概念 | **未启用**：Stash 5.0+ 的 `pre-matching` 只许目标为 REJECT 类的直达规则提前拒绝；本配置广告规则指向「🛑 广告拦截」组（可手动切 DIRECT 放行），改成 REJECT 直达会废掉这个开关、且提前拒绝不受 UnBan 放行表保护，风险高于收益，故不硬上。想要极致省电且永不放行广告的人，可自行把广告 RULE-SET 改成 `RULE-SET,BanAD,REJECT,pre-matching` 这类写法（改完广告组开关对这条规则不再生效） |

## 常见问题
- **某个组是空的**：先确认订阅链接换成了你自己的、且订阅里确实有那个地区的节点；地区组靠名字识别节点，订阅节点命名太怪时可能识别不到，换个组或手动选节点即可。
- **导入报错**：多半是改订阅链接时把 YAML 格式改坏了（缩进/引号）。只改那一行 URL，其余别动；还不行就重新下载原文件再改。

## 与 FlClash 基准版逐项对账（v3.7 功能清单，默认口径为 2026-12-08 新口径）

基准 = `mihomo/FlClash_override.js` 的完整功能清单，共 20 项。✓ = 有；◐ = 部分有 / 等价形式 / 有差距（差距写在说明里）；✗ = 机制上落不了（原因写明）。不许整块含糊——逐项如下：

| # | 基准项 | 本家族 | 说明 |
|---|---|---|---|
| 1 主组六件 | ✓ | 与通用 YAML 逐组一致 |
| 2 地区组 21+其他两级结构 | ✓ | 逐组一致 |
| 3 属性组 | ✓ | 逐组一致 |
| 4 服务组 18 个 | ✓ | 逐组一致 |
| 5 顺位链 9 条 | ✓ | 逐条一致，链首按新口径 |
| 6 默认口径（2026-12-08 新口径） | ✓ | 已同步 |
| 7 家宽规矩 | ◐ | 同通用 YAML：静态正则剔除，全家宽动态兜底做不到 |
| 8 分流规则 196 条 | ✓ | 逐条一致 |
| 9 去广告 ACL4SSR 四件套 | ✓ | rule-providers 同名同源引用 |
| 10 去广告 秋风 AWAvenue | ✓ | 已引用 |
| 11 内置广告分类 + 广告双组可切换 | ✓ | 规则同 YAML，广告组可改选放行 |
| 12 DNS 加密+分流解析 | ◐ | 按 Stash 写法重写：nameserver + nameserver-policy 分流解析在；没有 respect-rules 对应项，default-nameserver 为 Stash 形式 |
| 13 fake-ip + 兼容名单 | ◐ | fake-ip 是 Stash 内建行为（不用写、关不掉）；兼容名单没有字段可写，落不了 |
| 14 嗅探 | ✗ | Stash 没有 sniffer 字段（其内核不开放此配置） |
| 15 TCP 并发 + unified-delay + 客户端指纹 | ✗ | Stash 没有这三个对应字段 |
| 16 profile 持久化 | ◐ | 分组选择由 Stash 自己记住；profile 字段没有 |
| 17 测速节奏 | ◐ | 间隔/容差/超时随组定义带入；lazy 没有 Stash 对应字段 |
| 18 订阅信息条目过滤 | ◐ | 同通用 YAML：信息条目落「🌍 其他」组 |
| 19 链式前置组保留 | ✗ | 同通用 YAML：静态配置无此机制 |
| 20 兜底口径（国内直连、未被接住的国外走 🚀 节点选择） | ✓ | 同 mihomo YAML：MATCH → 🐟 漏网之鱼、默认首位 = 🚀 节点选择 |
