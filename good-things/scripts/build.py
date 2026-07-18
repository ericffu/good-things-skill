# -*- coding: utf-8 -*-
"""
build.py — 每日好事 双轨构建脚本

真相源: moments.json
产出:   好事记录.md (人类视图) + dashboard.html (贡献图可视化)

用法: 在 "好事记录/" 目录下运行  python3 build.py
"""
import json
import os
from datetime import date, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE, "moments.json")
MD_PATH = os.path.join(BASE, "好事记录.md")
HTML_PATH = os.path.join(BASE, "dashboard.html")

YEAR = date.today().year
MONTHS = ["", "1月", "2月", "3月", "4月", "5月", "6月",
          "7月", "8月", "9月", "10月", "11月", "12月"]

# 无配图时，用来渲染卡片底纹的组合（底色 + 纹样），呼应 Anthropic 研究页
# 里那些抽象小图标的做法——用几何纹样代替真实照片。
PATTERN_COUNT = 10


def load():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def compute_stats(moments):
    by_date = {}
    for m in moments:
        by_date.setdefault(m["date"], []).append(m)
    date_set = set(by_date.keys())

    total = len(moments)
    active = len(date_set)

    today = date.today()
    d = today
    if d.isoformat() not in date_set:
        d = d - timedelta(days=1)
    cur = 0
    while d.isoformat() in date_set:
        cur += 1
        d -= timedelta(days=1)

    best = 0
    run = 0
    prev = None
    for ds in sorted(date_set):
        dt = date.fromisoformat(ds)
        if prev is None or (dt - prev).days == 1:
            run += 1
        else:
            run = 1
        best = max(best, run)
        prev = dt

    return {
        "total": total,
        "active": active,
        "current_streak": cur,
        "longest_streak": best,
        "by_date": by_date,
    }


def build_weeks(year):
    jan1 = date(year, 1, 1)
    offset = (jan1.weekday() + 1) % 7
    start = jan1 - timedelta(days=offset)
    end = date(year, 12, 31)
    end_off = (5 - end.weekday()) % 7
    grid_end = end + timedelta(days=end_off)
    weeks = []
    cur = start
    while cur <= grid_end:
        weeks.append([cur + timedelta(days=i) for i in range(7)])
        cur += timedelta(days=7)
    return weeks


def level(cnt):
    if cnt <= 0:
        return 0
    if cnt == 1:
        return 1
    if cnt == 2:
        return 2
    if cnt == 3:
        return 3
    return 4


def render_grid(weeks, by_date):
    cols = []
    for week in weeks:
        cells = []
        for day in week:
            ds = day.isoformat()
            recs = by_date.get(ds, [])
            cnt = len(recs)
            lv = level(cnt)
            titles = [("%s %s" % (m["emoji"], m["title"])) for m in recs]
            tdata = json.dumps(titles, ensure_ascii=False).replace('"', "&quot;")
            WD = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
            wd = WD[day.weekday()]
            if cnt == 0:
                tip = "%s %s · 未记录" % (ds, wd)
            else:
                tip = "%s %s · %d 条记录" % (ds, wd, cnt)
            cells.append(
                '<div class="cell lv%d" data-date="%s" data-count="%d" '
                'data-tip="%s" data-titles="%s"></div>'
                % (lv, ds, cnt, tip, tdata))
        cols.append('<div class="col">%s</div>' % "".join(cells))
    return "".join(cols)


def render_month_labels(weeks, year):
    labels = []
    prev_month = None
    for week in weeks:
        year_days = [d for d in week if d.year == year]
        if not year_days:
            m = None
        else:
            m = year_days[0].month
        if m is not None and m != prev_month:
            labels.append('<div class="mlabel">%s</div>' % MONTHS[m])
            prev_month = m
        else:
            labels.append('<div class="mlabel"></div>')
    return "".join(labels)


def render_md(data):
    lines = [
        "# 每日好事 ✨",
        "",
        "> 记录每天发生的好事。",
        "",
        "---",
        "",
        "*这里会记录每一个值得记住的好事。*",
        "",
        "---",
        "",
    ]
    for m in data["moments"]:
        lines.append("## %s" % m["date"])
        lines.append("")
        lines.append("**%s %s**" % (m["emoji"], m["title"]))
        lines.append("")
        if m.get("description"):
            lines.append(m["description"].replace("\n", "  \n"))
            lines.append("")
        if m.get("image"):
            lines.append("![%s](%s)" % (m["title"], m["image"]))
            lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def _esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _esc_attr(s):
    return _esc(s).replace('"', "&quot;")


