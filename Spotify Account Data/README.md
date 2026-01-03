# Spotify Account Data

Place your Spotify account data files here.

## Setup Instructions

1. Request your data from [Spotify Privacy Settings](https://www.spotify.com/account/privacy/) - select "Account data"
2. Wait for email with download link (5-30 days)
3. Download and extract the ZIP file
4. Copy the following files to this directory:
   - `StreamingHistory_music_0.json`
   - `StreamingHistory_podcast_0.json`
   - `StreamingHistory_audiobook_0.json`
   - `Playlist1.json`
   - `YourLibrary.json`

## Example Files

This directory contains example files with `_example.json` suffix showing the expected data format:
- `StreamingHistory_music_0_example.json`
- `StreamingHistory_podcast_0_example.json`
- `StreamingHistory_audiobook_0_example.json`
- `Playlist1_example.json`
- `YourLibrary_example.json`

You can use these as references for the data structure, but **replace them with your actual Spotify data** for analysis.

## Privacy Note

Your actual data files (without `_example` suffix) are excluded from git via `.gitignore` to protect your privacy. Never commit your personal Spotify data!
