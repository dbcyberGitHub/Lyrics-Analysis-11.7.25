#!/usr/bin/env python3
"""
Tool Lyrics Word List Generator
Fetches all Tool songs and creates an alphabetical list of unique words used.
"""

import lyricsgenius
import re
from collections import Counter
import json

def clean_word(word):
    """Clean and normalize a word."""
    word = word.lower()
    word = re.sub(r'[^\w\s-]', '', word)
    return word.strip()

def extract_words(lyrics):
    """Extract all words from lyrics text."""
    lyrics = re.sub(r'\[.*?\]', '', lyrics)
    words = re.findall(r'\b[\w-]+\b', lyrics.lower())
    cleaned_words = [clean_word(w) for w in words if clean_word(w)]
    return cleaned_words

def main():
    print("=" * 60)
    print("TOOL LYRICS WORD LIST GENERATOR")
    print("=" * 60)
    print("\nYou'll need a Genius API token (free account).")
    print("Get one at: https://genius.com/api-clients")
    print("-" * 60)
    
    api_token = input("\nEnter your Genius API token: ").strip()
    
    if not api_token:
        print("Error: No API token provided. Exiting.")
        return
    
    print("\nInitializing Genius API...")
    genius = lyricsgenius.Genius(api_token)
    genius.verbose = False
    genius.remove_section_headers = True
    genius.skip_non_songs = True
    genius.excluded_terms = ["(Live)", "(Remix)", "(Demo)"]
    
    print("Searching for Tool's discography...")
    print("This may take a few minutes...\n")
    
    try:
        artist = genius.search_artist("Tool", max_songs=None, sort="popularity")
        
        if not artist:
            print("Error: Could not find Tool on Genius.")
            return
        
        print(f"Found {len(artist.songs)} songs by Tool")
        print("-" * 60)
        
        all_words = []
        song_count = 0
        
        for song in artist.songs:
            if song.lyrics:
                song_count += 1
                words = extract_words(song.lyrics)
                all_words.extend(words)
                print(f"Processed: {song.title}")
        
        print(f"\n{'-' * 60}")
        print(f"Total songs processed: {song_count}")
        print(f"Total words found: {len(all_words)}")
        
        unique_words = sorted(set(all_words))
        print(f"Unique words: {len(unique_words)}")
        
        word_freq = Counter(all_words)
        
        print(f"\n{'-' * 60}")
        print("Saving results...")
        
        with open('tool_words_alphabetical.txt', 'w', encoding='utf-8') as f:
            f.write("TOOL - Complete Alphabetical Word List\n")
            f.write("=" * 60 + "\n\n")
            for word in unique_words:
                f.write(f"{word}\n")
        
        print("✓ Saved: tool_words_alphabetical.txt")
        
        with open('tool_words_frequency.txt', 'w', encoding='utf-8') as f:
            f.write("TOOL - Word Frequency List (Most Common First)\n")
            f.write("=" * 60 + "\n\n")
            for word, count in word_freq.most_common():
                f.write(f"{word}: {count}\n")
        
        print("✓ Saved: tool_words_frequency.txt")
        
        data = {
            'total_songs': song_count,
            'total_words': len(all_words),
            'unique_words': len(unique_words),
            'word_frequency': dict(word_freq),
            'alphabetical_list': unique_words
        }
        
        with open('tool_lyrics_data.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        print("✓ Saved: tool_lyrics_data.json")
        
        print(f"\n{'-' * 60}")
        print("COMPLETE!")
        print(f"{'-' * 60}")
        print(f"\nTop 10 most common words:")
        for word, count in word_freq.most_common(10):
            print(f"  {word}: {count}")
        
        print(f"\n{'-' * 60}")
        print("Files created in current directory:")
        print("  • tool_words_alphabetical.txt - All unique words A-Z")
        print("  • tool_words_frequency.txt - Words by frequency")
        print("  • tool_lyrics_data.json - Raw data for further analysis")
        
    except Exception as e:
        print(f"\nError occurred: {e}")
        print("Please check your API token and internet connection.")

if __name__ == "__main__":
    main()