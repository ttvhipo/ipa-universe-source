"""Check public HTTPS downloads without fetching entire IPAs."""
import hashlib
import ipaddress
import json
import socket
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from pathlib import Path
from threading import BoundedSemaphore, local
from urllib.parse import urljoin, urlsplit

import requests

state = Path('failures.json')
workers = local()


def public(url):
    u = urlsplit(url)
    return (u.scheme == 'https' and u.hostname and not u.username and
            u.port in (None, 443) and all(ipaddress.ip_address(a[4][0]).is_global
            for a in socket.getaddrinfo(u.hostname, 443)))


def probe(url):
    if not hasattr(workers, 'client'):
        workers.client = requests.Session()
        workers.client.trust_env = False
    try:
        for _ in range(7):
            if not public(url):
                return 'invalid'
            with workers.client.get(url, stream=True, allow_redirects=False,
                                    headers={'User-Agent': 'IPAUniverseSource/1.0 CFNetwork', 'Accept-Encoding': 'identity'},
                                    timeout=(6, 10)) as r:
                if r.is_redirect:
                    url = urljoin(url, r.headers['Location'])
                    continue
                if r.status_code in (404, 410):
                    return 'missing'
                if r.status_code in (401, 403, 451):
                    return 'blocked'
                if r.status_code == 429:
                    return 'limited'
                if r.status_code != 200:
                    return 'unknown'
                head = next(r.iter_content(4), b'')
                if head != b'PK\x03\x04':
                    return 'invalid'
                size = int(r.headers.get('Content-Length', 0))
                if 'Content-Length' in r.headers and not 1024 <= size < 2**53:
                    return 'invalid'
                return ('ok', size)
    except (requests.RequestException, OSError, ValueError):
        pass
    return 'unknown'


def scan(urls):
    groups = defaultdict(list)
    for url in dict.fromkeys(urls):
        groups[urlsplit(url).hostname].append(url)
    slots = {h: BoundedSemaphore(3) for h in groups}
    paused = set()

    def check(url):
        host = urlsplit(url).hostname
        with slots[host]:
            if host in paused:
                return 'limited'
            result = probe(url)
            if result == 'limited':
                paused.add(host)
            time.sleep(.25)
            return result

    queue = [u for row in zip_longest(*groups.values()) for u in row if u]
    with ThreadPoolExecutor(12) as pool:
        return dict(zip(queue, pool.map(check, queue)))


def update(apps, results):
    visible = []
    failures = {}
    for app in apps:
        url = app['downloadURL']
        result = results[url]
        if isinstance(result, tuple) and result[0] == 'ok':
            if result[1]:
                app['size'] = app['versions'][0]['size'] = result[1]
            visible.append(app)
        else:
            failures[hashlib.sha256(url.encode()).hexdigest()] = result
    return visible, failures


def filter_apps(apps):
    results = scan(a['downloadURL'] for a in apps)
    retry = [u for u, status in results.items() if status == 'unknown']
    if retry and len(retry) < 200:
        time.sleep(5)
        results.update(scan(retry))
    print('Link results', dict(Counter('ok' if isinstance(v, tuple) else v for v in results.values())), flush=True)
    visible, failures = update(apps, results)
    if len(visible) < len(apps) * .5:
        raise RuntimeError('Over half the catalog failed. Keeping previous source.')
    state.write_text(json.dumps(failures, sort_keys=True, indent=2) + '\n')
    return visible
