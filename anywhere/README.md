# Anywhere（降级覆盖）

Anywhere 没有策略组、自动测速、顺位兜底、地区正则分组，所以这家只能降级覆盖：规则集齐全，节点指派要你在 App 里逐集手动选。基本模式靠指派表保住：国内直连、AI 走美国、顺位不含港台。真机未验。

## 导入

模块版（推荐，一次导入全部业务集）：
`https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/anywhere/YM-Anywhere.amod`
深链：`anywhere://add-module?link=https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/anywhere/YM-Anywhere.amod`

逐集版在 `rulesets/*.arrs`，深链 `anywhere://add-rule-set?link=<.arrs链接>` 一次订一集。

## 导入后必做三步

1. 模式选 Routed（关 Global），Country Bypass 选中国。
2. 内置服务集保持 Default，别给它们指派动作（会压过本模块）。
3. 按下表逐集指派节点（选该地区的节点；死了按顺位顺序换下一个地区，港台不进顺位）：

| 规则集 | 指派地区 | 顺位（手动换） |
|---|---|---|
| ai / payment / crypto / github | 美国 | 美国→新加坡→日本→其余（无港台） |
| streaming / social / games | 日本 | 日本→新加坡→美国→其余（无港台） |
| google（在 remote 集）/ fcm / telegram / speedtest | 新加坡 | 新加坡→日本→美国→其余（无港台） |
| proxy / remote | 新加坡（漏网兜底） | 同上 |
| direct / apple | DIRECT（导入已种） | — |

默认节点选新加坡（未命中规则走它，对应漏网之鱼顺位首位）。

## 如实说明

- 本地内联规则版：远程大表（cn 21万行等）装不进模块上限，国内直连靠 Country Bypass + direct 集，广告靠内置 Purify/ADBlock。
- 无自动测速/顺位，节点失效要手动改指派；自动化低于其余家族。
- 集名稳定，订阅刷新保留指派；改名会丢指派，所以别改集名。
- 生成：`scripts/gen_anywhere.py` 由小火箭配置转换，`scripts/check_anywhere.py` 校验。真机导入/指派/Country Bypass 效果未验。
