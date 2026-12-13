"""Generate static project cards and detail pages from one content source."""
import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = json.loads((ROOT / 'content/projects.json').read_text())
START = '<!-- selected-projects:start -->'
END = '<!-- selected-projects:end -->'


def e(value):
    return escape(str(value), quote=True)


def service_status(project):
    status = project['status']
    label = {'live': '운영 중', 'stopped': '운영 중단'}[status]
    return f'<span class="service-status {status}" lang="ko">{label}</span>'


def service_link(project):
    if project['status'] != 'live':
        return ''
    return f'<a class="service-url" href="{e(project["website"])}" target="_blank" rel="noopener noreferrer" aria-label="{e(project["name"])} 사이트 바로가기">사이트 바로가기</a>'


def tags(project):
    return '<ul class="tag-list" aria-label="기술 스택">' + ''.join(
        f'<li>{e(tag)}</li>' for tag in project['tags']) + '</ul>'


def mark(project, prefix=""):
    return f'<img class="project-mark" src="{prefix}images/projects/{e(project["logo"])}" width="64" height="64" alt="">'


def screen_image(screen, src, loading="lazy"):
    return f'<img src="{src}" width="{int(screen["width"])}" height="{int(screen["height"])}" alt="{e(screen["alt"])}" loading="{loading}">'


def card_preview(project, detail_url):
    images = [screen_image(screen, 'images/' + e(screen['image']))
              for screen in project['screens'] if screen.get('preview')]
    if not images:
        return ""
    return f'''<figure class="service-figure">
          <a class="preview-screens card-screens" href="{e(detail_url)}" aria-label="{e(project['name'])} 상세 페이지 열기">{''.join(images)}</a>
        </figure>'''


def project_tabs(project):
    nav = []
    for other in PROJECTS:
        current = ' aria-current="page"' if other == project else ""
        nav.append(f'<a href="{escape(other["slug"])}.html"{current}>{escape(other["name"])}</a>')
    return "".join(nav)


def repository_links(project):
    repositories = []
    for label, url in project["links"]:
        address = urlsplit(url)
        if address.hostname == "github.com" and len(address.path.strip("/").split("/")) == 2:
            repositories.append((label, url))
    return repositories


def project_destinations(project):
    anchors = "".join(
        f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(label)}</a>'
        for label, url in repository_links(project)
    )
    return f'<nav class="project-destinations" aria-label="프로젝트 바로가기">{anchors}</nav>' if anchors else ""


def screen_link(screen, loading="lazy"):
    src = "../images/" + e(screen["image"])
    return f'<a class="screen-image" href="{src}" target="_blank" rel="noopener noreferrer" aria-label="{e(screen["alt"])} 크게 보기">{screen_image(screen, src, loading)}</a>'


def detail_preview(project):
    screens = project["screens"]
    links = ''.join(screen_link(s, "eager") for s in screens if s.get("preview"))
    anchor = ' id="screens"' if all(s.get("preview") for s in screens) else ''
    return f'<figure class="preview-screens detail-preview"{anchor}>{links}</figure>' if links else ""


def screen_gallery(project):
    remaining = [s for s in project["screens"] if not s.get("preview")]
    if not remaining:
        return ""
    screens = []
    for screen in remaining:
        wide = ' class="screen-wide"' if screen.get("wide") or len(remaining) == 1 else ''
        screens.append(f'<figure{wide}>{screen_link(screen)}</figure>')
    return '<div class="screen-gallery" id="screens"><h3>프로젝트 화면</h3><div class="screen-grid">' + "".join(screens) + "</div></div>"


def project_facts(project):
    facts = [
        ("개발 기간", project["period"]),
        ("개발 인원", f'{project["team"]}명'),
        ("팀 내 역할", project["role"]),
        ("담당 파트", project["part"]),
    ]
    rows = '\n          '.join(
        f'<div><dt>{label}:</dt> <dd>{e(value)}</dd></div>' for label, value in facts
    )
    return f'''<dl class="case-period">
          {rows}
        </dl>'''


def card(project, index):
    detail_url = f'projects/{project["slug"]}.html'
    repositories = repository_links(project)
    repo_button = ""
    if repositories:
        url = repositories[0][1]
        repo_label = e(f'{project["name"]} GitHub 저장소')
        repo_button = f'''<a class="github-icon-link" href="{e(url)}" target="_blank" rel="noopener noreferrer" aria-label="{repo_label}" title="{repo_label}"><img src="images/github-mark.svg" width="22" height="22" alt=""></a>'''
    featured = ' id="featured-project"' if index == 0 else ''
    return f'''<article class="case-preview"{featured}>
      <div class="case-preview-heading">
        <p class="eyebrow" lang="en">Projects / {index + 1:02d} {service_status(project)}</p>
        <div class="project-title-row"><a class="work-title project-title-link" href="{e(detail_url)}">{mark(project)}<h3>{e(project['name'])}<span>{e(project['english'])}</span></h3></a>{service_link(project)}</div>
        <p class="project-summary">{e(project['cardSummary'])}</p>
      </div>
      {card_preview(project, detail_url)}
      <div class="case-preview-body">
        {project_facts(project)}
        {tags(project)}
        <div class="case-actions"><a class="button button-primary" href="{e(detail_url)}" aria-label="{e(project['name'])} Show More">Show More</a>
        {repo_button}</div>
      </div>
    </article>'''


def scope_note(project, key):
    return f'<p class="scope-note">{e(project[key])}</p>' if project.get(key) else ""


