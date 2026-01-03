#!/usr/bin/env python3
"""
Playlist Exporter
Exports Spotify playlists to various text formats for migration to other platforms.
"""

import json
import os
import csv
from pathlib import Path

def load_json(filepath):
    """Load a JSON file safely."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def export_to_text(playlists, output_dir):
    """Export playlists to simple text files."""
    text_dir = output_dir / "text"
    text_dir.mkdir(exist_ok=True)

    for playlist in playlists:
        name = playlist.get('name', 'Unknown')
        # Clean filename
        safe_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
        if not safe_name:
            safe_name = "Unknown_Playlist"

        filepath = text_dir / f"{safe_name}.txt"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"Playlist: {name}\n")
            f.write(f"Last Modified: {playlist.get('lastModifiedDate', 'Unknown')}\n")
            f.write(f"Total Items: {len(playlist.get('items', []))}\n")
            f.write("="*80 + "\n\n")

            for item in playlist.get('items', []):
                track = item.get('track')
                if track:
                    artist = track.get('artistName', 'Unknown Artist')
                    track_name = track.get('trackName', 'Unknown Track')
                    album = track.get('albumName', '')
                    f.write(f"{artist} - {track_name}")
                    if album:
                        f.write(f" [{album}]")
                    f.write("\n")

    print(f"Exported {len(playlists)} playlists to text format in {text_dir}")

def export_to_csv(playlists, output_dir):
    """Export all playlists to a single CSV file."""
    csv_dir = output_dir / "csv"
    csv_dir.mkdir(exist_ok=True)

    # One CSV per playlist
    for playlist in playlists:
        name = playlist.get('name', 'Unknown')
        safe_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
        if not safe_name:
            safe_name = "Unknown_Playlist"

        filepath = csv_dir / f"{safe_name}.csv"

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Artist', 'Track', 'Album', 'Spotify URI', 'Date Added'])

            for item in playlist.get('items', []):
                track = item.get('track')
                if track:
                    writer.writerow([
                        track.get('artistName', ''),
                        track.get('trackName', ''),
                        track.get('albumName', ''),
                        track.get('trackUri', ''),
                        item.get('addedDate', '')
                    ])

    # Also create a master CSV with all playlists
    master_filepath = csv_dir / "all_playlists.csv"
    with open(master_filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Playlist', 'Artist', 'Track', 'Album', 'Spotify URI', 'Date Added'])

        for playlist in playlists:
            name = playlist.get('name', 'Unknown')
            for item in playlist.get('items', []):
                track = item.get('track')
                if track:
                    writer.writerow([
                        name,
                        track.get('artistName', ''),
                        track.get('trackName', ''),
                        track.get('albumName', ''),
                        track.get('trackUri', ''),
                        item.get('addedDate', '')
                    ])

    print(f"Exported {len(playlists)} playlists to CSV format in {csv_dir}")

def export_to_m3u(playlists, output_dir):
    """Export playlists to M3U format (compatible with many music players)."""
    m3u_dir = output_dir / "m3u"
    m3u_dir.mkdir(exist_ok=True)

    for playlist in playlists:
        name = playlist.get('name', 'Unknown')
        safe_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
        if not safe_name:
            safe_name = "Unknown_Playlist"

        filepath = m3u_dir / f"{safe_name}.m3u"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("#EXTM3U\n")

            for item in playlist.get('items', []):
                track = item.get('track')
                if track:
                    artist = track.get('artistName', 'Unknown Artist')
                    track_name = track.get('trackName', 'Unknown Track')
                    f.write(f"#EXTINF:-1,{artist} - {track_name}\n")
                    # Note: M3U usually contains file paths, but we only have Spotify URIs
                    # You'll need to match these with local files later
                    f.write(f"# Spotify URI: {track.get('trackUri', '')}\n")

    print(f"Exported {len(playlists)} playlists to M3U format in {m3u_dir}")

def analyze_playlists(playlists):
    """Provide detailed analysis of playlists."""
    print("\n" + "="*80)
    print("PLAYLIST ANALYSIS")
    print("="*80)

    total_tracks = 0
    all_artists = []
    all_tracks = []

    for playlist in playlists:
        items = playlist.get('items', [])
        total_tracks += len(items)

        for item in items:
            track = item.get('track')
            if track:
                artist = track.get('artistName')
                track_name = track.get('trackName')
                if artist:
                    all_artists.append(artist)
                if artist and track_name:
                    all_tracks.append((artist, track_name))

    print(f"\nTotal playlists: {len(playlists)}")
    print(f"Total tracks: {total_tracks}")
    print(f"Unique artists: {len(set(all_artists))}")
    print(f"Unique tracks: {len(set(all_tracks))}")

    # Most common artists across all playlists
    from collections import Counter
    artist_counts = Counter(all_artists)
    print(f"\nMost featured artists across all playlists:")
    for artist, count in artist_counts.most_common(10):
        print(f"  {artist}: {count} tracks")

    # Largest playlists
    print(f"\nLargest playlists:")
    sorted_playlists = sorted(playlists, key=lambda x: len(x.get('items', [])), reverse=True)
    for pl in sorted_playlists[:10]:
        name = pl.get('name', 'Unknown')
        count = len(pl.get('items', []))
        print(f"  {name}: {count} tracks")

def main():
    """Main export function."""
    print("PLAYLIST EXPORTER")
    print("="*80)

    base_dir = Path(__file__).parent
    account_data = base_dir / "Spotify Account Data"
    output_dir = base_dir / "exported_playlists"

    playlist_file = account_data / "Playlist1.json"

    if not playlist_file.exists():
        print(f"Playlist file not found: {playlist_file}")
        return

    print(f"\nLoading playlists from {playlist_file}...")
    data = load_json(playlist_file)

    if not data or 'playlists' not in data:
        print("No playlists found in file!")
        return

    playlists = data['playlists']
    print(f"Found {len(playlists)} playlists")

    # Analyze playlists
    analyze_playlists(playlists)

    # Create output directory
    output_dir.mkdir(exist_ok=True)

    # Export to different formats
    print("\n" + "="*80)
    print("EXPORTING PLAYLISTS")
    print("="*80)

    export_to_text(playlists, output_dir)
    export_to_csv(playlists, output_dir)
    export_to_m3u(playlists, output_dir)

    print("\n" + "="*80)
    print("EXPORT COMPLETE")
    print("="*80)
    print(f"\nAll exports saved to: {output_dir}")
    print("\nFormats available:")
    print("  - text/: Simple text files, one per playlist")
    print("  - csv/: CSV files for spreadsheet import + master CSV")
    print("  - m3u/: M3U playlist files (compatible with many music players)")

if __name__ == "__main__":
    main()
