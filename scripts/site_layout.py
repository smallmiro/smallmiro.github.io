"""Render MiroLab's shared HTML navigation for every page at build time."""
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
LAYOUT_CSS = "layout.css?v=" + sha256((ASSETS / "layout.css").read_bytes()).hexdigest()[:12]
LAYOUT_JS = "layout.js?v=" + sha256((ASSETS / "layout.js").read_bytes()).hexdigest()[:12]
HOME_PATHS = {"en": "", "ko": "ko/", "ja": "ja/"}
ROADMO_SECTIONS = ("roadmo/", "roadmo/support/", "roadmo/privacy/")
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
PROJECTS = {
    "minecraft-server-manager": "Minecraft Server Manager",
    "tesla-ble-kmp": "Tesla BLE KMP",
    "codex-discussion-mcp": "Codex Discussion MCP",
}


def navigation(section, lang, root, language_root):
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
    for slug, name in PROJECTS.items():
        local = slug == "minecraft-server-manager"
        dest = url("mcctl/" + HOME_PATHS[lang]) if local else GITHUB + slug
        if local and section == "mcctl/":
            dest = language_root + "/" + HOME_PATHS[lang]
        mark = current if local and section == "mcctl/" else ""
        arrow = "" if local else ' <span aria-hidden="true">↗</span>'
        project_links.append(f'<a href="{dest}"{mark}>{escape(name)}{arrow}</a>')
    home = url(HOME_PATHS[lang])
    home_current = current if not section else ""
    home_link = f'<a href="{home}"{home_current}>{home_label}</a>'
    roadmo_current = current if section == "roadmo/" else ""
    roadmo_name = "로드모" if lang == "ko" else "Roadmo"
    roadmo = url("roadmo/" + HOME_PATHS[lang])
    roadmo_link = f'<a href="{roadmo}"{roadmo_current}>{roadmo_name}</a>'
    brand = f'<a class="ml-brand" href="{home}">MiroLab</a>'
    projects = "".join(project_links) + roadmo_link
    is_project = section == "mcctl/" or section in ROADMO_SECTIONS
    project_nav = ""
    if section == "mcctl/":
        project_nav = "<!-- mcctl-nav -->"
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
        leading_links="" if is_project else brand + home_link,
        menu_label="MiroLab" if is_project else projects_label,
        menu_links=home_link + projects if is_project else projects,
        project_nav=project_nav,
    )
    site_label, resources_label, sitemap_label = DIRECTORY[lang]
    footer = FOOTER.substitute(
        home=home, site_label=site_label, site_links=home_link,
        projects_label=projects_label, project_links=projects, resources_label=resources_label,
        sitemap=url("sitemap.xml"), sitemap_label=sitemap_label,
        sponsor_title=escape(SPONSOR_TITLES[lang]),
        project_credits="<!-- mcctl-credits -->" if section == "mcctl/" else "",
    )
    return header, footer


def export_mcctl_layout(destination, site_url):
    """Export static fragments and their assets for the independent mcctl builder."""
    pages = {}
    for lang, path in HOME_PATHS.items():
        project_root = posixpath.relpath(".", path or ".")
        header, footer = navigation("mcctl/", lang, site_url.rstrip("/"), project_root)
        pages[lang] = {"header": header, "footer": footer}
    package = {"version": 1, "pages": pages,
               "css": (ASSETS / "layout.css").read_text(encoding="utf-8"),
               "js": (ASSETS / "layout.js").read_text(encoding="utf-8")}
    destination.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def render_layout(page, section, lang):
    """Section is a site-relative directory, e.g. '' for home or 'roadmo/'."""
    root = posixpath.relpath(".", section + HOME_PATHS[lang] or ".")
    language_root = (root + "/" + section).rstrip("/")
    header, footer = navigation(section, lang, root, language_root)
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
