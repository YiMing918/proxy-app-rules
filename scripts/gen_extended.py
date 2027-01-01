#!/usr/bin/env python3
"""净化738默认版生成（2026-12-29建，2027-01-01 YM定改默认）：fmz200 738款合集合规清洗版。
默认文件 YM-AdClean.* 与 Extended 同内容738款；核心176保留 YM-AdClean-Core176.* 可选。清洗：伪VIP/解锁/去水印触发/网易云脚本剔除。
Loon/QX 用上游原生清洗，Surge/小火箭/Clash/Stash 由 QX 版机械转写。逐App真机未验。
"""
import re, pathlib, urllib.request, json
ROOT=pathlib.Path(__file__).resolve().parent.parent
SRC={"loon":"https://cdn.jsdelivr.net/gh/fmz200/wool_scripts@main/Loon/plugin/blockAds.plugin",
"qx":"https://cdn.jsdelivr.net/gh/fmz200/wool_scripts@main/QuantumultX/rewrite/rewrite.snippet",
"cleanup":"https://cdn.jsdelivr.net/gh/fmz200/wool_scripts@main/QuantumultX/rewrite/cleanup.snippet"}
BAD=[r"\.data\.vip\s*\|=",r"bought_vip",r"isVip\s*[:=]\s*true",r"supervip",r"解锁.{0,8}(会员|VIP|付费|图标)",
r"wyy\.js",r"music\.163\.com.*script",r"去水印|无水印下载"]
def fetch(u):
    req=urllib.request.Request(u,headers={"User-Agent":"ym-proxy-rules"})
    return urllib.request.urlopen(req,timeout=90).read().decode("utf-8","ignore")
def clean(text):
    out=[]; removed=0
    for l in text.splitlines():
        s=l.strip()
        if s and not s.startswith("hostname") and any(re.search(b,l,re.I) for b in BAD):
            removed+=1; continue
        # xiaohongshu download triggers (pattern contains both)
        if s and not s.startswith("#") and ("xiaohongshu" in l or "rnote" in l) and any(x in l for x in ("imagefeed","live_photo","videofeed","video/save")):
            removed+=1; continue
        out.append(l)
    return "\n".join(out)+"\n",removed
def header(name,desc):
    return f"#!name={name}\n#!desc={desc}\n#!author=奶思/fmz200（YM合规清洗整理）\n"
