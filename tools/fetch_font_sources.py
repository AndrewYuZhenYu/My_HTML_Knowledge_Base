"""Explicit network-only acquisition; normal website/font builds never call this.

python tools/fetch_font_sources.py
Official ZIP members are read by HTTP Range and ZIP CRC, avoiding a 134 MiB download.
The source lock also verifies extracted file SHA256 on subsequent acquisitions.
"""
from pathlib import Path
import hashlib
import io
import json
import time
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.build-deps/font-sources'
LOCK = ROOT / 'tools/font_sources.json'


def request(url, **kwargs):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'HKB-font-build', **kwargs.pop('headers', {})}, **kwargs), timeout=120)


class RemoteZip(io.RawIOBase):
    def __init__(self, url):
        self.url = url; self.pos = 0
        with request(url, method='HEAD') as response:
            self.size = int(response.headers['Content-Length'])

    def seek(self, offset, whence=0):
        self.pos = offset if whence == 0 else self.pos + offset if whence == 1 else self.size + offset
        return self.pos

    def tell(self):
        return self.pos

    def read(self, size=-1):
        size = min(self.size - self.pos, size if size >= 0 else self.size)
        if size <= 0:
            return b''
        with request(self.url, headers={'Range': f'bytes={self.pos}-{self.pos + size - 1}'}) as response:
            if response.status != 206:
                raise RuntimeError('Official server did not honor HTTP Range')
            data = response.read()
        if len(data) != size:
            raise RuntimeError('Incomplete HTTP Range response')
        self.pos += len(data)
        return data


def main():
    lock = json.loads(LOCK.read_text(encoding='utf-8')); CACHE.mkdir(parents=True, exist_ok=True)
    for item in lock['sources']:
        dest = CACHE / item['file']
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest() == item['sha256']:
            print('cached', dest.name, flush=True); continue
        for attempt in range(3):
            try:
                if item.get('member'):
                    with zipfile.ZipFile(RemoteZip(item['url'])) as archive:
                        data = archive.read(item['member'])
                else:
                    with request(item['url']) as response:
                        data = response.read()
                if hashlib.sha256(data).hexdigest() != item['sha256']:
                    raise RuntimeError('SHA256 mismatch: ' + item['file'])
                dest.write_bytes(data); print('fetched', dest.name, len(data), flush=True); break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2)


if __name__ == '__main__':
    main()
