// ★ YM版本 2026-12-15 · 指纹 cfd30abb（日期=本文件内容最后更新日；与仓库 VERSIONS.md 同指纹=最新版）
/*
 * YM 净化脚本（自有实现，五平台通用：Surge / Shadowrocket / Loon / Quantumult X / Stash）
 * 用法：响应脚本，argument 传模式名。只做去广告/去推广，不解锁任何付费功能。
 * 模式：ctrip / teld / pinterest / caiyun / fawvw / baozimh
 * 灵感来源：LOWERTOP/Shadowrocket-First、XiangwanGuan 的公开模块思路（接口与字段为事实信息，
 * 本脚本为独立重写，未复制其代码；LOWERTOP 仓无许可证）。
 */
(function () {
  var mode = (typeof $argument === "string" ? $argument : "").trim();
  var url = ($request && $request.url) || "";
  if (!mode) { // Quantumult X 无法传 argument，按接口域名推断
    if (/ctrip\.com/.test(url)) mode = "ctrip";
    else if (/teld\.(cn|cc)/.test(url)) mode = "teld";
    else if (/pinterest\.com/.test(url)) mode = "pinterest";
    else if (/cyapi\.cn/.test(url)) mode = "caiyun";
    else if (/faw-vw\.com/.test(url)) mode = "fawvw";
    else if (/(baozimhcn|dzmanga)\.com/.test(url)) mode = "baozimh";
  }
  var body = $response && $response.body;
  function done(b) { $done(b === undefined ? {} : { body: b }); }
  if (!body) return done();
  try {
    if (mode === "baozimh") {
      var html = String(body)
        .replace(/<[^>]+install_app_bar[^>]*>/gi, "")
        .replace(/<a[^>]+baozimhapp[^>]*>[\s\S]*?<\/a>/gi, "");
      return done(html);
    }
    var obj = JSON.parse(body);
    if (mode === "ctrip") {
      // 开屏(5)/弹窗(2)/信息流(1) 广告位一并滤掉，保留其余座位内容
      if (Array.isArray(obj.seats)) {
        obj.seats.forEach(function (s) {
          if (s && Array.isArray(s.ads)) {
            s.ads = s.ads.filter(function (a) {
              return [1, 2, 5].indexOf(Number(a && a.impType)) === -1;
            });
          }
        });
      }
    } else if (mode === "teld") {
      if (Array.isArray(obj.data)) obj.data = [];
      else if (obj.data && typeof obj.data === "object") obj.data = {};
    } else if (mode === "pinterest") {
      if (Array.isArray(obj.data)) {
        obj.data = obj.data.filter(function (p) {
          return !(p && (p.is_promoted === true || p.is_promoted === "true"));
        });
      }
    } else if (mode === "caiyun") {
      ["pic_page_card_orders", "map_page_card_orders"].forEach(function (k) {
        if (Array.isArray(obj[k])) {
          obj[k] = obj[k].filter(function (c) {
            return !(c && typeof c.name === "string" && /^(A|C01)/.test(c.name));
          });
        }
      });
      delete obj.search_suggestions;
      if (Array.isArray(obj.popups)) obj.popups = [];
      if (Array.isArray(obj.actions)) obj.actions = [];
      if (Array.isArray(obj.results)) obj.results.forEach(function (r) {
        if (r) { if (Array.isArray(r.popups)) r.popups = []; if (Array.isArray(r.actions)) r.actions = []; }
      });
      if (Array.isArray(obj.activities)) {
        if (/type_id=(A08|F04)/.test(url)) obj.activities = [];
        else obj.activities = obj.activities.filter(function (a) {
          return !(a && (a.name === "guide_svip" || a.name === "invite_svip"));
        });
      }
    } else if (mode === "fawvw") {
      var emptyObj = /getCollectionList/.test(url);
      return done(JSON.stringify({ returnStatus: "SUCCEED", data: emptyObj ? {} : [] }));
    } else {
      return done();
    }
    return done(JSON.stringify(obj));
  } catch (e) {
    return done();
  }
})();
