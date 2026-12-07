import json
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from scripts.build_site import SOURCE, build_site


SITE_URLS = ("https://smallmiro.github.io/", "https://smallmiro.github.io/www/", "https://www.mirolab.dev/")


class HomepageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class HomepageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.site = Path(folder.name) / "site"
        build_site(cls.site)
        parser = HomepageParser()
        parser.feed((cls.site / "index.html").read_text(encoding="utf-8"))
        parser.close()
        cls.elements = parser.elements

    def test_page_declares_language_and_structure(self):
        elements = dict(self.elements)
        self.assertTrue(elements["html"].get("lang"))
        for tag in ("title", "main", "h1"):
            self.assertIn(tag, elements)

    def test_local_links_and_assets_resolve(self):
        for site_url in SITE_URLS:
            base = urlsplit(site_url)
            for tag, attrs in self.elements:
                for attr in ("href", "src"):
                    if attr not in attrs:
                        continue
                    with self.subTest(base=site_url, tag=tag, url=attrs[attr]):
                        target = urlsplit(urljoin(site_url, attrs[attr]))
                        if target.netloc != base.netloc:
                            continue
                        path = unquote(target.path)
                        self.assertTrue(path.startswith(base.path), path)
                        file = self.site / path.removeprefix(base.path)
                        if file.is_dir():
                            file = file / "index.html"
                        self.assertTrue(file.is_file(), file)

    def test_in_page_links_reach_named_elements(self):
        ids = {attrs["id"] for _, attrs in self.elements if "id" in attrs}
        for tag, attrs in self.elements:
            href = attrs.get("href", "")
            if tag == "a" and href.startswith("#"):
                self.assertIn(href[1:], ids)

    def test_homepage_languages_and_project_links(self):
        home = {"en": "", "ko": "ko/", "ja": "ja/"}
        project = {"ko": "mcctl/ko/", "en": "mcctl/", "ja": "mcctl/ja/"}
        for lang, path in home.items():
            with self.subTest(lang=lang):
                parser = HomepageParser()
                parser.feed((self.site / path / "index.html").read_text(encoding="utf-8"))
                parser.close()
                self.assertEqual(dict(parser.elements)["html"]["lang"], lang)
                anchors = [attrs for tag, attrs in parser.elements if tag == "a"]
                current = [a["hreflang"] for a in anchors if a.get("aria-current") == "page"]
                self.assertEqual(current, [lang])
                for base in SITE_URLS:
                    location = base + path
                    switches = {a["hreflang"]: urljoin(location, a["href"])
                                for a in anchors if "hreflang" in a}
                    self.assertEqual(switches, {key: base + dest for key, dest in home.items()})
                    actions = [urljoin(location, a["href"]) for a in anchors if "hreflang" not in a]
                    self.assertEqual(actions, [base + project[lang]])

    def test_search_metadata_matches_translated_content(self):
        base = "https://www.mirolab.dev/"
        languages = {"en": base, "ko": base + "ko/", "ja": base + "ja/", "x-default": base}
        guide = (self.site / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(base + "mcctl/llms.txt", guide)
        for lang, path in (("en", ""), ("ko", "ko/"), ("ja", "ja/")):
            with self.subTest(lang=lang):
                url = base + path
                page = (self.site / path / "index.html").read_text(encoding="utf-8")
                parser = HomepageParser()
                parser.feed(page)
                links = [a for tag, a in parser.elements if tag == "link"]
                self.assertEqual([a["href"] for a in links if a["rel"] == "canonical"], [url])
                self.assertEqual({a["hreflang"]: a["href"] for a in links if a["rel"] == "alternate"}, languages)
                meta = {a.get("property", a.get("name")): a.get("content")
                        for tag, a in parser.elements if tag == "meta"}
                self.assertEqual(meta["og:url"], url)
                self.assertEqual(meta["og:description"], meta["description"])
                self.assertEqual(meta["og:locale"].split("_")[0], lang)
                self.assertEqual(meta["twitter:card"], "summary_large_image")
                self.assertTrue((self.site / meta["og:image"].removeprefix(base)).is_file())
                graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
                site, webpage = graph["@graph"]
                self.assertEqual(site["@type"], "WebSite")
                self.assertEqual(webpage["@type"], "WebPage")
                self.assertEqual(webpage["isPartOf"]["@id"], site["@id"])
                self.assertEqual(webpage["url"], url)
                self.assertEqual(webpage["inLanguage"], lang)
                self.assertEqual(webpage["description"], meta["description"])
                self.assertEqual(webpage["name"], meta["og:title"])
                self.assertIn(f'({url})', guide)
                self.assertIn(f'({base}mcctl/{path})', guide)
                project = (self.site / "mcctl" / path / "index.html").read_text(encoding="utf-8")
                project_graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', project, re.S)[1])
                self.assertIn(webpage["mentions"]["@id"], [n["@id"] for n in project_graph["@graph"]])

    def test_analytics_loads_once_per_content_page(self):
        container = "https://www.googletagmanager.com/gtm.js?id=GTM-WCM6VPFN"
        upstream = (SOURCE / "website/index.html").read_text(encoding="utf-8").split("</head>", 1)[0]
        project_tags = re.findall(r"gtag\('config', '[^']+'\)", upstream)
        for prefix in ("", "mcctl/"):
            for language in ("", "ko/", "ja/"):
                with self.subTest(prefix=prefix, language=language):
                    page = (self.site / prefix / language / "index.html").read_text(encoding="utf-8")
                    head = page.split("</head>", 1)[0]
                    parser = HomepageParser()
                    parser.feed(head)
                    loaders = [a for tag, a in parser.elements if tag == "script" and a.get("src") == container]
                    self.assertEqual(len(loaders), 1)
                    self.assertIn("async", loaders[0])
                    self.assertLess(head.index("event: 'gtm.js'"), head.index(container))
                    if prefix:
                        for project_tag in project_tags:
                            self.assertIn(project_tag, head)
        redirect = (self.site / "en/index.html").read_text(encoding="utf-8")
        self.assertNotIn(container, redirect)

    def test_mcctl_renders_native_language_pages(self):
        languages = {"en": "", "ko": "ko/", "ja": "ja/"}
        for lang, path in languages.items():
            page = (self.site / "mcctl" / path / "index.html").read_text(encoding="utf-8")
            parser = HomepageParser()
            parser.feed(page)
            elements = dict(parser.elements)
            self.assertEqual(elements["html"]["lang"], lang)
            self.assertIn("h1", elements)
            self.assertNotIn("iframe", elements)
            for base in SITE_URLS:
                location = urljoin(base, "mcctl/" + path)
                switches = {a["data-set-lang"]: urljoin(location, a["href"])
                            for tag, a in parser.elements if tag == "a" and "data-set-lang" in a}
                self.assertEqual(switches, {key: base + "mcctl/" + dest for key, dest in languages.items()})
                urls = [attrs[key] for _, attrs in parser.elements
                        for key in ("href", "src") if key in attrs]
                urls.extend(re.findall(r"""url\(["']?([^)'"]+)""", page))
                for url in urls:
                    target = urlsplit(urljoin(location, url))
                    if target.netloc != urlsplit(base).netloc:
                        continue
                    with self.subTest(page=location, url=url):
                        prefix = urlsplit(base).path + "mcctl/"
                        self.assertTrue(target.path.startswith(prefix))
                        file = self.site / "mcctl" / unquote(target.path[len(prefix):])
                        self.assertTrue(file.exists(), file)
