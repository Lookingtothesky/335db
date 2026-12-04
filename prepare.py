import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

BASE = Path(__file__).parent
RAW = BASE / 'raw'

def read(name):
    with (RAW / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def write(name, rows, fields):
    with (BASE / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

def norm(s):
    s = unicodedata.normalize('NFKD', s or '').casefold()
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9]+', ' ', s)).strip()

def number(s, lo=None, hi=None):
    try:
        v = float(s)
        return v if (lo is None or v >= lo) and (hi is None or v <= hi) else None
    except (TypeError, ValueError):
        return None

def release(s):
    s = s.strip()
    if re.fullmatch(r'\d{4}', s):
        return s + '-01-01', 'year'
    if re.fullmatch(r'\d{4}-\d{2}', s):
        return s + '-01', 'month'
    try:
        return date.fromisoformat(s).isoformat(), 'day'
    except ValueError:
        return '', 'invalid'

primary = read('spotify_songs.csv')
country = read('SpotifyTopSongsByCountry - May 2020.csv')
features = {'danceability': (0,1), 'energy': (0,1), 'valence': (0,1),
            'speechiness': (0,1), 'acousticness': (0,1), 'instrumentalness': (0,1),
            'tempo': (0,None), 'duration_ms': (1,None), 'loudness': (None,None)}
by_id = defaultdict(list)
rejects = Counter()
for row in primary:
    rid = row['track_id'].strip()
    d, precision = release(row['track_album_release_date'])
    if not re.fullmatch(r'[A-Za-z0-9]{22}', rid):
        rejects['invalid_track_id'] += 1; continue
    if not d:
        rejects['invalid_release_date'] += 1; continue
    if d > '2019-12-31':
        rejects['post_2019_release'] += 1; continue
    if not row['track_name'].strip() or not row['track_artist'].strip():
        rejects['missing_name_or_artist'] += 1; continue
    if number(row['track_popularity'],0,100) is None:
        rejects['invalid_popularity'] += 1; continue
    if any(number(row[k], *bounds) is None for k,bounds in features.items()):
        rejects['invalid_or_missing_audio_feature'] += 1; continue
    row['_release'] = d
    row['_precision'] = precision
    by_id[rid].append(row)

tracks = []
genres = []
conflicts = Counter()
for rid, group in sorted(by_id.items()):
    # Playlist membership repeats a track. Prefer the most complete, then earliest source row.
    chosen = max(group, key=lambda r: sum(bool(v.strip()) for v in r.values() if isinstance(v,str)))
    for col in ['track_name','track_artist','track_popularity','track_album_release_date'] + list(features):
        if len({r[col].strip() for r in group}) > 1: conflicts[col] += 1
    track = {'track_id':rid, 'track_name':chosen['track_name'].strip(),
             'track_artist':chosen['track_artist'].strip(),
             'track_popularity':int(float(chosen['track_popularity'])),
             'album_release_date':chosen['_release'], 'album_release_date_precision':chosen['_precision'],
             'album_release_year':int(chosen['_release'][:4]),
             'popularity_observation_date':'',
             'popularity_date_status':'not_recorded_in_source',
             'source_playlist_rows':len(group)}
    for k in features:
        track[k] = number(chosen[k],*features[k])
    tracks.append(track)
    for g,sg in sorted({(r['playlist_genre'].strip(),r['playlist_subgenre'].strip()) for r in group}):
        if g and sg:
            genres.append({'track_id':rid,'playlist_genre':g,'playlist_subgenre':sg})

track_fields = list(tracks[0])
write('spotify_tracks_2019_release_eligible.csv',tracks,track_fields)
write('spotify_track_playlist_genres.csv',genres,['track_id','playlist_genre','playlist_subgenre'])
track_lookup = {t['track_id']:t for t in tracks}
joined = [dict(track_lookup[g['track_id']], **g) for g in genres]
write('spotify_tracks_with_playlist_genres_joined.csv', joined,
      track_fields + ['playlist_genre','playlist_subgenre'])

charts = []
chart_rejects = Counter()
seen = set()
for r in country:
    rank = number(r['Rank'],1,50)
    if not all(r[k].strip() for k in ['Country','Continent','Title','Artists']) or rank is None or rank != int(rank):
        chart_rejects['missing_core_or_invalid_rank'] += 1; continue
    key = (r['Country'].strip(), int(rank))
    if key in seen:
        chart_rejects['duplicate_country_rank'] += 1; continue
    seen.add(key)
    charts.append({'country':r['Country'].strip(),'continent':r['Continent'].strip(),
                   'rank':int(rank),'title':r['Title'].strip(),'artists':r['Artists'].strip(),
                   'album':r['Album'].strip(),'explicit':r['Explicit'].strip(),
                   'duration_source':r['Duration'].strip(),'observation_period':'May 2020',
                   'source_track_id':''})
write('spotify_country_charts_may2020_context.csv',charts,list(charts[0]))

# Exact normalized title + artist only; no fuzzy matches or assumed IDs.
lookup = defaultdict(set)
for t in tracks:
    lookup[(norm(t['track_name']),norm(t['track_artist']))].add(t['track_id'])
match_counts = Counter()
matched = []
join_audit = []
for c in charts:
    ids = lookup.get((norm(c['title']),norm(c['artists'])),set())
    if not ids: match_counts['unmatched_rows'] += 1
    elif len(ids)>1: match_counts['ambiguous_rows'] += 1
    else:
        match_counts['unique_match_rows'] += 1
        matched.append((c,next(iter(ids))))
    join_audit.append({'country':c['country'],'rank':c['rank'],'title':c['title'],
                       'artists':c['artists'],'observation_period':'May 2020',
                       'match_status':'unmatched' if not ids else ('ambiguous' if len(ids)>1 else 'unique'),
                       'candidate_track_count':len(ids),
                       'candidate_track_ids':'|'.join(sorted(ids))})
write('country_to_track_match_audit.csv',join_audit,list(join_audit[0]))

report = {'raw_primary_rows':len(primary),'primary_rows_rejected':dict(rejects),
          'primary_valid_rows':sum(map(len,by_id.values())), 'primary_unique_tracks':len(tracks),
          'primary_duplicate_playlist_rows_removed_from_track_table':sum(map(len,by_id.values()))-len(tracks),
          'primary_field_conflict_track_counts':dict(conflicts),
          'genre_membership_rows':len(genres), 'raw_country_rows':len(country),
          'joined_track_genre_rows':len(joined),
          'country_clean_rows':len(charts),'country_rejects':dict(chart_rejects),
          'country_distinct_countries_including_global':len({c['country'] for c in charts}),
          'join_title_artist_exact_normalized':dict(match_counts),
          'join_unique_match_rate_of_country_rows':round(len(matched)/len(charts),4),
          'join_unique_tracks':len({tid for _,tid in matched}),
          'primary_zero_popularity_tracks':sum(t['track_popularity']==0 for t in tracks),
          'primary_album_release_year_counts':dict(sorted(Counter(t['album_release_year'] for t in tracks).items())),
          'primary_sha256':hashlib.sha256((RAW/'spotify_songs.csv').read_bytes()).hexdigest(),
          'country_zip_sha256':hashlib.sha256((RAW/'country_may2020.zip').read_bytes()).hexdigest()}
(BASE/'quality_metrics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
