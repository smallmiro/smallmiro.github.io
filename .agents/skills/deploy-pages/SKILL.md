---
name: deploy-pages
description: Use when releasing smallmiro/www from develop to main on GitHub Pages or verifying which homepage is live.
---

# Deploy the MiroLab homepage

Run from the repository root. For a verification-only request, read the published homepage and upstream revisions from `mcctl/source.json` at the active Pages URL. A scheduled check may finish successfully without deploying. Use the reported homepage commit or a revision the user specifies for the comparison in step 5. For a release, use the following sequence.

1. Fetch `origin`, review `git status --short --branch` and the intended changes on `develop`. Initialize the pinned submodule with `git submodule update --init`. Run `python3 -B -m unittest discover -s tests -v`. For visual changes, build with `python3 -B scripts/build_site.py` and preview the site with `python3 -m http.server 8000 --bind 127.0.0.1 --directory _site` and inspect the changed layout and links.
2. Push the tested `develop` commit. Verify that **Check homepage / homepage** succeeded for that exact SHA on `develop`.
3. PR creation is locked for this repository. For a requested release, check out `main`, update it with `git pull --ff-only origin main`, and merge the verified commit directly with `git merge --no-ff <tested-sha>`. Run the tests and build on the merged tree, then push with `git push origin main`. Use the merge SHA from `git rev-parse HEAD` for verification.
4. In Actions, find **Publish MiroLab Pages** on `main` for that merge revision. Use `gh run list --branch main --commit <merge-sha>` and `gh run watch <run-id> --exit-status`. Allow time for the run to appear. A failed job can be inspected with `gh run view <run-id> --log-failed`.
5. Read the active public URL with `gh api repos/smallmiro/www/pages --jq .html_url`. Verify the merged HTML and any changed assets against their public responses. For the homepage, set `revision` to the merge SHA, then run:

   ```sh
   set -e
   site_url=$(gh api repos/smallmiro/www/pages --jq .html_url)
   work_dir=$(mktemp -d)
   run_id=$(gh run list --branch main --commit "$revision" --workflow pages.yml --status success --json databaseId --jq '.[0].databaseId')
   gh run download "$run_id" --name github-pages --dir "$work_dir"
   tar -xOf "$work_dir/artifact.tar" ./index.html > "$work_dir/expected.html"
   curl -fsSL --max-time 30 "${site_url%/}/?rev=${revision}" -o "$work_dir/live.html"
   cmp "$work_dir/expected.html" "$work_dir/live.html"
   ```

   If Cloudflare adds a script to the live HTML, inspect the difference and verify the title, canonical URL, language alternates, JSON-LD and visible text against the downloaded artifact.

Report the merge revision, test results, Pages run, and verified URL. If HTTPS or DNS is pending, report the successful GitHub deployment and the outstanding public check separately.

For the account root, run the same workflow and checks against `smallmiro/smallmiro.github.io`. For a homepage release covering both sites, publish the same tested release to both production branches using a fast-forward push. For an mcctl-only update, run **Publish MiroLab Pages** on each site or wait for the hourly refresh. Read `mcctl/source.json` at each public URL, confirm the expected upstream website tree, and open `mcctl/`, `mcctl/ko/`, and `mcctl/ja/` directly.
