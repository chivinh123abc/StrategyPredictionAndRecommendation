"""Normalize a PandaScore page into public fixture rows, preserving provider order."""


def _text(value):
    return value.strip() or None if isinstance(value, str) else None


def _finished_games(raw_games, team_names):
    games = {}
    for g in raw_games if isinstance(raw_games, list) else []:
        if not isinstance(g, dict) or g.get('status') != 'finished':
            continue
        gid = g.get('id')
        if type(gid) is not int or gid <= 0:
            continue
        winner = g.get('winner')
        winner_id = winner.get('id') if isinstance(winner, dict) else None
        position = g.get('position')
        games[gid] = dict(id=gid, number=position if type(position) is int else None,
                          winner=team_names.get(winner_id) if type(winner_id) is int else None,
                          forfeit=g.get('forfeit') is True, start=_text(g.get('begin_at')))
    return sorted(games.values(), key=lambda g:(g['number'] is None, g['number'], g['id']))


def clean_schedule(rows):
    if not isinstance(rows, list):
        raise ValueError('Invalid schedule page')
    matches = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        match_id = row.get('id')
        if type(match_id) is not int or match_id <= 0 or match_id in seen:
            continue
        seen.add(match_id)
        teams = []
        team_names = {}
        codes = []
        logos = []
        scores = []
        results = row.get('results')
        points = {r['team_id']: r['score'] for r in results
                  if isinstance(r, dict) and type(r.get('team_id')) is int
                  and type(r.get('score')) is int and r['score'] >= 0} if isinstance(results, list) else {}
        opponents = row.get('opponents')
        for entry in opponents if isinstance(opponents, list) else []:
            opponent = entry.get('opponent') if isinstance(entry, dict) else None
            teams.append(_text(opponent.get('name')) if isinstance(opponent, dict) else None)
            codes.append(_text(opponent.get('acronym')) if isinstance(opponent, dict) else None)
            logo = _text(opponent.get('image_url')) if isinstance(opponent, dict) else None
            logos.append(logo if logo and logo.startswith('https://') else None)
            team_id = opponent.get('id') if isinstance(opponent, dict) else None
            if type(team_id) is int:
                team_names[team_id] = teams[-1]
            scores.append(points.get(team_id) if type(team_id) is int else None)
        league = row.get('league')
        tournament = row.get('tournament')
        count = row.get('number_of_games')
        matches.append(dict(id=match_id, teams=teams, codes=codes, name=_text(row.get('name')),
                            games=_finished_games(row.get('games'), team_names),
                            stage=_text(tournament.get('name')) if isinstance(tournament, dict) else None,
                            league=_text(league.get('name')) if isinstance(league, dict) else None,
                            league_id=league.get('id') if isinstance(league, dict) else None,
                            start=_text(row.get('scheduled_at')) or _text(row.get('begin_at')),
                            status=_text(row.get('status')), logos=logos,
                            scores=scores if row.get('status') in ('finished', 'running') and len(scores) == 2 and None not in scores else None,
                            format=count if type(count) is int and count > 0 else None))
    if rows and not matches:
        raise ValueError('No identifiable fixtures in nonempty page')
    return matches
