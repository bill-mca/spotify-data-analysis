#!/usr/bin/env python3
"""
All-Time Top Artists, Albums, and Songs
Comprehensive rankings based on extended streaming history.
Creates a summary perfect for deciding what music to purchase for a local library.
"""

import json
import os
from collections import defaultdict, Counter
from pathlib import Path

def load_json(filepath):
    """Load a JSON file safely."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def load_extended_history(base_path):
    """Load all extended streaming history."""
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

    return all_data

def analyze_top_artists(data, top_n=50):
    """Get top artists by play count and listening time."""
    print("\n" + "="*80)
    print("TOP ARTISTS OF ALL TIME")
    print("="*80)

    artist_stats = defaultdict(lambda: {'plays': 0, 'ms_played': 0, 'tracks': set(), 'albums': set()})

    for entry in data:
        artist = entry.get('master_metadata_album_artist_name')
        track = entry.get('master_metadata_track_name')
        album = entry.get('master_metadata_album_album_name')

        if not artist:
            continue

        artist_stats[artist]['plays'] += 1
        artist_stats[artist]['ms_played'] += entry.get('ms_played', 0)

        if track:
            artist_stats[artist]['tracks'].add(track)
        if album:
            artist_stats[artist]['albums'].add(album)

    # Sort by play count
    sorted_by_plays = sorted(artist_stats.items(), key=lambda x: x[1]['plays'], reverse=True)

    print(f"\nTop {top_n} Artists by Play Count:")
    print("-" * 80)
    print(f"{'Rank':<5} {'Artist':<40} {'Plays':<8} {'Hours':<8} {'Tracks':<8}")
    print("-" * 80)

    for i, (artist, stats) in enumerate(sorted_by_plays[:top_n], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        print(f"{i:<5} {artist[:39]:<40} {stats['plays']:<8} {hours:<8.1f} {len(stats['tracks']):<8}")

    # Sort by listening time
    sorted_by_time = sorted(artist_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)

    print(f"\n\nTop {top_n} Artists by Listening Time:")
    print("-" * 80)
    print(f"{'Rank':<5} {'Artist':<40} {'Hours':<8} {'Days':<8} {'Plays':<8}")
    print("-" * 80)

    for i, (artist, stats) in enumerate(sorted_by_time[:top_n], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        days = hours / 24
        print(f"{i:<5} {artist[:39]:<40} {hours:<8.1f} {days:<8.2f} {stats['plays']:<8}")

    return artist_stats

def analyze_top_tracks(data, top_n=100):
    """Get top tracks by play count and listening time."""
    print("\n" + "="*80)
    print("TOP TRACKS OF ALL TIME")
    print("="*80)

    track_stats = defaultdict(lambda: {'plays': 0, 'ms_played': 0})

    for entry in data:
        artist = entry.get('master_metadata_album_artist_name')
        track = entry.get('master_metadata_track_name')

        if not artist or not track:
            continue

        key = (artist, track)
        track_stats[key]['plays'] += 1
        track_stats[key]['ms_played'] += entry.get('ms_played', 0)

    # Sort by play count
    sorted_by_plays = sorted(track_stats.items(), key=lambda x: x[1]['plays'], reverse=True)

    print(f"\nTop {top_n} Tracks by Play Count:")
    print("-" * 80)
    print(f"{'Rank':<5} {'Plays':<7} {'Hours':<7} {'Artist - Track'}")
    print("-" * 80)

    for i, ((artist, track), stats) in enumerate(sorted_by_plays[:top_n], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        print(f"{i:<5} {stats['plays']:<7} {hours:<7.1f} {artist} - {track}")

    return track_stats

def analyze_top_albums(data, top_n=50):
    """Get top albums by play count and listening time."""
    print("\n" + "="*80)
    print("TOP ALBUMS OF ALL TIME")
    print("="*80)

    album_stats = defaultdict(lambda: {'plays': 0, 'ms_played': 0, 'tracks': set()})

    for entry in data:
        artist = entry.get('master_metadata_album_artist_name')
        album = entry.get('master_metadata_album_album_name')
        track = entry.get('master_metadata_track_name')

        if not artist or not album:
            continue

        key = (artist, album)
        album_stats[key]['plays'] += 1
        album_stats[key]['ms_played'] += entry.get('ms_played', 0)

        if track:
            album_stats[key]['tracks'].add(track)

    # Sort by play count
    sorted_by_plays = sorted(album_stats.items(), key=lambda x: x[1]['plays'], reverse=True)

    print(f"\nTop {top_n} Albums by Play Count:")
    print("-" * 80)
    print(f"{'Rank':<5} {'Plays':<7} {'Hours':<7} {'Tracks':<8} {'Artist - Album'}")
    print("-" * 80)

    for i, ((artist, album), stats) in enumerate(sorted_by_plays[:top_n], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        print(f"{i:<5} {stats['plays']:<7} {hours:<7.1f} {len(stats['tracks']):<8} {artist} - {album}")

    return album_stats

def save_summary(artist_stats, track_stats, album_stats, output_dir):
    """Save comprehensive summary to a text file."""
    output_file = output_dir / "ALL_TIME_RANKINGS.txt"

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("SPOTIFY ALL-TIME LISTENING RANKINGS\n")
        f.write("Summary for Building a Local Music Library\n")
        f.write("="*80 + "\n\n")

        # Top 100 Artists
        f.write("TOP 100 ARTISTS\n")
        f.write("-"*80 + "\n")
        sorted_artists = sorted(artist_stats.items(), key=lambda x: x[1]['plays'], reverse=True)
        for i, (artist, stats) in enumerate(sorted_artists[:100], 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            f.write(f"{i:3d}. {artist} ({stats['plays']} plays, {hours:.1f} hours, "
                   f"{len(stats['albums'])} albums)\n")

        # Top 100 Albums
        f.write("\n\nTOP 100 ALBUMS\n")
        f.write("-"*80 + "\n")
        sorted_albums = sorted(album_stats.items(), key=lambda x: x[1]['plays'], reverse=True)
        for i, ((artist, album), stats) in enumerate(sorted_albums[:100], 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            f.write(f"{i:3d}. {artist} - {album} ({stats['plays']} plays, {hours:.1f} hours)\n")

        # Top 200 Tracks
        f.write("\n\nTOP 200 TRACKS\n")
        f.write("-"*80 + "\n")
        sorted_tracks = sorted(track_stats.items(), key=lambda x: x[1]['plays'], reverse=True)
        for i, ((artist, track), stats) in enumerate(sorted_tracks[:200], 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            f.write(f"{i:3d}. {artist} - {track} ({stats['plays']} plays, {hours:.1f} hours)\n")

        # Purchase recommendations
        f.write("\n\n" + "="*80 + "\n")
        f.write("RECOMMENDED PURCHASES FOR LOCAL LIBRARY\n")
        f.write("="*80 + "\n\n")

        f.write("Essential Artists (Top 20 by listening time):\n")
        f.write("-"*80 + "\n")
        sorted_by_time = sorted(artist_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)
        for i, (artist, stats) in enumerate(sorted_by_time[:20], 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            f.write(f"{i:2d}. {artist}\n")
            f.write(f"    Total listening: {hours:.1f} hours ({hours/24:.1f} days)\n")
            f.write(f"    Total plays: {stats['plays']}\n")
            f.write(f"    Unique albums: {len(stats['albums'])}\n")
            f.write(f"    Unique tracks: {len(stats['tracks'])}\n\n")

    print(f"\nComprehensive summary saved to: {output_file}")

def save_csv_reports(artist_stats, track_stats, album_stats, output_dir):
    """Save detailed CSV reports."""
    import csv

    # Artists CSV
    with open(output_dir / "top_artists.csv", 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Rank', 'Artist', 'Plays', 'Hours', 'Albums', 'Tracks'])
        sorted_artists = sorted(artist_stats.items(), key=lambda x: x[1]['plays'], reverse=True)
        for i, (artist, stats) in enumerate(sorted_artists, 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            writer.writerow([i, artist, stats['plays'], f"{hours:.2f}",
                           len(stats['albums']), len(stats['tracks'])])

    # Albums CSV
    with open(output_dir / "top_albums.csv", 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Rank', 'Artist', 'Album', 'Plays', 'Hours', 'Tracks'])
        sorted_albums = sorted(album_stats.items(), key=lambda x: x[1]['plays'], reverse=True)
        for i, ((artist, album), stats) in enumerate(sorted_albums, 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            writer.writerow([i, artist, album, stats['plays'], f"{hours:.2f}",
                           len(stats['tracks'])])

    # Tracks CSV
    with open(output_dir / "top_tracks.csv", 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Rank', 'Artist', 'Track', 'Plays', 'Hours'])
        sorted_tracks = sorted(track_stats.items(), key=lambda x: x[1]['plays'], reverse=True)
        for i, ((artist, track), stats) in enumerate(sorted_tracks, 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            writer.writerow([i, artist, track, stats['plays'], f"{hours:.2f}"])

    print(f"CSV reports saved to: {output_dir}")

def main():
    """Main analysis function."""
    print("ALL-TIME SPOTIFY RANKINGS")
    print("="*80)

    base_dir = Path(__file__).parent
    extended_data = base_dir / "Spotify Extended Streaming History"
    output_dir = base_dir / "analysis_results"
    output_dir.mkdir(exist_ok=True)

    if not extended_data.exists():
        print("Extended streaming history not found!")
        return

    print("\nLoading extended streaming history...")
    data = load_extended_history(extended_data)

    if not data:
        print("No data loaded!")
        return

    print(f"Loaded {len(data)} listening events")

    # Analyze
    artist_stats = analyze_top_artists(data, top_n=50)
    track_stats = analyze_top_tracks(data, top_n=100)
    album_stats = analyze_top_albums(data, top_n=50)

    # Save reports
    print("\n" + "="*80)
    print("SAVING REPORTS")
    print("="*80)
    save_summary(artist_stats, track_stats, album_stats, output_dir)
    save_csv_reports(artist_stats, track_stats, album_stats, output_dir)

    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)

if __name__ == "__main__":
    main()
