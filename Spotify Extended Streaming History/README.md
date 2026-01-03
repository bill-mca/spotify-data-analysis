# Spotify Extended Streaming History

Place your extended streaming history files here.

## Setup Instructions

1. Request your data from [Spotify Privacy Settings](https://www.spotify.com/account/privacy/) - select "Extended streaming history"
2. Wait for email with download link (up to 30 days)
3. Download and extract the ZIP file
4. Copy all the `Streaming_History_Audio_*.json` files to this directory

The files will be named something like:
- `Streaming_History_Audio_2021-2022_0.json`
- `Streaming_History_Audio_2022-2024_1.json`
- `Streaming_History_Audio_2024-2025_2.json`
- etc.

## Example Files

This directory contains example files with `_example.json` suffix showing the expected data format:
- `Streaming_History_Audio_2021-2022_0_example.json`
- `Streaming_History_Audio_2022-2024_1_example.json`
- `Streaming_History_Audio_2024-2025_2_example.json`

You can use these as references for the data structure, but **replace them with your actual Spotify data** for analysis.

## What's Different from Basic History?

Extended streaming history includes:
- Complete listening history (not just last year)
- Platform information (device types)
- IP addresses (anonymized in examples)
- Skip behavior (did you skip the track?)
- Reason for starting/ending tracks
- Shuffle mode status
- Much more detailed timestamps

This provides much richer data for analysis compared to the basic account data.

## Privacy Note

Your actual data files (without `_example` suffix) are excluded from git via `.gitignore` to protect your privacy. The extended history contains IP addresses and detailed listening patterns - keep it safe!
