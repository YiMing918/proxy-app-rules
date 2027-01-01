#!/usr/bin/env python3
"""文件头版本戳（2027-01-01 YM定：一眼知道是不是最新）。

每个用户面配置/脚本/模块文件头前几行盖一行：
  ★ YM版本 2027-01-01 · 指纹 a1b2c3d4（日期=本文件内容最后更新日）
- 日期：内容与上次盖戳时没变就保持原日期（不许每日刷日期冒充更新）；
  内容变了才记当天（北京时间）。首次盖戳取 git 最后提交日，不冒充今天。
- 指纹：去掉版本戳行后的全文 sha256 前8位。内容一变指纹必变；
  手机里文件的指纹与仓库 VERSIONS.md 里同名文件一致 = 就是最新版。
- JSON/ZIP 格式不能加注释、sing-box 等对未知字段严格报错，不硬塞字段；
  这类文件只进 VERSIONS.md 清单（日期+指纹），打开清单一眼对。
- 本脚本由 auto-update 管线在生成器之后、自检之前自动跑；也可手动跑。
  幂等：重复跑不重复盖、不刷日期。
"""
import datetime
import hashlib
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAMP_RE = re.compile(r"^.*★ YM版本 (\d{4}-\d{2}-\d{2}) · 指纹 ([0-9a-f]{8}).*$", re.M)
TODAY = datetime.datetime.now(
    datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d")

# 能加注释行的用户面文件（配置/脚本/模块/规则集/清单txt）
STAMP_GLOBS = [
    "surge/*.conf", "shadowrocket/*.conf", "loon/*.conf",
    "quantumultx/*.conf", "surfboard/*.conf",
    "egern/*.yaml", "stash/*.yaml", "mihomo/*.yaml", "mihomo/*.js",
    "openclash/*.yaml",
    "modules/**/*.sgmodule", "modules/**/*.plugin",
    "modules/**/*.conf", "modules/**/*.stoverride", "modules/scripts/*.js",
    "anywhere/*.amod", "anywhere/rulesets/*.arrs",
    "xray/*.txt",
]
# 不能加注释的用户面文件：只进清单
MANIFEST_ONLY_GLOBS = [
    "sing-box/*.json", "karing/rulesets/*.json", "karing/*.zip",
    "xray/*.json",
]


def collect(globs):
    out = []
    for g in globs:
        out += [p for p in ROOT.glob(g) if p.is_file()]
    return sorted(set(out), key=lambda p: str(p.relative_to(ROOT)))


def strip_stamp(text):
    return STAMP_RE.sub("", text, count=1).replace("\n\n\n", "\n\n", 1) \
        if "★ YM版本" in text else text


def fingerprint(text):
    body = "\n".join(l for l in text.splitlines()
                     if "★ YM版本" not in l)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()[:8]


def git_last_date(rel):
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", rel],
            cwd=ROOT, capture_output=True, text=True, timeout=30).stdout.strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", out):
            return out
    except Exception:
        pass
    return TODAY


def git_dirty(rel, body_text):
    """工作区内容（去戳）与 HEAD 版（去戳）不同 = 本轮内容真变了。"""
    try:
        head = subprocess.run(
            ["git", "show", f"HEAD:{rel}"], cwd=ROOT,
            capture_output=True, text=True, timeout=30)
        if head.returncode != 0:
            return True
        norm = lambda t: "\n".join(
            l for l in t.splitlines() if "★ YM版本" not in l)
        return norm(head.stdout) != norm(body_text)
    except Exception:
        return True


def comment_prefix(path):
    if path.suffix == ".js":
        return "// "
    if path.suffix == ".txt":
        return ""
    return "# "