def feature_flow(flow):
    steps = ''.join(
        f'<li><strong>{e(step["title"])}</strong><p>{e(step["text"])}</p></li>'
        for step in flow['steps']
    )
    return f'<figure class="flow-figure"><figcaption>{e(flow["title"])}</figcaption><ol role="list">{steps}</ol></figure>'


def project_cases(project):
    summary = f'''<dl class="case-summary">
            <div><dt>문제</dt><dd>{e(project['problem'])}</dd></div>
            <div><dt>선택</dt><dd>{e(project['decision'])}</dd></div>
            <div><dt>결과</dt><dd>{e(project['result'])}</dd></div>
          </dl>'''
    # A single case can already be fully described by the project summary.
    if len(project['cases']) == 1:
        case = project['cases'][0]
        if (case.get('problem') == project['problem'] and case.get('solution') == project['decision']
                and not case.get('reason') and not case.get('verification')):
            return f'''<article class="case-study" id="case-1">
          <p class="eyebrow" lang="en">Case 01</p><h3>{e(case['title'])}</h3>
          {summary}</article>'''

    cases = summary
    for index, case in enumerate(project['cases'], 1):
        rows = []
        for key, label in (("problem", "문제"), ("solution", "변경"), ("reason", "판단"), ("verification", "검증")):
            if case.get(key):
                style = ' class="verified"' if key == "verification" else ""
                rows.append(f'<div{style}><dt>{label}</dt><dd>{e(case[key])}</dd></div>')
        cases += f'''<article class="case-study" id="case-{index}">
          <p class="eyebrow" lang="en">Case 0{index}</p><h3>{e(case['title'])}</h3>
          <dl class="case-breakdown">{''.join(rows)}</dl></article>'''
    return cases


def detail(project):
    scope = ''.join(f'<article><h3>{e(title)}</h3><p>{e(body)}</p></article>' for title, body in project['scope'])
    flows = '\n'.join(feature_flow(flow) for flow in project['flows'])
    results = ''.join(f'<li>{e(result)}</li>' for result in project['results'])
    return f'''<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(project['name'])} | 김민준 프로젝트 사례</title>
  <meta name="description" content="{e(project['headline'])}. {e(project['ownership'])}">
  <meta name="theme-color" content="#060D18">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🌱</text></svg>">
  <link rel="canonical" href="https://nuj1min.github.io/projects/{e(project['slug'])}.html">
  <link rel="preload" href="../fonts/pretendard/PretendardVariable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../css/portfolio.css?v=navy-20">
  <script src="../js/reveal.js?v=5" defer></script>
</head>
<body class="detail-page">
  <a class="skip-link" href="#main">본문으로 바로가기</a>
  <header class="site-header"><div class="container header-inner">
    <a class="brand" href="../index.html" aria-label="dev.io · 김민준 포트폴리오 홈"><strong>dev.io</strong></a>
    <a class="header-cta" href="../index.html#projects">프로젝트 목록</a>
  </div></header>
  <main id="main">
    <div class="container detail-hero">
      <nav class="work-tabs" aria-label="프로젝트 선택">{project_tabs(project)}</nav>
      <div class="detail-intro">
        <div class="detail-intro-copy">
          <p class="eyebrow">{service_status(project)}</p>
          <div class="project-title-row"><div class="work-title">{mark(project, '../')}<h1>{e(project['name'])}</h1></div>{service_link(project)}</div>
          <p class="detail-subtitle">{e(project['headline'])}</p>
          {project_facts(project)}{tags(project)}
          {project_destinations(project)}
        </div>
        {detail_preview(project)}
      </div>
    </div>
    <div class="container detail-layout">
      <nav class="case-toc" aria-label="프로젝트 목차">
        <a href="#overview">01 프로젝트 소개</a><a href="#ownership">02 담당 범위</a>
        <a href="#flows">03 기능 흐름</a><a href="#cases">04 문제 해결 과정</a><a href="#results">05 결과와 검증</a>
      </nav>
      <div class="detail-content">
        <section id="overview"><p class="eyebrow" lang="en">Overview</p><h2>어떤 서비스인가요?</h2>
          <p class="lead">{e(project['summary'])}</p>
          {screen_gallery(project)}</section>
        <section id="ownership"><p class="eyebrow" lang="en">My contribution</p><h2>제가 맡은 범위</h2>
          <p class="lead">{e(project['ownership'])}</p><div class="scope-grid">{scope}</div>
{scope_note(project, 'boundary')}
        </section>
        <section id="flows"><h2>담당 기능의 작동 흐름</h2>{flows}</section>
        <section id="cases"><p class="eyebrow" lang="en">Problem → Decision → Evidence</p><h2>문제와 해결 과정</h2>
          {project_cases(project)}
        </section>
        <section id="results"><p class="eyebrow" lang="en">Results</p><h2>변경한 동작과 검증 근거</h2>
          <ul class="result-list">{results}</ul>{scope_note(project, 'note')}
        </section>
      </div>
    </div>
  </main>
  <footer class="site-footer"><div class="container footer-inner"><span lang="en">Minjun Kim · Division of Computer Engineering, Hankuk University of Foreign Studies</span><a href="mailto:minjun0123@naver.com">minjun0123@naver.com</a><a href="../index.html#projects">프로젝트 목록</a></div></footer>
</body>
</html>
'''


home = ROOT / 'index.html'
html = home.read_text()
if START not in html or END not in html:
    raise SystemExit('Missing generated-content markers in index.html')
before, rest = html.split(START, 1)
_, after = rest.split(END, 1)
cards = "\n".join(card(project, i) for i, project in enumerate(PROJECTS))
home.write_text(before + START + "\n" + cards + "\n" + END + after)
for project in PROJECTS:
    (ROOT / "projects" / (project["slug"] + ".html")).write_text(detail(project))
