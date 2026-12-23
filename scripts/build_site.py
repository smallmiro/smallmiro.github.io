"""Build the homepage and the mcctl submodule into one static Pages artifact."""
import inspect
import json
import os
import re
import runpy
import shutil
import subprocess
import tempfile
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

if __package__:
    from . import site_layout, tesla_manual
else:
    import site_layout
    import tesla_manual

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_sources" / "minecraft-server-manager"
PUBLIC_URL = "https://www.mirolab.dev/"
MCCTL_URL = "https://mcctl.mirolab.dev/"
HOME_PATHS = site_layout.HOME_PATHS
LOCAL_SECTIONS = ("", *site_layout.ROADMO_SECTIONS, site_layout.DISCUSSION_SECTION, site_layout.DOCKER_SECTION, *tesla_manual.SECTIONS)
DISCUSSION_REPO = site_layout.GITHUB + "codex-discussion-mcp"
LOCALES = {"en": "en_US", "ko": "ko_KR", "ja": "ja_JP"}
GTM_URL = "https://www.googletagmanager.com/gtm.js?id=GTM-WCM6VPFN"
# Upstream assumes it owns /. Use relative paths so the same artifact works
# at /mcctl/, /www/mcctl/, and on the custom domain.
HTML_ROOT_URL = re.compile(r"""(\b(?:href|src)\s*=\s*["'])/(?!/)""", re.IGNORECASE)
VERSIONED_PACKAGE = re.compile(r"<code\b[^>]*>[^<]*@minecraft-docker/[\w-]+@\d[^<]*</code>")
CSS_ROOT_URL = re.compile(r"""(\burl\(\s*["']?)/(?!/)""", re.IGNORECASE)


def revision(repo, ref):
    return subprocess.check_output(["git", "-C", str(repo), "rev-parse", ref], text=True).strip()


def add_tag_manager(page, section, lang):
    head, end_head, body = page.partition("</head>")
    if GTM_URL in head or not end_head:
        return page
    # Queue the page context before either the site container or mcctl's own tag.
    snippet = """<script>
  (function (context) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag('set', context);
    window.dataLayer.push(context);
    window.dataLayer.push({'gtm.start': Date.now(), event: 'gtm.js'});
    window.gtag('event', 'view_site_content', {send_to: 'G-9045B2G62B', ...context});
  })(PAGE_CONTEXT);
</script>
"""
    context = {"content_group": section.strip("/") or "home", "site_language": lang}
    snippet = snippet.replace("PAGE_CONTEXT", json.dumps(context))
    before, script, after = head.partition("<script")
    return before + snippet + f'<script async src="{GTM_URL}"></script>\n' + script + after + end_head + body


class PageMetadata(HTMLParser):
    """Read localized titles, descriptions and linkable topics from the visible page source."""

    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ""
        self.description = ""
        self.headings = {}
        self.heading_id = None
        self.section_ids = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "section":
            self.section_ids.append(values.get("id"))
        if tag == "meta" and values.get("name") == "description":
            self.description = values["content"]
        if tag == "h2":
            self.heading_id = values.get("id") or (self.section_ids[-1] if self.section_ids else None)
            if self.heading_id:
                self.headings[self.heading_id] = ""

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "h2":
            self.heading_id = None
        if tag == "section" and self.section_ids:
            self.section_ids.pop()

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.heading_id:
            self.headings[self.heading_id] += data


