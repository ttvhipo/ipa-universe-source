import json
import subprocess
from concurrent.futures import ThreadPoolExecutor


def fetch(i):
    url = f'https://www.ipauniverse.com/split_groups/group_{i}.json'
    body = subprocess.check_output(['curl', '-sSL', '--retry', '3', '--max-time', '60',
                                    '--max-filesize', '24000000', '--proto', '=https',
                                    '-w', '%{http_code}', url])
    status, data = body[-3:], body[:-3]
    if status in (b'404', b'410'):
        return []
    if status != b'200':
        raise RuntimeError(f'Page {i} returned {status}')
    if data.lstrip().lower().startswith(b'<!doctype html') and b'split_groups/group_' in data:
        return []
    items = json.loads(data)
    if not isinstance(items, list):
        raise ValueError(f'Unexpected response for page {i}')
    return items


def pages(load=fetch):
    start = 1
    gap = None
    with ThreadPoolExecutor(4) as pool:
        while True:
            for i, rows in enumerate(pool.map(load, range(start, start + 4)), start):
                if not rows:
                    if gap:
                        return
                    gap = i
                elif gap:
                    raise RuntimeError(f'Missing intermediate catalog page {gap}')
                else:
                    yield rows
            start += 4
