# Shared Power BI measures

Import the CSVs with these table names:

- `Tracks` = `spotify_tracks_2019_release_eligible.csv`
- `TrackGenres` = `spotify_track_playlist_genres.csv`
- `CountryCharts_May2020` = `spotify_country_charts_may2020_context.csv`

Set `track_id` to Text in both track tables. Create a one-to-many relationship `Tracks[track_id]` → `TrackGenres[track_id]`, with single-direction filtering. Keep `CountryCharts_May2020` disconnected. Add the following measures to `Tracks`, one at a time. `TREATAS` makes genre slicers work without a bidirectional relationship and counts each track once when multiple genre memberships are selected.

```DAX
Track Count =
CALCULATE (
    DISTINCTCOUNT ( Tracks[track_id] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Popularity =
CALCULATE (
    AVERAGE ( Tracks[track_popularity] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Median Popularity =
CALCULATE (
    MEDIAN ( Tracks[track_popularity] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Danceability =
CALCULATE (
    AVERAGE ( Tracks[danceability] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Energy =
CALCULATE (
    AVERAGE ( Tracks[energy] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Valence =
CALCULATE (
    AVERAGE ( Tracks[valence] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Speechiness =
CALCULATE (
    AVERAGE ( Tracks[speechiness] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Acousticness =
CALCULATE (
    AVERAGE ( Tracks[acousticness] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Instrumentalness =
CALCULATE (
    AVERAGE ( Tracks[instrumentalness] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Tempo BPM =
CALCULATE (
    AVERAGE ( Tracks[tempo] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Duration Minutes =
CALCULATE (
    AVERAGE ( Tracks[duration_ms] ) / 60000,
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

```DAX
Average Loudness dB =
CALCULATE (
    AVERAGE ( Tracks[loudness] ),
    TREATAS ( VALUES ( TrackGenres[track_id] ), Tracks[track_id] )
)
```

Add this measure to the separate May 2020 chart table if using it for contextual visuals:

```DAX
May 2020 Chart Entries = COUNTROWS ( CountryCharts_May2020 )
```

These are reusable measure definitions, not measures already installed in a `.pbix` file. No Power BI report was provided, so the model relationship and DAX still need to be added in Power BI. Do not label any of these popularity measures as observed in 2019; the source does not record a popularity observation date. The May 2020 measure is for the separate chart only.
