#!/usr/bin/env python3
"""Build the static web magazine (docs/) from the issue markdown."""
import html
import os
import re
import shutil

import markdown

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "magazine/2026/12/2026-12-10.md")
DOCS = os.path.join(ROOT, "docs")
ASSETS = os.path.join(DOCS, "assets")

ISSUE = {
    "date_iso": "2026-12-10",
    "date_ko": "2026년 12월 10일 목요일",
    "kicker": "AI · IT 주간이 아니라, 매일",
    "title": "값이 먼저 꺾였다",
    "dek": "낸드 현물가 한 주에 20.46% 폭락, 계약가도 2년 만에 첫 하락. 같은 날 HBM4는 두 배가 됐다. "
           "구글은 러스트 검증기 Anneal을, 웨이트 스페이스 랩스는 모델의 모델 Theta를, 영국 AISI는 "
           "오픈웨이트 Kimi K3.1 Pro의 프런티어급 사이버 능력을 내놨다.",
    "stats": [("25", "수집 기사"), ("7", "섹션"), ("5", "생성 이미지"), ("14", "원본 이미지")],
    "top3": [
        ("01", "낸드 현물가 -20.46%", "계약가도 2년 만에 첫 하락. 범용은 꺾이고 HBM4는 두 배."),
        ("02", "구글 Anneal", "러스트를 린 4로 검증하고 '영수증'을 발행한다. HN 715점."),
        ("03", "Kimi K3.1 Pro = 미토스 5", "AISI 새 사이버 레인지에서 오픈웨이트 첫 동급. 공격 1회 42달러."),
    ],
}


def slug(text: str) -> str:
    t = re.sub(r"[^\w\s가-힣-]", "", text).strip()
    return re.sub(r"\s+", "-", t)


def build_issue_html() -> str:
    raw = open(SRC, encoding="utf-8").read()

    # strip the title line and the meta line + cover image (the hero carries them)
    lines = raw.split("\n")
    body_lines = []
    skipped_cover = False
    for i, line in enumerate(lines):
        if i == 0 and line.startswith("# "):
            continue
        if not skipped_cover and line.startswith("![표지]("):
            skipped_cover = True
            continue
        body_lines.append(line)
    md = "\n".join(body_lines)

    # callout blocks -> styled div
    md = re.sub(r"<callout>\s*", '<div class="callout" markdown="1">\n', md)
    md = md.replace("</callout>", "\n</div>")
    # horizontal rules: keep but make them section separators
    md = md.replace("\n---\n", '\n\n<div class="rule"></div>\n\n')

    html_body = markdown.markdown(
        md, extensions=["tables", "md_in_html", "attr_list", "sane_lists"]
    )

    # add ids to h2 and collect the table of contents
    toc = []

    def h2(m):
        text = m.group(1)
        plain = re.sub(r"<[^>]+>", "", text)
        sid = slug(plain)
        toc.append((sid, plain))
        return f'<h2 id="{sid}">{text}</h2>'

    html_body = re.sub(r"<h2>(.*?)</h2>", h2, html_body, flags=re.S)

    toc_html = "\n".join(
        f'<li><a href="#{sid}">{html.escape(name)}</a></li>' for sid, name in toc
    )

    # first paragraph after the TOC title becomes the lede? keep simple
    css = "assets/style.css"
    cover = "assets/2026-12-10-cover.jpg"

    tpl = f"""<!doctype html>
<html lang="ko" data-wide>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ISSUE['title']} — THE DAILY BRIEF · {ISSUE['date_iso']}</title>
<meta name="description" content="{html.escape(ISSUE['dek'])}">
<meta property="og:title" content="{ISSUE['title']} — THE DAILY BRIEF">
<meta property="og:description" content="{html.escape(ISSUE['dek'])}">
<meta property="og:image" content="{cover}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600;900&family=Noto+Sans+KR:wght@300;400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{css}">
</head>
<body>
<div class="progress" aria-hidden="true"></div>
<header class="hero">
  <div class="hero-inner">
    <div class="masthead">
      <span class="mast-logo">THE DAILY BRIEF</span>
      <span class="mast-sub">AI · IT · 펌웨어 / 매일 아침</span>
    </div>
    <div class="hero-grid">
      <div class="hero-copy">
        <p class="kicker">{ISSUE['date_ko']} · 제 2026-12-10 호</p>
        <h1>{ISSUE['title']}</h1>
        <p class="dek">{ISSUE['dek']}</p>
        <ul class="stat-row">
          {''.join(f'<li><b>{v}</b><span>{k}</span></li>' for v, k in ISSUE['stats'])}
        </ul>
      </div>
      <figure class="hero-cover">
        <img src="{cover}" alt="2026년 12월 10일 표지 — 값이 먼저 꺾였다">
      </figure>
    </div>
  </div>
</header>

<nav class="issue-nav">
  <a class="back" href="../">← 지난 호 · 목록</a>
  <span class="issue-nav-date">{ISSUE['date_iso']}</span>
</nav>

<main class="layout">
  <aside class="sidebar">
    <p class="sidebar-title">이 번호</p>
    <ol class="toc">
      {toc_html}
    </ol>
    <div class="top3">
      <p class="sidebar-title">TOP 3</p>
      {''.join(f'<div class="top3-item"><span>{n}</span><div><b>{t}</b><p>{d}</p></div></div>' for n, t, d in ISSUE['top3'])}
    </div>
  </aside>
  <article class="issue">
    {html_body}
    <footer class="issue-foot">
      <p>THE DAILY BRIEF · {ISSUE['date_ko']} · 수집 구간 2026-12-09 06:10 ~ 12-10 06:06 (KST)</p>
      <p><a href="../">목록으로</a> · <a href="https://github.com/angmuni/IT_Insights_Daily_Briefing">GitHub 저장소</a></p>
    </footer>
  </article>
</main>
<script>
const bar = document.querySelector('.progress');
addEventListener('scroll', () => {{
  const h = document.documentElement;
  const p = h.scrollTop / (h.scrollHeight - h.clientHeight || 1);
  bar.style.transform = `scaleX(${{p}})`;
}}, {{passive: true}});
</script>
</body>
</html>
"""
    return tpl


