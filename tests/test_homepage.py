import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SITE_URLS = ("https://smallmiro.github.io/www/", "https://www.mirolab.dev/")


class HomepageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class HomepageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parser = HomepageParser()
        parser.feed((ROOT / "index.html").read_text(encoding="utf-8"))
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
                        file = ROOT / path.removeprefix(base.path)
                        if file.is_dir():
                            file = file / "index.html"
                        self.assertTrue(file.is_file(), file)

    def test_in_page_links_reach_named_elements(self):
        ids = {attrs["id"] for _, attrs in self.elements if "id" in attrs}
        for tag, attrs in self.elements:
            href = attrs.get("href", "")
            if tag == "a" and href.startswith("#"):
                self.assertIn(href[1:], ids)

    def test_project_entry_displays_the_published_mcctl_site(self):
        links = [attrs.get("href") for tag, attrs in self.elements if tag == "a"]
        self.assertIn("./mcctl/", links)
        entry = HomepageParser()
        entry.feed((ROOT / "mcctl/index.html").read_text(encoding="utf-8"))
        entry.close()
        frames = [attrs for tag, attrs in entry.elements if tag == "iframe"]
        self.assertEqual([frame.get("src") for frame in frames], ["https://mcctl.mirolab.dev/"])
        self.assertTrue(frames[0].get("title"))
