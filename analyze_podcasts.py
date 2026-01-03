#!/usr/bin/env python3
"""
Podcast Listening Analysis
Analyzes podcast listening habits, favorite shows, and listening patterns.
"""

import json
import os
from datetime import datetime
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

def analyze_podcast_overview(data):
    """Provide overview statistics."""
    print("\n" + "="*80)
    print("PODCAST LISTENING OVERVIEW")
    print("="*80)

    total_entries = len(data)
    total_ms = sum(entry.get('msPlayed', 0) for entry in data)
    total_hours = total_ms / (1000 * 60 * 60)

    print(f"\nTotal podcast listening:")
    print(f"  Episodes listened: {total_entries}")
    print(f"  Total time: {total_hours:.2f} hours ({total_hours/24:.2f} days)")

    # Unique shows
    shows = set(entry.get('podcastName') for entry in data if entry.get('podcastName'))
    print(f"  Unique podcasts: {len(shows)}")

    # Average episode length
    avg_ms = total_ms / total_entries if total_entries > 0 else 0
    avg_minutes = avg_ms / (1000 * 60)
    print(f"  Average episode length: {avg_minutes:.1f} minutes")

def analyze_top_podcasts(data, top_n=20):
    """Analyze most-listened podcasts."""
    print("\n" + "="*80)
    print("TOP PODCASTS")
    print("="*80)

    podcast_stats = defaultdict(lambda: {'episodes': 0, 'ms_played': 0, 'episode_names': []})

    for entry in data:
        podcast = entry.get('podcastName')
        episode = entry.get('episodeName')
        ms = entry.get('msPlayed', 0)

        if not podcast:
            continue

        podcast_stats[podcast]['episodes'] += 1
        podcast_stats[podcast]['ms_played'] += ms
        if episode:
            podcast_stats[podcast]['episode_names'].append(episode)

    # Sort by listening time
    sorted_by_time = sorted(podcast_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)

    print(f"\nTop {top_n} Podcasts by Listening Time:")
    print("-" * 80)
    print(f"{'Rank':<5} {'Podcast':<45} {'Episodes':<10} {'Hours':<8}")
    print("-" * 80)

    for i, (podcast, stats) in enumerate(sorted_by_time[:top_n], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        print(f"{i:<5} {podcast[:44]:<45} {stats['episodes']:<10} {hours:<8.2f}")

    # Sort by episode count
    sorted_by_episodes = sorted(podcast_stats.items(), key=lambda x: x[1]['episodes'], reverse=True)

    print(f"\n\nTop {top_n} Podcasts by Episode Count:")
    print("-" * 80)
    print(f"{'Rank':<5} {'Podcast':<45} {'Episodes':<10} {'Hours':<8}")
    print("-" * 80)

    for i, (podcast, stats) in enumerate(sorted_by_episodes[:top_n], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        print(f"{i:<5} {podcast[:44]:<45} {stats['episodes']:<10} {hours:<8.2f}")

    return podcast_stats

def analyze_temporal_patterns(data):
    """Analyze when podcasts are listened to."""
    print("\n" + "="*80)
    print("TEMPORAL LISTENING PATTERNS")
    print("="*80)

    # Parse timestamps
    month_data = defaultdict(lambda: {'count': 0, 'ms_played': 0})
    year_data = defaultdict(lambda: {'count': 0, 'ms_played': 0})
    hour_data = defaultdict(int)

    for entry in data:
        end_time = entry.get('endTime')
        if not end_time:
            continue

        try:
            # Format: "2024-12-29 00:28"
            dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M")

            # Year analysis
            year = dt.year
            year_data[year]['count'] += 1
            year_data[year]['ms_played'] += entry.get('msPlayed', 0)

            # Month analysis
            month_key = f"{dt.year}-{dt.month:02d}"
            month_data[month_key]['count'] += 1
            month_data[month_key]['ms_played'] += entry.get('msPlayed', 0)

            # Hour analysis
            hour_data[dt.hour] += 1

        except ValueError:
            continue

    # Year breakdown
    print("\nListening by Year:")
    for year in sorted(year_data.keys()):
        yd = year_data[year]
        hours = yd['ms_played'] / (1000 * 60 * 60)
        print(f"  {year}: {yd['count']} episodes, {hours:.2f} hours")

    # Hour breakdown
    print("\nListening by Hour of Day:")
    for hour in range(24):
        count = hour_data[hour]
        if count > 0:
            bar = '█' * (count // 5 + 1)
            print(f"  {hour:02d}:00 - {count:3d} episodes {bar}")

def analyze_episode_details(data, podcast_stats):
    """Show most-listened episodes and favorite shows."""
    print("\n" + "="*80)
    print("EPISODE INSIGHTS")
    print("="*80)

    # Most-replayed episodes
    episode_plays = Counter()
    episode_podcast = {}

    for entry in data:
        podcast = entry.get('podcastName')
        episode = entry.get('episodeName')

        if podcast and episode:
            key = (podcast, episode)
            episode_plays[key] += 1
            episode_podcast[key] = podcast

    print("\nMost Replayed Episodes (listened more than once):")
    replayed = [(ep, count) for ep, count in episode_plays.items() if count > 1]
    replayed.sort(key=lambda x: x[1], reverse=True)

    if replayed:
        for (podcast, episode), count in replayed[:10]:
            print(f"  {count}x - {podcast}: {episode}")
    else:
        print("  No episodes replayed")

    # Longest listening sessions
    print("\nLongest Individual Listening Sessions:")
    sorted_data = sorted(data, key=lambda x: x.get('msPlayed', 0), reverse=True)

    for i, entry in enumerate(sorted_data[:10], 1):
        podcast = entry.get('podcastName', 'Unknown')
        episode = entry.get('episodeName', 'Unknown')
        ms = entry.get('msPlayed', 0)
        hours = ms / (1000 * 60 * 60)
        print(f"  {i}. {hours:.2f} hours - {podcast}: {episode}")

def save_podcast_summary(podcast_stats, data, output_dir):
    """Save detailed podcast summary to file."""
    output_file = output_dir / "PODCAST_ANALYSIS.txt"

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("PODCAST LISTENING ANALYSIS\n")
        f.write("="*80 + "\n\n")

        # Overview
        total_entries = len(data)
        total_ms = sum(entry.get('msPlayed', 0) for entry in data)
        total_hours = total_ms / (1000 * 60 * 60)

        f.write("OVERVIEW\n")
        f.write("-"*80 + "\n")
        f.write(f"Total episodes: {total_entries}\n")
        f.write(f"Total listening time: {total_hours:.2f} hours ({total_hours/24:.2f} days)\n")
        f.write(f"Unique podcasts: {len(podcast_stats)}\n\n")

        # All podcasts sorted by time
        f.write("ALL PODCASTS (Sorted by Listening Time)\n")
        f.write("-"*80 + "\n")
        sorted_by_time = sorted(podcast_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)

        for i, (podcast, stats) in enumerate(sorted_by_time, 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            f.write(f"{i:3d}. {podcast}\n")
            f.write(f"     Episodes: {stats['episodes']}, Time: {hours:.2f} hours\n\n")

    print(f"\nDetailed summary saved to: {output_file}")

    # Save CSV
    import csv
    csv_file = output_dir / "podcast_stats.csv"

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Rank', 'Podcast', 'Episodes', 'Hours'])

        sorted_by_time = sorted(podcast_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)
        for i, (podcast, stats) in enumerate(sorted_by_time, 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            writer.writerow([i, podcast, stats['episodes'], f"{hours:.2f}"])

    print(f"CSV report saved to: {csv_file}")

def main():
    """Main analysis function."""
    print("PODCAST LISTENING ANALYSIS")
    print("="*80)

    base_dir = Path(__file__).parent
    account_data = base_dir / "Spotify Account Data"
    output_dir = base_dir / "analysis_results"
    output_dir.mkdir(exist_ok=True)

    podcast_file = account_data / "StreamingHistory_podcast_0.json"

    if not podcast_file.exists():
        print(f"\nPodcast file not found: {podcast_file}")
        return

    print(f"\nLoading podcast data from {podcast_file.name}...")
    data = load_json(podcast_file)

    if not data:
        print("No podcast data loaded!")
        return

    # Run analyses
    analyze_podcast_overview(data)
    podcast_stats = analyze_top_podcasts(data, top_n=20)
    analyze_temporal_patterns(data)
    analyze_episode_details(data, podcast_stats)

    # Save summary
    print("\n" + "="*80)
    print("SAVING REPORTS")
    print("="*80)
    save_podcast_summary(podcast_stats, data, output_dir)

    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)

if __name__ == "__main__":
    main()