def build_local_page(section, lang, base_url, manual=None):
    if manual:
        route = section.removeprefix(tesla_manual.SECTION)
        source = manual.render(route)
    else:
        source = (ROOT / section / HOME_PATHS[lang] / "index.html").read_text(encoding="utf-8")
    head = PageMetadata()
    head.feed(source)
    if not head.title or not head.description:
        raise ValueError(f"Missing title or description for {lang}")
    section_url = base_url + section
    is_roadmo = section in site_layout.ROADMO_SECTIONS
    is_discussion = section == site_layout.DISCUSSION_SECTION
    is_docker = section == site_layout.DOCKER_SECTION
    page_url = section_url + HOME_PATHS[lang]
    metadata = [f'<link rel="canonical" href="{page_url}">']
    for language, path in {**HOME_PATHS, "x-default": HOME_PATHS["en"]}.items():
        metadata.append(f'<link rel="alternate" hreflang="{language}" href="{section_url}{path}">')
    guide_section = project_guide(section)
    guide_url = base_url + guide_section + "llms.txt"
    metadata.append(f'<link rel="describedby" type="text/plain" href="{guide_url}">')
    metadata.append('<meta name="robots" content="max-image-preview:large">')
    image, alt, width, height = "assets/mirolab-social.png", "MiroLab", 1200, 630
    if manual:
        image, alt, width, height = "assets/tesla-ble-kmp/vehicle.webp", manual.words["image_alt"], 980, 654
    elif is_roadmo:
        image, alt, width, height = "assets/roadmo/trip-report.webp", "Roadmo", 1600, 900
    for prop, value in {
        "og:type": "article" if manual and route or is_docker else "website", "og:site_name": "MiroLab", "og:url": page_url,
        "og:locale": LOCALES[lang], "og:title": head.title, "og:description": head.description,
        "og:image": base_url + image, "og:image:alt": alt,
        "og:image:width": str(width), "og:image:height": str(height),
    }.items():
        metadata.append(f'<meta property="{prop}" content="{escape(value)}">')
    metadata.append('<meta name="twitter:card" content="summary_large_image">')
    publisher = {"@type": "Organization", "@id": base_url + "#organization",
                 "name": "MiroLab", "url": base_url, "sameAs": [site_layout.GITHUB.rstrip("/")]}
    website = {"@type": "WebSite", "@id": base_url + "#website", "url": base_url,
               "name": "MiroLab", "inLanguage": list(HOME_PATHS), "publisher": {"@id": publisher["@id"]}}
    webpage = {"@type": "ContactPage" if section == "roadmo/support/" else "WebPage",
               "@id": page_url + "#webpage", "url": page_url, "name": head.title,
               "description": head.description, "inLanguage": lang, "isPartOf": {"@id": website["@id"]}}
    graph = {"@context": "https://schema.org", "@graph": [website, webpage, publisher]}
    if not section:
        webpage["mentions"] = [
            {"@id": base_url + "mcctl/#software"},
            {"@id": base_url + "roadmo/" + HOME_PATHS[lang] + "#webpage"},
            {"@id": base_url + tesla_manual.SECTION + "#software"},
            {"@id": base_url + site_layout.DISCUSSION_SECTION + HOME_PATHS[lang] + "#webpage"},
        ]
    if is_roadmo:
        app_id = base_url + "roadmo/#app"
        webpage["about"] = {"@id": app_id}
        if section == "roadmo/":
            webpage["mainEntity"] = {"@id": app_id}
            graph["@graph"].append({"@type": "MobileApplication", "@id": app_id,
                                    "name": "Roadmo", "alternateName": "로드모",
                                    "url": base_url + "roadmo/", "operatingSystem": "iOS, iPadOS",
                                    "description": head.description, "publisher": {"@id": publisher["@id"]}})
    if manual and route:
        graph["@graph"].append(manual.chapter_schema(route, base_url + tesla_manual.SECTION, webpage))
    if is_docker:
        article_id = page_url + "#article"
        webpage["mainEntity"] = {"@id": article_id}
        graph["@graph"].append({"@type": "TechArticle", "@id": article_id, "url": page_url,
                                "headline": head.title.removesuffix(" | MiroLab"), "description": head.description,
                                "inLanguage": lang, "image": base_url + image,
                                "dateModified": re.search(r'<time datetime="([\d-]+)"', source)[1],
                                "mentions": {"@id": base_url + "mcctl/#software"},
                                "author": {"@id": publisher["@id"]}, "publisher": {"@id": publisher["@id"]}})
    if is_discussion or section == tesla_manual.SECTION:
        repo = DISCUSSION_REPO if is_discussion else tesla_manual.REPO
        code_id = section_url + "#software"
        webpage["mainEntity"] = {"@id": code_id}
        graph["@graph"].append({"@type": "SoftwareSourceCode", "@id": code_id,
                                "name": "Codex Discussion MCP" if is_discussion else "Tesla BLE KMP",
                                "url": section_url, "codeRepository": repo,
                                "license": repo + "/blob/main/LICENSE",
                                "publisher": {"@id": publisher["@id"]}})
        if manual:
            webpage["about"] = {"@id": code_id}
    payload = json.dumps(graph, ensure_ascii=False, indent=2).replace("<", r"\u003c")
    metadata.append(f'<script type="application/ld+json">\n{payload}\n    </script>')
    content = source.replace("  </head>", "    " + "\n    ".join(metadata) + "\n  </head>", 1)
    return content, head


