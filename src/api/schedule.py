"""Cache each PandaScore fixture list independently."""
from datetime import datetime, timedelta, timezone
from threading import Lock
from time import monotonic

import requests
from config.settings import pandascore_token
from schedule_data_contract import clean_schedule

_locks = {period: Lock() for period in ('past', 'running', 'upcoming')}
_caches = {period: {} for period in _locks}


def find_leagues(name):
    token = pandascore_token()
    if not token:
        return {'status': 'unconfigured', 'leagues': []}
    try:
        response = requests.get('https://api.pandascore.co/lol/leagues',
            headers={'Authorization': f'Bearer {token}'},
            params={'search[name]': name, 'per_page': 100}, timeout=(3, 6))
        response.raise_for_status()
        leagues = [{'id': row['id'], 'name': row['name']} for row in response.json()]
        return {'status': 'ok', 'leagues': leagues}
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return {'status': 'unavailable', 'leagues': []}


def fixture_feed(period, page=1, league_ids=(), year=None):
    token = pandascore_token()
    if not token:
        return {'status':'unconfigured','matches':[]}
    with _locks[period]:
        cache = _caches[period]
        key = (page, tuple(sorted(set(league_ids))), year)
        cached, expires = cache.get(key, (None, 0))
        if cached is not None and monotonic() < expires:
            return cached
        try:
            page_size = 50 if period == 'running' else 25
            params = {'per_page': page_size, 'page': page, 'sort': 'scheduled_at,id'}
            if league_ids:
                params['filter[league_id]'] = ','.join(str(i) for i in key[1])
            if year:
                zone = timezone(timedelta(hours=7))
                start = datetime(year, 1, 1, tzinfo=zone)
                end = start.replace(year=year+1) - timedelta(seconds=1)
                params['range[scheduled_at]'] = ','.join(
                    d.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') for d in (start, end))
            if period == 'past':
                params.update({'filter[status]': 'finished', 'sort': '-scheduled_at,-id'})
            response = requests.get(f'https://api.pandascore.co/lol/matches/{period}',
                headers={'Authorization':f'Bearer {token}'}, params=params,
                timeout=(3,6))
            response.raise_for_status()
            rows = response.json()
            matches = clean_schedule(rows)
        except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError):
            if cached and 'updated' in cached:
                result = {**cached,'status':'stale'}
            else:
                result = {'status':'unavailable','matches':[]}
            ttl = 60
        else:
            count = response.headers.get('X-Total', '')
            total = int(count) if count.isascii() and count.isdigit() else None
            has_more = page * page_size < total if total is not None else len(rows) == page_size
            result = dict(status='ok', matches=matches, has_more=has_more, total=total,
                          updated=datetime.now(timezone.utc).isoformat())
            ttl = 30 if period == 'running' else 300
        cache[key] = result, monotonic() + ttl
        if len(cache) > 85:
            del cache[next(iter(cache))]
        return result
