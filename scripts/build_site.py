"""Build the homepage and the mcctl submodule into one static Pages artifact."""
import json
import os
import re
import runpy
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_sources" / "minecraft-server-manager"
PUBLIC_URL = "https://www.mirolab.dev/"
MCCTL_URL = "https://mcctl.mirolab.dev/"
HOME_PATHS = {"en": "", "ko": "ko/", "ja": "ja/"}
# Upstream assumes it owns /. Use relative paths so the same artifact works
# at /mcctl/, /www/mcctl/, and on the custom domain.
HTML_ROOT_URL = re.compile(r"""(\b(?:href|src)\s*=\s*["'])/(?!/)""", re.IGNORECASE)
CSS_ROOT_URL = re.compile(r"""(\burl\(\s*["']?)/(?!/)""", re.IGNORECASE)


def revision(repo, ref):
    return subprocess.check_output(["git", "-C", str(repo), "rev-parse", ref], text=True).strip()


def write_sitemaps(output, base_url):
    index = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    (output / "sitemap.xml").write_text(index.replace(PUBLIC_URL, base_url), encoding="utf-8")
    (output / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {base_url}sitemap.xml\n", encoding="utf-8"
    )

    xhtml = "http://www.w3.org/1999/xhtml"
    ET.register_namespace("xhtml", xhtml)
    home = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in HOME_PATHS.values():
        entry = ET.SubElement(home, "url")
        ET.SubElement(entry, "loc").text = base_url + path
        for lang, target in {**HOME_PATHS, "x-default": HOME_PATHS["en"]}.items():
            ET.SubElement(entry, f"{{{xhtml}}}link", rel="alternate", hreflang=lang, href=base_url + target)
    ET.indent(home, space="  ")
    ET.ElementTree(home).write(output / "homepage-sitemap.xml", encoding="utf-8", xml_declaration=True)

    # Keep the upstream URL list and its metadata as the source of truth.
    for name in ("sitemap.xml", "robots.txt"):
        file = output / "mcctl" / name
        text = file.read_text(encoding="utf-8")
        file.write_text(text.replace(MCCTL_URL, base_url + "mcctl/"), encoding="utf-8")


def build_site(output, base_url=PUBLIC_URL):
    base_url = base_url.rstrip("/") + "/"
    builder = SOURCE / "website" / "build.py"
    if not builder.is_file():
        raise SystemExit("Initialize the mcctl source with: git submodule update --init")

    output.mkdir()
    homepages = [path + "index.html" for path in HOME_PATHS.values()]
    for asset in [*homepages, "en/index.html", "favicon.svg"]:
        destination = output / asset
        destination.parent.mkdir(exist_ok=True)
        shutil.copy2(ROOT / asset, destination)
    shutil.copytree(ROOT / "assets", output / "assets")

    mcctl = output / "mcctl"
    runpy.run_path(str(builder))["build"](str(mcctl))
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
        page.write_text(content, encoding="utf-8")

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
