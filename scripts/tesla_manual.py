"""Publish the pinned Tesla manuals with MiroLab routes and navigation."""
import json
import posixpath
import re
from html import escape, unescape
from pathlib import Path
from string import Template
from urllib.parse import urldefrag

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_sources/tesla-ble-kmp"
SECTION = "tesla-ble-kmp/"
REPO = "https://github.com/smallmiro/tesla-ble-kmp"
RAW_REPO = "https://raw.githubusercontent.com/smallmiro/tesla-ble-kmp"
GO_REPO = "https://github.com/teslamotors/vehicle-command"
GO_BASELINE = GO_REPO + "/tree/a4b43c1"
MARKDOWN = REPO + "/tree/main/documents/md"
LIBRARY_MD = REPO + "/blob/main/documents/md/11-lib-overview.md"
HOME = Template((ROOT / "templates/tesla-home.html").read_text(encoding="utf-8"))
# Keep chapter numbers in source references. Public routes describe the task.
FILES = {
    "": "index",
    "guide/overview/": "11-lib-overview",
    "guide/getting-started/": "12-lib-getting-started",
    "guide/platforms/": "17-lib-platform-notes",
    "guide/pairing/": "13-lib-pairing",
    "guide/vehicle-state/": "14-lib-reading-state",
    "guide/commands/": "15-lib-commands",
    "guide/error-handling/": "16-lib-errors",
    "guide/troubleshooting/": "18-lib-troubleshooting",
    "guide/architecture/": "19-lib-architecture",
    "api/": "11-lib-user-guide",
    "go/overview/": "01-overview",
    "go/getting-started/": "02-getting-started",
    "go/ble-transport/": "03-ble-transport",
    "go/protocol/": "04-protocol",
    "go/sdk/": "05-go-sdk",
    "go/cli/": "06-cli-tools",
    "go/commands/": "07-command-reference",
    "go/http-proxy/": "08-http-proxy",
    "go/troubleshooting/": "09-errors-troubleshooting",
}
ROUTES = {name + ".html": route for route, name in FILES.items()}
SECTIONS = tuple(SECTION + route for route in FILES)
GUIDE_GROUPS = (
    ("guide/overview/", "guide/getting-started/", "guide/platforms/"),
    ("guide/pairing/", "guide/vehicle-state/", "guide/commands/"),
    ("guide/error-handling/", "guide/troubleshooting/", "guide/architecture/"),
)
GO = tuple(route for route in FILES if route.startswith("go/"))
# The Go agent manual groups topics differently from the human-readable chapters.
GO_MARKDOWN = {
    "go/overview/": "01-architecture",
    "go/getting-started/": "09-recipes",
    "go/ble-transport/": "02-ble-transport",
    "go/protocol/": "03-protocol",
    "go/sdk/": "04-go-api-reference",
    "go/cli/": "06-cli-tools",
    "go/commands/": "05-command-catalog",
    "go/http-proxy/": "07-http-proxy",
    "go/troubleshooting/": "08-errors",
}
CHAPTER_NUMBERS = {name[:2]: route for route, name in FILES.items() if route.startswith("guide/")}


def plain(markup):
    return " ".join(unescape(re.sub("<[^>]+>", "", markup)).split())


def between(text, start, end):
    """Delimit the content of the pinned, static upstream templates."""
    _, found, remainder = text.partition(start)
    body, closed, _ = remainder.partition(end)
    if not found or not closed:
        raise ValueError(f"Tesla manual template changed near {start!r}")
    return body


