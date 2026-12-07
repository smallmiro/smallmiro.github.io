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
    from . import site_layout
else:
    import site_layout

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_sources" / "minecraft-server-manager"
PUBLIC_URL = "https://www.mirolab.dev/"
MCCTL_URL = "https://mcctl.mirolab.dev/"
HOME_PATHS = site_layout.HOME_PATHS
LOCAL_SECTIONS = ("", *site_layout.ROADMO_SECTIONS)
LOCALES = {"en": "en_US", "ko": "ko_KR", "ja": "ja_JP"}
GTM_URL = "https://www.googletagmanager.com/gtm.js?id=GTM-WCM6VPFN"
# Upstream assumes it owns /. Use relative paths so the same artifact works
# at /mcctl/, /www/mcctl/, and on the custom domain.
HTML_ROOT_URL = re.compile(r"""(\b(?:href|src)\s*=\s*["'])/(?!/)""", re.IGNORECASE)
CSS_ROOT_URL = re.compile(r"""(\burl\(\s*["']?)/(?!/)""", re.IGNORECASE)


def revision(repo, ref):
    return subprocess.check_output(["git", "-C", str(repo), "rev-parse", ref], text=True).strip()


def add_tag_manager(page):
    head, end_head, body = page.partition("</head>")
    if GTM_URL in head or not end_head:
        return page
    # mcctl already defines gtag and initializes this queue for its own GA4 stream.
    snippet = """<script>
  window.dataLayer = window.dataLayer || [];
  if (typeof window.gtag !== 'function') {
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
  }
  window.dataLayer.push({'gtm.start': Date.now(), event: 'gtm.js'});
</script>
"""
    return head + snippet + f'<script async src="{GTM_URL}"></script>\n' + end_head + body


class HomepageHead(HTMLParser):
    """Read the localized copy once for search results, link previews and JSON-LD."""

    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ""
        self.description = ""

    def handle_starttag(self, tag, attrs):
        self.in_title = tag == "title"
        values = dict(attrs)
        if tag == "meta" and values.get("name") == "description":
            self.description = values["content"]

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def build_local_page(section, lang, base_url):
    source = (ROOT / section / HOME_PATHS[lang] / "index.html").read_text(encoding="utf-8")
    head = HomepageHead()
    head.feed(source)
    if not head.title or not head.description:
        raise ValueError(f"Missing title or description for {lang}")
    section_url = base_url + section
    is_roadmo = section in site_layout.ROADMO_SECTIONS
    page_url = section_url + HOME_PATHS[lang]
    metadata = [f'<link rel="canonical" href="{page_url}">']
    for language, path in {**HOME_PATHS, "x-default": HOME_PATHS["en"]}.items():
        metadata.append(f'<link rel="alternate" hreflang="{language}" href="{section_url}{path}">')
    metadata.append(f'<link rel="describedby" type="text/plain" href="{base_url}llms.txt">')
    for prop, value in {
        "og:type": "website", "og:site_name": "MiroLab", "og:url": page_url,
        "og:locale": LOCALES[lang], "og:title": head.title, "og:description": head.description,
        "og:image": base_url + ("assets/roadmo/trip-report.webp" if is_roadmo else "assets/mirolab-social.png"),
        "og:image:alt": "Roadmo" if is_roadmo else "MiroLab",
        "og:image:width": "1600" if is_roadmo else "1200",
        "og:image:height": "900" if is_roadmo else "630",
    }.items():
        metadata.append(f'<meta property="{prop}" content="{escape(value)}">')
    metadata.append('<meta name="twitter:card" content="summary_large_image">')
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": base_url + "#website", "url": base_url,
             "name": "MiroLab", "inLanguage": list(HOME_PATHS)},
            {"@type": "WebPage", "@id": page_url + "#webpage", "url": page_url,
             "name": head.title, "description": head.description, "inLanguage": lang,
             "isPartOf": {"@id": base_url + "#website"}},
        ],
    }
    if not section:
        graph["@graph"][1]["mentions"] = [
            {"@id": base_url + "mcctl/#software"},
            {"@id": base_url + "roadmo/" + HOME_PATHS[lang] + "#webpage"},
            {"@id": site_layout.GITHUB + "tesla-ble-kmp"},
            {"@id": site_layout.GITHUB + "codex-discussion-mcp"},
        ]
    payload = json.dumps(graph, ensure_ascii=False, indent=2).replace("<", r"\u003c")
    metadata.append(f'<script type="application/ld+json">\n{payload}\n    </script>')
    return source.replace("  </head>", "    " + "\n    ".join(metadata) + "\n  </head>", 1)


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
    for section in LOCAL_SECTIONS:
        section_url = base_url + section
        for path in HOME_PATHS.values():
            entry = ET.SubElement(home, "url")
            ET.SubElement(entry, "loc").text = section_url + path
            for lang, target in {**HOME_PATHS, "x-default": HOME_PATHS["en"]}.items():
                ET.SubElement(entry, f"{{{xhtml}}}link", rel="alternate", hreflang=lang, href=section_url + target)
    ET.indent(home, space="  ")
    ET.ElementTree(home).write(output / "homepage-sitemap.xml", encoding="utf-8", xml_declaration=True)

    # Keep the upstream URL list and its metadata as the source of truth.
    for name in ("sitemap.xml", "robots.txt"):
        file = output / "mcctl" / name
        text = file.read_text(encoding="utf-8")
        file.write_text(text.replace(MCCTL_URL, base_url + "mcctl/"), encoding="utf-8")


def build_site(output, base_url=PUBLIC_URL):
    base_url = base_url.rstrip("/") + "/"
    if urlsplit(base_url).hostname == "smallmiro.github.io":
        base_url = PUBLIC_URL
    builder = SOURCE / "website" / "build.py"
    if not builder.is_file():
        raise SystemExit("Initialize the mcctl source with: git submodule update --init")

    output.mkdir()
    for section in LOCAL_SECTIONS:
        for lang, path in HOME_PATHS.items():
            destination = output / section / path / "index.html"
            destination.parent.mkdir(exist_ok=True, parents=True)
            content = build_local_page(section, lang, base_url)
            content = site_layout.render_layout(content, section, lang)
            destination.write_text(add_tag_manager(content), encoding="utf-8")
    for name in ("en/index.html", "llms.txt"):
        destination = output / name
        destination.parent.mkdir(exist_ok=True)
        source = (ROOT / name).read_text(encoding="utf-8")
        destination.write_text(source.replace(PUBLIC_URL, base_url), encoding="utf-8")
    shutil.copy2(ROOT / "favicon.svg", output / "favicon.svg")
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
            content = add_tag_manager(content)
        content = CSS_ROOT_URL.sub(lambda m: m[1] + prefix, content)
        if page in project_pages:
            lang = project_pages[page]
            content = site_layout.adapt_mcctl_navigation(content, lang)
            content = site_layout.render_layout(content, "mcctl/", lang)
            if "compose_project_layout" in project_builder:
                content = project_builder["compose_project_layout"](content)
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