def build_index_html() -> str:
    return f"""<!doctype html>
<html lang="ko" data-wide>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>THE DAILY BRIEF — AI·IT 매거진</title>
<meta name="description" content="매일 아침 AI·IT·펌웨어 뉴스를 잡지처럼 정리하는 웹 매거진.">
<meta property="og:title" content="THE DAILY BRIEF — AI·IT 매거진">
<meta property="og:image" content="assets/2026-12-10-cover.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600;900&family=Noto+Sans+KR:wght@300;400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
</head>
<body class="home">
<header class="hero home-hero">
  <div class="hero-inner">
    <div class="masthead">
      <span class="mast-logo">THE DAILY BRIEF</span>
      <span class="mast-sub">AI · IT · 펌웨어 / 매일 아침</span>
    </div>
    <div class="hero-grid">
      <div class="hero-copy">
        <p class="kicker">최신호 · {ISSUE['date_ko']}</p>
        <h1>{ISSUE['title']}</h1>
        <p class="dek">{ISSUE['dek']}</p>
        <p class="cta"><a class="button" href="issues/2026-12-10.html">이 번호 읽기 →</a></p>
      </div>
      <figure class="hero-cover">
        <a href="issues/2026-12-10.html"><img src="assets/2026-12-10-cover.jpg" alt="2026년 12월 10일 표지"></a>
      </figure>
    </div>
  </div>
</header>

<main class="layout home-layout">
  <section class="home-main">
    <h2>2026년 12월</h2>
    <ul class="archive">
      <li>
        <a href="issues/2026-12-10.html">
          <span class="date">12.10 <em>목</em></span>
          <span class="headline">{ISSUE['title']}</span>
          <span class="note">낸드 현물가 -20.46% · 구글 Anneal · Kimi K3.1 Pro · Solar Mini 4.5 · Theta</span>
        </a>
      </li>
    </ul>
    <p class="archive-empty">이 저장소는 2026년 12월 10일부터 시작합니다. 매일 아침 06:20(KST)에 새 호가 올라옵니다.</p>
  </section>
  <aside class="home-side">
    <div class="about">
      <p class="sidebar-title">이 매거진은</p>
      <p>지난 24시간의 AI·IT 뉴스를 <b>7개 섹션</b>으로 나눠, 표지 기사와 톱 3, 섹션별 리드문·인용구·원문 링크로 정리합니다. 펌웨어·스토리지·IoT는 별도 섹션으로 다룹니다.</p>
      <p class="small">매일 06:20 KST · <a href="https://github.com/angmuni/IT_Insights_Daily_Briefing">소스</a></p>
    </div>
    <div class="top3">
      <p class="sidebar-title">오늘의 TOP 3</p>
      {''.join(f'<div class="top3-item"><span>{n}</span><div><b>{t}</b><p>{d}</p></div></div>' for n, t, d in ISSUE['top3'])}
    </div>
  </aside>
</main>
<footer class="site-foot">
  <p>THE DAILY BRIEF · 매일 아침 AI·IT 브리핑 · GitHub Pages</p>
</footer>
</body>
</html>
"""


def main() -> None:
    os.makedirs(os.path.join(DOCS, "issues"), exist_ok=True)
    os.makedirs(ASSETS, exist_ok=True)
    for name in os.listdir(os.path.join(ROOT, "magazine/2026/12/assets")):
        shutil.copy2(
            os.path.join(ROOT, "magazine/2026/12/assets", name),
            os.path.join(ASSETS, name),
        )
    open(os.path.join(DOCS, "issues", "2026-12-10.html"), "w", encoding="utf-8").write(
        build_issue_html()
    )
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(build_index_html())
    print("built docs/index.html and docs/issues/2026-12-10.html")


if __name__ == "__main__":
    main()
