import subprocess
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts.build_site import ROOT, SOURCE, LOCAL_SECTIONS, build_site

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}


class SitemapTests(unittest.TestCase):
    def test_sitemap_index_and_pages_for_each_deployment(self):
        upstream = ET.parse(SOURCE / "website/sitemap.xml")
        upstream_urls = [node.text for node in upstream.findall("s:url/s:loc", NS)]
        base = "https://www.mirolab.dev/"
        shallow = subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "--is-shallow-repository"], text=True
        ).strip() == "true"
        for deployment in (base, "https://smallmiro.github.io/", "https://smallmiro.github.io/www/"):
            with self.subTest(deployment=deployment), tempfile.TemporaryDirectory() as folder:
                site = Path(folder) / "site"
                build_site(site, deployment)
                index = ET.parse(site / "sitemap.xml")
                self.assertEqual(index.getroot().tag, "{%s}sitemapindex" % NS["s"])
                children = [node.text for node in index.findall("s:sitemap/s:loc", NS)]
                self.assertEqual(children, [base + "homepage-sitemap.xml", base + "mcctl/sitemap.xml"])
                robots = (site / "robots.txt").read_text(encoding="utf-8")
                wildcard_group = robots.split("\n\n", 1)[0].splitlines()
                self.assertEqual(wildcard_group[0], "User-agent: *")
                self.assertIn("Content-Signal: search=yes, ai-input=yes, ai-train=yes", wildcard_group)
                self.assertIn("Allow: /", wildcard_group)
                self.assertIn("Sitemap: " + base + "sitemap.xml", robots.splitlines())
                home = ET.parse(site / "homepage-sitemap.xml")
                groups = {}
                for section in LOCAL_SECTIONS:
                    group = {lang: base + section + path for lang, path in (("en", ""), ("ko", "ko/"), ("ja", "ja/"))}
                    groups.update((url, group) for url in group.values())
                self.assertCountEqual([node.text for node in home.findall("s:url/s:loc", NS)], groups)
                for entry in home.findall("s:url", NS):
                    alternates = {a.get("hreflang"): a.get("href") for a in entry.findall("x:link", NS)
                                  if a.get("rel") == "alternate"}
                    group = groups[entry.findtext("s:loc", namespaces=NS)]
                    self.assertEqual(alternates, {**group, "x-default": group["en"]})
                    path = entry.findtext("s:loc", namespaces=NS).removeprefix(base) + "index.html"
                    sources = [path]
                    if path.startswith("tesla-ble-kmp/"):
                        language = next((lang for lang in ("ko", "ja") if path.endswith("/" + lang + "/index.html")), "en")
                        sources = ["_sources/tesla-ble-kmp", f"tesla-ble-kmp/{language}.json",
                                   "scripts/tesla_manual.py", "templates/tesla-home.html"]
                    expected_date = None if shallow else subprocess.check_output(
                        ["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", *sources], text=True
                    ).strip() or None
                    self.assertEqual(entry.findtext("s:lastmod", namespaces=NS), expected_date)
                project = ET.parse(site / "mcctl/sitemap.xml")
                pages = [node.text for node in project.findall("s:url/s:loc", NS)]
                self.assertTrue(upstream_urls)
                self.assertEqual(pages, [url.replace("https://mcctl.mirolab.dev/", base + "mcctl/")
                                         for url in upstream_urls])
                for url in pages:
                    self.assertTrue(url.startswith(base + "mcctl/"), url)
                    page = site / url.removeprefix(base)
                    if url.endswith("/"):
                        page = page / "index.html"
                    self.assertIn(f'<link rel="canonical" href="{url}">', page.read_text(encoding="utf-8"))
