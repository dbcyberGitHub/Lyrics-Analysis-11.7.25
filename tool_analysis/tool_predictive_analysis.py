import lyricsgenius
import re
import json
from collections import Counter, defaultdict
from datetime import datetime

class ToolLyricsAnalyzer:
    def __init__(self, api_token):
        self.genius = lyricsgenius.Genius(api_token)
        self.genius.verbose = False
        self.genius.remove_section_headers = True
        self.genius.skip_non_songs = True
        self.genius.excluded_terms = ["(Live)", "(Remix)", "(Demo)"]
        
        self.thematic_categories = {
            'body_anatomical': ['flesh', 'blood', 'bone', 'skin', 'eye', 'eyes', 'hand', 'hands', 
                               'body', 'heart', 'brain', 'spine', 'vein', 'veins', 'muscle',
                               'limb', 'limbs', 'arm', 'arms', 'finger', 'fingers'],
            'transformation': ['evolve', 'transform', 'change', 'transcend', 'ascend', 'descend',
                             'metamorphosis', 'shift', 'emerge', 'becoming', 'spiral', 'grow',
                             'growth', 'mutation', 'mutate', 'shed', 'rebirth', 'reborn'],
            'technology_mechanical': ['machine', 'tool', 'instrument', 'device', 'mechanical',
                                     'augment', 'enhance', 'extend', 'amplify', 'artificial',
                                     'synthetic', 'construct', 'build', 'forge'],
            'spiritual_consciousness': ['soul', 'spirit', 'consciousness', 'awareness', 'awaken',
                                       'enlighten', 'divine', 'sacred', 'holy', 'transcendent',
                                       'mind', 'psyche', 'pneuma', 'breath', 'light'],
            'containment_boundary': ['prison', 'cage', 'bind', 'bound', 'trap', 'trapped', 'vessel',
                                    'temple', 'shell', 'barrier', 'wall', 'limit', 'confined',
                                    'contain', 'border', 'edge', 'boundary'],
            'destruction_decay': ['decay', 'rot', 'corrupt', 'corrode', 'rust', 'wither', 'die',
                                'death', 'dying', 'dead', 'destroy', 'break', 'shatter', 'crumble'],
            'integration_unity': ['one', 'unite', 'unify', 'merge', 'blend', 'fuse', 'join',
                                'connect', 'connected', 'together', 'whole', 'complete', 'integrate'],
            'duality_conflict': ['two', 'dual', 'split', 'divide', 'separate', 'oppose', 'contrast',
                               'conflict', 'war', 'battle', 'fight', 'struggle', 'tension'],
            'perception_sight': ['see', 'seeing', 'watch', 'watching', 'witness', 'observe',
                               'vision', 'perceive', 'look', 'looking', 'gaze', 'view', 'blind'],
            'emotion_fear': ['fear', 'afraid', 'terror', 'dread', 'anxiety', 'panic', 'phobia'],
            'emotion_anger': ['anger', 'rage', 'fury', 'hate', 'hatred', 'mad', 'wrath', 'hostile'],
            'emotion_peace': ['peace', 'calm', 'serene', 'tranquil', 'quiet', 'still', 'rest']
        }
        
        self.songs_data = []
        
    def clean_lyrics(self, lyrics):
        if not lyrics:
            return ""
        lyrics = re.sub(r'\d+Embed$', '', lyrics)
        lyrics = re.sub(r'\[.*?\]', '', lyrics)
        return lyrics.strip()
    
    def tokenize(self, text):
        words = re.findall(r'\b[a-z]+\b', text.lower())
        return words
    
    def get_ngrams(self, words, n):
        return list(zip(*[words[i:] for i in range(n)]))
    
    def fetch_tool_songs(self):
        print("Fetching Tool's discography...")
        artist = self.genius.search_artist("Tool", max_songs=None, sort="popularity")
        
        if not artist:
            raise Exception("Could not find Tool on Genius")
        
        print(f"Found {len(artist.songs)} songs\n")
        
        for song in artist.songs:
            if song.lyrics:
                cleaned_lyrics = self.clean_lyrics(song.lyrics)
                words = self.tokenize(cleaned_lyrics)
                
                song_data = {
                    'title': song.title,
                    'album': song.album if hasattr(song, 'album') and song.album else 'Unknown',
                    'lyrics': cleaned_lyrics,
                    'words': words,
                    'word_count': len(words),
                    'unique_words': len(set(words)),
                    'year': song.year if hasattr(song, 'year') else None
                }
                
                self.songs_data.append(song_data)
                print(f"✓ {song.title}")
        
        return len(self.songs_data)
    
    def analyze_bigrams_trigrams(self):
        print("\n" + "="*60)
        print("ANALYZING BIGRAMS & TRIGRAMS")
        print("="*60)
        
        all_bigrams = []
        all_trigrams = []
        
        for song in self.songs_data:
            bigrams = self.get_ngrams(song['words'], 2)
            trigrams = self.get_ngrams(song['words'], 3)
            all_bigrams.extend(bigrams)
            all_trigrams.extend(trigrams)
        
        bigram_freq = Counter(all_bigrams)
        trigram_freq = Counter(all_trigrams)
        
        results = {
            'top_bigrams': [(' '.join(bg), count) for bg, count in bigram_freq.most_common(50)],
            'top_trigrams': [(' '.join(tg), count) for tg, count in trigram_freq.most_common(30)],
            'total_bigrams': len(bigram_freq),
            'total_trigrams': len(trigram_freq)
        }
        
        return results
    
    def analyze_thematic_categories(self):
        print("\n" + "="*60)
        print("ANALYZING THEMATIC CATEGORIES")
        print("="*60)
        
        category_counts = defaultdict(lambda: defaultdict(int))
        category_songs = defaultdict(lambda: defaultdict(list))
        
        for song in self.songs_data:
            word_set = set(song['words'])
            
            for category, keywords in self.thematic_categories.items():
                for keyword in keywords:
                    count = song['words'].count(keyword)
                    if count > 0:
                        category_counts[category][keyword] += count
                        category_songs[category][keyword].append({
                            'title': song['title'],
                            'count': count
                        })
        
        category_totals = {}
        for category, words in category_counts.items():
            category_totals[category] = sum(words.values())
        
        results = {
            'category_totals': dict(sorted(category_totals.items(), key=lambda x: x[1], reverse=True)),
            'category_details': dict(category_counts),
            'category_songs': dict(category_songs)
        }
        
        return results
    
    def analyze_word_cooccurrence(self, window_size=5):
        print("\n" + "="*60)
        print("ANALYZING WORD CO-OCCURRENCE NETWORKS")
        print("="*60)
        
        thematic_words = set()
        for category, words in self.thematic_categories.items():
            thematic_words.update(words)
        
        cooccurrence = defaultdict(lambda: defaultdict(int))
        
        for song in self.songs_data:
            words = song['words']
            
            for i, word in enumerate(words):
                if word in thematic_words:
                    start = max(0, i - window_size)
                    end = min(len(words), i + window_size + 1)
                    
                    for j in range(start, end):
                        if i != j and words[j] in thematic_words:
                            cooccurrence[word][words[j]] += 1
        
        cooccurrence_sorted = {}
        for word, neighbors in cooccurrence.items():
            cooccurrence_sorted[word] = sorted(neighbors.items(), key=lambda x: x[1], reverse=True)[:20]
        
        results = {
            'cooccurrence_network': dict(cooccurrence_sorted)
        }
        
        return results
    
    def analyze_title_patterns(self):
        print("\n" + "="*60)
        print("ANALYZING TITLE-TO-CONTENT PATTERNS")
        print("="*60)
        
        title_analysis = []
        
        for song in self.songs_data:
            title_words = self.tokenize(song['title'])
            lyrics_words = set(song['words'])
            
            title_in_lyrics = []
            for tw in title_words:
                if tw in lyrics_words:
                    count = song['words'].count(tw)
                    title_in_lyrics.append({'word': tw, 'count': count})
            
            title_analysis.append({
                'title': song['title'],
                'title_words': title_words,
                'title_in_lyrics': title_in_lyrics,
                'title_repetition': len(title_in_lyrics) > 0
            })
        
        titles_with_repetition = sum(1 for t in title_analysis if t['title_repetition'])
        repetition_rate = titles_with_repetition / len(title_analysis) * 100 if title_analysis else 0
        
        results = {
            'title_details': title_analysis,
            'titles_with_repetition': titles_with_repetition,
            'repetition_rate': repetition_rate,
            'total_songs': len(title_analysis)
        }
        
        return results
    
    def analyze_album_evolution(self):
        print("\n" + "="*60)
        print("ANALYZING ALBUM EVOLUTION")
        print("="*60)
        
        album_stats = defaultdict(lambda: {
            'songs': [],
            'total_words': 0,
            'unique_words': set(),
            'avg_word_count': 0,
            'thematic_presence': defaultdict(int)
        })
        
        for song in self.songs_data:
            # FIX: Handle album being a dict or None
            album = song.get('album', 'Unknown')
            if isinstance(album, dict):
                album = album.get('name', 'Unknown')
            if not album or album == '':
                album = 'Unknown'
            
            album_stats[album]['songs'].append(song['title'])
            album_stats[album]['total_words'] += song['word_count']
            album_stats[album]['unique_words'].update(song['words'])
            
            word_set = set(song['words'])
            for category, keywords in self.thematic_categories.items():
                for keyword in keywords:
                    if keyword in word_set:
                        album_stats[album]['thematic_presence'][category] += song['words'].count(keyword)
        
        for album in album_stats:
            num_songs = len(album_stats[album]['songs'])
            if num_songs > 0:
                album_stats[album]['avg_word_count'] = album_stats[album]['total_words'] / num_songs
            album_stats[album]['unique_word_count'] = len(album_stats[album]['unique_words'])
            album_stats[album]['unique_words'] = None
        
        results = {
            'album_statistics': dict(album_stats)
        }
        
        return results
    
    def predict_augment_the_flesh(self, all_analyses):
        print("\n" + "="*60)
        print("GENERATING PREDICTIONS FOR 'AUGMENT THE FLESH'")
        print("="*60)
        
        predictions = {
            'title': 'Augment the Flesh',
            'predicted_approach': {},
            'likely_vocabulary': {},
            'thematic_framework': {},
            'structural_predictions': {}
        }
        
        thematic = all_analyses['thematic_categories']['category_totals']
        
        predictions['thematic_framework'] = {
            'primary_theme': 'Body/Technology Interface',
            'relevant_categories': {
                'body_anatomical': thematic.get('body_anatomical', 0),
                'transformation': thematic.get('transformation', 0),
                'technology_mechanical': thematic.get('technology_mechanical', 0),
                'spiritual_consciousness': thematic.get('spiritual_consciousness', 0)
            },
            'interpretation': 'Based on thematic patterns, Tool would likely explore augmentation as both physical transformation and consciousness expansion, not purely mechanical.'
        }
        
        cooccur = all_analyses['cooccurrence']['cooccurrence_network']
        
        flesh_neighbors = []
        if 'flesh' in cooccur:
            flesh_neighbors = cooccur['flesh'][:10]
        
        predictions['likely_vocabulary'] = {
            'flesh_associated_words': flesh_neighbors,
            'transformation_vocabulary': [
                word for word, count in all_analyses['bigrams_trigrams']['top_bigrams']
                if any(t in word for t in ['evolve', 'transform', 'change', 'spiral', 'grow'])
            ][:10],
            'body_terms_frequency': {
                word: count for word, count in 
                all_analyses['thematic_categories']['category_details']['body_anatomical'].items()
            }
        }
        
        title_patterns = all_analyses['title_patterns']
        predictions['structural_predictions'] = {
            'title_repetition_likelihood': f"{title_patterns['repetition_rate']:.1f}%",
            'likely_repeats_title': title_patterns['repetition_rate'] > 50,
            'predicted_pov': 'First person (based on modern Tool style)',
            'predicted_length': '10+ minutes (consistent with Fear Inoculum era)',
            'predicted_structure': 'Extended build, minimal traditional verse/chorus'
        }
        
        predictions['predicted_approach'] = {
            'most_likely_interpretation': 'Transhumanism meets Spiritual Transcendence',
            'reasoning': [
                'Tool historically merges physical and metaphysical',
                'Body-as-vessel metaphor is recurring theme',
                'Technology seen as tool for consciousness expansion',
                'Likely explores boundary between human and enhanced'
            ],
            'emotional_trajectory': 'Contemplative to transcendent (Fear Inoculum pattern)',
            'probable_narrative': 'Journey from limitation → augmentation → integration → transcendence'
        }
        
        return predictions
    
    def generate_report(self):
        print("\n" + "="*60)
        print("TOOL PREDICTIVE ANALYSIS ENGINE")
        print("Analyzing songwriting patterns for: 'Augment the Flesh'")
        print("="*60)
        
        song_count = self.fetch_tool_songs()
        
        analyses = {
            'metadata': {
                'generated': datetime.now().isoformat(),
                'total_songs_analyzed': song_count,
                'target_song': 'Augment the Flesh'
            },
            'bigrams_trigrams': self.analyze_bigrams_trigrams(),
            'thematic_categories': self.analyze_thematic_categories(),
            'cooccurrence': self.analyze_word_cooccurrence(),
            'title_patterns': self.analyze_title_patterns(),
            'album_evolution': self.analyze_album_evolution()
        }
        
        predictions = self.predict_augment_the_flesh(analyses)
        analyses['predictions'] = predictions
        
        with open('tool_predictive_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(analyses, f, indent=2, ensure_ascii=False)
        
        self.generate_readable_report(analyses)
        
        print("\n" + "="*60)
        print("ANALYSIS COMPLETE!")
        print("="*60)
        print("\nFiles generated:")
        print("  • tool_predictive_analysis.json - Complete data")
        print("  • tool_prediction_report.txt - Human-readable report")
        
        return analyses
    
    def generate_readable_report(self, analyses):
        with open('tool_prediction_report.txt', 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("TOOL PREDICTIVE ANALYSIS: 'AUGMENT THE FLESH'\n")
            f.write("="*80 + "\n\n")
            
            pred = analyses['predictions']
            
            f.write("PREDICTED APPROACH\n")
            f.write("-"*80 + "\n")
            f.write(f"Title: {pred['title']}\n\n")
            f.write(f"Primary Interpretation: {pred['predicted_approach']['most_likely_interpretation']}\n\n")
            f.write("Reasoning:\n")
            for reason in pred['predicted_approach']['reasoning']:
                f.write(f"  • {reason}\n")
            f.write(f"\nEmotional Trajectory: {pred['predicted_approach']['emotional_trajectory']}\n")
            f.write(f"Probable Narrative: {pred['predicted_approach']['probable_narrative']}\n\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("THEMATIC FRAMEWORK\n")
            f.write("-"*80 + "\n")
            f.write(f"Primary Theme: {pred['thematic_framework']['primary_theme']}\n\n")
            f.write("Relevant Category Frequencies:\n")
            for cat, count in pred['thematic_framework']['relevant_categories'].items():
                f.write(f"  {cat}: {count} occurrences\n")
            f.write(f"\n{pred['thematic_framework']['interpretation']}\n\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("TOP RECURRING PHRASES (Bigrams)\n")
            f.write("-"*80 + "\n")
            for phrase, count in analyses['bigrams_trigrams']['top_bigrams'][:30]:
                f.write(f"  {phrase}: {count}\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("TOP RECURRING PHRASES (Trigrams)\n")
            f.write("-"*80 + "\n")
            for phrase, count in analyses['bigrams_trigrams']['top_trigrams'][:20]:
                f.write(f"  {phrase}: {count}\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("THEMATIC CATEGORY FREQUENCIES (Total Corpus)\n")
            f.write("-"*80 + "\n")
            for category, total in analyses['thematic_categories']['category_totals'].items():
                f.write(f"  {category}: {total}\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("STRUCTURAL PREDICTIONS\n")
            f.write("-"*80 + "\n")
            struct = pred['structural_predictions']
            f.write(f"  Title Repetition Likelihood: {struct['title_repetition_likelihood']}\n")
            f.write(f"  Likely to Repeat Title in Lyrics: {struct['likely_repeats_title']}\n")
            f.write(f"  Predicted POV: {struct['predicted_pov']}\n")
            f.write(f"  Predicted Length: {struct['predicted_length']}\n")
            f.write(f"  Predicted Structure: {struct['predicted_structure']}\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("END REPORT\n")
            f.write("="*80 + "\n")

def main():
    print("="*60)
    print("TOOL PREDICTIVE SONGWRITING ANALYSIS")
    print("Target Song: 'Augment the Flesh'")
    print("="*60)
    print("\nThis script analyzes Tool's complete discography to predict")
    print("how they would approach writing 'Augment the Flesh'")
    print("\nYou'll need a Genius API token (free).")
    print("Get one at: https://genius.com/api-clients")
    print("-"*60)
    
    api_token = input("\nEnter your Genius API token: ").strip()
    
    if not api_token:
        print("Error: No API token provided.")
        return
    
    try:
        analyzer = ToolLyricsAnalyzer(api_token)
        analyzer.generate_report()
        
        print("\n✓ Analysis complete!")
        print("\nCheck the generated files for detailed predictions.")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()