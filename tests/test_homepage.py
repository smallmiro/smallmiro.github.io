import base64
import json
import re
import tempfile
import unittest
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from scripts import tesla_manual
from scripts.build_site import SOURCE, build_site, revision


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

    def test_translated_homepages_link_to_published_favicons(self):
        expected = {
            ("icon", "16x16 32x32 48x48", "favicon.ico"),
            ("icon", "32x32", "assets/favicon-32x32.png"),
            ("icon", "48x48", "assets/favicon-48x48.png"),
            ("apple-touch-icon", "180x180", "assets/apple-touch-icon.png"),
        }
        base = "https://smallmiro.github.io/www/"
        for path in ("", "ko/", "ja/"):
            with self.subTest(path=path):
                parser = HomepageParser()
                parser.feed((self.site / path / "index.html").read_text())
                links = [(a["rel"], a.get("sizes"), urljoin(base + path, a["href"]))
                         for t, a in parser.elements if t == "link" and a["rel"] in ("icon", "apple-touch-icon")]
                self.assertCountEqual(links, [(rel, sizes, base + file) for rel, sizes, file in expected])
        for _, _, file in expected:
            self.assertTrue((self.site / file).is_file(), file)

    def test_homepage_languages_and_project_links(self):
        home = {"en": "", "ko": "ko/", "ja": "ja/"}
        project = {"ko": "mcctl/ko/", "en": "mcctl/", "ja": "mcctl/ja/"}
        for lang, path in home.items():
            with self.subTest(lang=lang):
                html = (self.site / path / "index.html").read_text(encoding="utf-8")
                parser = HomepageParser()
                parser.feed(html)
                parser.close()
                self.assertEqual(dict(parser.elements)["html"]["lang"], lang)
                anchors = [attrs for tag, attrs in parser.elements if tag == "a"]
                current = [a["hreflang"] for a in anchors if "hreflang" in a and a.get("aria-current") == "page"]
                self.assertEqual(current, [lang])
                mcctl = HomepageParser()
                mcctl.feed(re.search(r'<article\b[^>]*data-project="mcctl".*?</article>', html, re.S)[0])
                badge_sources = [urlsplit(a["src"]) for t, a in mcctl.elements if t == "img" and a.get("alt")]
                self.assertCountEqual([s.netloc + s.path for s in badge_sources], [
                    "img.shields.io/npm/v/@minecraft-docker/mcctl",
                    "img.shields.io/npm/dm/@minecraft-docker/mcctl",
                    "readthedocs.org/projects/minecraft-server-manager/badge/",
                    "img.shields.io/github/license/smallmiro/minecraft-server-manager",
                ])
                discussion = HomepageParser()
                discussion.feed(re.search(r'<article\b[^>]*data-project="codex-discussion-mcp".*?</article>', html, re.S)[0])
                self.assertCountEqual([a["href"] for t, a in discussion.elements if t == "a"], [
                    ("../" if path else "./") + "codex-discussion-mcp/" + path,
                    "https://www.npmjs.com/package/@mirolab/codex-discussion-mcp",
                    "https://www.npmjs.com/package/@mirolab/codex-discussion-mcp",
                    "https://github.com/smallmiro/codex-discussion-mcp#readme",
                    "https://github.com/smallmiro/codex-discussion-mcp/blob/main/LICENSE",
                ])
                for base in SITE_URLS:
                    location = base + path
                    switches = {a["hreflang"]: urljoin(location, a["href"])
                                for a in anchors if "hreflang" in a}
                    self.assertEqual(switches, {key: base + dest for key, dest in home.items()})
                    actions = [urljoin(location, a["href"]) for a in anchors if "hreflang" not in a]
                    ctas = [urljoin(location, a["href"]) for a in anchors if a.get("class") == "ml-primary"]
                    self.assertCountEqual(ctas, [base + project[lang], base + "roadmo/" + path,
                                                 base + "tesla-ble-kmp/" + path,
                                                 base + "codex-discussion-mcp/" + path])
                    self.assertCountEqual([urljoin(location, a["href"]) for t, a in mcctl.elements if t == "a"], [
                        base + project[lang],
                        "https://www.npmjs.com/package/@minecraft-docker/mcctl",
                        "https://www.npmjs.com/package/@minecraft-docker/mcctl",
                        "https://minecraft-server-manager.readthedocs.io/",
                        "https://github.com/smallmiro/minecraft-server-manager/blob/main/LICENSE",
                    ])
                    self.assertIn(base + "roadmo/" + path, actions)
                    self.assertIn(base + "tesla-ble-kmp/" + path, actions)

    def test_shared_layout_and_language_routes(self):
        languages = {"en": "", "ko": "ko/", "ja": "ja/"}
        labels = {"en": "Projects", "ko": "프로젝트", "ja": "プロジェクト"}
        base = "https://smallmiro.github.io/www/"
        for section in ("", "roadmo/", "roadmo/support/", "roadmo/privacy/", "mcctl/", "codex-discussion-mcp/", "docker-minecraft-server/",
                        "tesla-ble-kmp/", "tesla-ble-kmp/guide/getting-started/", "tesla-ble-kmp/api/"):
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
                                    base + "tesla-ble-kmp/" + path,
                                    base + "codex-discussion-mcp/" + path}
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
                    if not section:
                        home_label = {"en": "Home", "ko": "홈", "ja": "ホーム"}[lang]
                        brand, = [a for t, a in outside_menu.elements if t == "a" and a.get("class") == "ml-brand"]
                        self.assertEqual(urljoin(url, brand["href"]), base + path)
                        image, = [a for t, a in outside_menu.elements if t == "img"]
                        self.assertEqual(image["alt"], f"MiroLab {home_label}")
                        self.assertRegex(header, r'class="ml-brand"[^>]*>\s*<img\b')
                    else:
                        image, = [a for t, a in menu_parser.elements if t == "img"]
                        self.assertEqual(image["alt"], "MiroLab")
                        self.assertRegex(menu, r'<summary>\s*<img\b[^>]*>\s*</summary>')
                    self.assertEqual(urljoin(url, image["src"]), base + "assets/mirolab-logo-dark.webp")
                    self.assertRegex(footer, r'class="ml-brand"[^>]*>MiroLab</a>')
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
                                if t == "a" and "data-set-lang" in a]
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
                            emails = [a["href"].split("?", 1)[0] for t, a in parser.elements
                                      if t == "a" and a.get("href", "").startswith("mailto:")]
                            self.assertEqual(set(emails), {"mailto:mirolab.dev@gmail.com"})
                            self.assertNotIn("Junhwan Oh", contents)
                            self.assertNotIn("github.com/smallmiro/www/discussions/categories/q-a", contents)
                        if section == "roadmo/privacy/":
                            self.assertIn('datetime="2026-12-07"', contents)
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
        for section in ("", "roadmo/", "roadmo/support/", "roadmo/privacy/", "mcctl/", "codex-discussion-mcp/"):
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
            logo, = [a for t, a in parser.elements if t == "img" and a.get("class") == "ml-logo"]
            mime, data = logo["src"].split(",", 1)
            self.assertEqual(mime, "data:image/webp;base64")
            self.assertEqual(base64.b64decode(data), (self.site / "assets/mirolab-logo-dark.webp").read_bytes())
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
                self.assertIn(base + "tesla-ble-kmp/#software", mentioned)
                self.assertIn(base + "codex-discussion-mcp/" + path + "#webpage", mentioned)

    def test_analytics_loads_once_per_content_page(self):
        container = "https://www.googletagmanager.com/gtm.js?id=GTM-WCM6VPFN"
        upstream = (SOURCE / "website/index.html").read_text(encoding="utf-8").split("</head>", 1)[0]
        project_tags = re.findall(r"gtag\('config', '[^']+'\)", upstream)
        for prefix in ("", "mcctl/", "roadmo/", "roadmo/support/", "roadmo/privacy/", "codex-discussion-mcp/", "docker-minecraft-server/"):
            for language in ("", "ko/", "ja/"):
                with self.subTest(prefix=prefix, language=language):
                    page = (self.site / prefix / language / "index.html").read_text(encoding="utf-8")
                    head = page.split("</head>", 1)[0]
                    parser = HomepageParser()
                    parser.feed(head)
                    loaders = [a for tag, a in parser.elements if tag == "script" and a.get("src") == container]
                    self.assertEqual(len(loaders), 1)
                    self.assertIn("async", loaders[0])
                    context = json.loads(re.search(r'\}\)\((\{"content_group"[^\n]+\})\)', head)[1])
                    self.assertEqual(context, {"content_group": prefix.strip("/") or "home",
                                               "site_language": language.strip("/") or "en"})
                    self.assertLess(head.index("gtag('set', context)"), head.index("event: 'gtm.js'"))
                    self.assertLess(head.index("dataLayer.push(context)"), head.index("event: 'gtm.js'"))
                    site_view = "window.gtag('event', 'view_site_content', {send_to: 'G-9045B2G62B', ...context})"
                    self.assertEqual(head.count(site_view), 1)
                    self.assertLess(head.index("event: 'gtm.js'"), head.index(site_view))
                    self.assertLess(head.index("event: 'gtm.js'"), head.index(container))
                    if prefix == "mcctl/":
                        for project_tag in project_tags:
                            self.assertLess(head.index(container), head.index(project_tag))
        redirect = (self.site / "en/index.html").read_text(encoding="utf-8")
        self.assertNotIn(container, redirect)
        self.assertNotIn("view_site_content", redirect)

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

    def test_docker_guide_is_consistent_and_discoverable(self):
        base = "https://www.mirolab.dev/"
        guide = (self.site / "llms.txt").read_text()
        examples = set()
        for path in ("", "ko/", "ja/"):
            url = base + "docker-minecraft-server/" + path
            page = (self.site / "docker-minecraft-server" / path / "index.html").read_text()
            graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
            article, = [n for n in graph["@graph"] if n["@type"] == "TechArticle"]
            self.assertEqual(article["url"], url)
            self.assertIn(f"[{article['headline']}]({url}): {article['description']}", guide)
            self.assertIn(f'rel="describedby" type="text/plain" href="{base}llms.txt"', page)
            examples.add(tuple(re.findall(r"<pre.*?</pre>", page, re.S)))
            for source in ("", "mcctl/"):
                footer = (self.site / source / path / "index.html").read_text().split('<footer class="ml-footer">')[1]
                links = HomepageParser()
                links.feed(footer)
                self.assertIn(url, [urljoin(base + source + path, x.get("href", "")) for _, x in links.elements])
        self.assertEqual(len(examples), 1)

    def test_discussion_entity_and_localized_topic_index(self):
        base = "https://www.mirolab.dev/codex-discussion-mcp/"
        repo = "https://github.com/smallmiro/codex-discussion-mcp"
        guide = (self.site / "codex-discussion-mcp/llms.txt").read_text()
        self.assertIn(base + "llms.txt", (self.site / "llms.txt").read_text())
        for lang, path in (("en", ""), ("ko", "ko/"), ("ja", "ja/")):
            page = (self.site / "codex-discussion-mcp" / path / "index.html").read_text()
            self.assertIn(f'rel="describedby" type="text/plain" href="{base}llms.txt"', page)
            graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
            nodes = {node["@type"]: node for node in graph["@graph"]}
            webpage, software = nodes["WebPage"], nodes["SoftwareSourceCode"]
            self.assertEqual(webpage["inLanguage"], lang)
            self.assertEqual(webpage["mainEntity"]["@id"], software["@id"])
            self.assertEqual(software["@id"], base + "#software")
            self.assertEqual(software["codeRepository"], repo)
            for fragment in ("setup", "usage", "remote-app-server"):
                heading = re.search(f'<section [^>]*id="{fragment}"[^>]*>.*?<h2>(.*?)</h2>', page, re.S)[1]
                self.assertIn(f"[{heading}]({base}{path}#{fragment})", guide)

    def test_tesla_manual_links_and_translated_api_targets(self):
        base = "https://preview.example/www/"
        product = "tesla-ble-kmp/"
        root = self.site / product
        guides = "https://github.com/smallmiro/tesla-ble-kmp/tree/main/documents/md"
        self.assertIn(guides, (self.site / "llms.txt").read_text())
        self.assertIn(guides, (root / "llms.txt").read_text())
        ids, links = {}, {}
        for file in root.rglob("index.html"):
            path = file.relative_to(self.site).as_posix().removesuffix("index.html")
            url = base + path
            parser = HomepageParser()
            parser.feed(file.read_text())
            targets = [a["id"] for _, a in parser.elements if "id" in a]
            self.assertEqual(len(set(targets)), len(targets), path)
            ids[url] = set(targets)
            links[url] = [a for t, a in parser.elements if t == "a" and "href" in a]
        self.assertEqual(len(ids), 60)
        for url, anchors in links.items():
            for a in anchors:
                target = urlsplit(urljoin(url, a["href"]))
                if target.netloc != "preview.example":
                    continue
                self.assertTrue(target.path.startswith("/www/"), (url, target))
                destination = self.site / unquote(target.path).removeprefix("/www/")
                if target.path.endswith("/"):
                    destination /= "index.html"
                self.assertTrue(destination.is_file(), (url, target))
                if target.fragment:
                    self.assertIn(unquote(target.fragment), ids[target._replace(fragment="").geturl()], url)
        for lang in ("", "ko/", "ja/"):
            home = base + product + lang
            self.assertIn(guides, {a["href"] for a in links[home]})
            start = (root / "guide/getting-started" / lang / "index.html").read_text()
            self.assertIn(":sdk:linkDebugFrameworkIosArm64", start)
            self.assertIn("iosSimulatorArm64/debugFramework/Teslable.framework", start)
            go_sdk = (root / "go/sdk" / lang / "index.html").read_text()
            protected = re.findall(r"<!--email_off--><pre>(.*?)</pre><!--/email_off-->", go_sdk, re.S)
            self.assertTrue(any("github.com/teslamotors/vehicle-command@v0.4.1" in code for code in protected))
            api = base + product + "api/" + lang
            self.assertEqual(ids[api], ids[base + product + "api/"])
            self.assertTrue({"api-Vehicle-getState", "model-VehicleResult", "schema-ChargeState"} <= ids[api])
            fragments = {a["href"] for a in links[api]}
            for target in ids[api]:
                if target.startswith(("api-", "schema-", "model-")):
                    self.assertIn("#" + target, fragments)

    def test_tesla_metadata_and_agent_sources_match_the_published_chapter(self):
        base = "https://www.mirolab.dev/"
        root = self.site / "tesla-ble-kmp"
        guide = (root / "llms.txt").read_text()
        commit = revision(tesla_manual.SOURCE, "HEAD")
        pinned = f"{tesla_manual.REPO}/blob/{commit}/"
        raw = f"{tesla_manual.RAW_REPO}/{commit}/"
        for file in root.rglob("index.html"):
            with self.subTest(page=file.relative_to(root)):
                html = file.read_text()
                parser = HomepageParser()
                parser.feed(html)
                lang = dict(parser.elements)["html"]["lang"]
                page_url = base + file.relative_to(self.site).as_posix().removesuffix("index.html")
                home_url = base + "tesla-ble-kmp/" + ("" if lang == "en" else lang + "/")
                graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)[1])
                nodes = {node["@type"]: node for node in graph["@graph"]}
                page = nodes["WebPage"]
                meta = {a.get("property", a.get("name")): a.get("content") for t, a in parser.elements if t == "meta"}
                self.assertEqual(meta["og:image"], base + "assets/tesla-ble-kmp/vehicle.webp")
                self.assertEqual((meta["og:image:width"], meta["og:image:height"]), ("980", "654"))
                self.assertIn(f'[{page["name"]}]({page_url}): {meta["description"]}', guide)
                if page_url == home_url:
                    self.assertEqual(page["mainEntity"]["@id"], base + "tesla-ble-kmp/#software")
                    self.assertEqual(meta["og:type"], "website")
                    continue
                article = nodes["TechArticle"]
                self.assertEqual(page["mainEntity"]["@id"], article["@id"])
                self.assertEqual(article["url"], page_url)
                self.assertEqual(article["inLanguage"], lang)
                self.assertEqual(article["description"], meta["og:description"])
                self.assertEqual(meta["og:type"], "article")
                crumbs = page["breadcrumb"]["itemListElement"]
                self.assertEqual([item["item"] for item in crumbs], [home_url, page_url])
                self.assertEqual(crumbs[-1]["name"], article["headline"])
                expected_subject = tesla_manual.GO_REPO if "/go/" in page_url else base + "tesla-ble-kmp/#software"
                self.assertEqual(article["about"]["@id"], expected_subject)
                hrefs = {a["href"] for t, a in parser.elements if t == "a" and "href" in a}
                for source in article["isBasedOn"] + article["citation"]:
                    self.assertIn(source, hrefs)
                    if source == tesla_manual.GO_BASELINE:
                        continue
                    prefix = raw if source.endswith(".md") else pinned
                    self.assertTrue(source.startswith(prefix), source)
                    path, _, fragment = source.removeprefix(prefix).partition("#")
                    source_file = tesla_manual.SOURCE / path
                    self.assertTrue(source_file.is_file(), source_file)
                    if fragment:
                        self.assertIn(f'id="{fragment}"', source_file.read_text())
                    if path.endswith(".md"):
                        self.assertIn("(" + source + ")", guide)
                if "/go/sdk/" in page_url:
                    self.assertIn(raw + "documents/md/04-go-api-reference.md", article["citation"])
                if "/guide/getting-started/" in page_url:
                    self.assertIn(pinned + f"documents/html/{lang}/11-lib-user-guide.html#setup", article["isBasedOn"])
                if "/api/" in page_url:
                    for key in ("api", "models", "schemas"):
                        self.assertIn(f"({page_url}#{key})", guide)

    def test_mcctl_renders_native_language_pages(self):
        languages = {"en": "", "ko": "ko/", "ja": "ja/"}
        for lang, path in languages.items():
            page = (self.site / "mcctl" / path / "index.html").read_text(encoding="utf-8")
            protected = re.findall(r"<!--email_off-->(.*?)<!--/email_off-->", page, re.S)
            self.assertTrue(any("@minecraft-docker/mcctl-wsl@" in code for code in protected))
            unprotected = re.sub(r"<!--email_off-->.*?<!--/email_off-->", "", page, flags=re.S)
            visible = re.sub(r"<[^>]+>", "", unprotected)
            self.assertIsNone(re.search(r"@minecraft-docker/[\w-]+@\d", visible))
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