class Manual:
    def __init__(self, lang, language_path, commit):
        self.lang = lang
        self.language_path = language_path
        self.commit = commit
        self.words = json.loads((ROOT / SECTION / f"{lang}.json").read_text(encoding="utf-8"))
        self.titles = {"": "Tesla BLE KMP", "api/": self.words["api"]}
        self.documents = {}
        self.descriptions = {"": self.words["intro"], "api/": self.words["api_description"]}
        for route, name in FILES.items():
            if not route:
                continue
            file = SOURCE / "documents/html" / lang / (name + ".html")
            page = file.read_text(encoding="utf-8")
            if route == "api/":
                parts = re.findall(r'<section class="chapter" id="(?:api|models|schemas)">.*?</section>', page, re.S)
                if len(parts) != 3:
                    raise ValueError(f"Missing API reference sections in {file}")
                self.documents[route] = "\n".join(parts)
                # The combined guide also contains the source-build instructions missing from chapter 12.
                setup = between(page, '<section class="chapter" id="setup">', "</section>")
                source_build, = (part for part in re.split(r"(?=<h3>)", setup) if ":sdk:linkDebugFrameworkIosArm64" in part)
            else:
                body = between(page, '<main class="content">', '<footer class="page-nav">')
                heading = between(body, "<h1>", "</h1>")
                self.titles[route] = re.sub(r"^\s*\d+\.\s*", "", plain(heading))
                self.documents[route] = body.split("</h1>", 1)[1]
                lead = plain(between(body, '<p class="lead">', "</p>"))
                self.descriptions[route] = re.split(r"(?<=[.!?])\s+(?=[A-Z가-힣])|(?<=。)", lead, maxsplit=1)[0]
        self.descriptions.update(self.words["summaries"])
        route = "guide/getting-started/"
        installation, next_heading, flow = self.documents[route].partition('<h2 id="sec-flow">')
        if not next_heading:
            raise ValueError("Missing setup section in the Tesla getting started chapter")
        source_build = source_build.replace("<h3>", '<h3 id="sec-ios-framework">', 1)
        self.documents[route] = installation + source_build + "\n" + next_heading + flow

    def url(self, current, target):
        source = SECTION + current + self.language_path
        destination = SECTION + target + self.language_path
        return posixpath.relpath(destination, source) + "/"

    def html_sources(self, route):
        directory = f"{REPO}/blob/{self.commit}/documents/html/{self.lang}/"
        urls = [directory + FILES[route] + ".html"]
        if route == "guide/getting-started/":
            urls.append(directory + "11-lib-user-guide.html#setup")
        return urls

    def markdown_url(self, route):
        name = "README" if not route else GO_MARKDOWN.get(route, FILES[route])
        return f"{RAW_REPO}/{self.commit}/documents/md/{name}.md"

    def chapter_schema(self, route, product_url, webpage):
        page_url = webpage["url"]
        home = product_url + self.language_path
        subject = {"@id": product_url + "#software"}
        if route in GO:
            subject = {"@type": "SoftwareSourceCode", "@id": GO_REPO, "name": "Tesla vehicle-command",
                       "codeRepository": GO_REPO, "programmingLanguage": "Go"}
        webpage["about"] = subject
        webpage["breadcrumb"] = {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Tesla BLE KMP", "item": home},
                {"@type": "ListItem", "position": 2, "name": self.titles[route], "item": page_url},
            ],
        }
        article_id = page_url + "#article"
        webpage["mainEntity"] = {"@id": article_id}
        return {"@type": "TechArticle", "@id": article_id, "url": page_url,
                "headline": self.titles[route], "description": self.descriptions[route], "inLanguage": self.lang,
                "mainEntityOfPage": {"@id": webpage["@id"]}, "isPartOf": {"@id": home + "#webpage"},
                "about": {"@id": subject["@id"]}, "isBasedOn": self.html_sources(route),
                "citation": [self.markdown_url(route)] + ([GO_BASELINE] if route in GO else [])}

    def link_list(self, current, routes):
        links = []
        for route in routes:
            active = ' aria-current="page"' if route == current else ""
            links.append(f'<li><a href="{self.url(current, route)}"{active}>{escape(self.titles[route])}</a></li>')
        return "<ul>" + "".join(links) + "</ul>"

    def home(self, root):
        words = self.words
        groups = []
        for label, description, routes in zip(words["groups"], words["group_descriptions"], GUIDE_GROUPS):
            groups.append(f'<section><h3>{label}</h3><p>{description}</p>{self.link_list("", routes)}</section>')
        return HOME.substitute(words, root=root, repo=REPO, markdown=MARKDOWN, library_md=LIBRARY_MD,
                               start_url=self.url("", "guide/getting-started/"), api_url=self.url("", "api/"),
                               state_url=self.url("", "guide/vehicle-state/"), errors_url=self.url("", "guide/error-handling/"),
                               guide_groups="".join(groups), go_links=self.link_list("", GO))

    def api_index(self, body):
        words = self.words
        # Keep links visible with scripting disabled, including links to the field schemas.
        entries = re.findall(r'<article class="api-entry" id="([^"]+)"><h3>(.*?)</h3>', body)
        entries.extend(re.findall(r'<h3 id="((?:model|schema)-[^"]+)">(.*?)</h3>', body))
        links = [f'<li><a href="#{symbol}"><code>{escape(plain(label))}</code></a></li>'
                 for symbol, label in entries]
        finder = (f'<div class="ble-finder" data-matches="{words["matches"]}" data-empty="{words["no_matches"]}">'
                  f'<div class="ble-search" hidden><label for="ble-filter">{words["search"]}</label>'
                  f'<input type="search" id="ble-filter" placeholder="getState" autocomplete="off">'
                  '<output aria-live="polite"></output></div>'
                  f'<details><summary>{words["all_symbols"]}</summary><ul>{"".join(links)}</ul></details></div>')
        body = re.sub(r'<div class="api-tools">.*?</div>', '', body, count=1, flags=re.S)
        headings = re.findall(r'<section class="chapter" id="([^"]+)"><h2>(.*?)</h2>', body)
        links = "".join(f'<li><a href="#{key}">{title}</a></li>' for key, title in headings)
        return (f'<p class="lead">{words["api_description"]}</p>{finder}'
                f'<nav class="ble-api-toc" aria-label="{words["contents"]}"><ul>{links}</ul></nav>{body}')

    def article(self, route):
        words = self.words
        body = self.documents[route]
        if route == "api/":
            body = self.api_index(body)

        def remap(match):
            href = match[1]
            file, anchor = urldefrag(href)
            if route == "api/" and not file and anchor.startswith("ch") and anchor[2:4] in CHAPTER_NUMBERS:
                target = CHAPTER_NUMBERS[anchor[2:4]]
                anchor = anchor[4:].lstrip("-")
            elif file in ROUTES:
                target = ROUTES[file]
            else:
                return match[0]
            url = self.url(route, target) + ("#" + anchor if anchor else "")
            return f'href="{url}"'

        body = re.sub(r'href="([^"]+)"', remap, body)
        # Cloudflare's email obfuscator mistakes versioned Go module paths for email addresses.
        def protect_go_command(match):
            code = match[0]
            if re.search(r'github\.com/[\w./-]+@v\d', code):
                return "<!--email_off-->" + code + "<!--/email_off-->"
            return code

        if route in GO:
            body = re.sub(r'<pre>.*?</pre>', protect_go_command, body, flags=re.S)
        body = re.sub(r'<div class="toc"><strong>(.*?)</strong>(.*?)</div>',
                      r'<details class="ble-toc"><summary>\1</summary>\2</details>', body, count=1, flags=re.S)
        # Scroll the table itself on narrow screens, keeping the document and its headings in view.
        if route != "api/":
            body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
        side = []
        for label, routes in zip(words["groups"], GUIDE_GROUPS):
            side.append(f'<h3>{label}</h3>{self.link_list(route, routes)}')
        side.append(self.link_list(route, ["api/"]))
        side.append(f'<h3>{words["go"]}</h3>{self.link_list(route, GO)}')
        sidebar = (f'<aside class="ble-sidebar"><details><summary>{words["chapters"]}</summary>'
                   f'<nav aria-label="{words["chapters"]}">{"".join(side)}</nav></details></aside>')
        group = words["go"] if route in GO else words["guide"]
        trail = (f'<div class="ble-trail"><a href="{self.url(route, "")}">Tesla BLE KMP</a>'
                 f'<span aria-hidden="true">/</span>{group}</div>')
        order = list(FILES)
        position = order.index(route)
        pager = []
        for label, index in [(words["previous"], position - 1), (words["next"], position + 1)]:
            if index < len(order):
                target = order[index]
                pager.append(f'<a href="{self.url(route, target)}"><small>{label}</small>{escape(self.titles[target])}</a>')
        return (f'{sidebar}<article class="ble-article">{trail}<h1>{escape(self.titles[route])}</h1>{body}'
                f'<div class="ble-pager">{"".join(pager)}</div></article>')

    def render(self, route):
        root = posixpath.relpath(".", SECTION + route + self.language_path)
        words = self.words
        title = self.titles[route]
        if route in GO and title != "Go SDK":
            title += " · Go SDK"
        title += (" · Tesla BLE KMP" if route else "") + " · MiroLab"
        body = self.article(route) if route else self.home(root)
        sources = self.html_sources(route)
        edition = words["edition"] if route else words["upstream_index"]
        credits = (f'<div class="ble-credits"><p>{words["notice"]}</p><div>'
                   f'<a href="{sources[0]}">{edition} · {self.commit[:7]}</a>'
                   f'<a href="{root}/tesla-ble-kmp/LICENSE.txt">Apache-2.0</a>'
                   f'<a href="{root}/tesla-ble-kmp/NOTICE.txt">{words["license"]}</a>')
        if route:
            credits += f'<a hreflang="en" href="{self.markdown_url(route)}">{words["related_md"]}</a>'
        if len(sources) > 1:
            credits += f'<a href="{sources[1]}">{words["setup_source"]}</a>'
        if route in GO:
            credits += (f'<a href="{GO_BASELINE}">'
                        f'{words["go_version"]} · a4b43c1</a>')
        return f'''<!doctype html>
<html lang="{self.lang}" class="ble-site">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)}</title>
    <meta name="description" content="{escape(self.descriptions[route])}">
    <link rel="icon" href="{root}/favicon.ico">
    <link rel="stylesheet" href="{root}/assets/site.css">
    <link rel="stylesheet" href="{root}/assets/tesla-ble-kmp/manual.css">
    <script defer src="{root}/assets/tesla-ble-kmp/manual.js"></script>
  </head>
  <body>
    <main class="ble-main"><div class="{'ble-reader' if route else 'ble-home'}">{body}</div>
      {credits}</div></div>
    </main>
  </body>
</html>
'''
