import json
import re
import tempfile
import unittest
from xml.etree import ElementTree as ET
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

    def test_every_sitemap_entry_matches_its_indexable_html(self):
        base = "https://www.mirolab.dev/"
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
        indexed = set()
        for child in ET.parse(self.site / "sitemap.xml").findall("s:sitemap/s:loc", ns):
            sitemap = ET.parse(self.site / child.text.removeprefix(base))
            for entry in sitemap.findall("s:url", ns):
                url = entry.findtext("s:loc", namespaces=ns)
                with self.subTest(url=url):
                    self.assertNotIn(url, indexed)
                    indexed.add(url)
                    path = self.site / url.removeprefix(base) / "index.html"
                    parser = HomepageParser()
                    parser.feed(path.read_text())
                    links = [a for t, a in parser.elements if t == "link"]
                    self.assertEqual([a["href"] for a in links if a["rel"] == "canonical"], [url])
                    alternates = {a.get("hreflang"): a.get("href") for a in entry.findall("x:link", ns)}
                    self.assertEqual({a["hreflang"]: a["href"] for a in links if "hreflang" in a}, alternates)
                    self.assertEqual(alternates[dict(parser.elements)["html"]["lang"]], url)
                    self.assertEqual(sum(t == "h1" for t, _ in parser.elements), 1)
                    for tag, attrs in parser.elements:
                        if tag == "meta" and attrs.get("name") in {"robots", "googlebot"}:
                            self.assertNotRegex(attrs["content"].lower(), r"\b(noindex|none)\b")
        published = {base + path.relative_to(self.site).as_posix().removesuffix("index.html")
                     for path in self.site.rglob("index.html") if path != self.site / "en/index.html"}
        self.assertEqual(indexed, published)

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
                current = [a["hreflang"] for a in anchors if "hreflang" in a and a.get("aria-current") == "page"]
                self.assertEqual(current, [lang])
                for base in SITE_URLS:
                    location = base + path
                    switches = {a["hreflang"]: urljoin(location, a["href"])
                                for a in anchors if "hreflang" in a}
                    self.assertEqual(switches, {key: base + dest for key, dest in home.items()})
                    actions = [urljoin(location, a["href"]) for a in anchors if "hreflang" not in a]
                    self.assertIn(base + project[lang], actions)
                    self.assertIn(base + "roadmo/" + path, actions)
                    for slug in ("minecraft-server-manager", "tesla-ble-kmp", "codex-discussion-mcp"):
                        self.assertIn("https://github.com/smallmiro/" + slug, actions)

    def test_shared_layout_and_language_routes(self):
        languages = {"en": "", "ko": "ko/", "ja": "ja/"}
        labels = {"en": "Projects", "ko": "프로젝트", "ja": "プロジェクト"}
        base = "https://smallmiro.github.io/www/"
        for section in ("", "roadmo/", "roadmo/support/", "roadmo/privacy/", "mcctl/"):
            for lang, path in languages.items():
                with self.subTest(section=section, lang=lang):
                    contents = (self.site / section / path / "index.html").read_text(encoding="utf-8")
                    parser = HomepageParser()
                    parser.feed(contents)
                    for tag, klass in (("header", "ml-header"), ("footer", "ml-footer")):
                        self.assertEqual([a.get("class") for t, a in parser.elements if t == tag], [klass])
                    header = contents.split('<header class="ml-header">', 1)[1].split("</header>", 1)[0]
                    footer = contents.split('<footer class="ml-footer">', 1)[1].split("</footer>", 1)[0]
                    url = base + section + path
                    project_urls = {base + "mcctl/" + path, base + "roadmo/" + path,
                                    "https://github.com/smallmiro/tesla-ble-kmp",
                                    "https://github.com/smallmiro/codex-discussion-mcp"}
                    main_nav = re.search(r'<nav class="ml-gnb".*?</nav>', header, re.S)[0]
                    menu = re.search(r'<details class="ml-project-menu">.*?</details>', main_nav, re.S)[0]
                    if not section:
                        self.assertIn(f"<summary>{labels[lang]}</summary>", menu)
                    menu_parser = HomepageParser()
                    menu_parser.feed(menu)
                    menu_urls = [urljoin(url, a["href"]) for t, a in menu_parser.elements if t == "a"]
                    self.assertCountEqual(menu_urls, project_urls | ({base + path} if section else set()))
                    outside_menu = HomepageParser()
                    outside_menu.feed(main_nav.replace(menu, ""))
                    self.assertTrue(project_urls.isdisjoint(
                        urljoin(url, a["href"]) for t, a in outside_menu.elements if t == "a"))
                    directory = footer.split(f'<h2>{labels[lang]}</h2>', 1)
                    self.assertEqual(len(directory), 2)
                    project_group = HomepageParser()
                    project_group.feed(directory[1].split("</div>", 1)[0])
                    self.assertCountEqual([urljoin(url, a["href"]) for t, a in project_group.elements if t == "a"],
                                          project_urls)
                    self.assertEqual(header.count('class="ml-flag"'), 3)
                    self.assertNotRegex(header + footer, r'class="ml-brand"[^>]*>\s*<(?:img|svg)')
                    self.assertIn("© 2026 MiroLab", footer)
                    self.assertIn('href="https://www.mirolab.dev/">mirolab.dev</a>', footer)
                    footer_parser = HomepageParser()
                    footer_parser.feed(footer)
                    footer_urls = {urljoin(base + section + path, a["href"])
                                   for tag, a in footer_parser.elements if tag == "a"}
                    self.assertTrue({base + "sitemap.xml", base + path, base + "roadmo/" + path,
                                     base + "mcctl/" + path} <= footer_urls)
                    self.assertEqual(sum(t == "nav" and a.get("class") == "ml-gnb" for t, a in parser.elements), 1)
                    self.assertEqual(sum(a.get("id") == "ml-content" for _, a in parser.elements), 1)
                    switches = [(a["hreflang"], urljoin(url, a["href"])) for t, a in parser.elements
                                if t == "a" and "hreflang" in a]
                    self.assertCountEqual(switches, [(code, base + section + p) for code, p in languages.items()])
                    for _, attrs in parser.elements:
                        for key in ("src", "href"):
                            if key not in attrs:
                                continue
                            target = urlsplit(urljoin(url, attrs[key]))
                            if target.netloc == "smallmiro.github.io":
                                self.assertTrue(target.path.startswith("/www/"), target)
                                file = self.site / unquote(target.path.removeprefix("/www/"))
                                self.assertTrue((file / "index.html" if file.is_dir() else file).is_file(), file)
                    if section.startswith("roadmo/"):
                        nav = HomepageParser()
                        nav.feed(re.search(r'<nav class="nav".*?</nav>', header, re.S)[0])
                        routes = [(urljoin(url, a["href"]), a.get("aria-current")) for t, a in nav.elements if t == "a"]
                        self.assertEqual(routes, [(base + dest + path, "page" if dest == section else None)
                                                  for dest in ("roadmo/", "roadmo/support/", "roadmo/privacy/")])
                        if section == "roadmo/":
                            self.assertIn("trip-report.webp", contents)
                        else:
                            self.assertIn('href="mailto:mirolab.dev@gmail.com', contents)
                        if section == "roadmo/support/":
                            self.assertIn('href="https://github.com/smallmiro/www/discussions/categories/q-a"', contents)
                            self.assertIn("Junhwan Oh", contents)
                        if section == "roadmo/privacy/":
                            self.assertIn('datetime="2026-12-07"', contents)
                            prose = contents.split('<article', 1)[1].split('</article>', 1)[0]
                            statement, contact = prose.split('<h2 id="contact">', 1)
                            self.assertIn('Junhwan Oh', statement)
                            self.assertIn('Junhwan Oh', contact)
                        self.assertIn(f'({url.replace(base, "https://www.mirolab.dev/")})',
                                      (self.site / "llms.txt").read_text())
                    if section == "mcctl/":
                        for anchor in ("features", "console", "commands", "faq", "about"):
                            self.assertIn(f'href="#{anchor}"', header)
                        self.assertIn("data-version", header)
                        self.assertIn("/blob/main/LICENSE", footer)
                        self.assertIn("github.com/itzg/mc-router", footer)

    def test_shared_footer_embeds_the_sponsor_button_with_localized_titles(self):
        languages = {"": "Sponsor smallmiro", "ko/": "smallmiro 후원하기",
                     "ja/": "smallmiro をスポンサーする"}
        for section in ("", "roadmo/", "roadmo/support/", "roadmo/privacy/", "mcctl/"):
            for path, title in languages.items():
                with self.subTest(page=section + path):
                    contents = (self.site / section / path / "index.html").read_text(encoding="utf-8")
                    footer = contents.split('<footer class="ml-footer">', 1)[1].split("</footer>", 1)[0]
                    parser = HomepageParser()
                    parser.feed(footer)
                    sponsors = [attrs.get("title") for tag, attrs in parser.elements
                                if tag == "iframe" and attrs.get("src") == "https://github.com/sponsors/smallmiro/button"]
                    self.assertEqual(sponsors, [title])

    def test_exported_mcctl_layout_works_standalone(self):
        bundle = json.loads((self.site / "assets/mcctl-layout.json").read_text())
        self.assertEqual(bundle["version"], 1)
        self.assertEqual(bundle["css"], (self.site / "assets/layout.css").read_text())
        self.assertEqual(bundle["js"], (self.site / "assets/layout.js").read_text())
        for lang, path in (("en", ""), ("ko", "ko/"), ("ja", "ja/")):
            header = bundle["pages"][lang]["header"]
            self.assertIn('class="ml-gnb"', header)
            self.assertIn(f'href="https://www.mirolab.dev/roadmo/{path}"', header)
            self.assertIn('class="ml-footer"', bundle["pages"][lang]["footer"])
            parser = HomepageParser()
            parser.feed(header)
            urls = {a["hreflang"]: urljoin("https://preview.example/" + path, a["href"])
                    for t, a in parser.elements if t == "a" and "hreflang" in a}
            self.assertEqual(urls, {"en": "https://preview.example/", "ko": "https://preview.example/ko/",
                                    "ja": "https://preview.example/ja/"})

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
                nodes = {node["@type"]: node for node in graph["@graph"]}
                site, webpage = nodes["WebSite"], nodes["WebPage"]
                self.assertEqual(site["publisher"]["@id"], nodes["Organization"]["@id"])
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
                mentioned = [entry["@id"] for entry in webpage["mentions"]]
                self.assertIn(base + "mcctl/#software", mentioned)
                self.assertIn(base + "mcctl/#software", [n["@id"] for n in project_graph["@graph"]])
                self.assertIn(base + "roadmo/" + path + "#webpage", mentioned)

    def test_analytics_loads_once_per_content_page(self):
        container = "https://www.googletagmanager.com/gtm.js?id=GTM-WCM6VPFN"
        upstream = (SOURCE / "website/index.html").read_text(encoding="utf-8").split("</head>", 1)[0]
        project_tags = re.findall(r"gtag\('config', '[^']+'\)", upstream)
        for prefix in ("", "mcctl/", "roadmo/", "roadmo/support/", "roadmo/privacy/"):
            for language in ("", "ko/", "ja/"):
                with self.subTest(prefix=prefix, language=language):
                    page = (self.site / prefix / language / "index.html").read_text(encoding="utf-8")
                    head = page.split("</head>", 1)[0]
                    parser = HomepageParser()
                    parser.feed(head)
                    loaders = [a for tag, a in parser.elements if tag == "script" and a.get("src") == container]
                    self.assertEqual(len(loaders), 1)
                    self.assertIn("async", loaders[0])
                    context = json.loads(re.search(r'window.dataLayer.push\((\{"content_group"[^\n]+\})\)', head)[1])
                    self.assertEqual(context, {"content_group": prefix.strip("/") or "home",
                                               "site_language": language.strip("/") or "en"})
                    self.assertLess(head.index('"content_group"'), head.index("event: 'gtm.js'"))
                    self.assertLess(head.index("event: 'gtm.js'"), head.index(container))
                    if prefix == "mcctl/":
                        for project_tag in project_tags:
                            self.assertIn(project_tag, head)
        redirect = (self.site / "en/index.html").read_text(encoding="utf-8")
        self.assertNotIn(container, redirect)

    def test_roadmo_entity_and_citation_links(self):
        base = "https://www.mirolab.dev/"
        guide = (self.site / "roadmo/llms.txt").read_text()
        self.assertIn(base + "roadmo/llms.txt", (self.site / "llms.txt").read_text())
        for lang, path in (("en", ""), ("ko", "ko/"), ("ja", "ja/")):
            for section in ("roadmo/", "roadmo/support/", "roadmo/privacy/"):
                url = base + section + path
                page = (self.site / section / path / "index.html").read_text()
                graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
                nodes = {node["@type"]: node for node in graph["@graph"]}
                kind = "ContactPage" if section == "roadmo/support/" else "WebPage"
                self.assertEqual(nodes[kind]["about"]["@id"], base + "roadmo/#app")
                self.assertEqual(nodes[kind]["inLanguage"], lang)
                self.assertEqual(nodes[kind]["url"], url)
                self.assertIn(f"[{nodes[kind]['name']}]({url}): {nodes[kind]['description']}", guide)
                self.assertIn(f'rel="describedby" type="text/plain" href="{base}roadmo/llms.txt"', page)
                if section == "roadmo/":
                    self.assertEqual(nodes["MobileApplication"]["@id"], nodes[kind]["mainEntity"]["@id"])
                else:
                    self.assertIn(f"({url}#contact)", guide)
                for fragment in re.findall(re.escape(url) + r"#([\w-]+)\)", guide):
                    self.assertIn(f'id="{fragment}"', page)

    def test_mcctl_renders_native_language_pages(self):
        languages = {"en": "", "ko": "ko/", "ja": "ja/"}
        for lang, path in languages.items():
            page = (self.site / "mcctl" / path / "index.html").read_text(encoding="utf-8")
            parser = HomepageParser()
            parser.feed(page)
            elements = dict(parser.elements)
            self.assertEqual(elements["html"]["lang"], lang)
            self.assertIn("h1", elements)
            main = HomepageParser()
            main.feed(page.split("<main ", 1)[1].split("</main>", 1)[0])
            self.assertNotIn("iframe", dict(main.elements))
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
                        prefix = urlsplit(base).path
                        self.assertTrue(target.path.startswith(prefix))
                        file = self.site / unquote(target.path[len(prefix):])
                        self.assertTrue(file.exists(), file)
