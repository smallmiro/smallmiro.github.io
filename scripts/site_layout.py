"""Render MiroLab's shared HTML navigation for every page at build time."""
import base64
import json
import posixpath
import re
from html import escape
from hashlib import sha256
from pathlib import Path
from string import Template

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
HEADER = Template((TEMPLATES / "site-header.html").read_text(encoding="utf-8"))
FOOTER = Template((TEMPLATES / "site-footer.html").read_text(encoding="utf-8"))
ASSETS = TEMPLATES.parent / "assets"
HEADER_LOGO = "mirolab-logo-dark.webp"
LAYOUT_CSS = "layout.css?v=" + sha256((ASSETS / "layout.css").read_bytes()).hexdigest()[:12]
LAYOUT_JS = "layout.js?v=" + sha256((ASSETS / "layout.js").read_bytes()).hexdigest()[:12]
HOME_PATHS = {"en": "", "ko": "ko/", "ja": "ja/"}
ROADMO_SECTIONS = ("roadmo/", "roadmo/support/", "roadmo/privacy/")
DISCUSSION_SECTION = "codex-discussion-mcp/"
TESLA_SECTION = "tesla-ble-kmp/"
DOCKER_SECTION = "docker-minecraft-server/"
DOCKER_GUIDE = {"en": "Docker Minecraft server guide", "ko": "Docker 마인크래프트 서버 가이드",
                "ja": "Docker Minecraft サーバーガイド"}
DOCKER_MENU = {"en": ("Compose", "Multiple servers"), "ko": ("Compose", "여러 서버"), "ja": ("Compose", "複数サーバー")}
TESLA_MENU = {"en": ("Get started", "API reference"), "ko": ("시작하기", "API 레퍼런스"),
              "ja": ("はじめに", "API リファレンス")}
DISCUSSION_MENU = {"en": ("Setup", "Usage"), "ko": ("설치", "사용법"), "ja": ("セットアップ", "使い方")}
ROADMO_MENU = {
    "en": ("Overview", "Support", "Privacy Policy"),
    "ko": ("설명", "지원", "개인정보처리방침"),
    "ja": ("概要", "サポート", "プライバシーポリシー"),
}
LANGUAGE_NAMES = {"en": "English", "ko": "한국어", "ja": "日本語"}
FLAGS = {lang: (TEMPLATES / "flags" / f"{lang}.svg").read_text().strip() for lang in LANGUAGE_NAMES}
DIRECTORY = {
    "en": ("Site", "Resources", "Sitemap"),
    "ko": ("사이트", "자료", "사이트맵"),
    "ja": ("サイト", "リソース", "サイトマップ"),
}
SPONSOR_TITLES = {
    "en": "Sponsor smallmiro",
    "ko": "smallmiro 후원하기",
    "ja": "smallmiro をスポンサーする",
}
LABELS = {
    "en": ("Home", "Projects", "Main navigation", "Choose a language", "Skip to content", "Project resources"),
    "ko": ("홈", "프로젝트", "주 메뉴", "언어 선택", "본문으로 건너뛰기", "프로젝트 자료"),
    "ja": ("ホーム", "プロジェクト", "メインナビゲーション", "言語を選択", "本文へ移動", "プロジェクト資料"),
}
GITHUB = "https://github.com/smallmiro/"
PROJECTS = (
    ("Minecraft Server Manager", "mcctl/"),
    ("Tesla BLE KMP", TESLA_SECTION),
    ("Codex Discussion MCP", DISCUSSION_SECTION),
)


