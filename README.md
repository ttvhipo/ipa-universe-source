# IPA Universe (unofficial)

Paste this URL into Add Source or Add Repository in Feather, ESign or FlareStore.

    https://raw.githubusercontent.com/ttvhipo/ipa-universe-source/main/source.json

This independent index reads all consecutive catalog pages published by [IPA Universe](https://www.ipauniverse.com/). It keeps one recent release per bundle ID with an HTTPS IPA link, date and size. It includes both classic fields and a versions array. Some IDs are labels supplied by the site and may differ from the installed bundle ID.

Files are hosted by third parties. This project neither hosts nor verifies the apps. Links can expire or redirect. Only install software you trust and have permission to use.

GitHub Actions checks daily at 06:27 UTC. If a page fails, fewer than 146 pages load or fewer than 3,000 entries qualify, the previous catalog stays available. To rebuild locally, run `python3 build.py` with Python 3.11 or later and curl. Each run looks for two consecutive missing pages to find the end. Browser-only download pages are excluded. When the listed size is zero, the builder tries to recover the file size from the download server after confirming its ZIP header.

## Organization and daily download checks

Newest updates come first. Within each date, titles are alphabetical. Clients may override the order.

Each daily rebuild starts a normal HTTPS download and reads the first four bytes. Only links returning HTTP 200 and a ZIP header are listed. When available, Content-Length replaces the estimated size. Blocked, missing, rate-limited and inconclusive links stay out until a later successful scan. A rate limit pauses that host for the scan. If more than half the catalog fails, the previous source stays in place.

If the IPA Universe RyukGram mirror fails, the builder checks the [RyukSign Plugins feed](https://source.ryuksign.com/plugins) for the same bundle ID and labels the replacement with its own version and minimum iOS requirement.

The header check cannot guarantee a complete download, safe app or successful installation. Servers may respond differently to GitHub runners and phones. The file failures.json stores URL hashes and the latest failure reason. For local builds install requests first with python3 -m pip install requests.