def insert_at(lines, path):
    """戳插在第几行后：保住格式硬要求（Bettbox首行声明、#!元数据、Anywhere头）。"""
    if path.name == "Bettbox_override.js":
        return 1
    if path.suffix in (".sgmodule", ".plugin", ".stoverride", ".conf") \
            and "modules" in path.parts:
        i = 0
        while i < len(lines) and (lines[i].startswith("#!")
                                  or (i == 0 and lines[i].startswith("#"))):
            i += 1
            if i >= 6:
                break
        # stoverride 是 YAML：name/desc 两行后盖戳仍在文件头一眼可见
        if path.suffix == ".stoverride":
            return min(2, len(lines))
        return i
    if path.suffix in (".amod", ".arrs"):
        i = 0
        while i < len(lines) and re.match(r"^(name|description|routing)\s*=",
                                          lines[i]):
            i += 1
        return i
    return 0


def stamp_file(path):
    rel = str(path.relative_to(ROOT))
    text = path.read_text(encoding="utf-8")
    fp = fingerprint(text)
    m = STAMP_RE.search(text)
    if m and m.group(2) == fp:
        return rel, m.group(1), fp, False
    if m:
        date = TODAY if git_dirty(rel, text) else m.group(1)
    else:
        date = TODAY if git_dirty(rel, text) else git_last_date(rel)
    stamp = (f"{comment_prefix(path)}★ YM版本 {date} · 指纹 {fp}"
             f"（日期=本文件内容最后更新日；与仓库 VERSIONS.md 同指纹=最新版）")
    lines = [l for l in text.splitlines() if "★ YM版本" not in l]
    at = insert_at(lines, path)
    lines.insert(at, stamp)
    new = "\n".join(lines) + "\n"
    if new != text:
        path.write_text(new, encoding="utf-8")
        return rel, date, fp, True
    return rel, date, fp, False


def manifest_entry(path):
    rel = str(path.relative_to(ROOT))
    data = path.read_bytes()
    fp = hashlib.sha256(data).hexdigest()[:8]
    # JSON/ZIP 无戳可比：内容与 HEAD 不同记今天，否则记最后提交日
    try:
        head = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT,
                              capture_output=True, timeout=30)
        dirty = head.returncode != 0 or head.stdout != data
    except Exception:
        dirty = True
    date = TODAY if dirty else git_last_date(rel)
    return rel, date, fp


def main():
    rows, changed = [], 0
    for p in collect(STAMP_GLOBS):
        rel, date, fp, did = stamp_file(p)
        rows.append((rel, date, fp, "文件头"))
        changed += did
    for p in collect(MANIFEST_ONLY_GLOBS):
        rel, date, fp = manifest_entry(p)
        rows.append((rel, date, fp, "清单（JSON/ZIP不能加注释）"))
    rows.sort()
    stamped = sum(1 for r in rows if r[3] == "文件头")
    lines = [
        "# 版本清单 · 一眼看是不是最新",
        "",
        "自动管线每轮刷新本清单；内容没变清单不变，不制造无意义提交。",
        f"现行清单共 {len(rows)} 个用户面文件：{stamped} 个文件头盖戳，"
        f"{len(rows) - stamped} 个 JSON/ZIP 只进清单。",
        "",
        "**怎么看**：打开你手机里的配置/脚本/模块，看文件头前几行"
        "「★ YM版本 日期 · 指纹 xxxxxxxx」。日期=该文件内容最后更新日；"
        "指纹和下表同名文件一致 = 你手里就是最新版，不一致就重新获取/更新。",
        "JSON/ZIP 文件格式不能加注释（硬加字段会让 sing-box 等导入报错），"
        "只在本清单标日期+指纹。",
        "",
        "| 文件 | 版本日期 | 指纹 | 标识在哪 |",
        "|---|---|---|---|",
    ]
    lines += [f"| {r} | {d} | {f} | {w} |" for r, d, f, w in rows]
    lines.append("")
    (ROOT / "VERSIONS.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"版本戳：{len(rows)} 个用户面文件，本轮盖/更新 {changed} 个，"
          f"VERSIONS.md 已刷新")
    return 0


if __name__ == "__main__":
    sys.exit(main())
