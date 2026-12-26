# IPA Universe (unofficial)

Paste this URL into Add Source or Add Repository in Feather, ESign or FlareStore.

    https://raw.githubusercontent.com/ttvhipo/ipa-universe-source/main/source.json

This independent index reads all consecutive catalog pages published by [IPA Universe](https://www.ipauniverse.com/). It keeps one recent release per bundle ID with an HTTPS IPA link, date and size. It includes both classic fields and a versions array. Some IDs are labels supplied by the site and may differ from the installed bundle ID.

Files are hosted by third parties. This project neither hosts nor verifies the apps. Links can expire or redirect. Only install software you trust and have permission to use.

GitHub Actions checks daily at 06:27 UTC. If a page fails, fewer than 146 pages load or fewer than 3,000 entries qualify, the previous catalog stays available. To rebuild locally, run `python3 build.py` with Python 3.11 or later and curl. Each run looks for two consecutive missing pages to find the end. Browser-only download pages are excluded. When the listed size is zero, the builder tries to recover the file size from the download server after confirming its ZIP header.

## Organization and daily download checks

Newest updates come first. Within each date, titles are alphabetical. Clients may override the order.

Each daily rebuild requests the first four bytes of each distinct download and checks for a ZIP signature. It follows public HTTPS redirects. Two 404 or 410 responses during a run hide a listing. Access denials and non-archive responses need a second failure at least 12 hours later. Timeouts, rate limits and server errors preserve the previous status. A rate limit pauses that host for the scan. Hidden links are checked again on future builds and restored after a successful check.

The check cannot detect a corrupt file beyond its header or guarantee an app is safe or installable. Some providers treat GitHub runners differently from phones. The refresh stops if more than half of the source would be hidden. The file failures.json stores URL hashes and failure state. For local builds install requests first with python3 -m pip install requests.
