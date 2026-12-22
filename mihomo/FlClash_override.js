// FlClash 覆写脚本 - qi 全功能版 v3.9 (省额度版, 基于 v3.7 改)
// v3.9: 只改兜底口径一处 (站长 2026-12-08 追加): 「🐟 漏网之鱼」组默认改压
//       「🚀 节点选择」打头——没被任何规则接住的国外流量一律走总开关,
//       不再默认落到「♻️ 自动选择」。国内段 (GEOSITE/GEOIP CN) 仍直连。
//       分组构成、其余默认、规则、DNS、测速节奏与 v3.8 完全一致。
// v3.8: 只改各服务组的默认指向(站长 2026-12-08 定, 全家族同步): AI 主用/顺位都=美国;
//       YouTube/流媒体/社交 主用=🚀 节点选择、顺位头=日本; Google/Telegram/游戏
//       主用与顺位头都=🚀 节点选择; GitHub/测速 默认=🚀 节点选择; 支付/加密货币
//       默认=美国。分组构成、规则、DNS、测速节奏与 v3.7 完全一致; 默认只是
//       预置选择, 用户在客户端改选后以用户选择为准, 不锁死。
// v3.7: 只修地区识别的一个老毛病, 分组/规则/DNS/测速节奏与 v3.6 完全一致。
//       三字母机场代码(FRA/HKG/SFO 等)以前是裸子串匹配: "San Francisco"
//       开头的 FRA 会把它撞进德国组, 又进不了美国组和"其他"组。全家族
//       (mihomo YAML/Surge/Loon/QuantumultX/Shadowrocket 同步)给三字母
//       代码统一加上与两字母代码同款的边界 (^|[^A-Za-z0-9])CODE([^A-Za-z]|$);
//       美国组补 San Francisco/旧金山/迈阿密/亚特兰大/华盛顿, 印度补
//       Delhi, 越南补 Hanoi, 日本补 Fukuoka——这几个城市名以前靠代码
//       子串命中, 加边界后改靠城市名命中, 不回退。
// v3.6: 只改测速的两处毛病, 分组/规则/DNS/测速节奏与 v3.5 完全一致。
//       ①测速地址 cp.cloudflare.com -> www.gstatic.com/generate_204:
//         同一订阅在 v2rayNG 里大半节点能测出延迟, 在 FlClash 里却全超时
//         但实际能用——原测速地址经很多节点根本测不通, 误判成节点全死。
//       ②测速超时 3000 -> 5000 毫秒: 节点一多批量测速时 3 秒太紧,
//         好节点也被挤成超时。改完重新测速, 延迟数字才作数。
// v3.5: 落实两条硬规矩。①顺位兜底链: 带地区默认的精细分流组(AI/YouTube/Google/
//       Telegram/流媒体/游戏/社交/支付/加密货币)第一位改走「·顺位」故障转移链——
//       默认地区没节点时自动顺位落到下一个地区, 链尾压「♻️ 自动选择」, 组永不为空;
//       链只是默认、不是锁: 每个组里仍列全所有地区与分组, 随时可手动改选任何地区/节点。
//       ②家宽只许手动: 名字带家宽/住宅的节点从全部自动组剔除(自动选择/故障转移/
//       负载均衡/各地区自动组/低倍率与优选IP的自动组), 地区手动组里也不再直接列
//       家宽节点; 家宽只在「🏠 家宽节点」组和「👋 手动选择」里手动选。全部节点
//       都是家宽时, 自动组成员改压「🏠 家宽节点」组(订阅里没家宽才退「👋 手动选择」),
//       绝不以 DIRECT 作默认出口, 保证配置不因空组被内核拒绝加载。
//       其余(各组默认地区/测速节奏/规则/DNS/dialer-proxy 处理)与 v3.4 完全一致。
// v3.4: 每个精细分流组的第一位(默认选择)按全网主流推荐地区预置好, 用户需要时自己改:
//       AI=美国(机主指定) / YouTube=香港 / Google=香港 / FCM=故障转移(固定不跳)
//       Telegram=新加坡 / 流媒体=新加坡 / 游戏=日本 / 社交媒体=新加坡
//       支付=美国 / 加密货币=新加坡 / 测速=直连; 另新增「⭐ 优选IP」组:
//       名字里带"优选IP"的节点单独成组(自带自动测速), 各分流组里都能选到它。
//       其余(分组构成/规则/DNS/测速节奏)与 v3.3 完全一致。
// v3.3: 分流规则/分组/节点与 v3.2 完全一致, 只改测速节奏省 Cloudflare 额度:
//       所有自动组间隔 180 秒 -> 600 秒, 并打开懒测 (lazy: true, 只测正在用的组);
//       v3.2 的全主动测速一天能打近 20 万次连接, 会烧光自建节点账号 10 万次/天的免费额度。
// v3.2: 用户不介意费电/费流量, 测速改全主动: 所有自动组每 180 秒测一轮且不懒测,
//       全局自动选择容差 80->50, 选优更跟手; 故障转移/负载均衡同步改 180 秒主动检测。
// v3.1 修复: 保留被节点 dialer-proxy 引用的原始分组(如 ⚡ CF前置 链式前置组),
//           否则家宽等链式节点找不到前置, 内核校验失败导致整个配置无法启动。
// 参考全网主流方案(MyClash / HiClash / ACL4SSR / MetaCubeX)整合:
// 地区分组(通用识别, 换任何订阅可用) + 每地区自动选择 + 故障转移 + 负载均衡
// + 倍率分组(低倍率/高倍率) + 家宽单独成组(只许手动, 自动组全剔除) + 精细分流组
// + 四层去广告(ACL4SSR BanAD/BanProgramAD/BanEasyList + 内置广告分类, 带 UnBan 防误杀)
// + fake-ip 兼容名单(游戏联机/语音通话/时间同步不被假IP弄坏)
// + 冷启动优化(记住选择和 fake-ip 映射) + DNS 分流防污染
// 注意: url-test 测的是响应延迟不是下载带宽, 已做容差优化防乱跳; 真实网速偶尔手测确认。

