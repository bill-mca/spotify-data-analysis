#!/usr/bin/env python3
"""
Audiobook Listening Analysis
Analyzes audiobook listening habits, favorite books, authors, and listening patterns.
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

def analyze_audiobook_overview(data):
    """Provide overview statistics."""
    print("\n" + "="*80)
    print("AUDIOBOOK LISTENING OVERVIEW")
    print("="*80)

    total_entries = len(data)
    total_ms = sum(entry.get('msPlayed', 0) for entry in data)
    total_hours = total_ms / (1000 * 60 * 60)

    print(f"\nTotal audiobook listening:")
    print(f"  Chapters/segments listened: {total_entries}")
    print(f"  Total time: {total_hours:.2f} hours ({total_hours/24:.2f} days)")

    # Unique books
    books = set(entry.get('audiobookName') for entry in data if entry.get('audiobookName'))
    print(f"  Unique audiobooks: {len(books)}")

    # Unique authors
    authors = set(entry.get('authorName') for entry in data if entry.get('authorName'))
    print(f"  Unique authors: {len(authors)}")

    # Average chapter length
    avg_ms = total_ms / total_entries if total_entries > 0 else 0
    avg_minutes = avg_ms / (1000 * 60)
    print(f"  Average chapter/segment length: {avg_minutes:.1f} minutes")

def analyze_top_audiobooks(data, top_n=20):
    """Analyze most-listened audiobooks."""
    print("\n" + "="*80)
    print("TOP AUDIOBOOKS")
    print("="*80)

    audiobook_stats = defaultdict(lambda: {'chapters': 0, 'ms_played': 0, 'author': None, 'chapter_names': []})

    for entry in data:
        book = entry.get('audiobookName')
        author = entry.get('authorName')
        chapter = entry.get('chapterName')
        ms = entry.get('msPlayed', 0)

        if not book:
            continue

        audiobook_stats[book]['chapters'] += 1
        audiobook_stats[book]['ms_played'] += ms
        if author and not audiobook_stats[book]['author']:
            audiobook_stats[book]['author'] = author
        if chapter:
            audiobook_stats[book]['chapter_names'].append(chapter)

    # Sort by listening time
    sorted_by_time = sorted(audiobook_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)

    print(f"\nTop {top_n} Audiobooks by Listening Time:")
    print("-" * 80)
    print(f"{'Rank':<5} {'Audiobook':<35} {'Author':<20} {'Chapters':<9} {'Hours':<8}")
    print("-" * 80)

    for i, (book, stats) in enumerate(sorted_by_time[:top_n], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        author = stats['author'] or 'Unknown'
        print(f"{i:<5} {book[:34]:<35} {author[:19]:<20} {stats['chapters']:<9} {hours:<8.2f}")

    return audiobook_stats

def analyze_top_authors(data):
    """Analyze favorite authors."""
    print("\n" + "="*80)
    print("TOP AUTHORS")
    print("="*80)

    author_stats = defaultdict(lambda: {'entries': 0, 'ms_played': 0, 'books': set()})

    for entry in data:
        author = entry.get('authorName')
        book = entry.get('audiobookName')
        ms = entry.get('msPlayed', 0)

        if not author:
            continue

        author_stats[author]['entries'] += 1
        author_stats[author]['ms_played'] += ms
        if book:
            author_stats[author]['books'].add(book)

    # Sort by listening time
    sorted_by_time = sorted(author_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)

    print(f"\nAuthors by Listening Time:")
    print("-" * 80)
    print(f"{'Rank':<5} {'Author':<30} {'Books':<7} {'Chapters':<10} {'Hours':<8}")
    print("-" * 80)

    for i, (author, stats) in enumerate(sorted_by_time[:20], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        print(f"{i:<5} {author[:29]:<30} {len(stats['books']):<7} {stats['entries']:<10} {hours:<8.2f}")

def analyze_temporal_patterns(data):
    """Analyze when audiobooks are listened to."""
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
            # Format: "2024-12-30 11:14"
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
        print(f"  {year}: {yd['count']} chapters, {hours:.2f} hours")

    # Month breakdown (recent months)
    print("\nListening by Month (Recent):")
    sorted_months = sorted(month_data.keys(), reverse=True)[:12]
    for month in sorted(sorted_months):
        md = month_data[month]
        hours = md['ms_played'] / (1000 * 60 * 60)
        print(f"  {month}: {md['count']} chapters, {hours:.2f} hours")

    # Hour breakdown
    print("\nListening by Hour of Day:")
    for hour in range(24):
        count = hour_data[hour]
        if count > 0:
            bar = '█' * (count // 3 + 1)
            print(f"  {hour:02d}:00 - {count:3d} chapters {bar}")

def analyze_listening_progress(data, audiobook_stats):
    """Analyze book completion and progress."""
    print("\n" + "="*80)
    print("LISTENING PROGRESS")
    print("="*80)

    print("\nBooks with Most Chapters Listened:")
    sorted_books = sorted(audiobook_stats.items(), key=lambda x: x[1]['chapters'], reverse=True)

    for i, (book, stats) in enumerate(sorted_books[:10], 1):
        hours = stats['ms_played'] / (1000 * 60 * 60)
        author = stats['author'] or 'Unknown'
        unique_chapters = len(set(stats['chapter_names']))
        print(f"  {i}. {book} by {author}")
        print(f"     {stats['chapters']} chapter plays ({unique_chapters} unique), {hours:.2f} hours")

    # Longest listening sessions
    print("\nLongest Individual Listening Sessions:")
    sorted_data = sorted(data, key=lambda x: x.get('msPlayed', 0), reverse=True)

    for i, entry in enumerate(sorted_data[:10], 1):
        book = entry.get('audiobookName', 'Unknown')
        chapter = entry.get('chapterName', 'Unknown')
        author = entry.get('authorName', 'Unknown')
        ms = entry.get('msPlayed', 0)
        hours = ms / (1000 * 60 * 60)
        print(f"  {i}. {hours:.2f} hours - {book} by {author}")
        print(f"     Chapter: {chapter}")

def save_audiobook_summary(audiobook_stats, data, output_dir):
    """Save detailed audiobook summary to file."""
    output_file = output_dir / "AUDIOBOOK_ANALYSIS.txt"

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("AUDIOBOOK LISTENING ANALYSIS\n")
        f.write("="*80 + "\n\n")

        # Overview
        total_entries = len(data)
        total_ms = sum(entry.get('msPlayed', 0) for entry in data)
        total_hours = total_ms / (1000 * 60 * 60)

        f.write("OVERVIEW\n")
        f.write("-"*80 + "\n")
        f.write(f"Total chapters/segments: {total_entries}\n")
        f.write(f"Total listening time: {total_hours:.2f} hours ({total_hours/24:.2f} days)\n")
        f.write(f"Unique audiobooks: {len(audiobook_stats)}\n\n")

        # All audiobooks sorted by time
        f.write("ALL AUDIOBOOKS (Sorted by Listening Time)\n")
        f.write("-"*80 + "\n")
        sorted_by_time = sorted(audiobook_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)

        for i, (book, stats) in enumerate(sorted_by_time, 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            author = stats['author'] or 'Unknown'
            f.write(f"{i:3d}. {book} by {author}\n")
            f.write(f"     Chapters: {stats['chapters']}, Time: {hours:.2f} hours\n\n")

    print(f"\nDetailed summary saved to: {output_file}")

    # Save CSV
    import csv
    csv_file = output_dir / "audiobook_stats.csv"

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Rank', 'Audiobook', 'Author', 'Chapters', 'Hours'])

        sorted_by_time = sorted(audiobook_stats.items(), key=lambda x: x[1]['ms_played'], reverse=True)
        for i, (book, stats) in enumerate(sorted_by_time, 1):
            hours = stats['ms_played'] / (1000 * 60 * 60)
            author = stats['author'] or 'Unknown'
            writer.writerow([i, book, author, stats['chapters'], f"{hours:.2f}"])

    print(f"CSV report saved to: {csv_file}")

def main():
    """Main analysis function."""
    print("AUDIOBOOK LISTENING ANALYSIS")
    print("="*80)

    base_dir = Path(__file__).parent
    account_data = base_dir / "Spotify Account Data"
    output_dir = base_dir / "analysis_results"
    output_dir.mkdir(exist_ok=True)

    audiobook_file = account_data / "StreamingHistory_audiobook_0.json"

    if not audiobook_file.exists():
        print(f"\nAudiobook file not found: {audiobook_file}")
        return

    print(f"\nLoading audiobook data from {audiobook_file.name}...")
    data = load_json(audiobook_file)

    if not data:
        print("No audiobook data loaded!")
        return

    # Run analyses
    analyze_audiobook_overview(data)
    audiobook_stats = analyze_top_audiobooks(data, top_n=20)
    analyze_top_authors(data)
    analyze_temporal_patterns(data)
    analyze_listening_progress(data, audiobook_stats)

    # Save summary
    print("\n" + "="*80)
    print("SAVING REPORTS")
    print("="*80)
    save_audiobook_summary(audiobook_stats, data, output_dir)

    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)

if __name__ == "__main__":
    main()
