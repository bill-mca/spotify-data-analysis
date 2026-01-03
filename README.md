# Spotify Data Analysis Toolkit

A comprehensive Python toolkit for analyzing your Spotify listening history, playlists, podcasts, and audiobooks. Perfect for users migrating to self-hosted music services or anyone curious about their listening habits.

This package was entirely vibe-coded by Claude Sonnet 4.5 in late December 2025. I have not thoroughly audited the code but the analysis results seemed correct so I'm releasing the scripts so that others can use them. It might be cool to convert this to javascript so that users could access a static site and then use the scripts from within their own web browser to analyse the JSONs that they requested from Spotify.

## Features

- **Music Analysis**: Detailed insights into your listening patterns, top artists, albums, and tracks
- **Podcast Analysis**: Discover your podcast listening habits and favorite shows
- **Audiobook Analysis**: Track your audiobook consumption and favorite authors
- **Playlist Export**: Export all playlists to text, CSV, and M3U formats
- **Temporal Patterns**: Understand when and how you listen (hourly, daily, yearly trends)
- **Skip Behavior**: Analyze which artists you skip vs complete
- **Platform Usage**: See which devices you use most
- **All-Time Rankings**: Generate comprehensive top 100 lists for building a music library

## Prerequisites

- Python 3.6 or higher
- Your Spotify data export (see below)
- No external dependencies required (uses only Python standard library)

## Getting Your Spotify Data

### Option 1: Basic Data (Quick - 5 days)

