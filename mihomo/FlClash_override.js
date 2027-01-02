// ★ YM版本 2027-01-02 · 指纹 23381fb9（日期=本文件内容最后更新日；与仓库 VERSIONS.md 同指纹=最新版）
// FlClash 覆写脚本 - qi 全功能版 v3.10 (省额度版, 基于 v3.7 改)
// v3.10: 只修正则捕获组超限 (2026-12-30 Bettbox 真机报 JS Script Error:
//       too many captures): 地区识别扩到全城市码后美国组一条正则 267 个
//       捕获组, 超 QuickJS 等引擎上限。过滤正则只做 test 不取捕获内容,
//       全家族统一转非捕获组 (?:...), 语义不变、新旧输出逐字一致;
//       JS 里内联关 i 修饰写法一并去掉 (旧引擎不认)。分组/规则/DNS/
//       测速节奏与 v3.9 完全一致。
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
//       ①测速地址 cp.cloudflare.com -> 必应图标测速（非204路径防假活，2027-01-01同类审计）:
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
// 🛡️ 故障转移 interval 600→300、max-failed-times 3→2，顺位 fallback 补 expected-status: 200；
// 2026-12-31 站长定测速：自动/地区 interval=7200 秒（120 分钟）、13顺位 fallback interval=600 秒（10 分钟，2027-01-02 真机卡泰国修复：顺位只测地区代表、结果有效期 7200 秒太长会卡错地区），故障转移/负载均衡 interval=0（停自动测速）；204路径、consistent-hashing、默认分组与兜底全不动。
function main(config) {
  if (!config || !Array.isArray(config.proxies) || config.proxies.length === 0) {
    return config;
  }

  var allNames = config.proxies.map(function (p) { return p && p.name; }).filter(Boolean);

  // 只过滤明显不是节点的信息条目, 其余全保留(包括家宽/住宅)
  var excludeRe = /(?:剩余流量|流量剩余|距离下次重置|下次重置|流量重置|重置时间|到期|过期|有效期|官网|官方网站|请更新订阅|更新订阅|订阅信息|账户信息|套餐[:：]|续费|倍率提示|剩余天数|剩余[:：]|已用流量|总流量|余额[:：]|expire|remaining traffic|traffic reset|subscription info)/i;
  var usable = allNames.filter(function (n) { return !excludeRe.test(n); });
  var pool = usable.length > 0 ? usable : allNames;

  // ---------- v3.5 规矩二: 家宽/住宅只许手动 ----------
  // autoPool 是剔除家宽后的池子: 一切自动组(自动选择/故障转移/负载均衡/
  // 各地区自动组/倍率与优选IP的自动组)只准用它; 家宽节点只进
  // 「🏠 家宽节点」和「👋 手动选择」两个纯手动组。
  var homeRe = /(?:家宽|住宅|家庭宽带|家用宽带|家庭网络|residential|home broadband|home ip)/i;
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
  var hkTwRe = /(?:🇭🇰|香港|港线|Hong ?Kong|(?:^|[^A-Za-z0-9])HKG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HKCN(?:[^A-Za-z]|$)|🇹🇼|台湾|臺灣|台北|臺北|台中|高雄|新北|桃园|Taiwan|Taichung|(?:^|[^A-Za-z0-9])TPE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KHH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])RMQ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TSA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TWCN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TW(?:[^A-Za-z]|$))/i;
  var cnExitRe = /(?:^|[^A-Za-z0-9])[A-Z]{3}-CN(?:[^A-Za-z]|$)/; // 机房码-CN=中国出口,不进全局自动池(手动保留)
  var globalAutoPool = autoPool.filter(function (n) { return !hkTwRe.test(n) && !cnExitRe.test(n); });
  var autoMembers = globalAutoPool.length > 0 ? globalAutoPool : (pool.some(isHome) ? ["🏠 家宽节点"] : ["👋 手动选择"]);

  var TEST_URL = "https://www.bing.com/favicon.ico";
  function autoGroup(name, members, tolerance) {
    return {
      name: name, type: "url-test", proxies: members,
      url: TEST_URL, interval: 7200, tolerance: tolerance || 50,
      lazy: true, timeout: 5000, "max-failed-times": 3
    };
  }

  // ---------- 地区分组(通用识别: 国旗/中文/英文/城市/机场代码/缩写) ----------
  var regions = [
    { label: "🇭🇰 香港",   re: /(?:🇭🇰|(?:^|[^A-Za-z0-9])HKG(?:[^A-Za-z]|$)|香港|港线|(?:^|[^A-Za-z0-9])HKCN(?:[^A-Za-z]|$)|港线|(?:^|[^A-Za-z0-9])HKCN(?:[^A-Za-z]|$)|Hong\s?Kong|(?:^|[^A-Za-z0-9])HK(?:[^A-Za-z]|$))/i },
    { label: "🇹🇼 台湾",   re: /(?:🇹🇼|(?:^|[^A-Za-z0-9])TNN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TXG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HUN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CYI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Tainan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Taoyuan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Hsinchu(?:[^A-Za-z]|$)|台南|桃园|新竹|彰化|(?:^|[^A-Za-z0-9])TPE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KHH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])RMQ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TSA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Taichung(?:[^A-Za-z]|$)|台中|台湾|(?:^|[^A-Za-z0-9])TWCN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TWCN(?:[^A-Za-z]|$)|臺灣|台北|臺北|高雄|新北|桃园|(?:^|[^A-Za-z])Taiwan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TW(?:[^A-Za-z]|$))/i },
    { label: "🇯🇵 日本",   re: /(?:🇯🇵|(?:^|[^A-Za-z0-9])ITM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])UKB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HIJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TAK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])AOJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HKD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KMJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KOJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KMI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])OIT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NGS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TOY(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KMQ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])FSZ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])IBR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HSG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MMY(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ISG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kobe(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Hiroshima(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Takamatsu(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Aomori(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Hakodate(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kumamoto(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kagoshima(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Miyazaki(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Oita(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Nagasaki(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Toyama(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Komatsu(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Shizuoka(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Ibaraki(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Saga(?:[^A-Za-z]|$)|神户|广岛|高松|青森|函馆|熊本|鹿儿岛|宫崎|大分|长崎|富山|小松|静冈|茨城|佐贺|埼玉|川日|沪日|深日|(?:^|[^A-Za-z0-9])NRT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HND(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KIX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NGO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])FUK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CTS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])OKA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SDJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Sapporo(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Okinawa(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Sendai(?:[^A-Za-z]|$)|札幌|冲绳|仙台|日本|(?:^|[^A-Za-z0-9])JPCN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])JPCN(?:[^A-Za-z]|$)|东京|東京|大阪|名古屋|福冈|(?:^|[^A-Za-z0-9])Japan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Tokyo(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Osaka(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Fukuoka(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Nagoya(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Nagoya(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])JP(?:[^A-Za-z]|$))/i },
    { label: "🇰🇷 韩国",   re: /(?:🇰🇷|(?:^|[^A-Za-z0-9])TAE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KWJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])RSU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])USN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CJJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MWX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Daegu(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Gwangju(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Yeosu(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Ulsan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Cheongju(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Incheon(?:[^A-Za-z]|$)|大邱|光州|丽水|蔚山|清州|仁川|春川|(?:^|[^A-Za-z0-9])ICN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GMP(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PUS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CJU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Busan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Jeju(?:[^A-Za-z]|$)|济州|韩国|(?:^|[^A-Za-z0-9])KRCN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KRCN(?:[^A-Za-z]|$)|韓國|首尔|首爾|釜山|(?:^|[^A-Za-z0-9])Korea(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Seoul(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KR(?:[^A-Za-z]|$))/i },
    { label: "🇸🇬 新加坡", re: /(?:🇸🇬|(?:^|[^A-Za-z0-9])SIN(?:[^A-Za-z]|$)|新加坡|(?:^|[^A-Za-z0-9])SGCN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SGCN(?:[^A-Za-z]|$)|狮城|獅城|(?:^|[^A-Za-z0-9])Singapore(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SG(?:[^A-Za-z]|$))/i },
    { label: "🇲🇾 马来西亚", re: /(?:🇲🇾|(?:^|[^A-Za-z0-9])KCH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MYY(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SDK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TWU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LGK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])IPH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KBR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])AOR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MKZ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kuching(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Miri(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Sandakan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Tawau(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Langkawi(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Ipoh(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kota\s?Bharu(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Alor\s?Setar(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Malacca(?:[^A-Za-z]|$)|古晋|美里|山打根|斗湖|兰卡威|怡保|哥打巴鲁|马六甲|沙巴|砂拉越|(?:^|[^A-Za-z0-9])KUL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PEN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])JHB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BKI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Penang(?:[^A-Za-z]|$)|Johor\s?Bahru|槟城|新山|马来西亚|大马|大马|馬來西亞|吉隆坡|(?:^|[^A-Za-z0-9])Malaysia(?:[^A-Za-z]|$)|Kuala\s?Lumpur|(?:^|[^A-Za-z0-9])MY(?:[^A-Za-z]|$))/i },
    { label: "🇹🇭 泰国",   re: /(?:🇹🇭|(?:^|[^A-Za-z0-9])USM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KBV(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])UTH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HDY(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CEI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NST(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])UBP(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KKC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Koh\s?Samui(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Krabi(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Udon\s?Thani(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Hat\s?Yai(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Chiang\s?Rai(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Surat\s?Thani(?:[^A-Za-z]|$)|苏梅岛|甲米|乌隆他尼|合艾|清莱|素叻他尼|(?:^|[^A-Za-z0-9])BKK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DMK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CNX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HKT(?:[^A-Za-z]|$)|Chiang\s?Mai|(?:^|[^A-Za-z])Phuket(?:[^A-Za-z]|$)|清迈|普吉|泰国|泰國|曼谷|(?:^|[^A-Za-z0-9])Thailand(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Bangkok(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TH(?:[^A-Za-z]|$))/i },
    { label: "🇻🇳 越南",   re: /(?:🇻🇳|(?:^|[^A-Za-z0-9])PQC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])VCA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HPH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])UIH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])VII(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Phu\s?Quoc(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Can\s?Tho(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Haiphong(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Quy\s?Nhon(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Vinh(?:[^A-Za-z]|$)|富国岛|芹苴|海防|归仁|(?:^|[^A-Za-z0-9])SGN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HAN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DAD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CXR(?:[^A-Za-z]|$)|Da\s?Nang|岘港|越南|胡志明|河内|河內|(?:^|[^A-Za-z0-9])Vietnam(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Hanoi(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])VN(?:[^A-Za-z]|$))/i },
    { label: "🇮🇩 印尼",   re: /(?:🇮🇩|(?:^|[^A-Za-z0-9])SUB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])UPG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KNO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BPN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PLM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SRG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])JOG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BTH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PKU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PNK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Surabaya(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Makassar(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Medan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Balikpapan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Palembang(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Semarang(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Yogyakarta(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Batam(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Pekanbaru(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Pontianak(?:[^A-Za-z]|$)|泗水|望加锡|棉兰|巴厘巴板|巨港|三宝垄|日惹|巴淡|坤甸|(?:^|[^A-Za-z0-9])CGK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DPS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Bali(?:[^A-Za-z]|$)|巴厘岛|印尼|印度尼西亚|雅加达|(?:^|[^A-Za-z0-9])Indonesia(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Jakarta(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ID(?:[^A-Za-z]|$))/i },
    { label: "🇵🇭 菲律宾", re: /(?:🇵🇭|(?:^|[^A-Za-z0-9])DVO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ILO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BCD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PPS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TAG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ZAM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GES(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Davao(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Iloilo(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Bacolod(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Palawan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Tagbilaran(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Zamboanga(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])General\s?Santos(?:[^A-Za-z]|$)|达沃|怡朗|巴科洛德|巴拉望|三宝颜|(?:^|[^A-Za-z0-9])MNL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CEB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CRK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Cebu(?:[^A-Za-z]|$)|宿务|菲律宾|菲律賓|马尼拉|(?:^|[^A-Za-z0-9])Philippines(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Manila(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PH(?:[^A-Za-z]|$))/i },
    { label: "🇮🇳 印度",   re: /(?:🇮🇳|(?:^|[^A-Za-z0-9])PNQ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])AMD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])COK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TRV(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GOI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])JAI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LKO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PAT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GAU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Pune(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Ahmedabad(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kochi(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Trivandrum(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Goa(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Jaipur(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Lucknow(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Patna(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Guwahati(?:[^A-Za-z]|$)|浦那|艾哈迈达巴德|科钦|果阿|斋浦尔|勒克瑙|(?:^|[^A-Za-z0-9])DEL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BOM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BLR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HYD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MAA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CCU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Bangalore(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Bengaluru(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Hyderabad(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Chennai(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Kolkata(?:[^A-Za-z]|$)|班加罗尔|海得拉巴|金奈|加尔各答|印度(?!尼西亚)|孟买|孟買|德里|(?:^|[^A-Za-z0-9])India(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Delhi(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Mumbai(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])IN(?:[^A-Za-z]|$))/i },
    { label: "🇦🇺 澳大利亚", re: /(?:🇦🇺|(?:^|[^A-Za-z0-9])OOL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CNS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HBA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DRW(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TSV(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Gold\s?Coast(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Cairns(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Hobart(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Darwin(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Townsville(?:[^A-Za-z]|$)|黄金海岸|凯恩斯|霍巴特|达尔文|(?:^|[^A-Za-z0-9])SYD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MEL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BNE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PER(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ADL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CBR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Perth(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Adelaide(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Canberra(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Brisbane(?:[^A-Za-z]|$)|珀斯|阿德莱德|堪培拉|布里斯班|澳大利亚|澳洲|悉尼|墨尔本|墨爾本|(?:^|[^A-Za-z0-9])Australia(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Sydney(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Melbourne(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])AU(?:[^A-Za-z]|$))/i },
    { label: "🇺🇸 美国",   re: /(?:🇺🇸|(?:^|[^A-Za-z0-9])LGA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SNA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ONT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BUR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LGB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])OAK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SMF(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])RNO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BOI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ABQ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TUS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ELP(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SAT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])OKC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TUL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MCI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])STL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])IND(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CMH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CLE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PIT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CVG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MEM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SDF(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BHM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MSY(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])JAX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])FLL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TPA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MCO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])RDU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ORF(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])RIC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BUF(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ALB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PVD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BDL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PWM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GRR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DSM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])OMA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ICT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])FAR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BIL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GEG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])EUG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])FAT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PSP(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SBA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Fremont(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Santa\s?Clara(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Oregon(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Virginia(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Texas(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Florida(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])California(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Nevada(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Arizona(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Colorado(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Utah(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Georgia(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Illinois(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Ohio(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Michigan(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Pennsylvania(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Tennessee(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kentucky(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Louisiana(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Alabama(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Mississippi(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Arkansas(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Missouri(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kansas(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Nebraska(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Iowa(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Wisconsin(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Minnesota(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Indiana(?:[^A-Za-z]|$)|波特兰|俄勒冈|凤凰城|费利蒙|圣克拉拉|拉斯维加斯|休斯顿|波士顿|丹佛|亚特兰大|华盛顿|奥斯汀|圣地亚哥|底特律|明尼阿波利斯|夏洛特|纳什维尔|费城|巴尔的摩|檀香山|萨克拉门托|盐湖城|美西|美东|美中|(?:^|[^A-Za-z0-9])LAX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SFO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SJC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SEA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ORD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DFW(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])JFK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])EWR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])IAD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MIA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ATL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PHX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])IAH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BOS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DEN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PDX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SLC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LAS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SAN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DTW(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MSP(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CLT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BNA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])AUS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DAL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HOU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])PHL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BWI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DCA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MDW(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HNL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ANC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Austin(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Denver(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Boston(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Phoenix(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Houston(?:[^A-Za-z]|$)|Las\s?Vegas|San\s?Diego|(?:^|[^A-Za-z0-9])Detroit(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Minneapolis(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Charlotte(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Nashville(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Philadelphia(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Baltimore(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Honolulu(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Sacramento(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Portland(?:[^A-Za-z]|$)|Salt\s?Lake\s?City|美国|(?:^|[^A-Za-z0-9])USCN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])USCN(?:[^A-Za-z]|$)|美國|旧金山|舊金山|洛杉矶|洛杉磯|纽约|紐約|硅谷|矽谷|圣何塞|聖何塞|西雅图|芝加哥|达拉斯|達拉斯|迈阿密|United\s?States|(?:^|[^A-Za-z0-9])Miami(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Atlanta(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Washington(?:[^A-Za-z]|$)|Los\s?Angeles|New\s?York|San\s?Jose|San\s?Francisco|(?:^|[^A-Za-z0-9])Seattle(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Chicago(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Dallas(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])US(?:[^A-Za-z]|$))/i },
    { label: "🇨🇦 加拿大", re: /(?:🇨🇦|(?:^|[^A-Za-z0-9])YWG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YQB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YHZ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YXE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YQR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YLW(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YXX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YQT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YQM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Winnipeg(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Quebec\s?City(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Halifax(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Saskatoon(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Regina(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Kelowna(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Abbotsford(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Thunder\s?Bay(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Moncton(?:[^A-Za-z]|$)|温尼伯|魁北克|哈利法克斯|萨斯卡通|里贾纳|基洛纳|(?:^|[^A-Za-z0-9])YYZ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YVR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YUL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YYC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YOW(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])YEG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Montreal(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Calgary(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Ottawa(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Edmonton(?:[^A-Za-z]|$)|蒙特利尔|卡尔加里|渥太华|加拿大|多伦多|多倫多|温哥华|溫哥華|(?:^|[^A-Za-z0-9])Canada(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Canadian(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Canadian(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Toronto(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Vancouver(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CA(?:[^A-Za-z]|$))/i },
    { label: "🇬🇧 英国",   re: /(?:🇬🇧|(?:^|[^A-Za-z0-9])LGW(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])STN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LTN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MAN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BRS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LPL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NCL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LBA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])EMA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SOU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ABZ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])INV(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BFS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BHD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CWL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Birmingham(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Bristol(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Liverpool(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Newcastle(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Leeds(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Southampton(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Aberdeen(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Inverness(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Belfast(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Cardiff(?:[^A-Za-z]|$)|伯明翰|布里斯托|利物浦|纽卡斯尔|利兹|南安普顿|阿伯丁|贝尔法斯特|加的夫|(?:^|[^A-Za-z0-9])LHR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])EDI(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GLA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BHX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Manchester(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Edinburgh(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Glasgow(?:[^A-Za-z]|$)|曼彻斯特|爱丁堡|格拉斯哥|英国|英國|伦敦|倫敦|(?:^|[^A-Za-z0-9])London(?:[^A-Za-z]|$)|United\s?Kingdom|(?:^|[^A-Za-z0-9])Britain(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])British(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])British(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])UK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GB(?:[^A-Za-z]|$))/i },
    { label: "🇩🇪 德国",   re: /(?:🇩🇪|(?:^|[^A-Za-z0-9])CGN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HAJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NUE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LEJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DRS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DTM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HHN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])FKB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NRN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Dusseldorf(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Hannover(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Nuremberg(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Leipzig(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Dresden(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Dortmund(?:[^A-Za-z]|$)|杜塞尔多夫|汉诺威|纽伦堡|莱比锡|德累斯顿|多特蒙德|(?:^|[^A-Za-z0-9])FRA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MUC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BER(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])HAM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DUS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])STR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Berlin(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Munich(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Hamburg(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Stuttgart(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Cologne(?:[^A-Za-z]|$)|柏林|汉堡|斯图加特|科隆|德国|德國|法兰克福|法蘭克福|慕尼黑|(?:^|[^A-Za-z0-9])Germany(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])German(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])German(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Frankfurt(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DE(?:[^A-Za-z]|$))/i },
    { label: "🇫🇷 法国",   re: /(?:🇫🇷|(?:^|[^A-Za-z0-9])TLS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BOD(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NTE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SXB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BVA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LIL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BIQ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])AJA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BIA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Toulouse(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Bordeaux(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Nantes(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Strasbourg(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Lille(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Biarritz(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Ajaccio(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Bastia(?:[^A-Za-z]|$)|图卢兹|波尔多|南特|斯特拉斯堡|里尔|(?:^|[^A-Za-z0-9])CDG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ORY(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NCE(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LYS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MRS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Nice(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Lyon(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Marseille(?:[^A-Za-z]|$)|尼斯|里昂|马赛|法国|法國|巴黎|(?:^|[^A-Za-z0-9])France(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])French(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])French(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Paris(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])FR(?:[^A-Za-z]|$))/i },
    { label: "🇳🇱 荷兰",   re: /(?:🇳🇱|(?:^|[^A-Za-z0-9])GRQ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MST(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Groningen(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Maastricht(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Utrecht(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Hague(?:[^A-Za-z]|$)|格罗宁根|马斯特里赫特|乌得勒支|海牙|(?:^|[^A-Za-z0-9])AMS(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])RTM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])EIN(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Rotterdam(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Eindhoven(?:[^A-Za-z]|$)|鹿特丹|荷兰|荷蘭|阿姆斯特丹|(?:^|[^A-Za-z0-9])Netherlands(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Dutch(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Dutch(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Amsterdam(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])NL(?:[^A-Za-z]|$))/i },
    { label: "🇷🇺 俄罗斯", re: /(?:🇷🇺|(?:^|[^A-Za-z0-9])DME(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])VKO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])OVB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SVX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KRR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])AER(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ROV(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])UFA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CEK(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KUF(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GOJ(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Novosibirsk(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Yekaterinburg(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Krasnodar(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Sochi(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Rostov(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Ufa(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Chelyabinsk(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Samara(?:[^A-Za-z]|$)|新西伯利亚|叶卡捷琳堡|克拉斯诺达尔|索契|罗斯托夫|乌法|车里雅宾斯克|萨马拉|(?:^|[^A-Za-z0-9])SVO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])LED(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])KZN(?:[^A-Za-z]|$)|Saint\s?Petersburg|(?:^|[^A-Za-z0-9])Kazan(?:[^A-Za-z]|$)|圣彼得堡|喀山|俄罗斯|俄羅斯|莫斯科|(?:^|[^A-Za-z0-9])Russia(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Moscow(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])RU(?:[^A-Za-z]|$))/i },
    { label: "🇹🇷 土耳其", re: /(?:🇹🇷|(?:^|[^A-Za-z0-9])ESB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])DLM(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BJV(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TZX(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GZT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Ankara(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Dalaman(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Bodrum(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Trabzon(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Gaziantep(?:[^A-Za-z]|$)|安卡拉|达拉曼|博德鲁姆|特拉布宗|(?:^|[^A-Za-z0-9])IST(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SAW(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])AYT(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])ADB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Antalya(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Izmir(?:[^A-Za-z]|$)|安塔利亚|伊兹密尔|土耳其|伊斯坦布尔|(?:^|[^A-Za-z0-9])Turkey(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Turkish(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Turkish(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])Istanbul(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])TR(?:[^A-Za-z]|$))/i },
    { label: "🇧🇷 巴西",   re: /(?:🇧🇷|(?:^|[^A-Za-z0-9])CGH(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SDU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])FOR(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])SSA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])REC(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])POA(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CWB(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])MAO(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BEL(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])VCP(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])CNF(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Fortaleza(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Salvador(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Recife(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Curitiba(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Manaus(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Belem(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Campinas(?:[^A-Za-z]|$)|(?:^|[^A-Za-z])Belo\s?Horizonte(?:[^A-Za-z]|$)|福塔莱萨|萨尔瓦多|累西腓|库里蒂巴|马瑙斯|贝伦|坎皮纳斯|贝洛奥里藏特|(?:^|[^A-Za-z0-9])GRU(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])GIG(?:[^A-Za-z]|$)|(?:^|[^A-Za-z0-9])BSB(?:[^A-Za-z]|$)|Rio\s?de\s?Janeiro|(?:^|[^A-Za-z0-9])Brasilia(?:[^A-Za-z]|$)|里约热内卢|巴西利亚|巴西|圣保罗|聖保羅|(?:^|[^A-Za-z0-9])Brazil(?:[^A-Za-z]|$)|Sao\s?Paulo|(?:^|[^A-Za-z0-9])BR(?:[^A-Za-z]|$))/i }
  ];

  var FAR_REGIONS = { "🇮🇳 印度": 1, "🇦🇺 澳大利亚": 1, "🇺🇸 美国": 1, "🇨🇦 加拿大": 1, "🇬🇧 英国": 1, "🇩🇪 德国": 1, "🇫🇷 法国": 1, "🇳🇱 荷兰": 1, "🇷🇺 俄罗斯": 1, "🇹🇷 土耳其": 1, "🇧🇷 巴西": 1 }; // 远区自动 tolerance=100，近区 50（2026-12-15 调优）
  var assigned = {};
  var regionSelectors = [];
  var regionGroups = [];
  regions.forEach(function (r) {
    var members = autoPool.filter(function (n) {
      if (assigned[n]) return false;
      // 出口码优先: 机房码-国家码(如 CDG-DE/LAX-CN)以第二个码为准;
      // HKG-CN/TPE-CN 例外仍算港/台(手动组),其余 CN 出口不进任何地区组
      var exitM = n.match(/(?:^|[^A-Za-z0-9])[A-Z]{3}-([A-Z]{2})(?:[^A-Za-z]|$)/);
      if (exitM) {
        var ccMap = {"香港":"HK","台湾":"TW","日本":"JP","韩国":"KR","新加坡":"SG","马来西亚":"MY","泰国":"TH","越南":"VN","印尼":"ID","菲律宾":"PH","印度":"IN","澳大利亚":"AU","美国":"US","加拿大":"CA","英国":"GB","德国":"DE","法国":"FR","荷兰":"NL","俄罗斯":"RU","土耳其":"TR","巴西":"BR"};
        var myCc = null;
        for (var k in ccMap) if (r.label.indexOf(k) >= 0) myCc = ccMap[k];
        var exitCc = exitM[1] === "UK" ? "GB" : exitM[1];
        var hkTwCn = exitCc === "CN" && (myCc === "HK" || myCc === "TW");
        if (!hkTwCn && exitCc !== myCc) return false;
      }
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
    url: TEST_URL, interval: 0, lazy: true, timeout: 5000, "max-failed-times": 2, "expected-status": 200
  });
  groups.push({
    name: LB, type: "load-balance", strategy: "consistent-hashing", proxies: autoMembers.slice(),
    url: TEST_URL, interval: 0, lazy: true, timeout: 5000, "expected-status": 200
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
    "🤖 AI服务":   ["🇺🇸 美国", "🇯🇵 日本", "🇸🇬 新加坡", "🇰🇷 韩国", "🇲🇾 马来西亚", "🇹🇭 泰国"],
    "📺 YouTube":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "🔍 Google服务":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "🔔 FCM推送":   ["🇸🇬 新加坡", "🇯🇵 日本", "🇺🇸 美国", "🇰🇷 韩国"],
    "✈️ Telegram":   ["🇸🇬 新加坡", "🇺🇸 美国", "🇯🇵 日本", "🇰🇷 韩国"],
    "🎬 流媒体":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "🎮 游戏平台":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "🐙 GitHub":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "📱 社交媒体":   ["🇯🇵 日本", "🇸🇬 新加坡", "🇺🇸 美国", "🇰🇷 韩国"],
    "💰 支付平台":   ["🇺🇸 美国", "🇨🇦 加拿大", "🇬🇧 英国", "🇩🇪 德国"],
    "₿ 加密货币":   ["🇺🇸 美国", "🇨🇦 加拿大", "🇬🇧 英国", "🇩🇪 德国"],
    "⏩ 测速":   [],
    "🐟 漏网之鱼":   ["🇸🇬 新加坡", "🇯🇵 日本", "🇺🇸 美国", "🇰🇷 韩国"]
  };
  var NO_TAIL = {"🤖 AI服务":1,"📺 YouTube":1,"🔍 Google服务":1,"🎬 流媒体":1,"🎮 游戏平台":1,"🐙 GitHub":1,"📱 社交媒体":1,"💰 支付平台":1,"₿ 加密货币":1,"⏩ 测速":1}; // 2027-01-02 YM定顺位链全长写死不接长尾
  function chainGroup(svcName) {
    var members = [];
    chainDefs[svcName].concat(NO_TAIL[svcName] ? [] : CHAIN_TAIL).forEach(function (r) {
      if ((r === MAIN || regionSelectors.indexOf(r) >= 0) && members.indexOf(r) < 0) members.push(r);
    });
    members.push(MAIN);
    return {
      name: svcName + "·顺位", type: "fallback", proxies: members,
      url: TEST_URL, interval: 600, lazy: true, timeout: 5000, "expected-status": 200, "max-failed-times": 3, "expected-status": 200
    };
  }
  var serviceGroups = [
    { name: "🤖 AI服务", proxies: svcOptions(["🇺🇸 美国"], "🤖 AI服务·顺位", "🇺🇸 美国") },
    { name: "📺 YouTube", proxies: svcOptions(["🇯🇵 日本", "🇭🇰 香港"], "📺 YouTube·顺位", "🇯🇵 日本") },
    { name: "🔍 Google服务", proxies: svcOptions(["🇭🇰 香港"], "🔍 Google服务·顺位", MAIN) },
    { name: "🔔 FCM推送", proxies: svcOptions([FALLBACK], "🔔 FCM推送·顺位") },
    { name: "✈️ Telegram", proxies: svcOptions(["🇸🇬 新加坡"], "✈️ Telegram·顺位") },
    { name: "🎬 流媒体", proxies: svcOptions(["🇯🇵 日本", "🇸🇬 新加坡"], "🎬 流媒体·顺位", MAIN) },
    { name: "🎮 游戏平台", proxies: svcOptions(["🇯🇵 日本"], "🎮 游戏平台·顺位", MAIN) },
    { name: "🐙 GitHub", proxies: svcOptions([MAIN], "🐙 GitHub·顺位", MAIN) },
    { name: "📱 社交媒体", proxies: svcOptions(["🇯🇵 日本", "🇺🇸 美国"], "📱 社交媒体·顺位", "🇯🇵 日本") },
    { name: "💰 支付平台", proxies: svcOptions(["🇺🇸 美国"], "💰 支付平台·顺位", "🇺🇸 美国") },
    { name: "₿ 加密货币", proxies: svcOptions(["🇺🇸 美国"], "₿ 加密货币·顺位", "🇺🇸 美国") },
    { name: "⏩ 测速", proxies: svcOptions([MAIN, "DIRECT"], "⏩ 测速·顺位", MAIN) },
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
    UnBan: adProvider("https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@a901ebd628df/Clash/UnBan.list", "UnBan.list"),
    BanAD: adProvider("https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@a901ebd628df/Clash/BanAD.list", "BanAD.list"),
    BanProgramAD: adProvider("https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@a901ebd628df/Clash/BanProgramAD.list", "BanProgramAD.list"),
    BanEasyList: adProvider("https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@a901ebd628df/Clash/BanEasyList.list", "BanEasyList.list"),
    // 秋风去广告(AWAvenue): 与 YAML 版 rule-provider 同名/同 behavior/同 interval,
    // format 为 yaml(与 YAML 版一致), 规则位置见下面 rules(白名单之后、服务分流之前)。
    TelegramBM: adProvider("https://cdn.jsdelivr.net/gh/blackmatrix7/ios_rule_script@0b6897dc17e0/rule/Clash/Telegram/Telegram.yaml", "TelegramBM.yaml", "yaml"),
    // 秋风三档可选（默认完整版不动；换档只换下一行文件名、只用一份）：
    // 纯广告: https://cdn.jsdelivr.net/gh/TG-Twilight/AWAvenue-Ads-Rule@0fa882e1479d/Filters/AWAvenue-Ads-Rule-Clash-Classical-Only.Ads.yaml
    // 广告+隐私: https://cdn.jsdelivr.net/gh/TG-Twilight/AWAvenue-Ads-Rule@0fa882e1479d/Filters/AWAvenue-Ads-Rule-Clash-Classical-No.Unwelcome.yaml
    // 广告+不受欢迎: https://cdn.jsdelivr.net/gh/TG-Twilight/AWAvenue-Ads-Rule@0fa882e1479d/Filters/AWAvenue-Ads-Rule-Clash-Classical-No.Privacy.yaml
    AWAvenue: adProvider("https://cdn.jsdelivr.net/gh/TG-Twilight/AWAvenue-Ads-Rule@0fa882e1479d/Filters/AWAvenue-Ads-Rule-Clash-Classical.yaml", "AWAvenue.yaml", "yaml")
  };

  // ---------- 分流规则(顺序即优先级) ----------
  config.rules = [
    // 防误杀白名单最先
    "RULE-SET,UnBan,DIRECT",
    // 去广告: 程序广告(APP开屏/内嵌) + 秋风去广告补强 + 广告域名 + EasyList + 内置广告分类
    "RULE-SET,BanProgramAD,🍃 应用净化",
    // TikTok 功能域名防误杀（2026-12-16 真机）：log/tnc 被广告集误拦（tnc 断了观看记录/推荐坏），须压在广告集之前走社交媒体；ads/analytics 等广告域名仍拦
    // TestFlight/App Store 接口国内直连白屏转圈（2026-12-28 真机）：接口走节点选择，下载 CDN 留苹果服务直连不烧节点额度；压广告集之前防误杀
    "DOMAIN-SUFFIX,testflight.apple.com,🚀 节点选择",
    "DOMAIN-SUFFIX,itunes.apple.com,🚀 节点选择",
    "DOMAIN-SUFFIX,apps.apple.com,🚀 节点选择",
    "DOMAIN-SUFFIX,appstoreconnect.apple.com,🚀 节点选择",
    "DOMAIN-SUFFIX,mzstatic.com,🍎 苹果服务",
    "DOMAIN-SUFFIX,cdn-apple.com,🍎 苹果服务",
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
    "DOMAIN-SUFFIX,302.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,firefly.adobe.io,🤖 AI服务",
    "DOMAIN,api.inferera.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aihubmix.com,🤖 AI服务",
    "DOMAIN,aws-language-servers.us-east-1.amazonaws.com,🤖 AI服务",
    "DOMAIN,aws-toolkit-language-servers.amazonaws.com,🤖 AI服务",
    "DOMAIN,client-telemetry.us-east-1.amazonaws.com,🤖 AI服务",
    "DOMAIN,codewhisperer.us-east-1.amazonaws.com,🤖 AI服务",
    "DOMAIN,cognito-identity.us-east-1.amazonaws.com,🤖 AI服务",
    "DOMAIN,idetoolkits-hostedfiles.amazonaws.com,🤖 AI服务",
    "DOMAIN,idetoolkits.amazonwebservices.com,🤖 AI服务",
    "DOMAIN,q-developer-integration.us-east-1.api.aws,🤖 AI服务",
    "DOMAIN-SUFFIX,augmentcode.com,🤖 AI服务",
    "DOMAIN-SUFFIX,bfl.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,bytegate-sg.byteintlapi.com,🤖 AI服务",
    "DOMAIN-SUFFIX,cici.com,🤖 AI服务",
    "DOMAIN-SUFFIX,ciciai.com,🤖 AI服务",
    "DOMAIN-SUFFIX,ciciaicdn.com,🤖 AI服务",
    "DOMAIN-SUFFIX,dola.com,🤖 AI服务",
    "DOMAIN-SUFFIX,marscode.com,🤖 AI服务",
    "DOMAIN-SUFFIX,trae-api-sg.mchost.guru,🤖 AI服务",
    "DOMAIN-SUFFIX,trae.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,traecdn.ai,🤖 AI服务",
    "DOMAIN,ark.ap-southeast.bytepluses.com,🤖 AI服务",
    "DOMAIN,ark-acg-ap-southeast-1.tos-ap-southeast-1.volces.com,🤖 AI服务",
    "DOMAIN,ark-content-generation-ap-southeast-1.tos-ap-southeast-1.volces.com,🤖 AI服务",
    "DOMAIN,ark-content-generation-v2-ap-southeast-1.tos-ap-southeast-1.volces.com,🤖 AI服务",
    "DOMAIN-SUFFIX,cartesia.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,chutes.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,continue.dev,🤖 AI服务",
    "DOMAIN,d-id-animations-prod.s3.us-west-2.amazonaws.com,🤖 AI服务",
    "DOMAIN,d-id-clips-prod.s3.us-west-2.amazonaws.com,🤖 AI服务",
    "DOMAIN,d-id-public-bucket.s3.us-west-2.amazonaws.com,🤖 AI服务",
    "DOMAIN,d-id-talks-prod.s3.us-west-2.amazonaws.com,🤖 AI服务",
    "DOMAIN-SUFFIX,d-id.com,🤖 AI服务",
    "DOMAIN-SUFFIX,deepgram.com,🤖 AI服务",
    "DOMAIN-SUFFIX,deepinfra.com,🤖 AI服务",
    "DOMAIN-SUFFIX,descript.com,🤖 AI服务",
    "DOMAIN-SUFFIX,elevenlabsusercontent.com,🤖 AI服务",
    "DOMAIN-SUFFIX,elevenmusic.io,🤖 AI服务",
    "DOMAIN-SUFFIX,factory.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,fal.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,fal.media,🤖 AI服务",
    "DOMAIN-SUFFIX,fal.run,🤖 AI服务",
    "DOMAIN-SUFFIX,falrun.com,🤖 AI服务",
    "DOMAIN-SUFFIX,fish.audio,🤖 AI服务",
    "DOMAIN-SUFFIX,gamma.app,🤖 AI服务",
    "DOMAIN-SUFFIX,grammarly.com,🤖 AI服务",
    "DOMAIN-SUFFIX,h2o.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,heygen.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,heygen.com,🤖 AI服务",
    "DOMAIN,images.higgs.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,higgsfield.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,inflection.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,pi.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,invideo.io,🤖 AI服务",
    "DOMAIN-SUFFIX,jasper.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,grazie.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,grazie.aws.intellij.net,🤖 AI服务",
    "DOMAIN-SUFFIX,jetbrains.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,kie.ai,🤖 AI服务",
    "DOMAIN,kieai.redpandaai.co,🤖 AI服务",
    "DOMAIN,static.aiquickdraw.com,🤖 AI服务",
    "DOMAIN,tempfile.aiquickdraw.com,🤖 AI服务",
    "DOMAIN,tempfile.redpandaai.co,🤖 AI服务",
    "DOMAIN-SUFFIX,kilo.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,kilo.codes,🤖 AI服务",
    "DOMAIN-SUFFIX,krea.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,lmarena.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,ltx.io,🤖 AI服务",
    "DOMAIN-SUFFIX,ltx.studio,🤖 AI服务",
    "DOMAIN-SUFFIX,cdn-luma.com,🤖 AI服务",
    "DOMAIN-SUFFIX,lumalabs.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,murf.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,novelai.net,🤖 AI服务",
    "DOMAIN-SUFFIX,novita.ai,🤖 AI服务",
    "DOMAIN,build.nvidia.com,🤖 AI服务",
    "DOMAIN,integrate.api.nvidia.com,🤖 AI服务",
    "DOMAIN-SUFFIX,openart.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,opencode.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,opus.pro,🤖 AI服务",
    "DOMAIN-SUFFIX,otter.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,pixverse.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,qoder.com,🤖 AI服务",
    "DOMAIN-SUFFIX,replicate.delivery,🤖 AI服务",
    "DOMAIN-SUFFIX,replicateassets.com,🤖 AI服务",
    "DOMAIN-SUFFIX,repl.co,🤖 AI服务",
    "DOMAIN-SUFFIX,repl.it,🤖 AI服务",
    "DOMAIN-SUFFIX,replit.app,🤖 AI服务",
    "DOMAIN-SUFFIX,replit.dev,🤖 AI服务",
    "DOMAIN-SUFFIX,runway.com,🤖 AI服务",
    "DOMAIN,dnznrvs05pmza.cloudfront.net,🤖 AI服务",
    "DOMAIN,runway-static-assets.s3.amazonaws.com,🤖 AI服务",
    "DOMAIN-SUFFIX,seaart.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,seaart.me,🤖 AI服务",
    "DOMAIN-SUFFIX,skyreels.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,ampcode.com,🤖 AI服务",
    "DOMAIN-SUFFIX,ampworkers.com,🤖 AI服务",
    "DOMAIN-SUFFIX,cody.dev,🤖 AI服务",
    "DOMAIN-SUFFIX,sourcegraph.com,🤖 AI服务",
    "DOMAIN-SUFFIX,speechify.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,speechify.com,🤖 AI服务",
    "DOMAIN,us-central1-speechifymobile.cloudfunctions.net,🤖 AI服务",
    "DOMAIN-SUFFIX,stableaudio.com,🤖 AI服务",
    "DOMAIN-SUFFIX,synthesia.io,🤖 AI服务",
    "DOMAIN-SUFFIX,tabnine.com,🤖 AI服务",
    "DOMAIN-SUFFIX,together.xyz,🤖 AI服务",
    "DOMAIN-SUFFIX,tripo3d.ai,🤖 AI服务",
    "DOMAIN,ai-gateway.vercel.sh,🤖 AI服务",
    "DOMAIN-SUFFIX,viggle.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,voyageai.com,🤖 AI服务",
    "DOMAIN-SUFFIX,codeiumdata.com,🤖 AI服务",
    "DOMAIN-SUFFIX,anythingllm.com,🤖 AI服务",
    "DOMAIN-SUFFIX,creatify.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,crewai.com,🤖 AI服务",
    "DOMAIN-SUFFIX,hedra.com,🤖 AI服务",
    "DOMAIN,arpeggi-prod-public.s3.us-west-2.amazonaws.com,🤖 AI服务",
    "DOMAIN-SUFFIX,arpeggi.io,🤖 AI服务",
    "DOMAIN-SUFFIX,kits.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,kitsstorage.com,🤖 AI服务",
    "DOMAIN-SUFFIX,magnific.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,magnific.com,🤖 AI服务",
    "DOMAIN-SUFFIX,mureka.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,notegpt.io,🤖 AI服务",
    "DOMAIN-SUFFIX,notegpt.jp,🤖 AI服务",
    "DOMAIN-SUFFIX,rask.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,recraft.ai,🤖 AI服务",
    "DOMAIN,rh-hk-canvas-files.xiaoyaoyou.com,🤖 AI服务",
    "DOMAIN,rh-hk-images.xiaoyaoyou.com,🤖 AI服务",
    "DOMAIN-SUFFIX,runninghub.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,tapnow.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,tapnow.plus,🤖 AI服务",
    "DOMAIN,aigc.s3.amazonaws.com,🤖 AI服务",
    "DOMAIN-SUFFIX,topview.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,topviewai.app,🤖 AI服务",
    "DOMAIN-SUFFIX,typecast.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,vidnoz.com,🤖 AI服务",
    "DOMAIN-SUFFIX,vidu.com,🤖 AI服务",
    "DOMAIN-SUFFIX,vidu.studio,🤖 AI服务",
    "DOMAIN,cdn.wanxai.com,🤖 AI服务",
    "DOMAIN-SUFFIX,wan.video,🤖 AI服务",
    "DOMAIN-SUFFIX,wavespeed.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,youmind.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,youmind.com,🤖 AI服务",
    "DOMAIN-SUFFIX,youmind.site,🤖 AI服务",
    "DOMAIN-SUFFIX,sider.ai,🤖 AI服务",
    "DOMAIN,clawhub.com,🤖 AI服务",
    "DOMAIN,www.clawhub.com,🤖 AI服务",
    "DOMAIN-SUFFIX,clawhub.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,openclaw.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,hermes-agent.nousresearch.com,🤖 AI服务",
    "DOMAIN-SUFFIX,diabrowser.com,🤖 AI服务",
    "DOMAIN-SUFFIX,diabrowser.engineering,🤖 AI服务",
    "DOMAIN-SUFFIX,artificialanalysis.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,acestudio.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,tdacestudio.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aiva.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,akool.com,🤖 AI服务",
    "DOMAIN-SUFFIX,clipdrop.co,🤖 AI服务",
    "DOMAIN-SUFFIX,comfy.org,🤖 AI服务",
    "DOMAIN-SUFFIX,comfyci.org,🤖 AI服务",
    "DOMAIN-SUFFIX,context7.com,🤖 AI服务",
    "DOMAIN-SUFFIX,lovart.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,flora.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,florafauna.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,adaptionlabs.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,mask-api.fe.apple-dns.net,🤖 AI服务",
    "DOMAIN-SUFFIX,mask-api.icloud.com,🤖 AI服务",
    "DOMAIN-SUFFIX,mask-t.apple-dns.net,🤖 AI服务",
    "DOMAIN-SUFFIX,mask.apple-dns.net,🤖 AI服务",
    "DOMAIN-SUFFIX,apple-relay.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,apple-relay.cloudflare.com,🤖 AI服务",
    "DOMAIN-SUFFIX,apple-relay.fastly-edge.com,🤖 AI服务",
    "DOMAIN-SUFFIX,apple-relay.mask.apple-dns.net,🤖 AI服务",
    "DOMAIN-SUFFIX,cp4.cloudflare.com,🤖 AI服务",
    "DOMAIN-SUFFIX,gspe1-ssl.ls.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,api-siri-prod.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,smp-device-content.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,issuer.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,ropes.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,mask-api.fe2.apple-dns.net,🤖 AI服务",
    "DOMAIN-SUFFIX,mask.icloud.com,🤖 AI服务",
    "DOMAIN-SUFFIX,mask-h2.icloud.com,🤖 AI服务",
    "DOMAIN-SUFFIX,app.apple.com,🤖 AI服务",
    "DOMAIN-SUFFIX,apple-carry-relay.cloudflare.com,🤖 AI服务",
    "DOMAIN-SUFFIX,apple-relay.akamaized.net,🤖 AI服务",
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
    "DOMAIN-SUFFIX,bard.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,gemini.gstatic.com,🤖 AI服务",
    "DOMAIN-SUFFIX,ai.studio,🤖 AI服务",
    "DOMAIN-SUFFIX,alkalimakersuite-pa.clients6.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,alkalicore-pa.clients6.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,webchannel-alkalimakersuite-pa.clients6.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,geminiweb-pa.clients6.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,appsgenaiserver-pa.clients6.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,appsgenaiserver-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,geller-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,robinfrontend-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,notebooklm-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,assistant.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aiplatform.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aistudio.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,generativelanguage.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aicode.clients.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aicode.clients6.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aicode.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aida.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aisandbox-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,alkalicore-pa.clients.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,alkalimakersuite-pa.clients.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,alkalimakersuiteapplets.pa.clients.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,alkalimakersuiteapplets.pa.clients6.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,antigravity-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,antigravity.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,antigravity.google,🤖 AI服务",
    "DOMAIN-SUFFIX,cloudaicompanion.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,cloudcode-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,daily-cloudcode-pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,geminiweb-pa.clients.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,notebooklm.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,labstailwind.pa.googleapis.com,🤖 AI服务",
    "DOMAIN-SUFFIX,flow.google,🤖 AI服务",
    "DOMAIN-SUFFIX,jules.google,🤖 AI服务",
    "DOMAIN-SUFFIX,opal.google,🤖 AI服务",
    "DOMAIN-SUFFIX,stitch.withgoogle.com,🤖 AI服务",
    "DOMAIN-SUFFIX,notebook.google,🤖 AI服务",
    "DOMAIN-SUFFIX,claude.com,🤖 AI服务",
    "DOMAIN-SUFFIX,clau.de,🤖 AI服务",
    "DOMAIN-SUFFIX,claude.dev,🤖 AI服务",
    "DOMAIN-SUFFIX,claudeusercontent.com,🤖 AI服务",
    "DOMAIN-SUFFIX,oaiusercontent.com,🤖 AI服务",
    "DOMAIN-SUFFIX,openai.org,🤖 AI服务",
    "DOMAIN-SUFFIX,searchgpt.com,🤖 AI服务",
    "DOMAIN-SUFFIX,chatgpt.site,🤖 AI服务",
    "DOMAIN-SUFFIX,githubcopilot.com,🤖 AI服务",
    "DOMAIN-SUFFIX,copilot-proxy.githubusercontent.com,🤖 AI服务",
    "DOMAIN-SUFFIX,sydney.bing.com,🤖 AI服务",
    "DOMAIN-SUFFIX,imagine.meta.com,🤖 AI服务",
    "DOMAIN-SUFFIX,aidemos.meta.com,🤖 AI服务",
    "DOMAIN-SUFFIX,metaaiusercontent.com,🤖 AI服务",
    "DOMAIN-SUFFIX,grokipedia.com,🤖 AI服务",
    "DOMAIN-SUFFIX,grokusercontent.com,🤖 AI服务",
    "DOMAIN-SUFFIX,perplexity.com,🤖 AI服务",
    "DOMAIN-SUFFIX,poecdn.net,🤖 AI服务",
    "DOMAIN-SUFFIX,hf.space,🤖 AI服务",
    "DOMAIN-SUFFIX,ollama.com,🤖 AI服务",
    "DOMAIN-SUFFIX,lmstudio.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,arena.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,civitai.com,🤖 AI服务",
    "DOMAIN-SUFFIX,duck.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,coze.com,🤖 AI服务",
    "DOMAIN-SUFFIX,dify.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,langchain.com,🤖 AI服务",
    "DOMAIN-SUFFIX,zed.dev,🤖 AI服务",
    "DOMAIN-SUFFIX,cline.bot,🤖 AI服务",
    "DOMAIN-SUFFIX,coderabbit.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,windsurf.build,🤖 AI服务",
    "DOMAIN-SUFFIX,lovable.app,🤖 AI服务",
    "DOMAIN-SUFFIX,v0.app,🤖 AI服务",
    "DOMAIN-SUFFIX,suno.ai,🤖 AI服务",
    "DOMAIN-SUFFIX,elevenlabs.com,🤖 AI服务",
    "DOMAIN-SUFFIX,manuscdn.com,🤖 AI服务",
    "DOMAIN-SUFFIX,kiro.dev,🤖 AI服务",
    "DOMAIN-SUFFIX,webchannel-alkalimakersuite-pa.clients.google.com,🤖 AI服务",
    "DOMAIN-SUFFIX,appsgenaiserver-pa.clients.google.com,🤖 AI服务",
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
    "DOMAIN,nls-gateway-cn-beijing.aliyuncs.com,DIRECT",
    "DOMAIN,nls-gateway-cn-shanghai.aliyuncs.com,DIRECT",
    "DOMAIN,nls-gateway-cn-shenzhen.aliyuncs.com,DIRECT",
    "DOMAIN,nls-meta.cn-shanghai.aliyuncs.com,DIRECT",
    "DOMAIN,ernie.baidu.com,DIRECT",
    "DOMAIN,qianfan.baidubce.com,DIRECT",
    "DOMAIN,wenxin.baidu.com,DIRECT",
    "DOMAIN,aip.baidubce.com,DIRECT",
    "DOMAIN,tsn.baidu.com,DIRECT",
    "DOMAIN-SUFFIX,codebuddy.ai,DIRECT",
    "DOMAIN-SUFFIX,codebuddy.cn,DIRECT",
    "DOMAIN-SUFFIX,workbuddy.ai,DIRECT",
    "DOMAIN-SUFFIX,workbuddy.cn,DIRECT",
    "DOMAIN-SUFFIX,workbuddy.host,DIRECT",
    "DOMAIN,api.modelarts-maas.com,DIRECT",
    "DOMAIN,agent.xfyun.cn,DIRECT",
    "DOMAIN,maas-api.cn-huabei-1.xf-yun.com,DIRECT",
    "DOMAIN,maas-coding-api.cn-huabei-1.xf-yun.com,DIRECT",
    "DOMAIN,maas-token-api-lac.xf-yun.com,DIRECT",
    "DOMAIN,maas-token-api.cn-huabei-1.xf-yun.com,DIRECT",
    "DOMAIN,maas.xfyun.cn,DIRECT",
    "DOMAIN,spark-api-open.xf-yun.com,DIRECT",
    "DOMAIN,spark-api.xf-yun.com,DIRECT",
    "DOMAIN,spark-openapi-n.cn-huabei-1.xf-yun.com,DIRECT",
    "DOMAIN,xingchen-api.xf-yun.com,DIRECT",
    "DOMAIN,console.xfyun.cn,DIRECT",
    "DOMAIN,sso.xfyun.cn,DIRECT",
    "DOMAIN,avatarcdn.xfyousheng.com,DIRECT",
    "DOMAIN,openstorage.xfyousheng.com,DIRECT",
    "DOMAIN,peiyin.xunfei.cn,DIRECT",
    "DOMAIN,static-openstorage.xfyousheng.com,DIRECT",
    "DOMAIN,api-dx.xf-yun.com,DIRECT",
    "DOMAIN,cbm01.cn-huabei-1.xf-yun.com,DIRECT",
    "DOMAIN,tts-api.xfyun.cn,DIRECT",
    "DOMAIN,avatar-hci.xfyousheng.com,DIRECT",
    "DOMAIN,cn-huabei-1.xf-yun.com,DIRECT",
    "DOMAIN,opentrain.xfyousheng.com,DIRECT",
    "DOMAIN-SUFFIX,jimeng.jianying.com,DIRECT",
    "DOMAIN,frontier.jianying.com,DIRECT",
    "DOMAIN,lf3-lv-buz.vlabstatic.com,DIRECT",
    "DOMAIN,p11-artist-safe-sign.byteimg.com,DIRECT",
    "DOMAIN,p11-dreamina-safe-sign.byteimg.com,DIRECT",
    "DOMAIN,p11-seeyou-cn.byteimg.com,DIRECT",
    "DOMAIN,p26-artist-safe-sign.byteimg.com,DIRECT",
    "DOMAIN,p26-dreamina-safe-sign.byteimg.com,DIRECT",
    "DOMAIN,p26-dreamina-sign.byteimg.com,DIRECT",
    "DOMAIN,p3-artist-safe-sign.byteimg.com,DIRECT",
    "DOMAIN,p3-dreamina-safe-sign.byteimg.com,DIRECT",
    "DOMAIN,p3-dreamina-sign.byteimg.com,DIRECT",
    "DOMAIN,p9-dreamina-sign.byteimg.com,DIRECT",
    "DOMAIN,v3-artist.vlabvod.com,DIRECT",
    "DOMAIN,v6-artist.vlabvod.com,DIRECT",
    "DOMAIN-SUFFIX,liblib.art,DIRECT",
    "DOMAIN-SUFFIX,liblib.tv,DIRECT",
    "DOMAIN-SUFFIX,libtv.com,DIRECT",
    "DOMAIN,liblibai-online.liblib.cloud,DIRECT",
    "DOMAIN,liblibai-web-static.liblib.cloud,DIRECT",
    "DOMAIN-SUFFIX,longcat.ai,DIRECT",
    "DOMAIN-SUFFIX,longcat.chat,DIRECT",
    "DOMAIN-SUFFIX,longcat.com,DIRECT",
    "DOMAIN-SUFFIX,metaso.cn,DIRECT",
    "DOMAIN,api-inference.modelscope.ai,DIRECT",
    "DOMAIN-SUFFIX,modelscope.cn,DIRECT",
    "DOMAIN-SUFFIX,modelscope.com,DIRECT",
    "DOMAIN-SUFFIX,sensenova.cn,DIRECT",
    "DOMAIN-SUFFIX,tiangong.cn,DIRECT",
    "DOMAIN-SUFFIX,miaibox.com,DIRECT",
    "DOMAIN-SUFFIX,mimo.mi.com,DIRECT",
    "DOMAIN-SUFFIX,xiaoaiassist.com,DIRECT",
    "DOMAIN-SUFFIX,xiaomimimo.com,DIRECT",
    "DOMAIN,ai.youdao.com,DIRECT",
    "DOMAIN,openapi.youdao.com,DIRECT",
    "DOMAIN,qanything.ai,DIRECT",
    "DOMAIN,qanything.youdao.com,DIRECT",
    "DOMAIN,tokenplan.youdao.com,DIRECT",
    "DOMAIN,aicloud-fe.ydstatic.com,DIRECT",
    "DOMAIN-SUFFIX,dui.ai,DIRECT",
    "DOMAIN-SUFFIX,duiopen.com,DIRECT",
    "DOMAIN-SUFFIX,askdiandian.com,DIRECT",
    "DOMAIN-SUFFIX,diandianlife.top,DIRECT",
    "DOMAIN-SUFFIX,dumate.cn,DIRECT",
    "DOMAIN-SUFFIX,miaoda.cn,DIRECT",
    "DOMAIN-SUFFIX,appmiaoda.com,DIRECT",
    "DOMAIN,mcpworld.bdstatic.com,DIRECT",
    "DOMAIN-SUFFIX,mcpworld.com,DIRECT",
    "DOMAIN,ai.zhaomi.cn,DIRECT",
    "DOMAIN,qcdn.zhaomi.cn,DIRECT",
    "DOMAIN,qncdn-file.zhaomi.cn,DIRECT",
    "DOMAIN-SUFFIX,namiso.com,DIRECT",
    "DOMAIN-SUFFIX,tianyin.163.com,DIRECT",
    "DOMAIN,nie.res.netease.com,DIRECT",
    "DOMAIN,nos.netease.com,DIRECT",
    "DOMAIN,tianyin.nos-jd.163yun.com,DIRECT",
    "DOMAIN,vodkgeyttp9c.vod.126.net,DIRECT",
    "DOMAIN-SUFFIX,ppio.cn,DIRECT",
    "DOMAIN-SUFFIX,ppio.com,DIRECT",
    "DOMAIN-SUFFIX,rwkv.cn,DIRECT",
    "DOMAIN-SUFFIX,rwkv.com,DIRECT",
    "DOMAIN-SUFFIX,tabbit.ai,DIRECT",
    "DOMAIN-SUFFIX,tabbit.com,DIRECT",
    "DOMAIN-SUFFIX,tts.tencentcloudapi.com,DIRECT",
    "DOMAIN-SUFFIX,vrs.tencentcloudapi.com,DIRECT",
    "DOMAIN,tts.cloud.tencent.com,DIRECT",
    "DOMAIN-SUFFIX,hivoice.cn,DIRECT",
    "DOMAIN-SUFFIX,unisound.com,DIRECT",
    "DOMAIN-SUFFIX,yunzhisheng.cn,DIRECT",
    "DOMAIN-SUFFIX,haimian.com,DIRECT",
    "DOMAIN-SUFFIX,haimianyinyue.com,DIRECT",
    "DOMAIN-SUFFIX,moyin.com,DIRECT",
    "DOMAIN,tc-nj-backend-ms-pub-cdn.mobvoi.com,DIRECT",
    "DOMAIN,rh-canvas-files.xiaoyaoyou.com,DIRECT",
    "DOMAIN,rh-canvas-static.xiaoyaoyou.com,DIRECT",
    "DOMAIN,rh-images.xiaoyaoyou.com,DIRECT",
    "DOMAIN-SUFFIX,runninghub.cn,DIRECT",
    "DOMAIN-SUFFIX,tapnow.top,DIRECT",
    "DOMAIN-SUFFIX,vidu.cn,DIRECT",
    "DOMAIN-SUFFIX,vidu.zone,DIRECT",
    "DOMAIN,cdn.wanx.aliyuncs.com,DIRECT",
    "DOMAIN,wanx.biz.aliyun.com,DIRECT",
    "DOMAIN,wanxiang.aliyun.com,DIRECT",
    "DOMAIN-SUFFIX,mureka.cn,DIRECT",
    "DOMAIN-SUFFIX,aorizon.cn,DIRECT",
    "DOMAIN-SUFFIX,happyhorse.cn,DIRECT",
    "DOMAIN-SUFFIX,happyshrimp.cn,DIRECT",
    "DOMAIN-SUFFIX,happywan.cn,DIRECT",
    "DOMAIN-SUFFIX,sleeplesshorizon.cn,DIRECT",
    "DOMAIN,seko-resource.sensetime.com,DIRECT",
    "DOMAIN-SUFFIX,seko.sensetime.com,DIRECT",
    "DOMAIN,dwg-aigc-paas.oss-cn-hangzhou.aliyuncs.com,DIRECT",
    "DOMAIN,senseavatar.sensetime.com,DIRECT",
    "DOMAIN-SUFFIX,senseavatar.ai,DIRECT",
    "DOMAIN-SUFFIX,senseavatar.com,DIRECT",
    "DOMAIN,shunjingai.oss-cn-chengdu.aliyuncs.com,DIRECT",
    "DOMAIN-SUFFIX,shunjing.xin,DIRECT",
    "DOMAIN,updream.bilibili.com,DIRECT",
    "DOMAIN-SUFFIX,updream.cn,DIRECT",
    "DOMAIN-SUFFIX,butterflyai.cn,DIRECT",
    "DOMAIN-SUFFIX,hailuoai.video,DIRECT",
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
    // YouTube 本地兜底
    "DOMAIN-SUFFIX,youtube.com,📺 YouTube",
    "DOMAIN-SUFFIX,youtu.be,📺 YouTube",
    "DOMAIN-SUFFIX,googlevideo.com,📺 YouTube",
    "DOMAIN-SUFFIX,ytimg.com,📺 YouTube",
    "GEOSITE,cn,DIRECT",
    "GEOIP,CN,DIRECT",
    // Cloudflare 自有域名直连（2027-01-01 真机：远程 proxy.list/geolocation 名单含 cloudflare.com 走节点，域名规则优先于 CF IP 直连，dash 被送进坏节点报 SSL；本地域名直连压远程名单，gateway.ai/speed 两个更具体例外在前照旧；pages.dev/workers.dev 同理）
    "DOMAIN-SUFFIX,cloudflare.com,DIRECT",
    "DOMAIN-SUFFIX,pages.dev,DIRECT",
    "DOMAIN-SUFFIX,workers.dev,DIRECT",
    "GEOSITE,geolocation-!cn,🚀 节点选择",
    // >>> cloudflare-direct >>>（Cloudflare 全段直连：挂 CF 的站不再被送进自有 CF 节点绕圈报 SSL 错误；cloudflare.com/pages.dev/workers.dev 已另有本地域名直连压远程名单（2027-01-01），其余域名规则优先（AI/YouTube 等照走节点），只有没被域名规则接住的 CF 站才靠本块直连；不带 no-resolve；静态段由 scripts/sync_cloudflare.py 每日拉官方自动更新，勿手改标记块内。）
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
