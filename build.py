"""Build the unofficial source with Python 3.11+."""
import datetime, json, pathlib, re
from catalog import pages
from sizes import recover
from ryuk import BUNDLE, replacement
from urllib.parse import urlsplit, quote
from health import filter_apps

site = 'https://www.ipauniverse.com'
source = 'https://raw.githubusercontent.com/ttvhipo/ipa-universe-source/main/source.json'
icon = site + '/favicon.ico'


def link(s, ipa=False):
    if not isinstance(s, str) or len(s) > 2048 or not s.startswith('https://'):
        return None
    u = urlsplit(s)
    if not re.fullmatch(r'[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', u.netloc):
        return None
    if ipa and not (u.path.lower().endswith('.ipa') or
                    (u.hostname == 'proxy-files.thuthuatjb.com' and u.query.lower().endswith('.ipa'))):
        return None
    return quote(s, safe="/:?&=%@+,;!$'()*~-_")


def convert(a):
    bid = str(a.get('bundleID') or '').strip()
    name = str(a.get('name') or '').strip()
    if not name or not bid or re.search(r'\s', bid):
        return
    for v in reversed(a['versions']):
        url = link(v.get('downloadURL'), True)
        version = str(v.get('version') or '').strip()
        if not url or not version:
            continue
        try:
            date = datetime.date.fromisoformat(v['versionDate']).isoformat()
            size = round(float(v['size']) * 1048576)
        except (ValueError, KeyError, TypeError, OverflowError):
            continue
        if not 0 < size < 2**53:
            continue
        desc = str(v.get('localizedDescription') or v.get('tweak_name') or name)[:1500]
        img = link(a.get('icon')) or icon
        release = dict(version=version, date=date, size=size, downloadURL=url)
        return dict(name=name, bundleIdentifier=bid, bundleID=bid,
                    developerName=str(a.get('developerName') or 'IPA Universe'),
                    localizedDescription=desc, iconURL=img, icon=img, type=1,
                    versions=[release], version=version, versionDate=date,
                    size=size, downloadURL=url, down=url)


apps = {}
total = 0
missing_sizes = []
for number, batch in enumerate(pages(), 1):
    total += len(batch)
    for row in batch:
        app = convert(row)
        if not app and any(not v.get('size') for v in row['versions']):
            missing_sizes.append(row)
        if app:
            key = app['bundleIdentifier'].lower()
            if key not in apps or app['versionDate'] > apps[key]['versionDate']:
                apps[key] = app

print(number, 'pages,', total, 'listings,', len(apps), 'eligible apps', flush=True)
if number < 146:
    raise RuntimeError('Catalog appears truncated, keeping previous source')
if len(apps) < 3000:
    raise RuntimeError('Unexpectedly small catalog, keeping previous source')
recover(missing_sizes, apps, convert)
visible = filter_apps(list(apps.values()))
if not any(a['bundleID'] == BUNDLE for a in visible):
    alternate = replacement(apps.get(BUNDLE))
    if alternate:
        visible.append(alternate)
visible.sort(key=lambda a: a['name'].casefold())
visible.sort(key=lambda a: a['versionDate'], reverse=True)
name = 'IPA Universe (Unofficial)'
data = dict(name=name, identifier='io.github.ttvhipo.ipauniverse', sourceURL=source,
            website=site, iconURL=icon, META=dict(repoName=name, repoIcon=icon),
            apps=visible)
pathlib.Path('source.json').write_bytes(json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode())
print(len(visible), 'apps')
