import json, zipfile, io
CDN="https://cdn.jsdelivr.net/gh/YiMing918/proxy-app-rules@main/karing/rulesets/"
# name, builtin, remote, action(server_groupid, server_name)
G=[
 ("🛑 广告拦截",["acl:BanAD","geosite:category-ads-all"],[],("block","block")),
 ("🇨🇳 国内直连",["acl:ChinaDomain","acl:ChinaIp"],[CDN+"cn-direct.json"],("direct","direct_out")),
 ("🤖 AI服务",[],[CDN+"ai.json"],("urltest","🇺🇸 美国自动")),
 ("📺 YouTube",["geosite:youtube"],[],("urltest","🇯🇵 日本自动")),
 ("🔍 Google服务",["geosite:google","geoip:google"],[],("urltest","🇸🇬 新加坡自动")),
 ("✈️ Telegram",["geosite:telegram","geoip:telegram"],[CDN+"telegram.json"],("urltest","🇸🇬 新加坡自动")),
 ("🎬 流媒体",["geosite:netflix","geosite:disney","geosite:hbo","geosite:spotify"],[CDN+"streaming.json"],("urltest","🇯🇵 日本自动")),
 ("📱 社交媒体",["geosite:twitter","geosite:facebook","geosite:instagram","geosite:tiktok"],[CDN+"social.json"],("urltest","🇯🇵 日本自动")),
 ("🎮 游戏平台",["geosite:steam"],[CDN+"games.json"],("urltest","🇯🇵 日本自动")),
 ("🐙 GitHub",["geosite:github"],[],("urltest","🇯🇵 日本自动")),
 ("💰 支付平台",["geosite:paypal"],[CDN+"payment.json"],("urltest","🇺🇸 美国自动")),
 ("₿ 加密货币",["geosite:category-cryptocurrency"],[CDN+"crypto.json"],("urltest","🇺🇸 美国自动")),
 ("⏩ 测速",[],[CDN+"speedtest.json"],("urltest","🇸🇬 新加坡自动")),
 ("🖥️ 远控工具",[],[CDN+"remote.json"],("direct","direct_out")),
 ("📺 B站直连",["geosite:bilibili","acl:Bilibili"],[],("direct","direct_out")),
 ("🍎 TestFlight商店",[],[CDN+"apple-store.json"],("urltest","🇸🇬 新加坡自动")),
 ("🍎 苹果直连",["geosite:apple"],[],("direct","direct_out")),
 ("Ⓜ️ 微软直连",["geosite:microsoft"],[],("direct","direct_out")),
 ("☁️ Cloudflare直连",[],[CDN+"cloudflare.json"],("direct","direct_out")),
 ("🌏 国外兜底",["geosite:geolocation-!cn"],[],("urltest","🇸🇬 新加坡自动")),
]
import os
def embed(g,url):
    # 远程 rule_set JSON 真机不命中（2026-12-16 探测实证），域名直接嵌进组
    fn=url.rsplit("/",1)[-1]
    for base in [os.path.join(os.path.dirname(os.path.abspath(__file__)),"rulesets"),
                 os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","karing","rulesets")]:
        p=os.path.join(base,fn)
        if os.path.exists(p):
            for r in json.load(open(p))["rules"]:
                for k,v in r.items(): g.setdefault(k,[]).extend(v)
            return
    raise FileNotFoundError(fn)
groups=[]
for i,(name,bi,remote,act) in enumerate(G):
    # or=True 才是 OR 逻辑；False=AND 会让组永不命中（2026-12-16 真机探测 final 实证）
    g={"groupid":"custom","name":name,"type":"","or":True}
    if bi: g["rule_set_build_in"]=bi
    for url in remote: embed(g,url)
    groups.append(g)
routing={"items":[{"groupid":"custom","urlOrPath":"","remark":"自定义","editAble":False,"groups":groups}],"rule_set_items":[]}
use={"disable":[],"select_default":"","recent":[{"groupid":"urltest","attach":"","latency":"","outlet_ip":"","outlet_region":"","type":"urltest","tag":"urltest_out"}],"fav":[],"ruleset_direct_download":[],
 "diversion_group":[{"diversion_groupid":"custom","diversion_name":n,"server_groupid":a[0],"server_name":a[1],"dns_servers":[]} for n,_,_,a in G],
 "server_select_search_select":[],"add_profile_select":[]}
use["diversion_group"].append({"diversion_groupid":"final","diversion_name":"","server_groupid":"urltest","server_name":"🇸🇬 新加坡自动","dns_servers":[]})
REGIONS=[("🇺🇸 美国自动","^(?!.*[A-Z]{3}-(?!US[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(LAX|SJC|SFO|ORD|DFW|JFK|EWR|LGA|IAD|SEA|MIA|ATL|DEN|PHX|IAH|BOS|PDX|SLC|LAS|SAN|DTW|MSP|CLT|BNA|AUS|DAL|HOU|PHL|BWI|DCA|MDW|HNL|ANC|SNA|ONT|BUR|LGB|OAK|SMF|RNO|BOI|ABQ|TUS|ELP|SAT|OKC|TUL|MCI|STL|IND|CMH|CLE|PIT|CVG|MEM|SDF|BHM|MSY|JAX|FLL|TPA|MCO|RDU|BUF|ALB|PVD|BDL|PWM|GRR|DSM|OMA|ICT|FAR|BIL|GEG|EUG|PSP|SBA|Los_Angeles|San_Jose|San_Francisco|Chicago|Dallas|New_York|Seattle|Miami|Atlanta|Denver|Phoenix|Houston|Boston|Austin|Portland|Las_Vegas|San_Diego|Detroit|Minneapolis|Charlotte|Nashville|Philadelphia|Baltimore|Honolulu|Sacramento|Salt_Lake_City|Fremont|Santa_Clara|United_States|America)"),
("🇯🇵 日本自动","^(?!.*[A-Z]{3}-(?!JP[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(NRT|HND|KIX|NGO|FUK|CTS|OKA|SDJ|ITM|UKB|HIJ|TAK|AOJ|HKD|KMJ|KOJ|KMI|OIT|NGS|TOY|KMQ|FSZ|Tokyo|Osaka|Nagoya|Fukuoka|Sapporo|Okinawa|Sendai|Kobe|Hiroshima|Japan)"),
("🇭🇰 香港自动","^(?!.*[A-Z]{3}-(?!(HK|CN)[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(HKG|Hong_Kong|HongKong)"),
("🇸🇬 新加坡自动","^(?!.*[A-Z]{3}-(?!SG[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(SIN|Singapore)"),
("🇩🇪 德国自动","^(?!.*[A-Z]{3}-(?!DE[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(FRA|BER|HAM|DUS|MUC|STR|CGN|HAJ|NUE|LEJ|DRS|DTM|Frankfurt|Berlin|Munich|Hamburg|Stuttgart|Cologne|Dusseldorf|Hannover|Nuremberg|Leipzig|Dresden|Dortmund|Germany)"),
("🇰🇷 韩国自动","^(?!.*[A-Z]{3}-(?!KR[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(ICN|GMP|PUS|CJU|TAE|KWJ|RSU|USN|CJJ|Seoul|Busan|Jeju|Daegu|Gwangju|Incheon|Korea)"),
("🇬🇧 英国自动","^(?!.*[A-Z]{3}-(?!(GB|UK)[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(LHR|LGW|STN|LTN|MAN|EDI|GLA|BHX|BRS|LPL|NCL|LBA|EMA|SOU|ABZ|BFS|CWL|London|Manchester|Edinburgh|Glasgow|Birmingham|Bristol|Liverpool|Newcastle|Leeds|Southampton|Aberdeen|Belfast|Cardiff)"),
("🇨🇦 加拿大自动","^(?!.*[A-Z]{3}-(?!CA[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(YYZ|YVR|YUL|YYC|YOW|YEG|YWG|YQB|YHZ|YXE|YQR|YLW|Toronto|Vancouver|Montreal|Calgary|Ottawa|Edmonton|Winnipeg|Halifax|Saskatoon|Regina|Kelowna|Canada)"),
("🇳🇱 荷兰自动","^(?!.*[A-Z]{3}-(?!NL[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(AMS|RTM|EIN|GRQ|MST|Amsterdam|Rotterdam|Eindhoven|Netherlands)"),
("🇫🇷 法国自动","^(?!.*[A-Z]{3}-(?!FR[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(CDG|ORY|NCE|LYS|MRS|TLS|BOD|NTE|SXB|Paris|Nice|Lyon|Marseille|Toulouse|Bordeaux|Nantes|Strasbourg|France)"),
("🇹🇼 台湾自动","^(?!.*[A-Z]{3}-(?!(TW|CN)[^A-Za-z])[A-Z]{2}[^A-Za-z]).*(TPE|KHH|RMQ|TSA|TNN|TXG|Taipei|Taichung|Tainan|Taoyuan|Taiwan)")]
subscribe={"items":[{"groupid":"custom","type":"unknown","site":"","remark":"自定义","urlOrPath":"","userAgentAppend":True,"userAgentCompatible":"","userAgentCompatibles":[""],"xhwid":False,"proxyFilter":{"method":"all","keywordOrRegx":"","matchAttribute":False},"proxyFilterRemove":[],"keepDiversionRules":False,"enableDiversionRules":True,"reloadAfterProfileUpdate":False,"testLatencyAfterProfileUpdate":False,"testLatencyAutoRemove":False,"enable":True,"editAble":True,"updateTime":"","proxyStrategy":"preferProxy","decryptPasswordAES":"","decryptPasswordAGE":"","outboundDns":[],"preferOutboundDns":True,"supportX25519MLKEM768":False,"updateDurationMinutes":None,"traffic":None,"announce":None,"isp":None,"servers":[],
 "urltests":[{"remark":n,"tags":[],"regexs":[r],"pre_proxy":""} for n,r in REGIONS]}]}
import os
setting=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"karing_setting_template.json")))
files={"karing_routing_group.json":routing,"karing_subscribe_use.json":use,"karing_subscribe.json":subscribe,"karing_setting.json":setting}
buf=io.BytesIO()
with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
    for fn,obj in files.items():
        # 固定时间戳：否则 zip 每轮字节必变、无上游变化也天天提交+purge
        # （2026-12-16 实跑两轮 bot 提交均含 zip 实证）
        info=zipfile.ZipInfo(fn,date_time=(1980,1,1,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED
        info.external_attr=0o644<<16
        z.writestr(info,json.dumps(obj,ensure_ascii=False,indent=1))
open("karing/YM-Karing.backup.zip","wb").write(buf.getvalue())
# validate
with zipfile.ZipFile("karing/YM-Karing.backup.zip") as z:
    print(z.namelist())
    for fn in z.namelist():
        d=json.loads(z.read(fn)); print(fn,"ok",list(d))
print("groups",len(groups),"regions",len(REGIONS),"bytes",len(buf.getvalue()))