def navigation(section, lang, root, language_root, logo_src):
    def url(directory):
        return root + "/" + directory

    home_label, projects_label, nav_label, lang_label, skip, _ = LABELS[lang]
    current = ' aria-current="page"'
    language_links = []
    for code, label in LANGUAGE_NAMES.items():
        dest = language_root + "/" + HOME_PATHS[code]
        language_links.append(
            f'<a lang="{code}" hreflang="{code}" data-set-lang="{code}" href="{dest}"'
            f' aria-label="{label}"{current if code == lang else ""}>{FLAGS[code]}<span>{label}</span></a>'
        )
    project_links = []
    for name, directory in PROJECTS:
        external = directory.startswith("https://")
        dest = directory if external else url(directory + HOME_PATHS[lang])
        if directory == section == "mcctl/":
            dest = language_root + "/" + HOME_PATHS[lang]
        mark = current if directory == section else ""
        arrow = ' <span aria-hidden="true">↗</span>' if external else ""
        project_links.append(f'<a href="{dest}"{mark}>{escape(name)}{arrow}</a>')
    home = url(HOME_PATHS[lang])
    home_current = current if not section else ""
    home_link = f'<a href="{home}"{home_current}>{home_label}</a>'
    roadmo_current = current if section == "roadmo/" else ""
    roadmo_name = "로드모" if lang == "ko" else "Roadmo"
    roadmo = url("roadmo/" + HOME_PATHS[lang])
    roadmo_link = f'<a href="{roadmo}"{roadmo_current}>{roadmo_name}</a>'
    projects = "".join(project_links) + roadmo_link
    is_project = bool(section)
    logo_alt = "MiroLab" if is_project else f"MiroLab {home_label}"
    logo = f'<img class="ml-logo" src="{logo_src}" width="112" height="21" alt="{logo_alt}">'
    project_nav = ""
    if section == "mcctl/":
        project_nav = "<!-- mcctl-nav -->"
    elif section.startswith(TESLA_SECTION):
        links = []
        for route, label in zip(("guide/getting-started/", "api/"), TESLA_MENU[lang]):
            dest = TESLA_SECTION + route
            links.append(f'<a href="{url(dest + HOME_PATHS[lang])}"{current if section == dest else ""}>{label}</a>')
        project_nav = (f'<div class="ml-project-nav ble-nav"><div class="wrap">'
                       f'<a class="brand" href="{url(TESLA_SECTION + HOME_PATHS[lang])}">Tesla BLE KMP</a>'
                       f'<nav class="nav" aria-label="Tesla BLE KMP">{"".join(links)}</nav></div></div>')
    elif section == DOCKER_SECTION:
        compose, multiple = DOCKER_MENU[lang]
        project_nav = (f'<div class="ml-project-nav dk-nav"><div class="wrap">'
                       f'<a class="brand" href="{url("mcctl/" + HOME_PATHS[lang])}">mcctl</a>'
                       f'<nav class="nav" aria-label="{DOCKER_GUIDE[lang]}">'
                       f'<a href="#compose">{compose}</a><a href="#multiple-servers">{multiple}</a>'
                       f'<a href="#faq">FAQ</a></nav></div></div>')
    elif section == DISCUSSION_SECTION:
        setup, usage = DISCUSSION_MENU[lang]
        project_nav = (f'<div class="ml-project-nav cd-nav"><div class="wrap">'
                       f'<a class="brand" href="{url(section + HOME_PATHS[lang])}">Codex Discussion MCP</a>'
                       f'<nav class="nav" aria-label="Codex Discussion MCP">'
                       f'<a href="#setup">{setup}</a><a href="#usage">{usage}</a></nav></div></div>')
    elif section in ROADMO_SECTIONS:
        links = []
        for dest, label in zip(ROADMO_SECTIONS, ROADMO_MENU[lang]):
            href = url(dest + HOME_PATHS[lang])
            links.append(f'<a href="{href}"{current if dest == section else ""}>{label}</a>')
        project_nav = (f'<div class="ml-project-nav ml-road-nav"><div class="wrap">'
                       f'<a class="brand" href="{roadmo}">{roadmo_name}</a>'
                       f'<nav class="nav" aria-label="{roadmo_name}">{"".join(links)}</nav></div></div>')
    header = HEADER.substitute(
        nav_label=nav_label, skip=skip, language_label=lang_label, languages="".join(language_links),
        leading_links="" if is_project else f'<a class="ml-brand" href="{home}">{logo}</a>' + home_link,
        menu_trigger=logo if is_project else projects_label,
        menu_links=home_link + projects if is_project else projects,
        project_nav=project_nav,
    )
    site_label, resources_label, sitemap_label = DIRECTORY[lang]
    footer = FOOTER.substitute(
        home=home, site_label=site_label, site_links=home_link,
        projects_label=projects_label, project_links=projects, resources_label=resources_label,
        docker_guide=url(DOCKER_SECTION + HOME_PATHS[lang]), docker_label=DOCKER_GUIDE[lang],
        sitemap=url("sitemap.xml"), sitemap_label=sitemap_label,
        sponsor_title=escape(SPONSOR_TITLES[lang]),
        project_credits="<!-- mcctl-credits -->" if section == "mcctl/" else "",
    )
    return header, footer


def export_mcctl_layout(destination, site_url):
    """Export static fragments and their assets for the independent mcctl builder."""
    pages = {}
    logo_src = "data:image/webp;base64," + base64.b64encode((ASSETS / HEADER_LOGO).read_bytes()).decode("ascii")
    for lang, path in HOME_PATHS.items():
        project_root = posixpath.relpath(".", path or ".")
        header, footer = navigation("mcctl/", lang, site_url.rstrip("/"), project_root, logo_src)
        pages[lang] = {"header": header, "footer": footer}
    package = {"version": 1, "pages": pages,
               "css": (ASSETS / "layout.css").read_text(encoding="utf-8"),
               "js": (ASSETS / "layout.js").read_text(encoding="utf-8")}
    destination.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def render_layout(page, section, lang):
    """Section is a site-relative directory, e.g. '' for home or 'roadmo/'."""
    root = posixpath.relpath(".", section + HOME_PATHS[lang] or ".")
    language_root = (root + "/" + section).rstrip("/")
    header, footer = navigation(section, lang, root, language_root, f"{root}/assets/{HEADER_LOGO}")
    assets = (f'<link rel="stylesheet" href="{root}/assets/{LAYOUT_CSS}">\n'
              f'<script defer src="{root}/assets/{LAYOUT_JS}"></script>\n')
    return (page.replace("</head>", assets + "</head>", 1)
            .replace("<body>", "<body>\n" + header, 1)
            .replace("<main", '<main id="ml-content" tabindex="-1"', 1)
            .replace("</body>", footer + "</body>", 1))


def adapt_mcctl_navigation(page, lang):
    """Keep upstream section links, credits and license inside the common layout."""
    if '<div class="top ml-project-nav">' in page:
        return page
    def project_nav(match):
        content = re.sub(r'<div class="lang"[^>]*>.*?</div>', '', match[1], flags=re.S)
        content = content.replace('aria-label="Primary"', 'aria-label="mcctl"')
        return '<div class="top ml-project-nav">' + content + '</div>'

    page, count = re.subn(r'<header class="top">(.*?)</header>', project_nav, page, count=1, flags=re.S)
    if count != 1 or page.count("<footer>") != 1 or page.count("</footer>") != 1:
        raise ValueError("Review the mcctl header and footer before publishing the shared layout")
    return (page.replace('<footer>', '<div class="ml-project-credits">', 1)
            .replace('</footer>', '</div>', 1)
            .replace('aria-label="Footer"', f'aria-label="mcctl · {LABELS[lang][-1]}"'))
