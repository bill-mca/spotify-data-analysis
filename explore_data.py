#!/usr/bin/env python3
"""
Spotify Data Explorer
This script analyzes all Spotify data exports to understand what's available
and identify opportunities for deeper analysis.
"""

import json
import os
from datetime import datetime
from collections import Counter
from pathlib import Path

def load_json(filepath):
    """Load a JSON file safely."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def explore_basic_streaming_history(base_path):
    """Analyze the basic streaming history from Account Data."""
    print("\n" + "="*80)
    print("BASIC STREAMING HISTORY ANALYSIS")
    print("="*80)

    for file_type in ['music', 'podcast', 'audiobook']:
        filepath = os.path.join(base_path, f'StreamingHistory_{file_type}_0.json')
        if not os.path.exists(filepath):
            continue

        data = load_json(filepath)
        if not data:
            continue

        print(f"\n{file_type.upper()} Streaming History:")
        print(f"  Total entries: {len(data)}")

        if data:
            # Calculate total listening time
            total_ms = sum(entry.get('msPlayed', 0) for entry in data)
            total_hours = total_ms / (1000 * 60 * 60)
            print(f"  Total time: {total_hours:.2f} hours")

            # Top artists
            artists = [entry.get('artistName') for entry in data if entry.get('artistName')]
            if artists:
                top_artists = Counter(artists).most_common(5)
                print(f"  Top 5 artists by play count:")
                for artist, count in top_artists:
                    print(f"    - {artist}: {count} plays")

            # Top tracks
            tracks = [(entry.get('artistName'), entry.get('trackName'))
                     for entry in data if entry.get('trackName')]
            if tracks:
                top_tracks = Counter(tracks).most_common(3)
                print(f"  Top 3 tracks:")
                for (artist, track), count in top_tracks:
                    print(f"    - {artist} - {track}: {count} plays")

def explore_extended_streaming_history(base_path):
    """Analyze the extended streaming history."""
    print("\n" + "="*80)
    print("EXTENDED STREAMING HISTORY ANALYSIS")
    print("="*80)

    all_data = []
    audio_files = [
        'Streaming_History_Audio_2021-2022_0.json',
        'Streaming_History_Audio_2022-2024_1.json',
        'Streaming_History_Audio_2024-2025_2.json'
    ]

    for filename in audio_files:
        filepath = os.path.join(base_path, filename)
        if os.path.exists(filepath):
            data = load_json(filepath)
            if data:
                all_data.extend(data)
                print(f"\n{filename}: {len(data)} entries")

    if all_data:
        print(f"\nTotal extended history entries: {len(all_data)}")

        # Total listening time
        total_ms = sum(entry.get('ms_played', 0) for entry in all_data)
        total_hours = total_ms / (1000 * 60 * 60)
        print(f"Total listening time: {total_hours:.2f} hours ({total_hours/24:.2f} days)")

        # Date range
        timestamps = [entry.get('ts') for entry in all_data if entry.get('ts')]
        if timestamps:
            dates = sorted([datetime.fromisoformat(ts.replace('Z', '+00:00')) for ts in timestamps])
            print(f"Date range: {dates[0].date()} to {dates[-1].date()}")

        # Platform analysis
        platforms = [entry.get('platform') for entry in all_data if entry.get('platform')]
        platform_counts = Counter(platforms).most_common(5)
        print(f"\nTop platforms:")
        for platform, count in platform_counts:
            print(f"  - {platform}: {count} plays")

        # Listening behavior
        skip_count = sum(1 for entry in all_data if entry.get('skipped'))
        shuffle_count = sum(1 for entry in all_data if entry.get('shuffle'))
        print(f"\nListening behavior:")
        print(f"  Skipped tracks: {skip_count} ({skip_count/len(all_data)*100:.1f}%)")
        print(f"  Shuffle mode: {shuffle_count} ({shuffle_count/len(all_data)*100:.1f}%)")

        # Top artists
        artists = [entry.get('master_metadata_album_artist_name')
                  for entry in all_data
                  if entry.get('master_metadata_album_artist_name')]
        if artists:
            top_artists = Counter(artists).most_common(10)
            print(f"\nTop 10 artists (by play count):")
            for artist, count in top_artists:
                print(f"  {count:5d} plays - {artist}")

        # Top tracks
        tracks = [(entry.get('master_metadata_album_artist_name'),
                  entry.get('master_metadata_track_name'))
                 for entry in all_data
                 if entry.get('master_metadata_track_name')]
        if tracks:
            top_tracks = Counter(tracks).most_common(10)
            print(f"\nTop 10 tracks:")
            for (artist, track), count in top_tracks:
                print(f"  {count:5d} plays - {artist} - {track}")

        return all_data

    return []

def explore_playlists(base_path):
    """Analyze playlist data."""
    print("\n" + "="*80)
    print("PLAYLIST ANALYSIS")
    print("="*80)

    filepath = os.path.join(base_path, 'Playlist1.json')
    if not os.path.exists(filepath):
        print("No playlist file found")
        return

    data = load_json(filepath)
    if not data or 'playlists' not in data:
        return

    playlists = data['playlists']
    print(f"\nTotal playlists: {len(playlists)}")

    total_tracks = sum(len(pl.get('items', [])) for pl in playlists)
    print(f"Total tracks across all playlists: {total_tracks}")

    print(f"\nYour playlists:")
    for pl in playlists:
        name = pl.get('name', 'Unknown')
        item_count = len(pl.get('items', []))
        last_modified = pl.get('lastModifiedDate', 'Unknown')
        print(f"  - '{name}': {item_count} items (last modified: {last_modified})")

def explore_other_data(base_path):
    """Explore other interesting data files."""
    print("\n" + "="*80)
    print("OTHER DATA")
    print("="*80)

    # Search queries
    filepath = os.path.join(base_path, 'SearchQueries.json')
    if os.path.exists(filepath):
        data = load_json(filepath)
        if data:
            print(f"\nSearch queries: {len(data)} searches recorded")

    # Your Library
    filepath = os.path.join(base_path, 'YourLibrary.json')
    if os.path.exists(filepath):
        data = load_json(filepath)
        if data:
            # Count different types in library
            tracks = data.get('tracks', [])
            albums = data.get('albums', [])
            shows = data.get('shows', [])
            episodes = data.get('episodes', [])
            print(f"\nYour Library:")
            print(f"  Saved tracks: {len(tracks)}")
            print(f"  Saved albums: {len(albums)}")
            print(f"  Saved shows: {len(shows)}")
            print(f"  Saved episodes: {len(episodes)}")

    # Wrapped 2024
    filepath = os.path.join(base_path, 'Wrapped2024.json')
    if os.path.exists(filepath):
        data = load_json(filepath)
        if data:
            print(f"\nWrapped 2024 data available")

def identify_opportunities():
    """Print analysis opportunities based on the available data."""
    print("\n" + "="*80)
    print("ANALYSIS OPPORTUNITIES")
    print("="*80)

    opportunities = [
        "1. Listening patterns over time - temporal analysis of when you listen",
        "2. Genre/mood analysis - track how your music taste has evolved",
        "3. Skip behavior analysis - understand what makes you skip songs",
        "4. Platform preferences - see which devices you use most",
        "5. Discovery patterns - analyze how you find new music (shuffle vs intentional)",
        "6. Playlist migration - convert playlists to text/CSV for other platforms",
        "7. Top artists/albums/tracks of all time - comprehensive rankings",
        "8. Listening time analysis - daily/weekly/monthly patterns",
        "9. Artist loyalty - see how your favorite artists change over time",
        "10. Song completion rates - which songs you listen to fully vs skip",
    ]

    print()
    for opp in opportunities:
        print(f"  {opp}")

def main():
    """Main exploration function."""
    print("SPOTIFY DATA EXPLORATION")
    print("="*80)

    base_dir = Path(__file__).parent
    account_data = base_dir / "Spotify Account Data"
    extended_data = base_dir / "Spotify Extended Streaming History"

    # Explore basic streaming history
    if account_data.exists():
        explore_basic_streaming_history(account_data)
        explore_playlists(account_data)
        explore_other_data(account_data)

    # Explore extended streaming history
    if extended_data.exists():
        extended_history = explore_extended_streaming_history(extended_data)

    # Identify opportunities
    identify_opportunities()

    print("\n" + "="*80)
    print("EXPLORATION COMPLETE")
    print("="*80)

if __name__ == "__main__":
    main()
