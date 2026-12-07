"""Build the homepage and the mcctl submodule into one static Pages artifact."""
import json
import os
import re
import runpy
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_sources" / "minecraft-server-manager"
# Upstream assumes it owns /. Use relative paths so the same artifact works
# at /mcctl/, /www/mcctl/, and on the custom domain. Keep its canonical URLs.
HTML_ROOT_URL = re.compile(r"""(\b(?:href|src)\s*=\s*["'])/(?!/)""", re.IGNORECASE)
CSS_ROOT_URL = re.compile(r"""(\burl\(\s*["']?)/(?!/)""", re.IGNORECASE)


def revision(repo, ref):
    return subprocess.check_output(["git", "-C", str(repo), "rev-parse", ref], text=True).strip()


def build_site(output):
    builder = SOURCE / "website" / "build.py"
    if not builder.is_file():
        raise SystemExit("Initialize the mcctl source with: git submodule update --init")

    output.mkdir()
    for asset in ("index.html", "en/index.html", "ko/index.html", "ja/index.html", "favicon.svg"):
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
        content = CSS_ROOT_URL.sub(lambda m: m[1] + prefix, content)
        page.write_text(content, encoding="utf-8")

    source = {
        "homepage_commit": revision(ROOT, "HEAD"),
        "upstream_commit": revision(SOURCE, "HEAD"),
        "website_tree": revision(SOURCE, "HEAD:website"),
    }
    (mcctl / "source.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        site = Path(folder) / "site"
        build_site(site)
        destination = ROOT / "_site"
        if destination.exists():
            shutil.rmtree(destination)
        site.rename(destination)