def content_dates():
    # A shallow checkout can identify its oldest commit as the modification date of every file.
    if revision(ROOT, "--is-shallow-repository") == "true":
        return {}
    dates = {}
    for section in LOCAL_SECTIONS:
        # The shallow Tesla submodule and shared templates cannot date individual published chapters.
        if section.startswith(tesla_manual.SECTION):
            continue
        for path in HOME_PATHS.values():
            source = section + path + "index.html"
            date = subprocess.check_output(
                ["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", source], text=True
            ).strip()
            if date:
                dates[section + path] = date
    return dates


def write_sitemaps(output, base_url):
    index = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    (output / "sitemap.xml").write_text(index.replace(PUBLIC_URL, base_url), encoding="utf-8")
    (output / "robots.txt").write_text(
        "User-agent: *\n"
        "Content-Signal: search=yes, ai-input=yes, ai-train=yes\n"
        "Allow: /\n\n"
        f"Sitemap: {base_url}sitemap.xml\n",
        encoding="utf-8",
    )

    xhtml = "http://www.w3.org/1999/xhtml"
    ET.register_namespace("xhtml", xhtml)
    home = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    dates = content_dates()
    for section in LOCAL_SECTIONS:
        section_url = base_url + section
        for path in HOME_PATHS.values():
            entry = ET.SubElement(home, "url")
            ET.SubElement(entry, "loc").text = section_url + path
            if section + path in dates:
                ET.SubElement(entry, "lastmod").text = dates[section + path]
            for lang, target in {**HOME_PATHS, "x-default": HOME_PATHS["en"]}.items():
                ET.SubElement(entry, f"{{{xhtml}}}link", rel="alternate", hreflang=lang, href=section_url + target)
    ET.indent(home, space="  ")
    ET.ElementTree(home).write(output / "homepage-sitemap.xml", encoding="utf-8", xml_declaration=True)

    # Keep the upstream URL list and its metadata as the source of truth.
    for name in ("sitemap.xml", "robots.txt"):
        file = output / "mcctl" / name
        text = file.read_text(encoding="utf-8")
        file.write_text(text.replace(MCCTL_URL, base_url + "mcctl/"), encoding="utf-8")


def project_guide(section):
    if section in site_layout.ROADMO_SECTIONS:
        return "roadmo/"
    if section.startswith(tesla_manual.SECTION):
        return tesla_manual.SECTION
    if section == site_layout.DOCKER_SECTION:
        return ""
    return section