// 2026-12-15 分组调优：远区地区自动 tolerance 50→100（印/澳/美/加/英/德/法/荷/俄/土/巴西/其他），
// 🛡️ 故障转移 interval 600→300、max-failed-times 3→2，顺位 fallback 补 expected-status: 204；
// 其余 interval=2100、generate_204、consistent-hashing、默认分组与兜底全不动。
function main(config) {
  if (!config || !Array.isArray(config.proxies) || config.proxies.length === 0) {
    return config;
  }

  var allNames = config.proxies.map(function (p) { return p && p.name; }).filter(Boolean);

  // 只过滤明显不是节点的信息条目, 其余全保留(包括家宽/住宅)
  var excludeRe = /(剩余流量|流量剩余|距离下次重置|下次重置|流量重置|重置时间|到期|过期|有效期|官网|官方网站|请更新订阅|更新订阅|订阅信息|账户信息|套餐[:：]|续费|倍率提示|剩余天数|剩余[:：]|已用流量|总流量|余额[:：]|expire|remaining traffic|traffic reset|subscription info)/i;
  var usable = allNames.filter(function (n) { return !excludeRe.test(n); });
  var pool = usable.length > 0 ? usable : allNames;

  // ---------- v3.5 规矩二: 家宽/住宅只许手动 ----------
  // autoPool 是剔除家宽后的池子: 一切自动组(自动选择/故障转移/负载均衡/
  // 各地区自动组/倍率与优选IP的自动组)只准用它; 家宽节点只进
  // 「🏠 家宽节点」和「👋 手动选择」两个纯手动组。
  var homeRe = /(家宽|住宅|家庭宽带|家用宽带|家庭网络|residential|home broadband|home ip)/i;
  function isHome(n) { return homeRe.test(n); }
  var autoPool = pool.filter(function (n) { return !isHome(n); });
  // 全部节点都是家宽时 autoPool 为空: 自动组成员改压「🏠 家宽节点」组
  // (全家宽订阅正是站长的真实场景; 若订阅里连家宽节点也没有, 才退
  // 「👋 手动选择」)。绝不以 DIRECT 作默认出口: mihomo 里 DIRECT 不是
  // inert 占位, 而是真的会承载流量的出口, 支付/加密货币等敏感流量会
  // 从真实 IP 直连目标站点。家宽组是纯手动 select 组, 经它出流量仍由
  // 用户在该组里手动选节点, 只是不再让自动链静默直连。
  // 注: autoMembers 只定自动组(AUTO/故障转移/负载均衡)与 13 条顺位链的
  // 链尾; 家宽组本身在下面由 homeNodes 生成, 全家宽时一定存在。
  // 2026-12-22: 全局自动组排除香港台湾(假低延迟/TikTok封港/电报落兜底);
  // 地区组与手动选择仍保留港台, autoPool 本身不动
  var hkTwRe = /(🇭🇰|香港|港线|Hong ?Kong|(^|[^A-Za-z0-9])HKG([^A-Za-z]|$)|(^|[^A-Za-z0-9])HKCN([^A-Za-z]|$)|🇹🇼|台湾|臺灣|台北|臺北|台中|高雄|新北|桃园|Taiwan|Taichung|(^|[^A-Za-z0-9])TPE([^A-Za-z]|$)|(^|[^A-Za-z0-9])KHH([^A-Za-z]|$)|(^|[^A-Za-z0-9])RMQ([^A-Za-z]|$)|(^|[^A-Za-z0-9])TSA([^A-Za-z]|$)|(^|[^A-Za-z0-9])TWCN([^A-Za-z]|$)|(^|[^A-Za-z0-9])HK([^A-Za-z]|$)|(^|[^A-Za-z0-9])TW([^A-Za-z]|$))/i;
  var globalAutoPool = autoPool.filter(function (n) { return !hkTwRe.test(n); });
  var autoMembers = globalAutoPool.length > 0 ? globalAutoPool : (pool.some(isHome) ? ["🏠 家宽节点"] : ["👋 手动选择"]);

  var TEST_URL = "https://www.gstatic.com/generate_204";
  function autoGroup(name, members, tolerance) {
    return {
      name: name, type: "url-test", proxies: members,
      url: TEST_URL, interval: 2100, tolerance: tolerance || 50,
      lazy: true, timeout: 5000, "max-failed-times": 3
    };
  }

  // ---------- 地区分组(通用识别: 国旗/中文/英文/城市/机场代码/缩写) ----------
  var regions = [
    { label: "🇭🇰 香港",   re: /(🇭🇰|(^|[^A-Za-z0-9])HKG([^A-Za-z]|$)|香港|港线|(^|[^A-Za-z0-9])HKCN([^A-Za-z]|$)|港线|(^|[^A-Za-z0-9])HKCN([^A-Za-z]|$)|Hong\s?Kong|(^|[^A-Za-z0-9])HK([^A-Za-z]|$))/i },
    { label: "🇹🇼 台湾",   re: /(🇹🇼|(^|[^A-Za-z0-9])TPE([^A-Za-z]|$)|(^|[^A-Za-z0-9])KHH([^A-Za-z]|$)|(^|[^A-Za-z0-9])RMQ([^A-Za-z]|$)|(^|[^A-Za-z0-9])TSA([^A-Za-z]|$)|(^|[^A-Za-z0-9])Taichung([^A-Za-z]|$)|台中|台湾|(^|[^A-Za-z0-9])TWCN([^A-Za-z]|$)|(^|[^A-Za-z0-9])TWCN([^A-Za-z]|$)|臺灣|台北|臺北|高雄|新北|桃园|(^|[^A-Za-z])Taiwan([^A-Za-z]|$)|(^|[^A-Za-z0-9])TW([^A-Za-z]|$))/i },
    { label: "🇯🇵 日本",   re: /(🇯🇵|(^|[^A-Za-z0-9])NRT([^A-Za-z]|$)|(^|[^A-Za-z0-9])HND([^A-Za-z]|$)|(^|[^A-Za-z0-9])KIX([^A-Za-z]|$)|(^|[^A-Za-z0-9])NGO([^A-Za-z]|$)|(^|[^A-Za-z0-9])FUK([^A-Za-z]|$)|(^|[^A-Za-z0-9])CTS([^A-Za-z]|$)|(^|[^A-Za-z0-9])OKA([^A-Za-z]|$)|(^|[^A-Za-z0-9])SDJ([^A-Za-z]|$)|(^|[^A-Za-z0-9])Sapporo([^A-Za-z]|$)|(^|[^A-Za-z0-9])Okinawa([^A-Za-z]|$)|(^|[^A-Za-z0-9])Sendai([^A-Za-z]|$)|札幌|冲绳|仙台|日本|(^|[^A-Za-z0-9])JPCN([^A-Za-z]|$)|(^|[^A-Za-z0-9])JPCN([^A-Za-z]|$)|东京|東京|大阪|名古屋|福冈|(^|[^A-Za-z0-9])Japan([^A-Za-z]|$)|(^|[^A-Za-z0-9])Tokyo([^A-Za-z]|$)|(^|[^A-Za-z0-9])Osaka([^A-Za-z]|$)|(^|[^A-Za-z0-9])Fukuoka([^A-Za-z]|$)|(^|[^A-Za-z])Nagoya([^A-Za-z]|$)|(^|[^A-Za-z0-9])Nagoya([^A-Za-z]|$)|(^|[^A-Za-z0-9])JP([^A-Za-z]|$))/i },
    { label: "🇰🇷 韩国",   re: /(🇰🇷|(^|[^A-Za-z0-9])ICN([^A-Za-z]|$)|(^|[^A-Za-z0-9])GMP([^A-Za-z]|$)|(^|[^A-Za-z0-9])PUS([^A-Za-z]|$)|(^|[^A-Za-z0-9])CJU([^A-Za-z]|$)|(^|[^A-Za-z0-9])Busan([^A-Za-z]|$)|(^|[^A-Za-z0-9])Jeju([^A-Za-z]|$)|济州|韩国|(^|[^A-Za-z0-9])KRCN([^A-Za-z]|$)|(^|[^A-Za-z0-9])KRCN([^A-Za-z]|$)|韓國|首尔|首爾|釜山|(^|[^A-Za-z0-9])Korea([^A-Za-z]|$)|(^|[^A-Za-z0-9])Seoul([^A-Za-z]|$)|(^|[^A-Za-z0-9])KR([^A-Za-z]|$))/i },
    { label: "🇸🇬 新加坡", re: /(🇸🇬|(^|[^A-Za-z0-9])SIN([^A-Za-z]|$)|新加坡|(^|[^A-Za-z0-9])SGCN([^A-Za-z]|$)|(^|[^A-Za-z0-9])SGCN([^A-Za-z]|$)|狮城|獅城|(^|[^A-Za-z0-9])Singapore([^A-Za-z]|$)|(^|[^A-Za-z0-9])SG([^A-Za-z]|$))/i },
    { label: "🇲🇾 马来西亚", re: /(🇲🇾|(^|[^A-Za-z0-9])KUL([^A-Za-z]|$)|(^|[^A-Za-z0-9])PEN([^A-Za-z]|$)|(^|[^A-Za-z0-9])JHB([^A-Za-z]|$)|(^|[^A-Za-z0-9])BKI([^A-Za-z]|$)|(^|[^A-Za-z0-9])Penang([^A-Za-z]|$)|Johor\s?Bahru|槟城|新山|马来西亚|大马|大马|馬來西亞|吉隆坡|(^|[^A-Za-z0-9])Malaysia([^A-Za-z]|$)|Kuala\s?Lumpur|(^|[^A-Za-z0-9])MY([^A-Za-z]|$))/i },
    { label: "🇹🇭 泰国",   re: /(🇹🇭|(^|[^A-Za-z0-9])BKK([^A-Za-z]|$)|(^|[^A-Za-z0-9])DMK([^A-Za-z]|$)|(^|[^A-Za-z0-9])CNX([^A-Za-z]|$)|(^|[^A-Za-z0-9])HKT([^A-Za-z]|$)|Chiang\s?Mai|(^|[^A-Za-z])Phuket([^A-Za-z]|$)|清迈|普吉|泰国|泰國|曼谷|(^|[^A-Za-z0-9])Thailand([^A-Za-z]|$)|(^|[^A-Za-z0-9])Bangkok([^A-Za-z]|$)|(^|[^A-Za-z0-9])TH([^A-Za-z]|$))/i },
    { label: "🇻🇳 越南",   re: /(🇻🇳|(^|[^A-Za-z0-9])SGN([^A-Za-z]|$)|(^|[^A-Za-z0-9])HAN([^A-Za-z]|$)|(^|[^A-Za-z0-9])DAD([^A-Za-z]|$)|(^|[^A-Za-z0-9])CXR([^A-Za-z]|$)|Da\s?Nang|岘港|越南|胡志明|河内|河內|(^|[^A-Za-z0-9])Vietnam([^A-Za-z]|$)|(^|[^A-Za-z0-9])Hanoi([^A-Za-z]|$)|(^|[^A-Za-z0-9])VN([^A-Za-z]|$))/i },
    { label: "🇮🇩 印尼",   re: /(🇮🇩|(^|[^A-Za-z0-9])CGK([^A-Za-z]|$)|(^|[^A-Za-z0-9])DPS([^A-Za-z]|$)|(^|[^A-Za-z0-9])Bali([^A-Za-z]|$)|巴厘岛|印尼|印度尼西亚|雅加达|(^|[^A-Za-z0-9])Indonesia([^A-Za-z]|$)|(^|[^A-Za-z0-9])Jakarta([^A-Za-z]|$)|(^|[^A-Za-z0-9])ID([^A-Za-z]|$))/i },
    { label: "🇵🇭 菲律宾", re: /(🇵🇭|(^|[^A-Za-z0-9])MNL([^A-Za-z]|$)|(^|[^A-Za-z0-9])CEB([^A-Za-z]|$)|(^|[^A-Za-z0-9])CRK([^A-Za-z]|$)|(^|[^A-Za-z0-9])Cebu([^A-Za-z]|$)|宿务|菲律宾|菲律賓|马尼拉|(^|[^A-Za-z0-9])Philippines([^A-Za-z]|$)|(^|[^A-Za-z0-9])Manila([^A-Za-z]|$)|(^|[^A-Za-z0-9])PH([^A-Za-z]|$))/i },
    { label: "🇮🇳 印度",   re: /(🇮🇳|(^|[^A-Za-z0-9])DEL([^A-Za-z]|$)|(^|[^A-Za-z0-9])BOM([^A-Za-z]|$)|(^|[^A-Za-z0-9])BLR([^A-Za-z]|$)|(^|[^A-Za-z0-9])HYD([^A-Za-z]|$)|(^|[^A-Za-z0-9])MAA([^A-Za-z]|$)|(^|[^A-Za-z0-9])CCU([^A-Za-z]|$)|(^|[^A-Za-z0-9])Bangalore([^A-Za-z]|$)|(^|[^A-Za-z0-9])Bengaluru([^A-Za-z]|$)|(^|[^A-Za-z0-9])Hyderabad([^A-Za-z]|$)|(^|[^A-Za-z0-9])Chennai([^A-Za-z]|$)|(^|[^A-Za-z0-9])Kolkata([^A-Za-z]|$)|班加罗尔|海得拉巴|金奈|加尔各答|印度(?!尼西亚)|孟买|孟買|德里|(^|[^A-Za-z0-9])India([^A-Za-z]|$)|(^|[^A-Za-z0-9])Delhi([^A-Za-z]|$)|(^|[^A-Za-z0-9])Mumbai([^A-Za-z]|$)|(^|[^A-Za-z0-9])IN([^A-Za-z]|$))/i },
    { label: "🇦🇺 澳大利亚", re: /(🇦🇺|(^|[^A-Za-z0-9])SYD([^A-Za-z]|$)|(^|[^A-Za-z0-9])MEL([^A-Za-z]|$)|(^|[^A-Za-z0-9])BNE([^A-Za-z]|$)|(^|[^A-Za-z0-9])PER([^A-Za-z]|$)|(^|[^A-Za-z0-9])ADL([^A-Za-z]|$)|(^|[^A-Za-z0-9])CBR([^A-Za-z]|$)|(^|[^A-Za-z0-9])Perth([^A-Za-z]|$)|(^|[^A-Za-z0-9])Adelaide([^A-Za-z]|$)|(^|[^A-Za-z0-9])Canberra([^A-Za-z]|$)|(^|[^A-Za-z0-9])Brisbane([^A-Za-z]|$)|珀斯|阿德莱德|堪培拉|布里斯班|澳大利亚|澳洲|悉尼|墨尔本|墨爾本|(^|[^A-Za-z0-9])Australia([^A-Za-z]|$)|(^|[^A-Za-z0-9])Sydney([^A-Za-z]|$)|(^|[^A-Za-z0-9])Melbourne([^A-Za-z]|$)|(^|[^A-Za-z0-9])AU([^A-Za-z]|$))/i },
    { label: "🇺🇸 美国",   re: /(🇺🇸|(^|[^A-Za-z0-9])LAX([^A-Za-z]|$)|(^|[^A-Za-z0-9])SFO([^A-Za-z]|$)|(^|[^A-Za-z0-9])SJC([^A-Za-z]|$)|(^|[^A-Za-z0-9])SEA([^A-Za-z]|$)|(^|[^A-Za-z0-9])ORD([^A-Za-z]|$)|(^|[^A-Za-z0-9])DFW([^A-Za-z]|$)|(^|[^A-Za-z0-9])JFK([^A-Za-z]|$)|(^|[^A-Za-z0-9])EWR([^A-Za-z]|$)|(^|[^A-Za-z0-9])IAD([^A-Za-z]|$)|(^|[^A-Za-z0-9])MIA([^A-Za-z]|$)|(^|[^A-Za-z0-9])ATL([^A-Za-z]|$)|(^|[^A-Za-z0-9])PHX([^A-Za-z]|$)|(^|[^A-Za-z0-9])IAH([^A-Za-z]|$)|(^|[^A-Za-z0-9])BOS([^A-Za-z]|$)|(^|[^A-Za-z0-9])DEN([^A-Za-z]|$)|(^|[^A-Za-z0-9])PDX([^A-Za-z]|$)|(^|[^A-Za-z0-9])SLC([^A-Za-z]|$)|(^|[^A-Za-z0-9])LAS([^A-Za-z]|$)|(^|[^A-Za-z0-9])SAN([^A-Za-z]|$)|(^|[^A-Za-z0-9])DTW([^A-Za-z]|$)|(^|[^A-Za-z0-9])MSP([^A-Za-z]|$)|(^|[^A-Za-z0-9])CLT([^A-Za-z]|$)|(^|[^A-Za-z0-9])BNA([^A-Za-z]|$)|(^|[^A-Za-z0-9])AUS([^A-Za-z]|$)|(^|[^A-Za-z0-9])DAL([^A-Za-z]|$)|(^|[^A-Za-z0-9])HOU([^A-Za-z]|$)|(^|[^A-Za-z0-9])PHL([^A-Za-z]|$)|(^|[^A-Za-z0-9])BWI([^A-Za-z]|$)|(^|[^A-Za-z0-9])DCA([^A-Za-z]|$)|(^|[^A-Za-z0-9])MDW([^A-Za-z]|$)|(^|[^A-Za-z0-9])HNL([^A-Za-z]|$)|(^|[^A-Za-z0-9])ANC([^A-Za-z]|$)|(^|[^A-Za-z0-9])Austin([^A-Za-z]|$)|(^|[^A-Za-z0-9])Denver([^A-Za-z]|$)|(^|[^A-Za-z0-9])Boston([^A-Za-z]|$)|(^|[^A-Za-z0-9])Phoenix([^A-Za-z]|$)|(^|[^A-Za-z0-9])Houston([^A-Za-z]|$)|Las\s?Vegas|San\s?Diego|(^|[^A-Za-z0-9])Detroit([^A-Za-z]|$)|(^|[^A-Za-z0-9])Minneapolis([^A-Za-z]|$)|(^|[^A-Za-z0-9])Charlotte([^A-Za-z]|$)|(^|[^A-Za-z0-9])Nashville([^A-Za-z]|$)|(^|[^A-Za-z0-9])Philadelphia([^A-Za-z]|$)|(^|[^A-Za-z0-9])Baltimore([^A-Za-z]|$)|(^|[^A-Za-z0-9])Honolulu([^A-Za-z]|$)|(^|[^A-Za-z0-9])Sacramento([^A-Za-z]|$)|(^|[^A-Za-z0-9])Portland([^A-Za-z]|$)|Salt\s?Lake\s?City|美国|(^|[^A-Za-z0-9])USCN([^A-Za-z]|$)|(^|[^A-Za-z0-9])USCN([^A-Za-z]|$)|美國|旧金山|舊金山|洛杉矶|洛杉磯|纽约|紐約|硅谷|矽谷|圣何塞|聖何塞|西雅图|芝加哥|达拉斯|達拉斯|迈阿密|United\s?States|(^|[^A-Za-z0-9])Miami([^A-Za-z]|$)|(^|[^A-Za-z0-9])Atlanta([^A-Za-z]|$)|(^|[^A-Za-z0-9])Washington([^A-Za-z]|$)|Los\s?Angeles|New\s?York|San\s?Jose|San\s?Francisco|(^|[^A-Za-z0-9])Seattle([^A-Za-z]|$)|(^|[^A-Za-z0-9])Chicago([^A-Za-z]|$)|(^|[^A-Za-z0-9])Dallas([^A-Za-z]|$)|(^|[^A-Za-z0-9])US([^A-Za-z]|$))/i },
    { label: "🇨🇦 加拿大", re: /(🇨🇦|(^|[^A-Za-z0-9])YYZ([^A-Za-z]|$)|(^|[^A-Za-z0-9])YVR([^A-Za-z]|$)|(^|[^A-Za-z0-9])YUL([^A-Za-z]|$)|(^|[^A-Za-z0-9])YYC([^A-Za-z]|$)|(^|[^A-Za-z0-9])YOW([^A-Za-z]|$)|(^|[^A-Za-z0-9])YEG([^A-Za-z]|$)|(^|[^A-Za-z0-9])Montreal([^A-Za-z]|$)|(^|[^A-Za-z0-9])Calgary([^A-Za-z]|$)|(^|[^A-Za-z0-9])Ottawa([^A-Za-z]|$)|(^|[^A-Za-z0-9])Edmonton([^A-Za-z]|$)|蒙特利尔|卡尔加里|渥太华|加拿大|多伦多|多倫多|温哥华|溫哥華|(^|[^A-Za-z0-9])Canada([^A-Za-z]|$)|(^|[^A-Za-z])Canadian([^A-Za-z]|$)|(^|[^A-Za-z0-9])Canadian([^A-Za-z]|$)|(^|[^A-Za-z0-9])Toronto([^A-Za-z]|$)|(^|[^A-Za-z0-9])Vancouver([^A-Za-z]|$)|(^|[^A-Za-z0-9])CA([^A-Za-z]|$))/i },
    { label: "🇬🇧 英国",   re: /(🇬🇧|(^|[^A-Za-z0-9])LHR([^A-Za-z]|$)|(^|[^A-Za-z0-9])EDI([^A-Za-z]|$)|(^|[^A-Za-z0-9])GLA([^A-Za-z]|$)|(^|[^A-Za-z0-9])BHX([^A-Za-z]|$)|(^|[^A-Za-z0-9])Manchester([^A-Za-z]|$)|(^|[^A-Za-z0-9])Edinburgh([^A-Za-z]|$)|(^|[^A-Za-z0-9])Glasgow([^A-Za-z]|$)|曼彻斯特|爱丁堡|格拉斯哥|英国|英國|伦敦|倫敦|(^|[^A-Za-z0-9])London([^A-Za-z]|$)|United\s?Kingdom|(^|[^A-Za-z0-9])Britain([^A-Za-z]|$)|(^|[^A-Za-z])British([^A-Za-z]|$)|(^|[^A-Za-z0-9])British([^A-Za-z]|$)|(^|[^A-Za-z0-9])UK([^A-Za-z]|$)|(^|[^A-Za-z0-9])GB([^A-Za-z]|$))/i },
    { label: "🇩🇪 德国",   re: /(🇩🇪|(^|[^A-Za-z0-9])FRA([^A-Za-z]|$)|(^|[^A-Za-z0-9])MUC([^A-Za-z]|$)|(^|[^A-Za-z0-9])BER([^A-Za-z]|$)|(^|[^A-Za-z0-9])HAM([^A-Za-z]|$)|(^|[^A-Za-z0-9])DUS([^A-Za-z]|$)|(^|[^A-Za-z0-9])STR([^A-Za-z]|$)|(^|[^A-Za-z0-9])Berlin([^A-Za-z]|$)|(^|[^A-Za-z0-9])Munich([^A-Za-z]|$)|(^|[^A-Za-z0-9])Hamburg([^A-Za-z]|$)|(^|[^A-Za-z0-9])Stuttgart([^A-Za-z]|$)|(^|[^A-Za-z0-9])Cologne([^A-Za-z]|$)|柏林|汉堡|斯图加特|科隆|德国|德國|法兰克福|法蘭克福|慕尼黑|(^|[^A-Za-z0-9])Germany([^A-Za-z]|$)|(^|[^A-Za-z])German([^A-Za-z]|$)|(^|[^A-Za-z0-9])German([^A-Za-z]|$)|(^|[^A-Za-z0-9])Frankfurt([^A-Za-z]|$)|(^|[^A-Za-z0-9])DE([^A-Za-z]|$))/i },
    { label: "🇫🇷 法国",   re: /(🇫🇷|(^|[^A-Za-z0-9])CDG([^A-Za-z]|$)|(^|[^A-Za-z0-9])ORY([^A-Za-z]|$)|(^|[^A-Za-z0-9])NCE([^A-Za-z]|$)|(^|[^A-Za-z0-9])LYS([^A-Za-z]|$)|(^|[^A-Za-z0-9])MRS([^A-Za-z]|$)|(^|[^A-Za-z0-9])Nice([^A-Za-z]|$)|(^|[^A-Za-z0-9])Lyon([^A-Za-z]|$)|(^|[^A-Za-z0-9])Marseille([^A-Za-z]|$)|尼斯|里昂|马赛|法国|法國|巴黎|(^|[^A-Za-z0-9])France([^A-Za-z]|$)|(^|[^A-Za-z])French([^A-Za-z]|$)|(^|[^A-Za-z0-9])French([^A-Za-z]|$)|(^|[^A-Za-z0-9])Paris([^A-Za-z]|$)|(^|[^A-Za-z0-9])FR([^A-Za-z]|$))/i },
    { label: "🇳🇱 荷兰",   re: /(🇳🇱|(^|[^A-Za-z0-9])AMS([^A-Za-z]|$)|(^|[^A-Za-z0-9])RTM([^A-Za-z]|$)|(^|[^A-Za-z0-9])EIN([^A-Za-z]|$)|(^|[^A-Za-z0-9])Rotterdam([^A-Za-z]|$)|(^|[^A-Za-z0-9])Eindhoven([^A-Za-z]|$)|鹿特丹|荷兰|荷蘭|阿姆斯特丹|(^|[^A-Za-z0-9])Netherlands([^A-Za-z]|$)|(^|[^A-Za-z])Dutch([^A-Za-z]|$)|(^|[^A-Za-z0-9])Dutch([^A-Za-z]|$)|(^|[^A-Za-z0-9])Amsterdam([^A-Za-z]|$)|(^|[^A-Za-z0-9])NL([^A-Za-z]|$))/i },
    { label: "🇷🇺 俄罗斯", re: /(🇷🇺|(^|[^A-Za-z0-9])SVO([^A-Za-z]|$)|(^|[^A-Za-z0-9])LED([^A-Za-z]|$)|(^|[^A-Za-z0-9])KZN([^A-Za-z]|$)|Saint\s?Petersburg|(^|[^A-Za-z0-9])Kazan([^A-Za-z]|$)|圣彼得堡|喀山|俄罗斯|俄羅斯|莫斯科|(^|[^A-Za-z0-9])Russia([^A-Za-z]|$)|(^|[^A-Za-z0-9])Moscow([^A-Za-z]|$)|(^|[^A-Za-z0-9])RU([^A-Za-z]|$))/i },
    { label: "🇹🇷 土耳其", re: /(🇹🇷|(^|[^A-Za-z0-9])IST([^A-Za-z]|$)|(^|[^A-Za-z0-9])SAW([^A-Za-z]|$)|(^|[^A-Za-z0-9])AYT([^A-Za-z]|$)|(^|[^A-Za-z0-9])ADB([^A-Za-z]|$)|(^|[^A-Za-z0-9])Antalya([^A-Za-z]|$)|(^|[^A-Za-z0-9])Izmir([^A-Za-z]|$)|安塔利亚|伊兹密尔|土耳其|伊斯坦布尔|(^|[^A-Za-z0-9])Turkey([^A-Za-z]|$)|(^|[^A-Za-z])Turkish([^A-Za-z]|$)|(^|[^A-Za-z0-9])Turkish([^A-Za-z]|$)|(^|[^A-Za-z0-9])Istanbul([^A-Za-z]|$)|(^|[^A-Za-z0-9])TR([^A-Za-z]|$))/i },
    { label: "🇧🇷 巴西",   re: /(🇧🇷|(^|[^A-Za-z0-9])GRU([^A-Za-z]|$)|(^|[^A-Za-z0-9])GIG([^A-Za-z]|$)|(^|[^A-Za-z0-9])BSB([^A-Za-z]|$)|Rio\s?de\s?Janeiro|(^|[^A-Za-z0-9])Brasilia([^A-Za-z]|$)|里约热内卢|巴西利亚|巴西|圣保罗|聖保羅|(^|[^A-Za-z0-9])Brazil([^A-Za-z]|$)|Sao\s?Paulo|(^|[^A-Za-z0-9])BR([^A-Za-z]|$))/i }
  ];

  var FAR_REGIONS = { "🇮🇳 印度": 1, "🇦🇺 澳大利亚": 1, "🇺🇸 美国": 1, "🇨🇦 加拿大": 1, "🇬🇧 英国": 1, "🇩🇪 德国": 1, "🇫🇷 法国": 1, "🇳🇱 荷兰": 1, "🇷🇺 俄罗斯": 1, "🇹🇷 土耳其": 1, "🇧🇷 巴西": 1 }; // 远区自动 tolerance=100，近区 50（2026-12-15 调优）
  var assigned = {};
  var regionSelectors = [];
  var regionGroups = [];
  regions.forEach(function (r) {
    var members = autoPool.filter(function (n) {
      if (assigned[n]) return false;
      if (!(/north\s?korea|朝鲜|北韩/i.test(n) && r.label.indexOf("韩国") >= 0) && r.re.test(n.replace(/\b(in|id|us|my|au|br|th|ph)\b/g, ""))) { assigned[n] = true; return true; }
      return false;
    });
    if (members.length === 0) return;
    var autoName = r.label + "自动";
    regionGroups.push(autoGroup(autoName, members, FAR_REGIONS[r.label] ? 100 : 50));
    regionGroups.push({ name: r.label, type: "select", proxies: [autoName].concat(members) });
    regionSelectors.push(r.label);
  });
  // 同步点(L11): 「🌍 其他」组没有独立正则, 由上面 regions 表逐个认领后剩下
  // 的 rest 自动得到; YAML 版 mihomo-universal.yaml 里「🌍 其他自动」/「🌍 其他」
  // 的 exclude-filter 是手写巨型正则。地区表改一处, 另一处也要同步改。
  var rest = autoPool.filter(function (n) { return !assigned[n]; });
  if (rest.length > 0) {
    regionGroups.push(autoGroup("🌍 其他自动", rest, 100));
    regionGroups.push({ name: "🌍 其他", type: "select", proxies: ["🌍 其他自动"].concat(rest) });
    regionSelectors.push("🌍 其他");
  }

  // ---------- 属性分组: 家宽 / 倍率 ----------
  // 家宽只在这里成组(纯手动 select), 外加「👋 手动选择」里也能手动选到;
  // 地区组和一切自动组里都没有家宽(v3.5 规矩二)。倍率/优选IP 的手动组照旧
  // 列全节点(手动选不受限), 只有它们的自动子组用剔了家宽的成员。
  var extraSelectors = [];
  var extraGroups = [];

  var homeNodes = pool.filter(isHome);
  if (homeNodes.length > 0) {
    extraGroups.push({ name: "🏠 家宽节点", type: "select", proxies: homeNodes.slice() });
    extraSelectors.push("🏠 家宽节点");
  }

  function rateOf(name) {
    var m = name.match(/倍率\s*[:：]?\s*(\d+(?:\.\d+)?)/) || name.match(/(?:^|[^0-9.])(\d+(?:\.\d+)?)\s*(?:x|×|倍)/i);
    return m ? parseFloat(m[1]) : null;
  }
  var lowRate = pool.filter(function (n) { var r = rateOf(n); return r !== null && r < 1; });
  var highRate = pool.filter(function (n) { var r = rateOf(n); return r !== null && r >= 2; });
  if (lowRate.length > 0) {
    var lowAuto = lowRate.filter(function (n) { return !isHome(n); });
    if (lowAuto.length > 0) {
      extraGroups.push(autoGroup("💰 低倍率自动", lowAuto, 50));
      extraGroups.push({ name: "💰 低倍率", type: "select", proxies: ["💰 低倍率自动"].concat(lowRate) });
    } else {
      // 低倍率节点全是家宽: 不建自动子组, 只留手动组
      extraGroups.push({ name: "💰 低倍率", type: "select", proxies: lowRate.slice() });
    }
    extraSelectors.push("💰 低倍率");
  }
  if (highRate.length > 0) {
    extraGroups.push({ name: "💎 高倍率", type: "select", proxies: highRate.slice() });
    extraSelectors.push("💎 高倍率");
  }

  // 优选IP单独成组: 这类节点名字里没有地区词, 进不了地区组,
  // 单独拢成一组(自带自动测速), 方便在各分流组里一键选到这一整组。
  var prefNodes = pool.filter(function (n) { return /优选\s*(IP|域名)/i.test(n); });
  if (prefNodes.length > 0) {
    var prefAuto = prefNodes.filter(function (n) { return !isHome(n); });
    if (prefAuto.length > 0) {
      extraGroups.push(autoGroup("⭐ 优选IP自动", prefAuto, 50));
      extraGroups.push({ name: "⭐ 优选IP", type: "select", proxies: ["⭐ 优选IP自动"].concat(prefNodes) });
    } else {
      extraGroups.push({ name: "⭐ 优选IP", type: "select", proxies: prefNodes.slice() });
    }
    extraSelectors.push("⭐ 优选IP");
  }

  // ---------- 主策略组 ----------
  var MAIN = "🚀 节点选择";
  var AUTO = "♻️ 自动选择";
  var FALLBACK = "🛡️ 故障转移";
  var LB = "⚖️ 负载均衡";
  var MANUAL = "👋 手动选择";
  var FINAL = "🐟 漏网之鱼";
  var mainOptions = [AUTO, FALLBACK, LB].concat(regionSelectors, extraSelectors, [MANUAL, "DIRECT"]);

  var groups = [];
  groups.push({ name: MAIN, type: "select", proxies: mainOptions.slice() });
  groups.push(autoGroup(AUTO, autoMembers, 50));
  groups.push({
    name: FALLBACK, type: "fallback", proxies: autoMembers.slice(),
    url: TEST_URL, interval: 2100, lazy: true, timeout: 5000, "max-failed-times": 2
  });
  groups.push({
    name: LB, type: "load-balance", strategy: "consistent-hashing", proxies: autoMembers.slice(),
    url: TEST_URL, interval: 2100, lazy: true, timeout: 5000
  });
  groups.push({ name: MANUAL, type: "select", proxies: pool.slice() });

  // ---------- 精细分流组 ----------
  // v3.5 规矩一: 带地区默认的组, 第一位改走「·顺位」兜底链(见下方 chainDefs),
  // 默认地区是链首, 没节点自动顺位往下, 链尾压自动选择; 链只是默认不是锁——
  // 组里照旧列全: 默认地区、总开关、自动组、全部地区、附加组、手动选择,
  // 用户随时可改选任何一个。无地区默认的组(FCM/测速/哔哩/苹果/微软/远控等)与 v3.4 一致。
  function svcOptions(preferred, chainName, lead) {
    var list = [];
    function push(x) { if (x && list.indexOf(x) < 0) list.push(x); }
    if (lead && (lead===MAIN||lead===AUTO||lead===FALLBACK||lead===MANUAL||lead==="DIRECT"||regionSelectors.indexOf(lead)>=0||extraSelectors.indexOf(lead)>=0)) push(lead);
    if (chainName) push(chainName);
    (preferred || []).forEach(function (p) {
      if (p === "DIRECT" || p === MAIN || p === AUTO || p === FALLBACK || p === MANUAL ||
          regionSelectors.indexOf(p) >= 0 || extraSelectors.indexOf(p) >= 0) push(p);
    });
    push(MAIN); push(AUTO); push(FALLBACK);
    regionSelectors.forEach(push);
    extraSelectors.forEach(push);
    push(MANUAL);
    return list;
  }
  // 顺位链地区顺序: 链首几位按各组用途的通行最优排(与全家其他包口径一致),
  // 后面统一接 CHAIN_TAIL, 订阅里没有的地区在生成时自动跳过, 最后压自动选择。
  var CHAIN_TAIL = ["🇲🇾 马来西亚", "🇹🇭 泰国", "🇻🇳 越南", "🇮🇩 印尼", "🇵🇭 菲律宾", "🇮🇳 印度", "🇦🇺 澳大利亚", "🇨🇦 加拿大", "🇬🇧 英国", "🇩🇪 德国", "🇫🇷 法国", "🇳🇱 荷兰", "🇷🇺 俄罗斯", "🇹🇷 土耳其", "🇧🇷 巴西"];
  var chainDefs = {
    "🤖 AI服务":   ["🇺🇸 美国", "🇸🇬 新加坡", "🇯🇵 日本", "🇰🇷 韩国"],
    "📺 YouTube":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "🔍 Google服务":   ["🇸🇬 新加坡", "🇯🇵 日本", "🇺🇸 美国", "🇰🇷 韩国"],
    "🔔 FCM推送":   ["🇸🇬 新加坡", "🇯🇵 日本", "🇺🇸 美国", "🇰🇷 韩国"],
    "✈️ Telegram":   ["🇸🇬 新加坡", "🇺🇸 美国", "🇯🇵 日本", "🇰🇷 韩国"],
    "🎬 流媒体":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "🎮 游戏平台":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "🐙 GitHub":   ["🇺🇸 美国", "🇯🇵 日本", "🇸🇬 新加坡", "🇰🇷 韩国"],
    "📱 社交媒体":   ["🇯🇵 日本", "🇺🇸 美国", "🇸🇬 新加坡", "🇰🇷 韩国"],
    "💰 支付平台":   ["🇺🇸 美国", "🇨🇦 加拿大", "🇬🇧 英国", "🇩🇪 德国"],
    "₿ 加密货币":   ["🇺🇸 美国", "🇸🇬 新加坡", "🇯🇵 日本", "🇰🇷 韩国"],
    "⏩ 测速":   ["🇸🇬 新加坡", "🇯🇵 日本", "🇺🇸 美国", "🇰🇷 韩国"],
    "🐟 漏网之鱼":   ["🇸🇬 新加坡", "🇯🇵 日本", "🇺🇸 美国", "🇰🇷 韩国"]
  };
  function chainGroup(svcName) {
    var members = [];
    chainDefs[svcName].concat(svcName === "💰 支付平台" ? [] : CHAIN_TAIL).forEach(function (r) {
      if ((r === MAIN || regionSelectors.indexOf(r) >= 0) && members.indexOf(r) < 0) members.push(r);
    });
    members.push(MAIN);
    return {
      name: svcName + "·顺位", type: "fallback", proxies: members,
      url: TEST_URL, interval: 3600, lazy: true, timeout: 5000, "max-failed-times": 3, "expected-status": 204
    };
  }
  var serviceGroups = [
    { name: "🤖 AI服务", proxies: svcOptions(["🇺🇸 美国"], "🤖 AI服务·顺位") },
    { name: "📺 YouTube", proxies: svcOptions(["🇯🇵 日本", "🇭🇰 香港"], "📺 YouTube·顺位") },
    { name: "🔍 Google服务", proxies: svcOptions(["🇭🇰 香港"], "🔍 Google服务·顺位") },
    { name: "🔔 FCM推送", proxies: svcOptions([FALLBACK], "🔔 FCM推送·顺位") },
    { name: "✈️ Telegram", proxies: svcOptions(["🇸🇬 新加坡"], "✈️ Telegram·顺位") },
    { name: "🎬 流媒体", proxies: svcOptions(["🇯🇵 日本", "🇸🇬 新加坡"], "🎬 流媒体·顺位") },
    { name: "🎮 游戏平台", proxies: svcOptions(["🇯🇵 日本"], "🎮 游戏平台·顺位") },
    { name: "🐙 GitHub", proxies: svcOptions([MAIN], "🐙 GitHub·顺位") },
    { name: "📱 社交媒体", proxies: svcOptions(["🇯🇵 日本", "🇺🇸 美国"], "📱 社交媒体·顺位") },
    { name: "💰 支付平台", proxies: svcOptions(["🇺🇸 美国"], "💰 支付平台·顺位") },
    { name: "₿ 加密货币", proxies: svcOptions(["🇺🇸 美国"], "₿ 加密货币·顺位") },
    { name: "⏩ 测速", proxies: svcOptions([MAIN, "DIRECT"], "⏩ 测速·顺位") },
    { name: "📺 哔哩哔哩", proxies: svcOptions(["DIRECT"]) },
    { name: "🍎 苹果服务", proxies: svcOptions(["DIRECT"]) },
    { name: "Ⓜ️ 微软服务", proxies: svcOptions(["DIRECT"]) },
    { name: "🖥️ 远控工具", proxies: svcOptions(["DIRECT"]) }
  ];
  serviceGroups.forEach(function (s) {
    groups.push({ name: s.name, type: "select", proxies: s.proxies.slice() });
    if (chainDefs[s.name]) groups.push(chainGroup(s.name));
  });
  groups.push({ name: "🛑 广告拦截", type: "select", proxies: ["REJECT", "DIRECT"] });
  groups.push({ name: "🍃 应用净化", type: "select", proxies: ["REJECT", "DIRECT"] });
  groups.push({ name: FINAL, type: "select", proxies: [FINAL + "·顺位", MAIN].concat(mainOptions) });
  groups.push(chainGroup(FINAL));

  // ---------- 保留链式代理依赖的原始分组 ----------
  // 有些订阅的家宽等节点是链式节点(dialer-proxy 先经前置组再出去),
  // 删掉被引用的前置组, 内核会报 "dialer-proxy not found" 并拒绝加载整个配置。
  var generatedNames = {};
  groups.concat(regionGroups, extraGroups).forEach(function (g) { generatedNames[g.name] = true; });
  var originalGroups = Array.isArray(config["proxy-groups"]) ? config["proxy-groups"] : [];
  var origByName = {};
  originalGroups.forEach(function (g) { if (g && g.name) origByName[g.name] = g; });
  var proxyByName = {};
  config.proxies.forEach(function (p) { if (p && p.name) proxyByName[p.name] = p; });
  var needed = {};
  config.proxies.forEach(function (p) { if (p && p["dialer-proxy"]) needed[p["dialer-proxy"]] = true; });
  var queue = Object.keys(needed);
  while (queue.length > 0) {
    var cur = queue.shift();
    var og = origByName[cur];
    if (og && Array.isArray(og.proxies)) {
      og.proxies.forEach(function (m) {
        if (origByName[m] && !needed[m]) { needed[m] = true; queue.push(m); }
      });
    }
  }
  var preserved = [];
  Object.keys(needed).forEach(function (n) {
    if (generatedNames[n] || proxyByName[n]) return;
    if (origByName[n]) { preserved.push(origByName[n]); return; }
    // 原配置里也没有这个组: 兜底新建, 成员为所有非链式、非家宽节点, 保证链不断
    // (家宽只许手动, 不能让链式节点自动经家宽前置拨出; 复用上面的 isHome 判断)。
    // front 为空时才回落 DIRECT: 这个前置组本身不承载最终出口选择, 只被链式节点
    // 当 dialer-proxy 用, 空组会让内核报 dialer-proxy not found 而拒绝加载整个
    // 配置; DIRECT 在此只是让链式节点能直连其上游服务器的保命占位。
    var front = pool.filter(function (x) { var px = proxyByName[x]; return !isHome(x) && !(px && px["dialer-proxy"]); });
    preserved.push({ name: n, type: "select", proxies: front.length > 0 ? front : ["DIRECT"] });
  });
  groups = groups.concat(regionGroups, extraGroups, preserved);
  config["proxy-groups"] = groups;

  // ---------- 去广告规则集(ACL4SSR, 每日自动更新, UnBan 先行防误杀) ----------
  function adProvider(url, file, format) {
    return { type: "http", behavior: "classical", format: format || "text", interval: 86400, url: url, path: "./ruleset/" + file };
  }
  config["rule-providers"] = {
    UnBan: adProvider("https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@5ff7653a9d5e/Clash/UnBan.list", "UnBan.list"),
    BanAD: adProvider("https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@5ff7653a9d5e/Clash/BanAD.list", "BanAD.list"),
    BanProgramAD: adProvider("https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@5ff7653a9d5e/Clash/BanProgramAD.list", "BanProgramAD.list"),
    BanEasyList: adProvider("https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@5ff7653a9d5e/Clash/BanEasyList.list", "BanEasyList.list"),
    // 秋风去广告(AWAvenue): 与 YAML 版 rule-provider 同名/同 behavior/同 interval,
    // format 为 yaml(与 YAML 版一致), 规则位置见下面 rules(白名单之后、服务分流之前)。
    TelegramBM: adProvider("https://cdn.jsdelivr.net/gh/blackmatrix7/ios_rule_script@0b6897dc17e0/rule/Clash/Telegram/Telegram.yaml", "TelegramBM.yaml", "yaml"),
    AWAvenue: adProvider("https://cdn.jsdelivr.net/gh/TG-Twilight/AWAvenue-Ads-Rule@b70d71b65b83/Filters/AWAvenue-Ads-Rule-Clash-Classical.yaml", "AWAvenue.yaml", "yaml")
  };

  // ---------- 分流规则(顺序即优先级) ----------
  config.rules = [
    // 防误杀白名单最先
    "RULE-SET,UnBan,DIRECT",
    // 去广告: 程序广告(APP开屏/内嵌) + 秋风去广告补强 + 广告域名 + EasyList + 内置广告分类
    "RULE-SET,BanProgramAD,🍃 应用净化",
    // TikTok 功能域名防误杀（2026-12-16 真机）：log/tnc 被广告集误拦（tnc 断了观看记录/推荐坏），须压在广告集之前走社交媒体；ads/analytics 等广告域名仍拦
    "DOMAIN-WILDCARD,log*-normal-*.tiktokv.us,📱 社交媒体",
    "DOMAIN-WILDCARD,log*-normal-*.tiktokv.com,📱 社交媒体",
    "DOMAIN-WILDCARD,log*-normal-*.tiktokv.eu,📱 社交媒体",
    "DOMAIN-WILDCARD,tnc*.tiktokv.us,📱 社交媒体",
    "DOMAIN-WILDCARD,tnc*.tiktokv.com,📱 社交媒体",
    "DOMAIN-WILDCARD,tnc*.tiktokv.eu,📱 社交媒体",
    "DOMAIN-SUFFIX,squareup.com,💰 支付平台",
    "RULE-SET,AWAvenue,🍃 应用净化",
    "RULE-SET,BanAD,🛑 广告拦截",
    "RULE-SET,BanEasyList,🛑 广告拦截",
    "GEOSITE,category-ads-all,🛑 广告拦截",
    // 局域网/私有直连
    "GEOIP,private,DIRECT,no-resolve",
    "GEOSITE,private,DIRECT",
    // AI
    "DOMAIN-SUFFIX,openai.com,🤖 AI服务",
    "DOMAIN-SUFFIX,chatgpt.com,🤖 AI服务",
    "DOMAIN-SUFFIX,oaistatic.com,🤖 AI服务",
    "DOMAIN-SUFFIX,anthropic.com,🤖 AI服务",
    "DOMAIN-SUFFIX,claude.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,meta.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,metaaivm.com,🤖 AI服务",
    "DOMAIN-SUFFIX,livekit.cloud,🤖 AI服务",
    "DOMAIN-SUFFIX,cursor-cdn.com,🤖 AI服务",
    "DOMAIN-SUFFIX,cursorapi.com,🤖 AI服务",
    "DOMAIN-SUFFIX,generativeai.google,🤖 AI服务",
    "DOMAIN-SUFFIX,makersuite.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,deepmind.com,🤖 AI服务",
    "DOMAIN-SUFFIX,smoot.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,guzzoni.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,gateway.ai.cloudflare.com,🤖 AI服务",
    "DOMAIN-SUFFIX,proactivebackend-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,ai.meta.com,🤖 AI服务",
    "DOMAIN-SUFFIX,perplexity.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,x.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,grok.com,🤖 AI服务",
    "DOMAIN-SUFFIX,poe.com,🤖 AI服务",
    "DOMAIN-SUFFIX,gemini.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aistudio.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,generativelanguage.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,notebooklm.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,copilot.microsoft.com,🤖 AI服务",
    "DOMAIN-SUFFIX,mistral.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,cohere.com,🤖 AI服务",
    "DOMAIN-SUFFIX,huggingface.co,🤖 AI服务",
    "DOMAIN-SUFFIX,replicate.com,🤖 AI服务",
    "DOMAIN-SUFFIX,together.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,groq.com,🤖 AI服务",
    "DOMAIN-SUFFIX,fireworks.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,openrouter.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,character.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,you.com,🤖 AI服务",
    "DOMAIN-SUFFIX,phind.com,🤖 AI服务",
    "DOMAIN-SUFFIX,cursor.com,🤖 AI服务",
    "DOMAIN-SUFFIX,windsurf.com,🤖 AI服务",
    "DOMAIN-SUFFIX,codeium.com,🤖 AI服务",
    "DOMAIN-SUFFIX,replit.com,🤖 AI服务",
    "DOMAIN-SUFFIX,v0.dev,🤖 AI服务",
    "DOMAIN-SUFFIX,lovable.dev,🤖 AI服务",
    "DOMAIN-SUFFIX,bolt.new,🤖 AI服务",
    "DOMAIN-SUFFIX,runwayml.com,🤖 AI服务",
    "DOMAIN-SUFFIX,pika.art,🤖 AI服务",
    "DOMAIN-SUFFIX,suno.com,🤖 AI服务",
    "DOMAIN-SUFFIX,udio.com,🤖 AI服务",
    "DOMAIN-SUFFIX,elevenlabs.io,🤖 AI服务",
    "DOMAIN-SUFFIX,midjourney.com,🤖 AI服务",
    "DOMAIN-SUFFIX,stability.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,leonardo.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,ideogram.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,blackforestlabs.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,sora.com,🤖 AI服务",
    "DOMAIN-SUFFIX,pplx.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,hf.co,🤖 AI服务",
    "DOMAIN-SUFFIX,cursor.sh,🤖 AI服务",
    "DOMAIN-SUFFIX,manus.im,🤖 AI服务",
    "DOMAIN-SUFFIX,devin.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,genspark.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,kagi.com,🤖 AI服务",
    "DOMAIN-SUFFIX,cohere.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,llama.com,🤖 AI服务",
    "DOMAIN-SUFFIX,muse.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,copilot.com,🤖 AI服务",
    "DOMAIN-SUFFIX,ai.google.dev,🤖 AI服务",
    "DOMAIN-SUFFIX,deepmind.google,🤖 AI服务",
    "DOMAIN-SUFFIX,labs.google,🤖 AI服务",
    "DOMAIN-SUFFIX,cerebras.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,deepseek.com,DIRECT",
    "DOMAIN-SUFFIX,doubao.com,DIRECT",
    "DOMAIN-SUFFIX,kimi.com,DIRECT",
    "DOMAIN-SUFFIX,moonshot.cn,DIRECT",
    "DOMAIN-SUFFIX,tongyi.aliyun.com,DIRECT",
    "DOMAIN-SUFFIX,qianwen.com,DIRECT",
    "DOMAIN-SUFFIX,yiyan.baidu.com,DIRECT",
    "DOMAIN-SUFFIX,chatglm.cn,DIRECT",
    "DOMAIN-SUFFIX,zhipuai.cn,DIRECT",
    "DOMAIN-SUFFIX,minimaxi.com,DIRECT",
    "DOMAIN-SUFFIX,stepfun.com,DIRECT",
    "DOMAIN-SUFFIX,baichuan-ai.com,DIRECT",
    "DOMAIN-SUFFIX,hunyuan.tencent.com,DIRECT",
    "DOMAIN-SUFFIX,xinghuo.xfyun.cn,DIRECT",
    "DOMAIN-SUFFIX,qwen.ai,DIRECT",
    "DOMAIN-SUFFIX,kimi.ai,DIRECT",
    "DOMAIN-SUFFIX,minimax.io,DIRECT",
    "DOMAIN-SUFFIX,glm.ai,DIRECT",
    "DOMAIN-SUFFIX,z.ai,DIRECT",
    "DOMAIN-SUFFIX,bigmodel.cn,DIRECT",
    "DOMAIN-SUFFIX,tongyi.com,DIRECT",
    "DOMAIN-SUFFIX,qianwenai.com,DIRECT",
    "DOMAIN-SUFFIX,yuanbao.tencent.com,DIRECT",
    "DOMAIN-SUFFIX,hailuoai.com,DIRECT",
    "DOMAIN-SUFFIX,klingai.com,DIRECT",
    "DOMAIN-SUFFIX,volcengine.com,DIRECT",
    "DOMAIN-SUFFIX,volces.com,DIRECT",
    "DOMAIN-SUFFIX,coze.cn,DIRECT",
    "DOMAIN-SUFFIX,siliconflow.cn,DIRECT",
    "DOMAIN-SUFFIX,doubaocdn.com,DIRECT",
    "DOMAIN-SUFFIX,snssdk.com,DIRECT",
    "DOMAIN-SUFFIX,isnssdk.com,DIRECT",
    "DOMAIN-SUFFIX,stepfun.ai,DIRECT",
    "GEOSITE,openai,🤖 AI服务",
    "GEOSITE,category-ai-!cn,🤖 AI服务",
    // 常用国外服务
    "GEOSITE,youtube,📺 YouTube",
    "DOMAIN,mtalk.google.com,🔔 FCM推送",
    "DOMAIN-SUFFIX,fcm.googleapis.com,🔔 FCM推送",
    "GEOSITE,google,🔍 Google服务",
    "DOMAIN,api.imem.app,✈️ Telegram",
    "DOMAIN,api.swiftgram.app,✈️ Telegram",
    "IP-CIDR,139.59.210.98/32,✈️ Telegram,no-resolve",
    "IP-CIDR,196.55.216.167/32,✈️ Telegram,no-resolve",
    "IP-CIDR6,2001:67c:4e8::/48,✈️ Telegram,no-resolve",
    "IP-CIDR6,2001:b28:f23c::/47,✈️ Telegram,no-resolve",
    "IP-CIDR6,2001:b28:f23f::/48,✈️ Telegram,no-resolve",
    "IP-CIDR6,2a0a:f280::/29,✈️ Telegram,no-resolve",
    "GEOSITE,telegram,✈️ Telegram",
    "GEOIP,telegram,✈️ Telegram,no-resolve",
    "RULE-SET,TelegramBM,✈️ Telegram",
    "GEOSITE,netflix,🎬 流媒体",
    "GEOSITE,disney,🎬 流媒体",
    "GEOSITE,hbo,🎬 流媒体",
    "GEOSITE,spotify,🎬 流媒体",
    "GEOSITE,github,🐙 GitHub",
    "DOMAIN-SUFFIX,steamcontent.com,DIRECT",
    "DOMAIN-SUFFIX,steamstatic.com,DIRECT",
    "DOMAIN-SUFFIX,steamchina.com,DIRECT",
    "DOMAIN-SUFFIX,dl.steam.clngaa.com,DIRECT",
    "DOMAIN-SUFFIX,dl.steam.ksyna.com,DIRECT",
    "DOMAIN-SUFFIX,bscstorage.net,DIRECT",
    "DOMAIN-SUFFIX,eccdnx.com,DIRECT",
    "DOMAIN-SUFFIX,pinyuncloud.com,DIRECT",
    "DOMAIN-SUFFIX,wmsj.cn,DIRECT",
    "DOMAIN-SUFFIX,steamusercontent.com,DIRECT",
    "DOMAIN-SUFFIX,discord.com,📱 社交媒体",
    "DOMAIN-SUFFIX,reddit.com,📱 社交媒体",
    "DOMAIN-SUFFIX,linkedin.com,📱 社交媒体",
    "DOMAIN-SUFFIX,snapchat.com,📱 社交媒体",
    "DOMAIN-SUFFIX,threads.net,📱 社交媒体",
    "DOMAIN-SUFFIX,primevideo.com,🎬 流媒体",
    "DOMAIN-SUFFIX,hulu.com,🎬 流媒体",
    "DOMAIN-SUFFIX,twitch.tv,🎬 流媒体",
    "DOMAIN-SUFFIX,vimeo.com,🎬 流媒体",
    "DOMAIN-SUFFIX,tidal.com,🎬 流媒体",
    "DOMAIN-SUFFIX,deezer.com,🎬 流媒体",
    "DOMAIN-SUFFIX,soundcloud.com,🎬 流媒体",
    "DOMAIN-SUFFIX,emby.media,🎬 流媒体",
    "DOMAIN-SUFFIX,epicgames.com,🎮 游戏平台",
    "DOMAIN-SUFFIX,riotgames.com,🎮 游戏平台",
    "DOMAIN-SUFFIX,battle.net,🎮 游戏平台",
    "DOMAIN-SUFFIX,playstation.com,🎮 游戏平台",
    "DOMAIN-SUFFIX,nintendo.com,🎮 游戏平台",
    "DOMAIN-SUFFIX,roblox.com,🎮 游戏平台",
    "DOMAIN-SUFFIX,wise.com,💰 支付平台",
    "DOMAIN-SUFFIX,revolut.com,💰 支付平台",
    "DOMAIN-SUFFIX,adyen.com,💰 支付平台",
    "DOMAIN-SUFFIX,checkout.com,💰 支付平台",
    "DOMAIN-SUFFIX,payoneer.com,💰 支付平台",
    "DOMAIN-SUFFIX,skrill.com,💰 支付平台",
    "DOMAIN-SUFFIX,cash.app,💰 支付平台",
    "DOMAIN-SUFFIX,stripe.com,💰 支付平台",
    "DOMAIN-SUFFIX,bitget.com,₿ 加密货币",
    "DOMAIN-SUFFIX,mexc.com,₿ 加密货币",
    "DOMAIN-SUFFIX,htx.com,₿ 加密货币",
    "DOMAIN-SUFFIX,upbit.com,₿ 加密货币",
    "DOMAIN-SUFFIX,metamask.io,₿ 加密货币",
    "DOMAIN-SUFFIX,phantom.app,₿ 加密货币",
    "DOMAIN-SUFFIX,trustwallet.com,₿ 加密货币",
    "DOMAIN-SUFFIX,ledger.com,₿ 加密货币",
    "DOMAIN-SUFFIX,crypto.com,₿ 加密货币",
    "DOMAIN-SUFFIX,hyperliquid.xyz,₿ 加密货币",
    "DOMAIN-SUFFIX,polymarket.com,₿ 加密货币",
    "DOMAIN-SUFFIX,fast.com,⏩ 测速",
    "DOMAIN-SUFFIX,ooklaserver.net,⏩ 测速",
    "DOMAIN-SUFFIX,speed.cloudflare.com,⏩ 测速",
    "GEOSITE,steam,🎮 游戏平台",
    "GEOSITE,twitter,📱 社交媒体",
    "GEOSITE,facebook,📱 社交媒体",
    "GEOSITE,instagram,📱 社交媒体",
    "GEOSITE,tiktok,📱 社交媒体",
    "GEOSITE,paypal,💰 支付平台",
    "GEOSITE,category-cryptocurrency,₿ 加密货币",
    "DOMAIN-SUFFIX,speedtest.net,⏩ 测速",
    "DOMAIN-SUFFIX,ookla.com,⏩ 测速",
    // 国内服务(默认直连, 组里可改)
    "GEOSITE,bilibili,📺 哔哩哔哩",
    "GEOSITE,apple,🍎 苹果服务",
    "GEOSITE,microsoft,Ⓜ️ 微软服务",
    "DOMAIN-SUFFIX,teamviewer.com,🖥️ 远控工具",
    "DOMAIN-SUFFIX,anydesk.com,🖥️ 远控工具",
    "DOMAIN-SUFFIX,todesk.com,🖥️ 远控工具",
    // 国内外分流兜底
    "GEOSITE,cn,DIRECT",
    "GEOIP,CN,DIRECT",
    "GEOSITE,geolocation-!cn,🚀 节点选择",
    // >>> cloudflare-direct >>>（Cloudflare 全段直连：挂 CF 的站不再被送进自有 CF 节点绕圈报 SSL 错误；域名规则优先（AI/YouTube 等照走节点），只有没被域名规则接住的 CF 站才直连；不带 no-resolve；静态段由 scripts/sync_cloudflare.py 每日拉官方自动更新，勿手改标记块内。）
    "IP-ASN,13335,DIRECT",
    "IP-CIDR,173.245.48.0/20,DIRECT",
    "IP-CIDR,103.21.244.0/22,DIRECT",
    "IP-CIDR,103.22.200.0/22,DIRECT",
    "IP-CIDR,103.31.4.0/22,DIRECT",
    "IP-CIDR,141.101.64.0/18,DIRECT",
    "IP-CIDR,108.162.192.0/18,DIRECT",
    "IP-CIDR,190.93.240.0/20,DIRECT",
    "IP-CIDR,188.114.96.0/20,DIRECT",
    "IP-CIDR,197.234.240.0/22,DIRECT",
    "IP-CIDR,198.41.128.0/17,DIRECT",
    "IP-CIDR,162.158.0.0/15,DIRECT",
    "IP-CIDR,104.16.0.0/13,DIRECT",
    "IP-CIDR,104.24.0.0/14,DIRECT",
    "IP-CIDR,172.64.0.0/13,DIRECT",
    "IP-CIDR,131.0.72.0/22,DIRECT",
    "IP-CIDR6,2400:cb00::/32,DIRECT",
    "IP-CIDR6,2606:4700::/32,DIRECT",
    "IP-CIDR6,2803:f800::/32,DIRECT",
    "IP-CIDR6,2405:b500::/32,DIRECT",
    "IP-CIDR6,2405:8100::/32,DIRECT",
    "IP-CIDR6,2a06:98c0::/29,DIRECT",
    "IP-CIDR6,2c0f:f248::/32,DIRECT",
    // <<< cloudflare-direct
    "MATCH,🐟 漏网之鱼"
  ];

  // ---------- 网速/连接优化 ----------
  config["tcp-concurrent"] = true;
  config["unified-delay"] = true;
  // 内核已移除 global-client-fingerprint: 删掉, 改逐节点 client-fingerprint
  delete config["global-client-fingerprint"];
  delete config.tun; delete config.listeners; delete config.inbounds; config.mode = 'rule';
  config.proxies.forEach(function (p) {
    if (p && (p.type === "vless" || p.type === "vmess" || p.type === "trojan") && !p["client-fingerprint"]) p["client-fingerprint"] = "chrome";
  });
  // 删订阅自带端口/控制字段: 客户端自己管, 留着会 7890 占用起不来
  ["port","socks-port","mixed-port","redir-port","tproxy-port","external-controller","external-ui","secret","allow-lan","bind-address"].forEach(function (k) { delete config[k]; });
  config.profile = { "store-selected": true, "store-fake-ip": true };
  config.sniffer = {
    enable: true,
    "force-dns-mapping": true,
    "parse-pure-ip": true,
    "override-destination": false,
    sniff: {
      HTTP: { ports: [80, "8080-8880"] },
      TLS: { ports: [443, 8443] },
      QUIC: { ports: [443, 8443] }
    }
  };

  // ---------- DNS: 国内/国外分开解析防污染, fake-ip 兼容名单 ----------
  config.ipv6 = false;
  config.dns = {
    enable: true,
    ipv6: false,
    "enhanced-mode": "fake-ip",
    "fake-ip-range": "198.18.0.1/16",
    "fake-ip-filter": [
      "*.lan", "*.local", "localhost", "localhost.ptlogin2.qq.com",
      "time.*.com", "time.*.gov", "ntp.*.com", "ntp.*.org",
      "+.stun.*.*", "+.stun.*.*.*", "stun.*.*", "stun.*.*.*",
      "*.battlenet.com", "*.blizzard.com",
      "*.srv.nintendo.net", "*.stun.playstation.net", "+.sonyentertainmentnetwork.com",
      "*.xboxlive.com",
      "*.msftconnecttest.com", "*.msftncsi.com",
      "*.music.163.com", "*.126.net"
    ],
    "use-hosts": true,
    "respect-rules": true,
    "default-nameserver": ["223.5.5.5", "119.29.29.29"],
    nameserver: ["https://dns.alidns.com/dns-query", "https://doh.pub/dns-query"],
    "proxy-server-nameserver": ["https://dns.alidns.com/dns-query", "https://doh.pub/dns-query"],
    "nameserver-policy": {
      "geosite:cn,private": ["https://dns.alidns.com/dns-query", "https://doh.pub/dns-query"],
      "geosite:geolocation-!cn": ["https://dns.cloudflare.com/dns-query", "https://dns.google/dns-query"]
    }
  };

  return config;
}
