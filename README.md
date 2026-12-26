# IPA Universe (unofficial)

Paste this URL into Add Source or Add Repository in Feather, ESign or FlareStore.

    https://raw.githubusercontent.com/ttvhipo/ipa-universe-source/main/source.json

This independent index reads the first 100 catalog pages published by [IPA Universe](https://www.ipauniverse.com/). It keeps one recent release per bundle ID with an HTTPS IPA link, date and size. It includes both classic fields and a versions array. Some IDs are labels supplied by the site and may differ from the installed bundle ID.

Files are hosted by third parties. This project neither hosts nor verifies the apps. Links can expire or redirect. Only install software you trust and have permission to use.

GitHub Actions checks daily at 06:27 UTC. If a page fails or fewer than 3,000 entries qualify, the previous catalog stays available. To rebuild locally, run `python3 build.py` with Python 3.11 or later.