def build_site(output, base_url=PUBLIC_URL):
    base_url = base_url.rstrip("/") + "/"
    if urlsplit(base_url).hostname == "smallmiro.github.io":
        base_url = PUBLIC_URL
    builder = SOURCE / "website" / "build.py"
    if not builder.is_file():
        raise SystemExit("Initialize the mcctl source with: git submodule update --init")
    if not (tesla_manual.SOURCE / "documents/html").is_dir():
        raise SystemExit("Initialize the Tesla manual with: git submodule update --init _sources/tesla-ble-kmp")
    commit = revision(tesla_manual.SOURCE, "HEAD")
    manuals = {lang: tesla_manual.Manual(lang, path, commit) for lang, path in HOME_PATHS.items()}

    output.mkdir()
    guides = {section: {lang: [] for lang in HOME_PATHS}
              for section in ("roadmo/", site_layout.DISCUSSION_SECTION, tesla_manual.SECTION)}
    for section in LOCAL_SECTIONS:
        for lang, path in HOME_PATHS.items():
            destination = output / section / path / "index.html"
            destination.parent.mkdir(exist_ok=True, parents=True)
            manual = manuals[lang] if section.startswith(tesla_manual.SECTION) else None
            content, metadata = build_local_page(section, lang, base_url, manual)
            guide_section = project_guide(section)
            if guide_section in guides:
                url = base_url + section + path
                entries = guides[guide_section][lang]
                entries.append(f"- [{metadata.title}]({url}): {metadata.description}")
                if manual and lang == "en" and section != tesla_manual.SECTION:
                    route = section.removeprefix(tesla_manual.SECTION)
                    entries.append(f"  - [Related Markdown for this edition]({manual.markdown_url(route)})")
                if not manual or section == tesla_manual.SECTION + "api/":
                    for fragment, label in metadata.headings.items():
                        entries.append(f"  - [{label}]({url}#{fragment})")
            content = site_layout.render_layout(content, section, lang)
            destination.write_text(add_tag_manager(content, section, lang), encoding="utf-8")
    for section, by_lang in guides.items():
        if section == site_layout.DISCUSSION_SECTION:
            guide = ["# Codex Discussion MCP", "",
                     "> Coding assistants consult Codex through a local MCP server and an optional discussion skill.",
                     "", "## Sources", "",
                     f"- [Source and README]({DISCUSSION_REPO}#readme)",
                     f"- [Skill manual]({DISCUSSION_REPO}/blob/main/docs/skills.md)",
                     f"- [Remote Codex CLI setup]({DISCUSSION_REPO}/blob/main/docs/remote-app-server.md)"]
        elif section == tesla_manual.SECTION:
            guide = ["# Tesla BLE KMP", "",
                     "> AI coding agents should use the upstream English Markdown manual in documents/md.",
                     "", f"- [Current agent manual]({tesla_manual.MARKDOWN})",
                     f"- [Start here for KMP]({tesla_manual.LIBRARY_MD})",
                     f"- [English Markdown index for this edition]({manuals['en'].markdown_url('')})",
                     f"- [Go reference baseline]({tesla_manual.GO_BASELINE})",
                     f"- [MiroLab manual source revision]({tesla_manual.REPO}/tree/{commit}/documents/html)"]
        else:
            guide = ["# Roadmo", "",
                     "> MiroLab built Roadmo for iPhone to test Tesla BLE KMP with real Tesla vehicles. "
                     "The app offers vehicle controls and trip logging, with synced trip history on iPad."]
        for lang, entries in by_lang.items():
            guide.extend(["", "## " + site_layout.LANGUAGE_NAMES[lang], "", *entries])
        (output / section / "llms.txt").write_text("\n".join(guide) + "\n", encoding="utf-8")
    for name in ("LICENSE", "NOTICE"):
        shutil.copyfile(tesla_manual.SOURCE / name, output / tesla_manual.SECTION / (name + ".txt"))
    for name in ("en/index.html", "llms.txt"):
        destination = output / name
        destination.parent.mkdir(exist_ok=True)
        source = (ROOT / name).read_text(encoding="utf-8")
        destination.write_text(source.replace(PUBLIC_URL, base_url), encoding="utf-8")
    shutil.copy2(ROOT / "favicon.ico", output / "favicon.ico")
    shutil.copytree(ROOT / "assets", output / "assets")

    mcctl = output / "mcctl"
    project_builder = runpy.run_path(str(builder))
    build_project = project_builder["build"]
    options = {"embedded": True} if "embedded" in inspect.signature(build_project).parameters else {}
    build_project(str(mcctl), **options)
    project_pages = {mcctl / path / "index.html": lang for lang, path in HOME_PATHS.items()}
    (mcctl / ".assetsignore").unlink(missing_ok=True)
    for page in mcctl.rglob("*"):
        if page.suffix not in {".html", ".css"}:
            continue
        prefix = os.path.relpath(mcctl, page.parent).replace(os.sep, "/") + "/"
        content = page.read_text(encoding="utf-8")
        if page.suffix == ".html":
            content = HTML_ROOT_URL.sub(lambda m: m[1] + prefix, content)
            head, separator, body = content.partition("</head>")
            content = head.replace(MCCTL_URL, base_url + "mcctl/") + separator + body
        content = CSS_ROOT_URL.sub(lambda m: m[1] + prefix, content)
        if page in project_pages:
            lang = project_pages[page]
            guide_link = f'<link rel="describedby" type="text/plain" href="{base_url}mcctl/llms.txt">'
            if guide_link not in content:
                content = content.replace("</head>", guide_link + "\n</head>", 1)
            content = add_tag_manager(content, "mcctl/", lang)
            content = site_layout.adapt_mcctl_navigation(content, lang)
            content = site_layout.render_layout(content, "mcctl/", lang)
            if "compose_project_layout" in project_builder:
                content = project_builder["compose_project_layout"](content)
            # Cloudflare's email obfuscator mistakes versioned npm packages for email addresses.
            content = VERSIONED_PACKAGE.sub(r"<!--email_off-->\g<0><!--/email_off-->", content)
        page.write_text(content, encoding="utf-8")

    site_layout.export_mcctl_layout(output / "assets" / "mcctl-layout.json", base_url)
    write_sitemaps(output, base_url)
    source = {
        "homepage_commit": revision(ROOT, "HEAD"),
        "upstream_commit": revision(SOURCE, "HEAD"),
        "website_tree": revision(SOURCE, "HEAD:website"),
    }
    (mcctl / "source.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        site = Path(folder) / "site"
        build_site(site, os.environ.get("PAGES_BASE_URL", PUBLIC_URL))
        destination = ROOT / "_site"
        if destination.exists():
            shutil.rmtree(destination)
        site.rename(destination)
