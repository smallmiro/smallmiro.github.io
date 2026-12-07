import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts.build_site import SOURCE, build_site

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}


class SitemapTests(unittest.TestCase):
    def test_sitemap_index_and_pages_for_each_deployment(self):
        upstream = ET.parse(SOURCE / "website/sitemap.xml")
        upstream_urls = [node.text for node in upstream.findall("s:url/s:loc", NS)]
        base = "https://www.mirolab.dev/"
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
                languages = {"en": base, "ko": base + "ko/", "ja": base + "ja/"}
                roadmo = {lang: url.replace(base, base + "roadmo/", 1) for lang, url in languages.items()}
                self.assertCountEqual([node.text for node in home.findall("s:url/s:loc", NS)],
                                      [*languages.values(), *roadmo.values()])
                for entry in home.findall("s:url", NS):
                    alternates = {a.get("hreflang"): a.get("href") for a in entry.findall("x:link", NS)
                                  if a.get("rel") == "alternate"}
                    group = roadmo if entry.findtext("s:loc", namespaces=NS) in roadmo.values() else languages
                    self.assertEqual(alternates, {**group, "x-default": group["en"]})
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
