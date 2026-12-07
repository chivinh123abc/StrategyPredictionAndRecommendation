"""Cache PandaScore LoL logos for the tournament team directory."""
import json
import sys
import unicodedata
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from analysis_data import load_clean_tables
from config.settings import pandascore_token


def normalized(name):
    folded = name.casefold().replace('ø', 'o')
    return ''.join(c for c in unicodedata.normalize('NFKD', folded) if c.isalnum())


def main():
    _, matches, _ = load_clean_tables()
    names = sorted(matches.teamname.unique())
    index = defaultdict(dict)
    with requests.Session() as api:
        api.headers['Authorization'] = 'Bearer ' + pandascore_token()
        page = 1
        while True:
            resp = api.get('https://api.pandascore.co/lol/teams',
                           params={'page': page, 'per_page': 100, 'sort': 'id'}, timeout=20)
            resp.raise_for_status()
            rows = resp.json()
            for row in rows:
                if row.get('image_url'):
                    index[normalized(row['name'])][row['id']] = row
            if len(rows) < 100:
                break
            page += 1
    folder = ROOT / 'web/public/team-logos'
    folder.mkdir(exist_ok=True)
    manifest = {}
    with requests.Session() as cdn:
        for name in names:
            candidates = index[normalized(name)] or index[normalized(name + ' Esports')]
            if len(candidates) != 1:
                continue
            team = next(iter(candidates.values()))
            url = team['image_url']
            if urlsplit(url).hostname != 'cdn-api.pandascore.co':
                continue
            target = folder / f"{team['id']}.png"
            res = cdn.get(url, timeout=20)
            res.raise_for_status()
            with Image.open(BytesIO(res.content)) as source:
                logo = source.convert('RGBA')
                logo.thumbnail((144, 144), Image.Resampling.LANCZOS)
                logo.save(target, optimize=True)
            manifest[name] = '/team-logos/' + target.name
    (ROOT / 'web/src/team-logos.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(f'{len(manifest)}/{len(names)}')
    print(ascii(sorted(set(names)-manifest.keys())))


if __name__ == '__main__':
    main()
