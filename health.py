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
                                    headers={'Range': 'bytes=0-3', 'Accept-Encoding': 'identity'},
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
                if r.status_code not in (200, 206):
                    return 'unknown'
                head = next(r.iter_content(4), b'')
                return 'ok' if head == b'PK\x03\x04' else 'invalid'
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


def update(apps, results, old, now):
    failures = {}
    hidden = set()
    for url, result in results.items():
        key = hashlib.sha256(url.encode()).hexdigest()
        prior = old.get(key, {})
        if result == 'ok':
            continue
        if result in ('unknown', 'limited'):
            entry = prior
        else:
            since = prior.get('since', now)
            entry = dict(since=since, hidden=bool(prior.get('hidden') or
                         result == 'missing' or now - since >= 43200))
        if entry:
            failures[key] = entry
            if entry.get('hidden'):
                hidden.add(url)
    return [a for a in apps if a['downloadURL'] not in hidden], failures


def filter_apps(apps):
    old = json.loads(state.read_bytes()) if state.exists() else {}
    results = scan(a['downloadURL'] for a in apps)
    missing = [u for u, status in results.items() if status == 'missing']
    if missing:
        time.sleep(5)
        results.update(scan(missing))
    print('Link results', dict(Counter(results.values())), flush=True)
    visible, failures = update(apps, results, old, int(time.time()))
    if len(visible) < len(apps) * .5:
        raise RuntimeError('Over half the catalog failed. Keeping previous source.')
    state.write_text(json.dumps(failures, sort_keys=True, indent=2) + '\n')
    return visible
