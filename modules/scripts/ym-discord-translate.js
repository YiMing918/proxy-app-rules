// ★ YM版本 2026-12-15 · 指纹 30a79d4c（日期=本文件内容最后更新日；与仓库 VERSIONS.md 同指纹=最新版）
/*
 * YM Discord 自动翻译（自有实现，五平台通用）
 * 拦截频道历史消息接口，把纯外文消息批量送 Google 免费翻译，译文附在原文下方。
 * argument 可选："条数|目标语言"，默认 50|zh-CN。新消息走 WebSocket，重进频道触发。
 * 灵感来源：LOWERTOP/Shadowrocket-First 的 Discord 模块思路，本脚本为独立重写。
 */
(function () {
  var arg = (typeof $argument === "string" ? $argument : "").split("|");
  var limit = Math.min(parseInt(arg[0], 10) || 50, 200);
  var target = (arg[1] || "zh-CN").trim() || "zh-CN";
  var body = $response && $response.body;
  function done(b) { $done(b === undefined ? {} : { body: b }); }
  if (!body) return done();
  var msgs;
  try { msgs = JSON.parse(body); } catch (e) { return done(); }
  if (!Array.isArray(msgs)) return done();
  var picked = [];
  for (var i = 0; i < msgs.length && picked.length < limit; i++) {
    var c = msgs[i] && msgs[i].content;
    if (typeof c !== "string" || c.length < 2) continue;
    if (/[\u4e00-\u9fff]/.test(c)) continue;              // 已有中文跳过
    if (/^https?:\/\/\S+$/.test(c.trim())) continue;       // 纯链接跳过
    if (!/[A-Za-z\u3040-\u30ff\uac00-\ud7af]/.test(c)) continue; // 纯表情/符号跳过
    picked.push(msgs[i]);
  }
  if (!picked.length) return done();
  var SEP = "\n@@@YM@@@\n";
  var text = picked.map(function (m) { return m.content; }).join(SEP);
  var reqUrl = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl="
    + encodeURIComponent(target) + "&dt=t&q=" + encodeURIComponent(text);
  function apply(respBody) {
    try {
      var data = JSON.parse(respBody);
      var translated = (data[0] || []).map(function (seg) { return seg[0] || ""; }).join("");
      var parts = translated.split(/@@@YM@@@/);
      if (parts.length === picked.length) {
        picked.forEach(function (m, idx) {
          var t = parts[idx].trim();
          if (t && t !== m.content) m.content = m.content + "\n🌐 " + t;
        });
        return done(JSON.stringify(msgs));
      }
    } catch (e) {}
    return done();
  }
  if (typeof $task !== "undefined" && $task.fetch) {
    $task.fetch({ url: reqUrl }).then(function (r) { apply(r.body); }, function () { done(); });
  } else if (typeof $httpClient !== "undefined" && $httpClient.get) {
    $httpClient.get(reqUrl, function (err, resp, data) {
      if (err) return done();
      apply(data);
    });
  } else {
    return done();
  }
})();