1. Go to your [Spotify Account Privacy Settings](https://www.spotify.com/account/privacy/)
2. Scroll to "Download your data"
3. Request "Account data"
4. Wait 5-30 days for email with download link
5. Download and extract the ZIP file

This gives you basic streaming history for the last year.

### Option 2: Extended Streaming History (Detailed - 30 days)

1. Go to your [Spotify Account Privacy Settings](https://www.spotify.com/account/privacy/)
2. Scroll to "Download your data"
3. Request "Extended streaming history"
4. Wait up to 30 days for email with download link
5. Download and extract the ZIP file

This gives you complete detailed streaming history including skip behavior, platforms, and timestamps.

**Recommendation**: Request both! The Extended history provides much richer data for analysis.

## Setup

1. Clone this repository:
```bash
git clone https://github.com/yourusername/spotify-data-analysis.git
cd spotify-data-analysis
```

2. Extract your Spotify data export and organize the files:
```
spotify-data-analysis/
├── Spotify Account Data/           # From "Account data" export
│   ├── StreamingHistory_music_0.json
│   ├── StreamingHistory_podcast_0.json
│   ├── StreamingHistory_audiobook_0.json
│   ├── Playlist1.json
│   └── YourLibrary.json
└── Spotify Extended Streaming History/  # From "Extended streaming history" export
    ├── Streaming_History_Audio_2021-2022_0.json
    ├── Streaming_History_Audio_2022-2024_1.json
    └── Streaming_History_Audio_2024-2025_2.json
```

**Note**: Example data files are provided in these directories. Replace them with your actual Spotify data exports.

3. You're ready to run the scripts!

## Usage

### 1. Explore Your Data

Get a quick overview of all available data:

```bash
python3 explore_data.py
```

**What it shows:**
- Total listening time and entry counts
- Top artists, tracks, and albums summary
- Available playlists and library items
- Analysis opportunities

### 2. Analyze Listening Patterns

Deep dive into your music listening habits:

```bash
python3 analyze_listening_patterns.py
```

**What it analyzes:**
- Yearly listening trends and evolution
- Day of week preferences
- Hourly listening distribution
- Skip behavior patterns
- How you start and end tracks (shuffle, playlist, etc.)

**Example output:**
```
YEARLY LISTENING ANALYSIS
2024:
  Total plays: 8219
  Total hours: 567.33
  Top 5 artists:
    - Artist Name: 922 plays
    - Another Artist: 572 plays
    ...
```

### 3. Analyze Podcasts

Understand your podcast consumption:

```bash
python3 analyze_podcasts.py
```

**What it analyzes:**
- Total episodes and listening time
- Top podcasts by plays and time
- Temporal patterns (when you listen)
- Most replayed episodes
- Longest listening sessions

**Output:** `analysis_results/PODCAST_ANALYSIS.txt` and `podcast_stats.csv`

### 4. Analyze Audiobooks

Track your audiobook listening:

```bash
python3 analyze_audiobooks.py
```

**What it analyzes:**
- Total chapters and listening time
- Top audiobooks and authors
- Listening progress
- Temporal patterns
- Longest sessions

**Output:** `analysis_results/AUDIOBOOK_ANALYSIS.txt` and `audiobook_stats.csv`

### 5. Generate All-Time Rankings

Create comprehensive rankings for building a music library:

```bash
python3 top_all_time.py
```

**What it generates:**
- Top 100 artists (by plays and listening time)
- Top 100 albums
- Top 200 tracks
- Purchase recommendations with listening hours

**Output:** `analysis_results/ALL_TIME_RANKINGS.txt` plus CSV files for each category

**Perfect for:** Deciding which music to buy when building a local music library!

### 6. Export Playlists

Convert all playlists to portable formats:

```bash
python3 playlist_exporter.py
```

**Exports to:**
- **Text files**: Human-readable, one per playlist
- **CSV files**: Spreadsheet-compatible (individual + master CSV)
- **M3U playlists**: Compatible with most music players

**Output:** `exported_playlists/` with subdirectories for each format

## Understanding Your Data

### Data Files Explained

**Basic Streaming History** (`Spotify Account Data/`):
- Simpler format with artist, track, and play time
- Usually covers the last year
- Includes music, podcasts, and audiobooks separately

**Extended Streaming History** (`Spotify Extended Streaming History/`):
- Detailed format with platform, IP address, skip info, timestamps
- Can include your entire Spotify history
- Better for deep analysis

### Key Metrics

- **ms_played**: Milliseconds played (divide by 60000 for minutes)
- **reason_start**: How the track started (playbtn, trackdone, clickrow, etc.)
- **reason_end**: How it ended (trackdone, endplay, fwdbtn, etc.)
- **skipped**: Whether you skipped before completion
- **shuffle**: Whether shuffle was on

## Output Files

All analysis results are saved to `analysis_results/`:

- `ALL_TIME_RANKINGS.txt` - Comprehensive rankings report
- `top_artists.csv` - All artists ranked by plays and time
- `top_albums.csv` - All albums ranked
- `top_tracks.csv` - All tracks ranked
- `PODCAST_ANALYSIS.txt` - Podcast listening report
- `podcast_stats.csv` - Podcast data in CSV format
- `AUDIOBOOK_ANALYSIS.txt` - Audiobook listening report
- `audiobook_stats.csv` - Audiobook data in CSV format

## Use Cases

### Migrating to Self-Hosted Music

1. Run `top_all_time.py` to get purchase recommendations
2. Use the top artists/albums list to prioritize your music library
3. Export playlists with `playlist_exporter.py` for recreation on new platform

### Understanding Your Taste

1. Run `analyze_listening_patterns.py` to see how your taste evolves
2. Check skip behavior to find artists you truly love
3. Analyze temporal patterns to understand your listening moods

### Building Playlists

1. Use the top tracks rankings to create "best of" playlists
2. Check temporal patterns to create context-appropriate playlists (morning, evening, workout, etc.)
3. Export existing playlists for backup

## Troubleshooting

### "File not found" errors

Make sure your data directories match exactly:
- `Spotify Account Data/` (with capital S, A, D)
- `Spotify Extended Streaming History/` (with capital S, E, S, H)

### No extended history data

If you only have basic account data, the scripts will still work but with less detailed analysis. The extended history provides richer insights.

### Empty analysis results

Check that your JSON files are in the correct locations and not empty. The example files should be replaced with your actual Spotify exports.

## Privacy & Security

- **All processing is local** - no data is sent anywhere
- **Keep your data safe** - the `.gitignore` excludes your personal data from version control
- **IP addresses and identifiers** are in the extended history - keep these files private!

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. Some ideas:

- Additional analysis types (genre analysis, mood patterns)
- Visualization tools (charts, graphs)
- Export to additional formats
- Integration with music library managers

## License

MIT License - feel free to use and modify for your own purposes.

## Acknowledgments

Created to help Spotify users maintain their listening data when migrating to self-hosted solutions or simply to better understand their music habits.

## FAQ

**Q: How long does it take to get my data?**
A: Account data: 5-30 days. Extended history: up to 30 days. Request both at once!

**Q: What if I don't have extended history?**
A: The scripts work with just account data, but extended history provides much richer analysis.

**Q: Can I analyze just podcasts or audiobooks?**
A: Yes! Each script can run independently.

**Q: Will this work with other music services?**
A: Currently designed for Spotify data format, but could be adapted for other services with similar export formats.

**Q: How much data will I have?**
A: Varies greatly by usage. Heavy users might have 40,000+ entries spanning years.

## Support

If you encounter issues or have questions:
1. Check that your data files are in the correct format
2. Verify file paths match the expected structure
3. Open an issue on GitHub with details about the error

Happy analyzing! 🎵
