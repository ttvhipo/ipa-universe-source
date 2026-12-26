from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

import requests
from health import public


def measure(url):
    try:
        with requests.Session() as client:
            client.trust_env = False
            for _ in range(7):
                if not public(url):
                    return
                with client.get(url, stream=True, allow_redirects=False, timeout=(6, 10),
                                headers={'Range':'bytes=0-3','Accept-Encoding':'identity'}) as r:
                    if r.is_redirect:
                        url = urljoin(url, r.headers['Location'])
                        continue
                    if r.status_code not in (200, 206) or next(r.iter_content(4), b'') != b'PK\x03\x04':
                        return
                    value = (r.headers.get('Content-Range', '').split('/')[-1] if r.status_code == 206
                             else r.headers.get('Content-Length', ''))
                    if value.isdecimal() and 4 < int(value) < 2**53:
                        return int(value)
                    return
    except (requests.RequestException, OSError, ValueError):
        return


def recover(rows, apps, convert):
    candidates = {}
    for row in rows:
        key = str(row.get('bundleID') or '').strip().lower()
        if key in apps:
            continue
        for v in reversed(row['versions']):
            if v.get('size'):
                continue
            app = convert(dict(row, versions=[dict(v, size=1)]))
            if app:
                candidates[key] = app
                break
    with ThreadPoolExecutor(3) as pool:
        for (key, app), size in zip(candidates.items(), pool.map(measure, [a['downloadURL'] for a in candidates.values()])):
            if size:
                app['size'] = app['versions'][0]['size'] = size
                apps[key] = app
    print('Size recovery:', len(candidates), 'candidates,', len(apps), 'apps after recovery')
