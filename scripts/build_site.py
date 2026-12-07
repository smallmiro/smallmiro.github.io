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


def add_tag_manager(page, section, lang):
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
  window.dataLayer.push(PAGE_CONTEXT);
  window.dataLayer.push({'gtm.start': Date.now(), event: 'gtm.js'});
</script>
"""
    context = {"content_group": section.strip("/") or "home", "site_language": lang}
    snippet = snippet.replace("PAGE_CONTEXT", json.dumps(context))
    return head + snippet + f'<script async src="{GTM_URL}"></script>\n' + end_head + body


class PageMetadata(HTMLParser):
    """Read localized titles, descriptions and linkable topics from the visible page source."""

    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ""
        self.description = ""
        self.headings = {}
        self.heading_id = None

    def handle_starttag(self, tag, attrs):
        self.in_title = tag == "title"
        values = dict(attrs)
        if tag == "meta" and values.get("name") == "description":
            self.description = values["content"]
        if tag == "h2" and values.get("id"):
            self.heading_id = values["id"]
            self.headings[self.heading_id] = ""

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "h2":
            self.heading_id = None

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.heading_id:
            self.headings[self.heading_id] += data


def build_local_page(section, lang, base_url):
    source = (ROOT / section / HOME_PATHS[lang] / "index.html").read_text(encoding="utf-8")
    head = PageMetadata()
    head.feed(source)
    if not head.title or not head.description:
        raise ValueError(f"Missing title or description for {lang}")
    section_url = base_url + section
    is_roadmo = section in site_layout.ROADMO_SECTIONS
    page_url = section_url + HOME_PATHS[lang]
    metadata = [f'<link rel="canonical" href="{page_url}">']
    for language, path in {**HOME_PATHS, "x-default": HOME_PATHS["en"]}.items():
        metadata.append(f'<link rel="alternate" hreflang="{language}" href="{section_url}{path}">')
    guide_url = base_url + ("roadmo/llms.txt" if is_roadmo else "llms.txt")
    metadata.append(f'<link rel="describedby" type="text/plain" href="{guide_url}">')
    metadata.append('<meta name="robots" content="max-image-preview:large">')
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
            {"@id": site_layout.GITHUB + "tesla-ble-kmp"},
            {"@id": site_layout.GITHUB + "codex-discussion-mcp"},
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


def build_site(output, base_url=PUBLIC_URL):
    base_url = base_url.rstrip("/") + "/"
    if urlsplit(base_url).hostname == "smallmiro.github.io":
        base_url = PUBLIC_URL
    builder = SOURCE / "website" / "build.py"
    if not builder.is_file():
        raise SystemExit("Initialize the mcctl source with: git submodule update --init")

    output.mkdir()
    roadmo_guide = {lang: [] for lang in HOME_PATHS}
    for section in LOCAL_SECTIONS:
        for lang, path in HOME_PATHS.items():
            destination = output / section / path / "index.html"
            destination.parent.mkdir(exist_ok=True, parents=True)
            content, metadata = build_local_page(section, lang, base_url)
            if section in site_layout.ROADMO_SECTIONS:
                url = base_url + section + path
                roadmo_guide[lang].append(f"- [{metadata.title}]({url}): {metadata.description}")
                for fragment, label in metadata.headings.items():
                    roadmo_guide[lang].append(f"  - [{label}]({url}#{fragment})")
            content = site_layout.render_layout(content, section, lang)
            destination.write_text(add_tag_manager(content, section, lang), encoding="utf-8")
    guide = ["# Roadmo", "", "> Tesla vehicle control and trip logging on iPhone, with synced trip history on iPad."]
    for lang, entries in roadmo_guide.items():
        guide.extend(["", "## " + site_layout.LANGUAGE_NAMES[lang], "", *entries])
    (output / "roadmo/llms.txt").write_text("\n".join(guide) + "\n", encoding="utf-8")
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
