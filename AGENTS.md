# Repository Guidelines

## Project Structure

MiroLab is a static homepage hosted on GitHub Pages. Edit `index.html` (Korean), `en/index.html` (English), and `ja/index.html` (Japanese) for homepage content. All three share `assets/site.css` for layout and typography. Store page images under `assets/`. The design is adapted from the Minecraft Server Manager website. See the root README for the source revision and asset license.

## Local Development and Testing

Initialize the mcctl source with `git submodule update --init`. Run `python3 -B scripts/build_site.py`, then `python3 -m http.server 8000 --bind 127.0.0.1 --directory _site` from the repository root. Open `http://127.0.0.1:8000/` and preview visual changes at desktop and mobile widths. The page uses plain HTML and CSS and requires no dependency installation.

Run `python3 -B -m unittest discover -s tests -v` before pushing. Tests in `tests/test_homepage.py` check the document structure, fragment links, and local asset paths. Use relative URLs so assets load under both the GitHub Pages project path and a custom domain.

## Style and Naming

Use two spaces for HTML and CSS and four for Python. Use semantic HTML, descriptive image alternatives, and lowercase hyphenated names for new assets. Preserve the reference site's color palette, fonts, and responsive layout.

## Development and Deployment

Develop on `develop`. Feature pull requests target `develop`. To release, open a PR from `develop` to `main`, wait for the homepage checks, and merge. The Pages workflow builds and tests the current upstream mcctl `main` and publishes `_site/`. Make mcctl content changes in the upstream repository’s `website/` directory. Follow the [deploy-pages skill](.agents/skills/deploy-pages/SKILL.md) to verify the Pages run and live content.

Use short, imperative commit subjects. In pull requests, describe the change and verification results. Include a screenshot for visible layout changes and link related issues when available.
