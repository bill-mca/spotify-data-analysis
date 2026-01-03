#!/usr/bin/env python3
"""
Listening Patterns Analysis
Analyzes temporal patterns, listening habits, and music preferences over time.
"""

import json
import os
from datetime import datetime, timedelta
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

def analyze_by_year(data):
    """Analyze listening patterns by year."""
    print("\n" + "="*80)
    print("YEARLY LISTENING ANALYSIS")
    print("="*80)

    yearly_data = defaultdict(lambda: {'plays': 0, 'ms_played': 0, 'artists': [], 'tracks': []})

    for entry in data:
        ts = entry.get('ts')
        if not ts:
            continue

        year = datetime.fromisoformat(ts.replace('Z', '+00:00')).year
        yearly_data[year]['plays'] += 1
        yearly_data[year]['ms_played'] += entry.get('ms_played', 0)

        artist = entry.get('master_metadata_album_artist_name')
        track = entry.get('master_metadata_track_name')

        if artist:
            yearly_data[year]['artists'].append(artist)
        if artist and track:
            yearly_data[year]['tracks'].append((artist, track))

    for year in sorted(yearly_data.keys()):
        yd = yearly_data[year]
        hours = yd['ms_played'] / (1000 * 60 * 60)
        print(f"\n{year}:")
        print(f"  Total plays: {yd['plays']}")
        print(f"  Total hours: {hours:.2f}")

        if yd['artists']:
            top_artists = Counter(yd['artists']).most_common(5)
            print(f"  Top 5 artists:")
            for artist, count in top_artists:
                print(f"    - {artist}: {count} plays")

        if yd['tracks']:
            top_tracks = Counter(yd['tracks']).most_common(3)
            print(f"  Top 3 tracks:")
            for (artist, track), count in top_tracks:
                print(f"    - {artist} - {track}: {count} plays")

def analyze_by_day_of_week(data):
    """Analyze listening patterns by day of week."""
    print("\n" + "="*80)
    print("DAY OF WEEK ANALYSIS")
    print("="*80)

    day_data = defaultdict(lambda: {'plays': 0, 'ms_played': 0})
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    for entry in data:
        ts = entry.get('ts')
        if not ts:
            continue

        dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
        day = dt.weekday()
        day_data[day]['plays'] += 1
        day_data[day]['ms_played'] += entry.get('ms_played', 0)

    print("\nAverage listening by day:")
    for day in range(7):
        dd = day_data[day]
        hours = dd['ms_played'] / (1000 * 60 * 60)
        print(f"  {day_names[day]:9s}: {dd['plays']:5d} plays, {hours:6.2f} hours")

def analyze_by_hour(data):
    """Analyze listening patterns by hour of day."""
    print("\n" + "="*80)
    print("HOURLY LISTENING ANALYSIS")
    print("="*80)

    hour_data = defaultdict(int)

    for entry in data:
        ts = entry.get('ts')
        if not ts:
            continue

        dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
        hour_data[dt.hour] += 1

    print("\nListening by hour of day:")
    for hour in range(24):
        count = hour_data[hour]
        bar = '█' * (count // 100)
        print(f"  {hour:02d}:00 - {count:5d} plays {bar}")

def analyze_skip_behavior(data):
    """Analyze what gets skipped vs completed."""
    print("\n" + "="*80)
    print("SKIP BEHAVIOR ANALYSIS")
    print("="*80)

    artist_stats = defaultdict(lambda: {'total': 0, 'skipped': 0, 'total_ms': 0})

    for entry in data:
        artist = entry.get('master_metadata_album_artist_name')
        if not artist:
            continue

        skipped = entry.get('skipped', False)
        ms_played = entry.get('ms_played', 0)

        artist_stats[artist]['total'] += 1
        artist_stats[artist]['total_ms'] += ms_played
        if skipped:
            artist_stats[artist]['skipped'] += 1

    # Artists with lowest skip rate (min 20 plays)
    qualified = {k: v for k, v in artist_stats.items() if v['total'] >= 20}
    skip_rates = {k: v['skipped'] / v['total'] for k, v in qualified.items()}

    print("\nArtists you NEVER skip (min 20 plays, sorted by total plays):")
    never_skip = {k: v for k, v in qualified.items() if skip_rates[k] == 0}
    never_skip_sorted = sorted(never_skip.items(), key=lambda x: x[1]['total'], reverse=True)
    for artist, stats in never_skip_sorted[:10]:
        hours = stats['total_ms'] / (1000 * 60 * 60)
        print(f"  {artist}: {stats['total']} plays, {hours:.1f} hours")

    print("\nArtists you skip most often (min 20 plays):")
    most_skipped = sorted(skip_rates.items(), key=lambda x: x[1], reverse=True)[:10]
    for artist, rate in most_skipped:
        stats = artist_stats[artist]
        print(f"  {artist}: {rate*100:.1f}% skip rate ({stats['skipped']}/{stats['total']})")

def analyze_listening_contexts(data):
    """Analyze different listening contexts (shuffle, platform, etc)."""
    print("\n" + "="*80)
    print("LISTENING CONTEXTS")
    print("="*80)

    # Reason for starting tracks
    start_reasons = Counter(entry.get('reason_start') for entry in data if entry.get('reason_start'))
    print("\nHow tracks start:")
    for reason, count in start_reasons.most_common():
        print(f"  {reason}: {count} ({count/len(data)*100:.1f}%)")

    # Reason for ending tracks
    end_reasons = Counter(entry.get('reason_end') for entry in data if entry.get('reason_end'))
    print("\nHow tracks end:")
    for reason, count in end_reasons.most_common():
        print(f"  {reason}: {count} ({count/len(data)*100:.1f}%)")

def main():
    """Main analysis function."""
    print("LISTENING PATTERNS ANALYSIS")
    print("="*80)

    base_dir = Path(__file__).parent
    extended_data = base_dir / "Spotify Extended Streaming History"

    if not extended_data.exists():
        print("Extended streaming history not found!")
        return

    print("\nLoading extended streaming history...")
    data = load_extended_history(extended_data)

    if not data:
        print("No data loaded!")
        return

    print(f"Loaded {len(data)} listening events")

    analyze_by_year(data)
    analyze_by_day_of_week(data)
    analyze_by_hour(data)
    analyze_skip_behavior(data)
    analyze_listening_contexts(data)

    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)

if __name__ == "__main__":
    main()
