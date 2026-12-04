# COMM 335 data handoff

## What is ready

| Task | Status | File or result |
|---|---|---|
| Collect datasets | Done | Original primary CSV and Kaggle country-chart ZIP are in `raw/`. |
| Clean and standardize | Done | 27,730 distinct main-table tracks; standardized dates, numeric fields, names, IDs. |
| Handle duplicates | Done | 4,318 repeated playlist rows collapsed in the main track table; genre memberships preserved. |
| Join tables | Done for track-to-playlist genre | `spotify_tracks_with_playlist_genres_joined.csv` is the combined detail file. The Power BI model should use `spotify_tracks_2019_release_eligible.csv` and `spotify_track_playlist_genres.csv` with a one-to-many relationship on `track_id`. |
| Geographic join | Evaluated, not built | The May 2020 chart has no track IDs; only 425/3,150 chart rows uniquely text-match. It remains separate context. |
| Shared measures | Definitions ready | `POWER_BI_MEASURES.md` has reusable DAX measures; they must be pasted into Power BI after import. No `.pbix` was supplied to install them in. |

## Required characteristics check

The main track table has `track_id`, `track_name`, `track_artist`, `track_popularity`, `danceability`, `energy`, `valence`, `speechiness`, `tempo`, `duration_ms`, `loudness`, `acousticness`, and `instrumentalness`. Genre and subgenre are in the related membership table and in the pre-joined detail file. No required field is missing from an included main-table track.

## 2019 scope check

The main table excludes album release dates after 2019-12-31, but **the popularity observation date is absent from the raw source**. This package is release-eligible for a 2019-focused historical sample; it is not verified as 2019-observed popularity. Older releases remain, because release year is different from observation year. The country chart is explicitly May 2020 and cannot answer 2019 regional questions.

## Recommended import

Import the main track table and genre membership table into Power BI. Use `Tracks[track_id]` (one) to `TrackGenres[track_id]` (many), single-direction filtering. Name the tables as specified in `POWER_BI_MEASURES.md`, then add those measures. Import the country chart as a separate, disconnected context table if needed. The pre-joined file is useful for inspection and export, but the related-table model is safer for overall track statistics.

## Reproducibility and checks

`prepare.py` rebuilds every clean CSV from the saved raw files. `quality_metrics.json` records counts, matching outcomes, and raw SHA-256 hashes. `METHODOLOGY_AND_QUALITY.md` explains the transformations and limitations.