WALL_ROTATIONS = [-2.2, 1.6, -1.1, 2.4, -1.7, 1.2, -2.6, 2.0, -1.4, 1.8]
WALL_LIFTS = [0, 12, -8, 6, -12, 4, -6, 10, -4, 8]


def _render_wall_card(m, i, extra=False):
    rot = WALL_ROTATIONS[i % len(WALL_ROTATIONS)]
    lift = WALL_LIFTS[i % len(WALL_LIFTS)]
    y, mo, d = m["date"].split("-")
    date_label = "%d月%d日" % (int(mo), int(d))
    title = _esc(m["title"])
    emoji = m.get("emoji", "")
    desc = (m.get("description") or "").strip().replace("\n", " ")
    desc_html = ('<p class="wall-desc">%s</p>' % _esc(desc)) if desc else ""

    if m.get("image"):
        media = ('<div class="wall-media">'
                  '<img src="%s" alt="%s" loading="lazy"/>'
                  '</div>' % (m["image"], title))
    else:
        idx = sum(ord(c) for c in (m["title"] + m["date"])) % PATTERN_COUNT
        media = ('<div class="wall-media pat-%d">'
                  '<span class="wall-emoji">%s</span>'
                  '</div>' % (idx, emoji))

    cls = "wall-card wall-card--extra" if extra else "wall-card"
    aria = _esc_attr("%s %s %s" % (date_label, emoji, m["title"]))
    style = "--r:%.1fdeg;--y:%dpx;" % (rot, lift)
    if extra:
        # 展开时错落淡入，越靠后的卡片延迟越久，做出「散落」的效果
        delay = min(i * 14, 640)
        style += "transition-delay:%dms;" % delay

    return (
        '<figure class="%s" style="%s" aria-label="%s" tabindex="0" '
        'data-tip="%s" data-title="%s" data-desc="%s">'
        '%s'
        '<span class="wall-pin"></span>'
        '<figcaption>'
        '<span class="wall-date">%s</span>'
        '<span class="wall-title">%s %s</span>'
        '%s'
        '</figcaption>'
        '</figure>'
        % (cls, style, aria,
           _esc_attr(date_label), _esc_attr("%s %s" % (emoji, m["title"])),
           _esc_attr(desc),
           media, date_label, emoji, title, desc_html)
    )


def render_wall(moments, primary_n=5, max_total=100):
    """渲染「好事墙」——一个类照片墙模块。默认只展示最近 primary_n 条大卡片，
    点击「展开所有好事」后，这些大卡片会缩小，和剩余记录一起变成散落的小照片，
    最多展示 max_total 条。"""
    ordered = sorted(moments, key=lambda m: m["date"], reverse=True)
    total = len(ordered)
    show_n = min(max_total, total)
    primary = ordered[:primary_n]
    extra = ordered[primary_n:show_n]

    cards = [_render_wall_card(m, i, extra=False) for i, m in enumerate(primary)]
    cards += [_render_wall_card(m, primary_n + i, extra=True)
              for i, m in enumerate(extra)]

    extra_count = len(extra)
    capped = total > max_total
    toggle_html = ""
    if extra_count > 0:
        more_sub = "还有 %d 条" % extra_count
        if capped:
            more_sub += "（最多展示 %d 条）" % max_total
        toggle_html = (
            '<div class="wall-toggle-row">'
            '<button type="button" id="wallToggle" class="wall-toggle" '
            'data-more="展开所有好事" data-more-sub="%s" '
            'data-less="收起" data-less-sub="只看最近 %d 条">'
            '<span class="wall-toggle-icon">＋</span>'
            '<span class="wall-toggle-text">展开所有好事</span>'
            '<span class="wall-toggle-count">%s</span>'
            '</button>'
            '</div>'
            % (more_sub, primary_n, more_sub)
        )

    return "".join(cards), toggle_html


