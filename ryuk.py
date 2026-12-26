"""Use the developer's current Plugins feed when the RyukGram mirror fails."""
import datetime
import re
from urllib.parse import urlsplit

import requests

from health import probe

FEED = 'https://source.ryuksign.com/plugins'
BUNDLE = 'com.burbn.instagram'


def replacement(original):
    if not original or original['bundleID'] != BUNDLE or 'ryukgram' not in original['name'].lower():
        return None
    try:
        r = requests.get(FEED, timeout=20, allow_redirects=False)
        if r.status_code != 200:
            return None
        row = next(x for x in r.json()['apps'] if x['bundleIdentifier'] == BUNDLE and x['name'] == 'RyukGram')
        url = row['downloadURL']
        if not re.fullmatch(r'https://source\.ryuksign\.com/ipas/[a-zA-Z0-9_-]+\.ipa', url):
            return None
        version = str(row['version'])
        date = datetime.date.fromisoformat(row['versionDate'][:10]).isoformat()
        if date < original['versionDate']:
            return None
        result = probe(url)
        size = int(row['size'])
        if result != ('ok', size) or size <= 0:
            return None
        title = 'Instagram (' + row['subtitle'].split('·')[-1].strip() + ')'
        icon = row['iconURL']
        if urlsplit(icon).scheme != 'https':
            return None
        release = dict(version=version, date=date, size=size, downloadURL=url,
                       minOSVersion=row['minOSVersion'])
        return dict(name=title, bundleIdentifier=BUNDLE, bundleID=BUNDLE,
                    developerName=row['developerName'], type=1, website=FEED,
                    localizedDescription='RyukSign Plugins build. ' + row['subtitle'],
                    icon=icon, iconURL=icon, versions=[release], version=version,
                    versionDate=date, size=size, downloadURL=url, down=url,
                    minOSVersion=row['minOSVersion'])
    except (requests.RequestException, ValueError, StopIteration, KeyError, TypeError, OSError):
        return None
