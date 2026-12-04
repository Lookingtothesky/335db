# COMM 335 Spotify data preparation

## Decision for the research question

The cleaned primary table contains Spotify track popularity and audio characteristics for tracks whose **album release date is no later than 2019-12-31**. The source has **no popularity observation date**. Consequently, the table cannot verify that its scores were measured in 2019. The release-date condition is an eligibility filter, not proof of the year of the popularity measurement. The source was published by TidyTuesday on 2020-01-21, but the raw file also contains 785 rows with 2020 album release dates, so its exact extraction or score date should not be inferred from the publication date.

Use the question “Which musical characteristics are associated with higher Spotify track popularity in this historical playlist sample?” unless a separately dated 2019 popularity source is obtained. If the assignment requires the literal phrase “In 2019,” the current data do not fully answer it. Associations are descriptive, not causal. Spotify popularity is a global track score, not a country-specific score.

## Sources and observation periods

| Source | File saved here | Evidence and limitation |
|---|---|---|
| [TidyTuesday Spotify songs CSV](https://github.com/rfordatascience/tidytuesday/blob/main/data/2020/2020-01-21/spotify_songs.csv) and [dictionary](https://github.com/rfordatascience/tidytuesday/blob/main/data/2020/2020-01-21/readme.md), corresponding to the requested [Kaggle listing](https://www.kaggle.com/datasets/joebeachcapital/30000-spotify-songs) | `raw/spotify_songs.csv` | 32,833 rows, 23 columns. It includes `track_popularity`, audio features, track ID, and playlist genre/subgenre. No popularity observation date. This copy was obtained from TidyTuesday rather than a direct Kaggle download; byte-for-byte identity with the Kaggle upload was not verified. |
| [Kaggle country chart listing](https://www.kaggle.com/datasets/hkapoor/spotify-top-songs-by-country-may-2020) | `raw/country_may2020.zip` and extracted CSV | The publisher labels the chart May 2020. It has 3,150 rows: Top 50 for 62 countries plus Global. Its eight columns have no Spotify track ID, chart day, stream count, or popularity score. It cannot represent 2019 regional popularity. |

Raw file SHA-256 values and exact counts are in `quality_metrics.json`. `raw/country_metadata.json` preserves the Kaggle dataset description consulted for the second source.

## Power BI files and relationships

- `spotify_tracks_2019_release_eligible.csv`: one row per Spotify track ID; the **main analysis table**. Fields include track ID, name, artist, popularity, album release date/year and date precision, danceability, energy, valence, speechiness, tempo, duration in milliseconds, loudness, acousticness, and instrumentalness. The popularity date field is blank and its status is `not_recorded_in_source` by design.
- `spotify_track_playlist_genres.csv`: distinct track-to-playlist-genre/subgenre memberships. Join on `track_id` only when breaking down genre. These are **playlist labels**, not necessarily intrinsic or exclusive track genres; a track can belong to multiple playlists, so summing across genres can count it more than once.
- `spotify_tracks_with_playlist_genres_joined.csv`: pre-joined track and playlist genre/subgenre detail, with all requested popularity and audio fields in one file. It has 32,048 rows because some tracks have multiple genre memberships. For overall track counts and averages, use the one-row-per-track main table; the joined table can otherwise weight repeated tracks more heavily.
- `spotify_country_charts_may2020_context.csv`: separate May 2020 country chart table with country, continent, rank, song metadata, and a constant observation-period label. `Global` is a chart category, not a country. Do not relate it to the main table for a 2019 popularity analysis.
- `country_to_track_match_audit.csv`: diagnostic matching table, not a relationship table. It shows unique, ambiguous and unmatched title/artist matches. The source chart has no actual track ID.

For a simple Power BI model, import the tracks and genre membership tables, set `track_id` as text, and create a one-to-many relationship from tracks to genre memberships. Import the May 2020 country table separately, without a relationship to tracks. Do not aggregate `track_popularity` by summing it; use averages, medians, distributions, or track counts.

## Cleaning rules and results

| Check | Result |
|---|---:|
| Primary raw rows | 32,833 |
| Removed because album release date is in 2020 | 785 |
| Other invalid IDs, dates, popularity, names, or required audio features | 0 |
| Eligible source playlist rows | 32,048 |
| Repeated playlist rows collapsed to one row per track ID | 4,318 |
| Main-table distinct tracks | 27,730 |
| Track-to-genre/subgenre membership rows retained | 32,048 |
| Main-table tracks with popularity of zero | 2,619 |
| Main-table tracks with album release year 2019 | 7,406 |
| Country chart raw and clean rows | 3,150 |
| Country chart rows removed | 0 |

IDs were trimmed and validated as 22 alphanumeric characters. Numeric values were parsed and checked: popularity 0–100, six bounded audio features 0–1, positive duration and nonnegative tempo. Names and artists were trimmed. Album release dates were standardized to ISO format, with a precision field for year-only and month-only values. No track-level conflicts in name, artist, popularity, release date, or required audio feature values were found among repeated primary rows. Zero popularity was retained because it is a valid source value, though the reason for zero is not documented.

The source has multiple rows per track because a recording can appear in multiple playlists. The main table selects one consistent row per track ID, and the genre table preserves all distinct playlist genre/subgenre memberships. The 2019 album release filter is intentionally **not** limited to songs released in 2019: older songs may have been popular in the sample. A stricter 2019-release subset would answer a different question.

## Geographic matching test

Matching used normalized title plus artist: Unicode accents removed, lowercased, punctuation converted to spaces, and whitespace collapsed. It was tested only against the main release-eligible track table. No fuzzy matches were accepted.

| Match status | May 2020 chart rows |
|---|---:|
| Exactly one candidate track ID | 425 (13.5%) |
| More than one candidate track ID | 159 (5.0%) |
| No candidate | 2,566 (81.5%) |

The 425 uniquely matched chart rows cover just 47 distinct main-table tracks. A repeated song across countries creates several chart rows. Even a unique text match is not definitive proof that the chart's recording is the same Spotify track, because the chart source provides no ID. Therefore no geographic lookup was produced. The May 2020 data are contextual only and must never be labeled “2019 regional popularity.”

## Reproduction

Run `python3 prepare.py` in this folder after placing the two raw CSV files in `raw/`. The script writes the four Power BI-ready CSVs and `quality_metrics.json` using only Python's standard library. Files use UTF-8 with BOM for smooth Power BI/Excel import. The source archives and preparation script are included for auditability.