# ── HTML 模板（使用 .replace() 填充占位符，CSS 中 { } 正常写即可）──
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>好事记录 · 每日打卡墙</title>
<style>
  :root {
    /* —— Anthropic 风格的暖色纸感调色板 —— */
    --canvas: #faf9f5;
    --surface: #ffffff;
    --surface-alt: #f0eee6;
    --ink: #141413;
    --body: #3d3d3a;
    --muted: #6b6a63;
    --muted-soft: #96948a;
    --hairline: rgba(20, 20, 19, .1);
    --hairline-strong: rgba(20, 20, 19, .16);

    --clay: #d97757;
    --clay-deep: #c05f3d;
    --manilla: #f5e3c7;
    --sky: #6a9bcc;
    --fig: #c46686;
    --cactus: #8fae9d;
    --heather: #9b98c2;

    --lv0: #ece9e0;
    --lv1: #f0d3ab;
    --lv2: #e8ab7c;
    --lv3: #d97757;
    --lv4: #a4472b;

    --serif: "Georgia", "Songti SC", "STSong", "Noto Serif SC", serif;
    --sans: -apple-system, BlinkMacSystemFont, "PingFang SC",
            "Helvetica Neue", "Segoe UI", "Microsoft YaHei", Arial, sans-serif;
    --mono: "SF Mono", "JetBrains Mono", "Menlo", ui-monospace, monospace;
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0;
    background: var(--canvas);
    color: var(--body);
    font-family: var(--sans);
    line-height: 1.6;
    min-height: 100vh;
  }
  .container { max-width: 900px; margin: 0 auto; padding: 64px 28px 88px; }

  /* ───────── header ───────── */
  .eyebrow {
    font-family: var(--mono); font-size: 11.5px; letter-spacing: .14em;
    text-transform: uppercase; color: var(--clay); margin: 0 0 18px;
    display: flex; align-items: center; gap: 8px;
  }
  .eyebrow::before { content: "✳"; font-size: 12px; }
  h1 {
    font-family: var(--serif); font-weight: 400; color: var(--ink);
    font-size: 46px; letter-spacing: -.01em; margin: 0 0 14px; line-height: 1.15;
  }
  .sub {
    color: var(--muted); margin: 0 0 46px; font-size: 16px;
    max-width: 46ch; font-family: var(--serif); font-style: italic;
  }

  /* ───────── stats row ───────── */
  .stats {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px;
    margin-bottom: 56px; background: var(--hairline-strong);
    border: 1px solid var(--hairline-strong); border-radius: 12px;
    overflow: hidden;
  }
  .stat {
    position: relative; background: var(--surface);
    padding: 22px 22px 20px; overflow: hidden;
  }
  .stat::before {
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: var(--accent, var(--clay));
  }
  .stat:nth-child(1) { --accent: var(--clay); }
  .stat:nth-child(2) { --accent: var(--sky); }
  .stat:nth-child(3) { --accent: var(--fig); }
  .stat:nth-child(4) { --accent: var(--cactus); }
  .stat .num {
    font-family: var(--mono); font-size: 30px; font-weight: 600;
    color: var(--accent, var(--ink)); line-height: 1.1; letter-spacing: -.02em;
  }
  .stat .label {
    display: flex; align-items: center; gap: 6px;
    font-size: 12px; color: var(--muted-soft); margin-top: 9px;
    letter-spacing: .03em;
  }
  .stat .label::before {
    content: ""; width: 6px; height: 6px; border-radius: 50%;
    background: var(--accent, var(--clay)); flex-shrink: 0;
  }

  /* ───────── section headers ───────── */
  .section { margin-bottom: 30px; }
  .section-title {
    font-family: var(--serif); font-size: 23px; font-weight: 400;
    color: var(--ink); margin: 0 0 8px; letter-spacing: -.005em;
  }
  .section-title::before { content: "✳ "; color: var(--clay); font-size: 15px; }
  .section-desc { font-size: 14px; color: var(--muted); margin: 0 0 24px; }

  /* ───────── heatmap ───────── */
  .heatmap-wrap {
    background: var(--surface);
    border: 1px solid var(--hairline-strong); border-radius: 12px;
    padding: 24px 26px; margin-bottom: 14px;
    overflow-x: auto;
  }
  .heatmap { display: flex; gap: 10px; align-items: flex-start; min-width: max-content; }

  .weekdays {
    display: flex; flex-direction: column; gap: 3px;
    flex-shrink: 0; width: 24px; padding-top: 17px; margin-right: 6px;
  }
  .weekdays .wcell {
    height: 11px; line-height: 11px; font-size: 10px;
    color: var(--muted-soft); text-align: right; user-select: none;
  }

  .grid-area { display: flex; flex-direction: column; }

  .mlabels {
    display: flex; gap: 3px; height: 15px; margin-bottom: 3px;
    position: relative; z-index: 2;
  }
  .mlabel {
    width: 11px; font-size: 10px; color: var(--muted-soft);
    white-space: nowrap; text-align: left;
  }

  .grid { display: flex; gap: 3px; }
  .col { display: flex; flex-direction: column; gap: 3px; }
  .cell {
    width: 11px; height: 11px; border-radius: 2px;
    background: var(--lv0); cursor: pointer;
    transition: transform .12s ease;
  }
  .cell:hover { transform: scale(1.35); z-index: 3; position: relative; }
  .cell.lv1 { background: var(--lv1); }
  .cell.lv2 { background: var(--lv2); }
  .cell.lv3 { background: var(--lv3); }
  .cell.lv4 { background: var(--lv4); }

  .legend {
    display: flex; align-items: center; gap: 6px;
    font-size: 12px; color: var(--muted-soft); margin-bottom: 64px; padding: 8px 2px 0;
  }
  .legend .cell { cursor: default; transition: none; }
  .legend .cell:hover { transform: none; }

  /* ───────── tooltip ───────── */
  #tooltip {
    position: fixed; pointer-events: none; z-index: 100;
    background: var(--ink); color: var(--canvas); padding: 10px 13px;
    border-radius: 8px; font-size: 12.5px; max-width: 270px;
    box-shadow: 0 8px 26px rgba(0,0,0,.22);
    opacity: 0; transition: opacity .15s; line-height: 1.55;
  }
  #tooltip .tt-date { font-weight: 600; margin-bottom: 4px; color: var(--manilla); }
  #tooltip .tt-item { opacity: .92; }
  #tooltip .tt-desc { opacity: .72; margin-top: 3px; }

  /* ───────── 好事墙 (photo wall) ───────── */
  .wall {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 34px 26px; padding: 20px 6px 8px;
    transition: grid-template-columns .45s cubic-bezier(.4,0,.2,1), gap .45s ease;
  }
  .wall-card {
    margin: 0; position: relative;
    transform: rotate(var(--r, 0deg)) translateY(var(--y, 0px));
    transition: transform .25s ease, box-shadow .25s ease;
  }
  .wall-card:hover {
    transform: rotate(0deg) translateY(calc(var(--y, 0px) - 4px)) scale(1.035);
    z-index: 4;
  }
  .wall-card { outline: none; }
  .wall-card:focus-visible .wall-media { outline: 2px solid var(--clay); outline-offset: 2px; }
  .wall-pin {
    position: absolute; top: -6px; left: 50%; transform: translateX(-50%);
    width: 10px; height: 10px; border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, #f0987a, var(--clay-deep));
    box-shadow: 0 2px 4px rgba(0,0,0,.25); z-index: 2;
    transition: width .3s ease, height .3s ease, top .3s ease;
  }
  .wall-media {
    aspect-ratio: 1 / 1; border-radius: 4px 4px 2px 2px;
    background: var(--surface-alt); overflow: hidden;
    box-shadow: 0 1px 2px rgba(20,20,19,.06), 0 10px 22px -8px rgba(20,20,19,.22);
    border: 6px solid var(--surface);
    outline: 1px solid var(--hairline);
    display: flex; align-items: center; justify-content: center;
    position: relative;
    transition: border-width .3s ease;
  }
  .wall-media img {
    width: 100%; height: 100%; object-fit: cover; display: block;
  }
  .wall-emoji {
    font-size: 46px; filter: drop-shadow(0 3px 6px rgba(0,0,0,.12));
    transition: font-size .3s ease;
  }

  /* 展开状态：大照片收缩成散落的小照片，和新加入的记录混在一起 */
  .wall.is-expanded {
    grid-template-columns: repeat(auto-fill, minmax(84px, 1fr));
    gap: 20px 14px;
  }
  .wall.is-expanded .wall-media { border-width: 3px; }
  .wall.is-expanded .wall-emoji { font-size: 26px; }
  .wall.is-expanded .wall-pin { width: 6px; height: 6px; top: -3px; }
  .wall.is-expanded .wall-card figcaption {
    max-height: 0; opacity: 0; margin-top: 0; padding-top: 0;
  }
  .wall-card figcaption {
    max-height: 220px; opacity: 1; overflow: hidden;
    transition: max-height .3s ease, opacity .2s ease, margin-top .3s ease, padding-top .3s ease;
  }

  /* 未展开时，扩展卡片不占位；展开后先出现在原位，再淡入 + 归位，做出散落感。
     扩展卡片直接以「小照片」的形态出现，不带文字说明，标题走 title 提示。 */
  .wall-card--extra { display: none; }
  .wall-card--extra figcaption { display: none; }
  .wall.is-expanded .wall-card--extra {
    display: block; opacity: 0;
    transform: rotate(var(--r, 0deg)) translateY(var(--y, 0px)) scale(.82);
    transition: opacity .4s ease, transform .4s cubic-bezier(.34,1.56,.64,1);
  }
  .wall.is-expanded .wall-card--extra.is-in {
    opacity: 1; transform: rotate(var(--r, 0deg)) translateY(var(--y, 0px)) scale(1);
  }
  .wall.is-expanded .wall-card--extra.is-in:hover {
    transform: rotate(0deg) translateY(var(--y, 0px)) scale(1.18);
    z-index: 5;
  }

  .pat-0 { background-color: #f5e3c7; background-image: radial-gradient(circle, #d97757 1.6px, transparent 1.8px); background-size: 14px 14px; }
  .pat-1 { background-color: #eaf0f6; background-image: repeating-linear-gradient(45deg, rgba(106,155,204,.55) 0 3px, transparent 3px 13px); }
  .pat-2 { background-color: #f7edf1; background-image: linear-gradient(rgba(196,102,134,.32) 1px, transparent 1px), linear-gradient(90deg, rgba(196,102,134,.32) 1px, transparent 1px); background-size: 16px 16px; }
  .pat-3 { background-color: #eaf1ec; background-image: repeating-radial-gradient(circle at 0 0, transparent 0, transparent 8px, rgba(111,148,131,.4) 8px, rgba(111,148,131,.4) 9px); background-size: 18px 18px; }
  .pat-4 { background-color: #f0eee6; background-image: linear-gradient(45deg, rgba(176,174,165,.55) 25%, transparent 25%, transparent 75%, rgba(176,174,165,.55) 75%), linear-gradient(45deg, rgba(176,174,165,.55) 25%, transparent 25%, transparent 75%, rgba(176,174,165,.55) 75%); background-size: 16px 16px; background-position: 0 0, 8px 8px; }
  .pat-5 { background-color: #efeef6; background-image: linear-gradient(rgba(155,152,194,.5) 1px, transparent 1px), linear-gradient(90deg, rgba(155,152,194,.5) 1px, transparent 1px); background-size: 11px 11px; }
  .pat-6 { background-color: #faece0; background-image: linear-gradient(45deg, rgba(217,119,87,.35) 1px, transparent 1px), linear-gradient(-45deg, rgba(217,119,87,.35) 1px, transparent 1px); background-size: 14px 14px; }
  .pat-7 { background-color: #eef4f0; background-image: conic-gradient(from 0deg, rgba(111,148,131,.45) 0 90deg, transparent 90deg 180deg); background-size: 13px 13px; }
  .pat-8 { background-color: #f3f1f8; background-image: repeating-radial-gradient(circle at 50% 50%, rgba(155,152,194,.45) 0 1.6px, transparent 1.6px 9px); }
  .pat-9 { background-color: #f9eef2; background-image: repeating-linear-gradient(90deg, rgba(196,102,134,.4) 0 2px, transparent 2px 9px), repeating-linear-gradient(0deg, rgba(196,102,134,.15) 0 1px, transparent 1px 9px); }

  .wall-card figcaption {
    display: flex; flex-direction: column; padding: 12px 4px 0;
  }
  .wall-date {
    font-family: var(--mono); font-size: 10.5px; color: var(--muted-soft);
    letter-spacing: .04em; margin-bottom: 3px;
  }
  .wall-title {
    font-size: 14px; font-weight: 600; color: var(--ink);
    letter-spacing: -.1px; line-height: 1.4;
  }
  .wall-desc {
    font-size: 12.5px; color: var(--muted); margin: 4px 0 0; line-height: 1.55;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
    overflow: hidden;
  }

  /* ───────── 展开/收起按钮 ───────── */
  .wall-toggle-row { display: flex; justify-content: center; margin-top: 8px; }
  .wall-toggle {
    display: inline-flex; align-items: center; gap: 10px;
    background: var(--surface); border: 1px solid var(--hairline-strong);
    border-radius: 999px; padding: 10px 20px 10px 16px; cursor: pointer;
    font-family: var(--sans); color: var(--ink);
    transition: border-color .2s ease, box-shadow .2s ease, transform .15s ease;
  }
  .wall-toggle:hover {
    border-color: var(--clay); box-shadow: 0 4px 16px -6px rgba(217,119,87,.35);
  }
  .wall-toggle:active { transform: scale(.97); }
  .wall-toggle-icon {
    font-family: var(--mono); color: var(--clay); font-size: 15px;
    line-height: 1; display: inline-block; transition: transform .3s ease;
  }
  .wall-toggle.is-active .wall-toggle-icon { transform: rotate(45deg); }
  .wall-toggle-text { font-size: 14px; font-weight: 600; }
  .wall-toggle-count {
    font-family: var(--mono); font-size: 12px; color: var(--muted-soft);
  }

  /* ───────── footer ───────── */
  .foot {
    margin-top: 68px; padding-top: 22px; border-top: 1px solid var(--hairline);
    font-size: 12px; color: var(--muted-soft); text-align: center;
  }

  @media (max-width: 560px) {
    .container { padding: 44px 18px 64px; }
    h1 { font-size: 34px; }
    .stats { grid-template-columns: repeat(2, 1fr); }
    .wall { grid-template-columns: repeat(2, 1fr); gap: 30px 14px; }
    .wall.is-expanded { grid-template-columns: repeat(3, 1fr); gap: 16px 10px; }
    .wall-card:hover { transform: rotate(0deg) translateY(var(--y, 0px)) scale(1.02); }
  }

  @media (prefers-reduced-motion: reduce) {
    .wall-card, .cell { transition: none; }
  }
</style>
</head>
<body>
<div class="container">
  <p class="eyebrow">个人记录 · Since 2026</p>
  <h1>好事记录</h1>
  <p class="sub">每天写下一件好事，日子久了，就成了现在这个样子。</p>

  <div class="stats">
    <div class="stat"><div class="num">{TOTAL}</div><div class="label">总记录数</div></div>
    <div class="stat"><div class="num">{ACTIVE}</div><div class="label">打卡天数</div></div>
    <div class="stat"><div class="num">{CUR}</div><div class="label">当前连续（天）</div></div>
    <div class="stat"><div class="num">{BEST}</div><div class="label">最长连续（天）</div></div>
  </div>

  <div class="section">
    <p class="section-title">打卡热力图</p>
    <p class="section-desc">{YEAR} 年的记录密度，颜色越深代表当天记录越多，把鼠标移到格子上看当天写了什么。</p>
    <div class="heatmap-wrap">
      <div class="heatmap">
        <div class="weekdays">
          <div class="wcell"></div><div class="wcell">一</div><div class="wcell"></div>
          <div class="wcell">三</div><div class="wcell"></div><div class="wcell">五</div>
          <div class="wcell"></div>
        </div>
        <div class="grid-area">
          <div class="mlabels">{MONTHS}</div>
          <div class="grid">{GRID}</div>
        </div>
      </div>
    </div>
    <div class="legend">
      <span>少</span>
      <div class="cell lv0"></div><div class="cell lv1"></div>
      <div class="cell lv2"></div><div class="cell lv3"></div><div class="cell lv4"></div>
      <span>多</span>
      <span style="margin-left:auto">悬停格子查看当天记录</span>
    </div>
  </div>

  <div class="section">
    <p class="section-title">好事墙</p>
    <p class="section-desc">最近发生的几件好事，剩下的先收进抽屉里，点一下就都倒出来看看。</p>
    <div class="wall">{WALL}</div>
    {WALL_TOGGLE}
  </div>

  <p class="foot">由 moments.json 自动生成 · 想新增记录就说一声「记一条好事」</p>
</div>

<div id="tooltip"></div>
<script>
  var tip = document.getElementById("tooltip");

  function placeTooltip(x, y) {
    var px = x + 14, py = y + 14;
    if (px + tip.offsetWidth > window.innerWidth) px = x - tip.offsetWidth - 14;
    if (py + tip.offsetHeight > window.innerHeight) py = y - tip.offsetHeight - 14;
    tip.style.left = px + "px";
    tip.style.top = py + "px";
  }

  function attachTooltip(elements, htmlFn) {
    elements.forEach(function (el) {
      el.addEventListener("mouseenter", function (e) {
        tip.innerHTML = htmlFn(el);
        tip.style.opacity = "1";
        placeTooltip(e.clientX, e.clientY);
      });
      el.addEventListener("mousemove", function (e) { placeTooltip(e.clientX, e.clientY); });
      el.addEventListener("mouseleave", function () { tip.style.opacity = "0"; });
      el.addEventListener("focus", function () {
        var r = el.getBoundingClientRect();
        tip.innerHTML = htmlFn(el);
        tip.style.opacity = "1";
        placeTooltip(r.left + r.width / 2, r.top);
      });
      el.addEventListener("blur", function () { tip.style.opacity = "0"; });
    });
  }

  attachTooltip(document.querySelectorAll(".cell[data-date]"), function (c) {
    var titles = [];
    try { titles = JSON.parse(c.getAttribute("data-titles") || "[]"); } catch (e) {}
    var html = '<div class="tt-date">' + c.getAttribute("data-tip") + "</div>";
    titles.forEach(function (t) { html += '<div class="tt-item">' + t + "</div>"; });
    return html;
  });

  attachTooltip(document.querySelectorAll(".wall-card[data-tip]"), function (c) {
    var html = '<div class="tt-date">' + c.getAttribute("data-tip") + "</div>";
    html += '<div class="tt-item">' + c.getAttribute("data-title") + "</div>";
    var desc = c.getAttribute("data-desc");
    if (desc) html += '<div class="tt-item tt-desc">' + desc + "</div>";
    return html;
  });

  var wallToggle = document.getElementById("wallToggle");
  var wall = document.querySelector(".wall");
  if (wallToggle && wall) {
    var setLabel = function (more) {
      var textEl = wallToggle.querySelector(".wall-toggle-text");
      var countEl = wallToggle.querySelector(".wall-toggle-count");
      textEl.textContent = more
        ? wallToggle.getAttribute("data-more")
        : wallToggle.getAttribute("data-less");
      countEl.textContent = more
        ? wallToggle.getAttribute("data-more-sub")
        : wallToggle.getAttribute("data-less-sub");
    };
    wallToggle.addEventListener("click", function () {
      var expanded = wall.classList.contains("is-expanded");
      if (!expanded) {
        wall.classList.add("is-expanded");
        wallToggle.classList.add("is-active");
        setLabel(false);
        requestAnimationFrame(function () {
          requestAnimationFrame(function () {
            wall.querySelectorAll(".wall-card--extra").forEach(function (c) {
              c.classList.add("is-in");
            });
          });
        });
      } else {
        wallToggle.classList.remove("is-active");
        setLabel(true);
        wall.querySelectorAll(".wall-card--extra").forEach(function (c) {
          c.classList.remove("is-in");
        });
        setTimeout(function () { wall.classList.remove("is-expanded"); }, 380);
      }
    });
  }
</script>
</body>
</html>
"""


def main():
    data = load()
    moments = data["moments"]
    st = compute_stats(moments)
    weeks = build_weeks(YEAR)

    grid_html = render_grid(weeks, st["by_date"])
    month_html = render_month_labels(weeks, YEAR)
    wall_html, wall_toggle_html = render_wall(moments, primary_n=5, max_total=100)

    html = HTML_TEMPLATE
    html = html.replace("{TOTAL}", str(st["total"]))
    html = html.replace("{ACTIVE}", str(st["active"]))
    html = html.replace("{CUR}", str(st["current_streak"]))
    html = html.replace("{BEST}", str(st["longest_streak"]))
    html = html.replace("{YEAR}", str(YEAR))
    html = html.replace("{MONTHS}", month_html)
    html = html.replace("{GRID}", grid_html)
    html = html.replace("{WALL_TOGGLE}", wall_toggle_html)
    html = html.replace("{WALL}", wall_html)

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write(render_md(data))

    print("OK  总记录:%d  打卡天数:%d  当前连续:%d  最长连续:%d"
          % (st["total"], st["active"], st["current_streak"], st["longest_streak"]))
    print("生成: %s" % HTML_PATH)
    print("生成: %s" % MD_PATH)


if __name__ == "__main__":
    main()