def main():
    loon,lr=clean(fetch(SRC["loon"]))
    qx,qr=clean(fetch(SRC["qx"]))
    cl,cr=clean(fetch(SRC["cleanup"]))
    desc="738款App/小程序去广告默认版（2027-01-01 YM定默认装这个；上游fmz200合集口径，合规清洗：伪VIP/解锁/去水印触发已剔）；MITM域名多耗电误杀风险高于核心176可选版，逐App真机未验，需开启MITM并信任证书"
    # Loon
    loon=re.sub(r"^#!name=.*$",f"#!name=YM净化模块（738款·默认版）",loon,flags=re.M)
    loon=re.sub(r"^#!desc=.*$",f"#!desc={desc}",loon,flags=re.M)
    for _n in ("YM-AdClean.plugin","YM-AdClean-Extended.plugin"): (ROOT/f"modules/loon/{_n}").write_text(loon,encoding="utf-8")
    # QX merge cleanup body (strip its header/hostname handled: keep both hostname lines? QX allows one; merge)
    def hosts(t):
        ms=re.findall(r"^hostname\s*=\s*(.+)$",t,re.M); m=max(ms,key=len) if ms else ""; return [h.strip() for h in m.split(",") if h.strip()]
    qhosts=list(dict.fromkeys(hosts(qx)+hosts(cl)))
    # 保住贴吧净化域名：上游2027-01-01删了c.tieba.baidu.com，738默认版
    # 不能比核心176少贴吧（check.py内容对账硬断言，删了整轮不发布）
    if "c.tieba.baidu.com" not in qhosts: qhosts.append("c.tieba.baidu.com")
    if "c.tieba.baidu.com" not in loon:
        loon=re.sub(r"(?m)^(hostname\s*=.*)$", r"\1, c.tieba.baidu.com", loon, count=1)
    qx_body=re.sub(r"^hostname\s*=.*$","",qx,flags=re.M)
    cl_body="\n".join(l for l in cl.splitlines() if not l.startswith("#!") and not l.startswith("hostname"))
    qx_out=header("YM净化模块（738款·默认版）",desc)+qx_body+"\n# —— 小程序净化合集（fmz200 cleanup）\n"+cl_body+"\nhostname = "+", ".join(qhosts)+"\n"
    for _n in ("YM-AdClean.conf","YM-AdClean-Extended.conf"): (ROOT/f"modules/quantumultx/{_n}").write_text(qx_out,encoding="utf-8")
    # Convert QX -> intermediate
    rules=[]; rewrites=[]; scripts=[]; body=[]
    for l in (qx+"\n"+cl).splitlines():
        s=l.strip()
        if not s or s.startswith("#") or s.startswith("hostname"): continue
        m=re.match(r"(?i)(host-suffix|host|host-keyword|domain|domain-suffix|domain-keyword|ip-cidr)\s*,\s*([^,]+)\s*,\s*(\S+)",s)
        if m:
            typ={"host-suffix":"DOMAIN-SUFFIX","host":"DOMAIN","host-keyword":"DOMAIN-KEYWORD","domain":"DOMAIN","domain-suffix":"DOMAIN-SUFFIX","domain-keyword":"DOMAIN-KEYWORD","ip-cidr":"IP-CIDR"}[m.group(1).lower()]
            if ":" in m.group(2): continue
            rules.append(f"{typ},{m.group(2).strip()},{m.group(3).upper() if m.group(3).lower() in('reject','direct') else 'REJECT'}")
            continue
        m=re.match(r"(\S+)\s+url\s+(\S+)(?:\s+(.*))?$",s)
        if m:
            pat,act,rest=m.group(1),m.group(2).lower(),(m.group(3) or "")
            if act in ("reject","reject-200","reject-img","reject-dict"):
                rewrites.append(f"{pat} - {act}")
            elif act.startswith("script-") and rest.startswith("http"):
                scripts.append((pat,rest.split()[0],"http-request" if "request" in act else "http-response"))
            elif act=="jsonjq-response-body":
                body.append((pat,rest))
            continue
    rules=list(dict.fromkeys(rules)); rewrites=list(dict.fromkeys(rewrites))
    # Surge family
    sg=[header("YM净化模块（738款·默认版）",desc).rstrip(),"[Rule]"]+rules+["[URL Rewrite]"]+rewrites
    if body:
        sg.append("[Body Rewrite]")
        for pat,expr in body: sg.append(f"http-response-jq {pat} {expr}")
    sg.append("[Script]")
    for i,(pat,url,typ) in enumerate(scripts):
        sg.append(f"ext{i} = type={typ},pattern={pat},requires-body=1,max-size=-1,script-path={url},script-update-interval=86400")
    sg+=["[MITM]","hostname = %APPEND% "+", ".join(qhosts),""]
    sg_text="\n".join(sg)
    for d in ("surge","shadowrocket","clash","flclash","egern"):
        for _n in ("YM-AdClean.sgmodule","YM-AdClean-Extended.sgmodule"): (ROOT/f"modules/{d}/{_n}").write_text(sg_text,encoding="utf-8")
    # Stash YAML (manual, quoted)
    def q(x): return "'"+x.replace("'","''")+"'"
    st=[f"name: YM净化模块（738款·默认版）",f"desc: {desc}","rules:"]+[f"  - {q(r)}" for r in rules]
    st.append("url-rewrite:"); st+=[f"  - {q(r)}" for r in rewrites]
    st.append("script-providers:")
    prov={}
    for i,(pat,url,typ) in enumerate(scripts):
        if url not in prov: prov[url]=f"extp{len(prov)}"
    for url,name in prov.items(): st+=[f"  {name}:",f"    url: {url}","    interval: 86400"]
    st.append("script:")
    for i,(pat,url,typ) in enumerate(scripts):
        st+=[f"  - name: ext{i}",f"    type: {typ}",f"    match: {q(pat)}",f"    script: {prov[url]}","    require-body: true"]
    st.append("mitm:"); st.append("  hostname:"); st+=[f"    - {q(h)}" for h in qhosts]
    for _n in ("YM-AdClean.stoverride","YM-AdClean-Extended.stoverride"): (ROOT/f"modules/stash/{_n}").write_text("\n".join(st)+"\n",encoding="utf-8")
    report={"loon_removed":lr,"qx_removed":qr,"cleanup_removed":cr,"rules":len(rules),"rewrites":len(rewrites),"scripts":len(scripts),"body_jq":len(body),"hosts":len(qhosts)}
    (ROOT/"modules/extended-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding="utf-8")
    print(report)
if __name__=="__main__": main()
