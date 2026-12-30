# Surfboard 家族包（安卓）

## 这是什么

- **文件**：`Surfboard.conf` —— Surfboard 专用完整配置（2026-12-15 新增，此前与 Surge 共用一份）。
  由 `scripts/gen_surfboard.py` 从 `surge/Surge.conf` 机械生成，勿手改：
  分组、默认线路、顺位链、地区识别、规则顺序、兜底与 Surge 家族逐组一致（63 组，Surge 64 组差订阅入口组）。
- **仓库链接**（两个域名是同一份文件，哪个能打开用哪个）：
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/surfboard/Surfboard.conf`
  - `https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/surfboard/Surfboard.conf`
- **有什么用**：分流（AI 走美国、YouTube 默认跟 🚀 节点选择、国内直连）+ 域名去广告，不用装证书。

## 与 Surge 版的差别（为什么要单独一份）

按 Surfboard 官方语法（Profile Syntax Reference，2026-12-15 核对）适配，只有这几处：

| 项目 | Surge 版 | 本文件（Surfboard） |
|---|---|---|
| 测速 URL | `https://www.gstatic.com/generate_204` | `http://www.gstatic.com/generate_204`（Surfboard 要求测速 URL 必须 http，https 不合规） |
| 地区组取成员 | `policy-regex-filter` 过滤全部节点 | 补 `include-all-proxies=true` 再过滤（不补 filter 过滤不到成员、组会空） |
| 负载均衡参数 | url/interval/timeout | 只留 `persistent=true`（Surfboard 的 load-balance 只有这个参数） |
| 本地网段直连 | `RULE-SET,LAN,DIRECT` | 四条 `IP-CIDR,…,DIRECT,no-resolve`（Surfboard 不支持 RULE-SET,LAN） |
| [MITM] 段 | 有（空的） | 整段删除（Surfboard 不认该段，安卓证书限制下也用不了） |
| [General] 键 | 含 `exclude-simple-hostnames` | 删除（不在 Surfboard 官方键表里） |

Surfboard 不支持模块/脚本，所以没有 Surge 那种改内容的模块层；去广告靠本配置的域名规则，
这点与 Surge 版不用证书时的效果一致，不假装有。

## 怎么用

1. 在 Surfboard 里先添加你自己的节点订阅（配置里不含节点）。
2. 导入本配置：用上面的仓库链接从 URL 导入，或先把文件存到手机再从文件导入。
3. **在配置列表里选中这份配置** —— 不选中不生效。
4. 打开开关验证：策略组里能看到 🤖 AI服务（默认 🇺🇸 美国）、📺 YouTube（默认 🚀 节点选择）等分组，
   节点能测出延迟、国内网站直连正常。

## 更新

远程规则集 Surfboard 会自己定期更新；配置文件本身有新版时对这份配置点一次更新重新拉取。
本文件由每日自动同步同轮机械重生成（钉版跟上游），不用手动维护。

## 常见问题

- **地区组是空的**：先确认订阅已添加且节点名带地区信息（香港/🇭🇰/HK 都认）；
  节点名不带地区信息的去「👋 手动选择」直接挑。
- **某个网站打不开**：「🛑 广告拦截」组临时改 DIRECT，能打开就是被误拦。
- **真机未验**：本专用版按官方语法生成并通过结构对账（与 Surge 逐组一致），
  Surfboard 真机导入效果待站长手机实测，未验前不算验收通过。
