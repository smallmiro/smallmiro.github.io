"""Render MiroLab's shared HTML navigation for every page at build time."""
import posixpath
import re
from html import escape
from pathlib import Path
from string import Template

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
HEADER = Template((TEMPLATES / "site-header.html").read_text(encoding="utf-8"))
FOOTER = Template((TEMPLATES / "site-footer.html").read_text(encoding="utf-8"))
HOME_PATHS = {"en": "", "ko": "ko/", "ja": "ja/"}
LANGUAGE_NAMES = {"en": "English", "ko": "한국어", "ja": "日本語"}
LABELS = {
    "en": ("Home", "Open source", "Main navigation", "Choose a language", "Skip to content", "Project resources"),
    "ko": ("홈", "오픈소스", "주 메뉴", "언어 선택", "본문으로 건너뛰기", "프로젝트 자료"),
    "ja": ("ホーム", "オープンソース", "メインナビゲーション", "言語を選択", "本文へ移動", "プロジェクト資料"),
}
GITHUB = "https://github.com/smallmiro/"
PROJECTS = {
    "minecraft-server-manager": "Minecraft Server Manager",
    "tesla-ble-kmp": "Tesla BLE KMP",
    "codex-discussion-mcp": "Codex Discussion MCP",
}


def render_layout(page, section, lang):
    """Section is a site-relative directory, e.g. '' for home or 'roadmo/'."""
    current_dir = section + HOME_PATHS[lang]
    root = posixpath.relpath(".", current_dir or ".")

    def url(directory):
        return root + "/" + directory

    home_label, projects_label, nav_label, lang_label, skip, _ = LABELS[lang]
    current = ' aria-current="page"'
    language_links = []
    for code, label in LANGUAGE_NAMES.items():
        dest = url(section + HOME_PATHS[code])
        language_links.append(
            f'<a lang="{code}" hreflang="{code}" data-set-lang="{code}" href="{dest}"'
            f'{current if code == lang else ""}>{label}</a>'
        )
    project_links = []
    for slug, name in PROJECTS.items():
        local = slug == "minecraft-server-manager"
        dest = url("mcctl/" + HOME_PATHS[lang]) if local else GITHUB + slug
        mark = current if local and section == "mcctl/" else ""
        arrow = "" if local else ' <span aria-hidden="true">↗</span>'
        project_links.append(f'<a href="{dest}"{mark}>{escape(name)}{arrow}</a>')
    home = url(HOME_PATHS[lang])
    header = HEADER.substitute(
        root=root, home=home, home_label=home_label, home_current=current if not section else "",
        projects_label=projects_label, nav_label=nav_label, language_label=lang_label, skip=skip,
        roadmo=url("roadmo/" + HOME_PATHS[lang]), roadmo_current=current if section == "roadmo/" else "",
        roadmo_label="로드모" if lang == "ko" else "Roadmo",
        languages="".join(language_links), project_links="".join(project_links),
    )
    footer = FOOTER.substitute(root=root, home=home)
    assets = (f'<link rel="stylesheet" href="{url("assets/layout.css")}">\n'
              f'<script defer src="{url("assets/layout.js")}"></script>\n')
    return (page.replace("</head>", assets + "</head>", 1)
            .replace("<body>", "<body>\n" + header, 1)
            .replace("<main", '<main id="ml-content" tabindex="-1"', 1)
            .replace("</body>", footer + "</body>", 1))


def adapt_mcctl_navigation(page, lang):
    """Keep upstream section links, credits and license inside the common layout."""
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
