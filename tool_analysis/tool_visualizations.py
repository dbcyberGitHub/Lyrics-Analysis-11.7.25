#!/usr/bin/env python3
"""
Tool Lyrics Visualization Suite
Creates visual representations of Tool's lyrical patterns and predictions
"""

import json
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for Windows
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import networkx as nx
from wordcloud import WordCloud
import numpy as np
from collections import Counter, defaultdict
import seaborn as sns

class ToolVisualizer:
    def __init__(self, analysis_file='tool_predictive_analysis.json'):
        print("Loading analysis data...")
        with open(analysis_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        plt.style.use('dark_background')
        self.colors = {
            'primary': '#8B0000',
            'secondary': '#DAA520',
            'accent': '#4169E1',
            'background': '#1a1a1a',
            'text': '#e0e0e0'
        }
        
    def create_cooccurrence_network(self, top_n=30, min_weight=3):
        print("\nGenerating co-occurrence network...")
        
        cooccur = self.data['cooccurrence']['cooccurrence_network']
        
        G = nx.Graph()
        edge_weights = []
        
        for word1, neighbors in cooccur.items():
            for word2, weight in neighbors[:10]:
                if weight >= min_weight:
                    G.add_edge(word1, word2, weight=weight)
                    edge_weights.append(weight)
        
        if len(G.nodes()) > top_n:
            degree_dict = dict(G.degree())
            top_nodes = sorted(degree_dict, key=degree_dict.get, reverse=True)[:top_n]
            G = G.subgraph(top_nodes).copy()
        
        fig, ax = plt.subplots(figsize=(20, 20), facecolor=self.colors['background'])
        ax.set_facecolor(self.colors['background'])
        
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        
        edges = G.edges()
        weights = [G[u][v]['weight'] for u, v in edges]
        max_weight = max(weights) if weights else 1
        
        nx.draw_networkx_edges(
            G, pos,
            width=[w/max_weight * 3 for w in weights],
            alpha=0.4,
            edge_color=self.colors['secondary'],
            ax=ax
        )
        
        node_sizes = [G.degree(node) * 300 for node in G.nodes()]
        nx.draw_networkx_nodes(
            G, pos,
            node_size=node_sizes,
            node_color=self.colors['primary'],
            alpha=0.8,
            ax=ax
        )
        
        nx.draw_networkx_labels(
            G, pos,
            font_size=10,
            font_color=self.colors['text'],
            font_weight='bold',
            ax=ax
        )
        
        ax.set_title(
            "Tool Lyrics: Word Co-occurrence Network\n"
            "Node size = connectivity | Edge thickness = co-occurrence frequency",
            fontsize=18,
            color=self.colors['text'],
            pad=20,
            fontweight='bold'
        )
        ax.axis('off')
        
        plt.tight_layout()
        plt.savefig('tool_cooccurrence_network.png', dpi=300, facecolor=self.colors['background'])
        print("✓ Saved: tool_cooccurrence_network.png")
        plt.close()
    
    def create_thematic_heatmap(self):
        print("\nGenerating thematic heatmap...")
        
        album_stats = self.data['album_evolution']['album_statistics']
        
        albums = []
        categories = set()
        
        for album, stats in album_stats.items():
            if 'thematic_presence' in stats and stats['thematic_presence']:
                albums.append(album)
                categories.update(stats['thematic_presence'].keys())
        
        categories = sorted(categories)
        
        matrix = []
        for album in albums:
            row = []
            for category in categories:
                count = album_stats[album]['thematic_presence'].get(category, 0)
                row.append(count)
            matrix.append(row)
        
        matrix = np.array(matrix)
        
        fig, ax = plt.subplots(figsize=(14, 10), facecolor=self.colors['background'])
        
        matrix_normalized = matrix / (matrix.sum(axis=1, keepdims=True) + 1e-10) * 100
        
        sns.heatmap(
            matrix_normalized,
            xticklabels=[c.replace('_', ' ').title() for c in categories],
            yticklabels=albums,
            cmap='YlOrRd',
            annot=matrix,
            fmt='g',
            cbar_kws={'label': '% of Album\'s Thematic Content'},
            ax=ax,
            linewidths=0.5,
            linecolor='black'
        )
        
        ax.set_title(
            'Tool Thematic Evolution Across Albums\n'
            'Numbers show raw frequency | Color shows % of album content',
            fontsize=16,
            color=self.colors['text'],
            pad=20,
            fontweight='bold'
        )
        
        ax.set_xlabel('Thematic Category', fontsize=12, color=self.colors['text'])
        ax.set_ylabel('Album', fontsize=12, color=self.colors['text'])
        
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right', fontsize=10)
        plt.setp(ax.get_yticklabels(), rotation=0, fontsize=11)
        
        plt.tight_layout()
        plt.savefig('tool_thematic_heatmap.png', dpi=300, facecolor=self.colors['background'])
        print("✓ Saved: tool_thematic_heatmap.png")
        plt.close()
    
    def create_wordcloud_by_album(self):
        print("\nGenerating album word clouds...")
        
        eras = {
            'Early Tool (Opiate/Undertow)': ['Opiate', 'Undertow'],
            'Progressive Era (Ænima/Lateralus)': ['Ænima', 'Lateralus'],
            'Mature Tool (10,000 Days/Fear Inoculum)': ['10,000 Days', 'Fear Inoculum']
        }
        
        album_stats = self.data['album_evolution']['album_statistics']
        
        fig, axes = plt.subplots(1, 3, figsize=(24, 8), facecolor=self.colors['background'])
        
        for idx, (era_name, albums) in enumerate(eras.items()):
            era_themes = defaultdict(int)
            for album in albums:
                if album in album_stats and 'thematic_presence' in album_stats[album]:
                    for category, count in album_stats[album]['thematic_presence'].items():
                        era_themes[category] += count
            
            if era_themes:
                wordcloud = WordCloud(
                    width=800,
                    height=600,
                    background_color=self.colors['background'],
                    colormap='RdYlBu_r',
                    relative_scaling=0.5,
                    min_font_size=10,
                    max_font_size=100
                ).generate_from_frequencies(era_themes)
                
                axes[idx].imshow(wordcloud, interpolation='bilinear')
                axes[idx].set_title(
                    era_name,
                    fontsize=14,
                    color=self.colors['text'],
                    fontweight='bold',
                    pad=10
                )
                axes[idx].axis('off')
        
        plt.suptitle(
            'Tool Thematic Evolution: Word Clouds by Era',
            fontsize=18,
            color=self.colors['text'],
            fontweight='bold',
            y=0.98
        )
        
        plt.tight_layout()
        plt.savefig('tool_wordclouds_by_era.png', dpi=300, facecolor=self.colors['background'])
        print("✓ Saved: tool_wordclouds_by_era.png")
        plt.close()
    
    def create_bigram_frequency_chart(self, top_n=25):
        print("\nGenerating bigram frequency chart...")
        
        bigrams = self.data['bigrams_trigrams']['top_bigrams'][:top_n]
        phrases = [phrase for phrase, _ in bigrams]
        counts = [count for _, count in bigrams]
        
        fig, ax = plt.subplots(figsize=(12, 10), facecolor=self.colors['background'])
        ax.set_facecolor(self.colors['background'])
        
        y_pos = np.arange(len(phrases))
        bars = ax.barh(y_pos, counts, color=self.colors['primary'], alpha=0.8, edgecolor='white', linewidth=0.5)
        
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count + max(counts)*0.01, i, f'{count}', 
                   va='center', ha='left', fontsize=9, color=self.colors['text'])
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(phrases, fontsize=10, color=self.colors['text'])
        ax.invert_yaxis()
        
        ax.set_xlabel('Frequency', fontsize=12, color=self.colors['text'], fontweight='bold')
        ax.set_title(
            f'Top {top_n} Most Common Two-Word Phrases in Tool Lyrics',
            fontsize=16,
            color=self.colors['text'],
            pad=20,
            fontweight='bold'
        )
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['bottom'].set_color(self.colors['text'])
        ax.spines['left'].set_color(self.colors['text'])
        ax.tick_params(colors=self.colors['text'])
        ax.grid(axis='x', alpha=0.2, color=self.colors['text'])
        
        plt.tight_layout()
        plt.savefig('tool_top_bigrams.png', dpi=300, facecolor=self.colors['background'])
        print("✓ Saved: tool_top_bigrams.png")
        plt.close()
    
    def create_prediction_infographic(self):
        print("\nGenerating prediction infographic...")
        
        pred = self.data['predictions']
        
        fig = plt.figure(figsize=(16, 20), facecolor=self.colors['background'])
        gs = fig.add_gridspec(6, 2, hspace=0.4, wspace=0.3)
        
        fig.suptitle(
            'TOOL: Predicted Approach to "AUGMENT THE FLESH"',
            fontsize=24,
            color=self.colors['secondary'],
            fontweight='bold',
            y=0.98
        )
        
        ax1 = fig.add_subplot(gs[0, :])
        ax1.axis('off')
        
        interpretation_text = f"{pred['predicted_approach']['most_likely_interpretation']}"
        box = FancyBboxPatch(
            (0.1, 0.2), 0.8, 0.6,
            boxstyle="round,pad=0.05",
            edgecolor=self.colors['primary'],
            facecolor=self.colors['primary'],
            alpha=0.3,
            linewidth=3
        )
        ax1.add_patch(box)
        ax1.text(
            0.5, 0.5, interpretation_text,
            ha='center', va='center',
            fontsize=18,
            color=self.colors['text'],
            fontweight='bold',
            transform=ax1.transAxes
        )
        ax1.set_xlim(0, 1)
        ax1.set_ylim(0, 1)
        
        ax2 = fig.add_subplot(gs[1, :])
        ax2.axis('off')
        ax2.text(
            0.05, 0.9, 'REASONING:',
            fontsize=14,
            color=self.colors['secondary'],
            fontweight='bold',
            transform=ax2.transAxes
        )
        
        reasoning = pred['predicted_approach']['reasoning']
        for i, reason in enumerate(reasoning):
            ax2.text(
                0.08, 0.7 - i*0.18, f'• {reason}',
                fontsize=11,
                color=self.colors['text'],
                transform=ax2.transAxes,
                wrap=True
            )
        
        ax3 = fig.add_subplot(gs[2, 0])
        categories = pred['thematic_framework']['relevant_categories']
        
        labels = [c.replace('_', ' ').title() for c in categories.keys()]
        sizes = list(categories.values())
        colors_pie = ['#8B0000', '#DAA520', '#4169E1', '#9370DB']
        
        wedges, texts, autotexts = ax3.pie(
            sizes,
            labels=labels,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors_pie,
            textprops={'color': self.colors['text'], 'fontsize': 10}
        )
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        ax3.set_title(
            'Relevant Thematic\nCategories',
            fontsize=12,
            color=self.colors['text'],
            fontweight='bold',
            pad=10
        )
        
        ax4 = fig.add_subplot(gs[2, 1])
        ax4.axis('off')
        
        struct = pred['structural_predictions']
        
        struct_text = f"""STRUCTURAL PREDICTIONS

Length: {struct['predicted_length']}

POV: {struct['predicted_pov']}

Structure: {struct['predicted_structure']}

Title Repetition: {struct['title_repetition_likelihood']}
"""
        
        ax4.text(
            0.05, 0.95, struct_text,
            fontsize=10,
            color=self.colors['text'],
            verticalalignment='top',
            transform=ax4.transAxes,
            family='monospace',
            bbox=dict(boxstyle='round', facecolor=self.colors['primary'], alpha=0.3, edgecolor=self.colors['secondary'], linewidth=2)
        )
        
        ax5 = fig.add_subplot(gs[3, :])
        ax5.set_facecolor(self.colors['background'])
        
        trajectory_stages = ['Contemplation', 'Recognition', 'Transformation', 'Integration', 'Transcendence']
        x_pos = np.arange(len(trajectory_stages))
        intensity = [3, 5, 7, 8, 10]
        
        ax5.plot(x_pos, intensity, color=self.colors['primary'], linewidth=4, marker='o', markersize=12, alpha=0.8)
        ax5.fill_between(x_pos, intensity, alpha=0.3, color=self.colors['primary'])
        
        ax5.set_xticks(x_pos)
        ax5.set_xticklabels(trajectory_stages, rotation=15, ha='right', fontsize=10, color=self.colors['text'])
        ax5.set_ylabel('Emotional Intensity', fontsize=11, color=self.colors['text'], fontweight='bold')
        ax5.set_title('Predicted Emotional Trajectory', fontsize=12, color=self.colors['text'], fontweight='bold', pad=10)
        
        ax5.spines['top'].set_visible(False)
        ax5.spines['right'].set_visible(False)
        ax5.spines['bottom'].set_color(self.colors['text'])
        ax5.spines['left'].set_color(self.colors['text'])
        ax5.tick_params(colors=self.colors['text'])
        ax5.grid(alpha=0.2, color=self.colors['text'])
        
        ax6 = fig.add_subplot(gs[4, :])
        ax6.axis('off')
        
        narrative = pred['predicted_approach']['probable_narrative']
        
        ax6.text(
            0.05, 0.8, 'PROBABLE NARRATIVE:',
            fontsize=14,
            color=self.colors['secondary'],
            fontweight='bold',
            transform=ax6.transAxes
        )
        
        ax6.text(
            0.5, 0.4, narrative,
            ha='center', va='center',
            fontsize=13,
            color=self.colors['text'],
            transform=ax6.transAxes,
            bbox=dict(boxstyle='round', facecolor=self.colors['accent'], alpha=0.2, edgecolor=self.colors['accent'], linewidth=2)
        )
        
        ax7 = fig.add_subplot(gs[5, :])
        ax7.axis('off')
        
        vocab = pred['likely_vocabulary']
        
        ax7.text(
            0.05, 0.95, 'LIKELY VOCABULARY ELEMENTS:',
            fontsize=14,
            color=self.colors['secondary'],
            fontweight='bold',
            transform=ax7.transAxes
        )
        
        flesh_words = [word for word, _ in vocab.get('flesh_associated_words', [])[:8]]
        
        vocab_text = f"""
Body Terms: {', '.join(list(vocab.get('body_terms_frequency', {}).keys())[:12])}

Transformation Phrases: {', '.join(vocab.get('transformation_vocabulary', ['evolving', 'transcending', 'spiraling'])[:8])}

Associated with 'flesh': {', '.join(flesh_words) if flesh_words else 'blood, bone, skin, vessel'}
"""
        
        ax7.text(
            0.08, 0.6, vocab_text,
            fontsize=10,
            color=self.colors['text'],
            verticalalignment='top',
            transform=ax7.transAxes,
            family='monospace'
        )
        
        plt.tight_layout()
        plt.savefig('tool_prediction_infographic.png', dpi=300, facecolor=self.colors['background'])
        print("✓ Saved: tool_prediction_infographic.png")
        plt.close()
    
    def create_album_vocabulary_evolution(self):
        print("\nGenerating vocabulary evolution chart...")
        
        album_stats = self.data['album_evolution']['album_statistics']
        
        albums = []
        unique_words = []
        avg_words = []
        
        for album, stats in album_stats.items():
            if stats.get('unique_word_count', 0) > 0:
                albums.append(album)
                unique_words.append(stats['unique_word_count'])
                avg_words.append(stats['avg_word_count'])
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), facecolor=self.colors['background'])
        
        x_pos = np.arange(len(albums))
        
        ax1.set_facecolor(self.colors['background'])
        ax1.plot(x_pos, unique_words, color=self.colors['primary'], linewidth=3, marker='o', markersize=10, label='Unique Words')
        ax1.fill_between(x_pos, unique_words, alpha=0.3, color=self.colors['primary'])
        
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(albums, rotation=30, ha='right', fontsize=11, color=self.colors['text'])
        ax1.set_ylabel('Unique Words per Album', fontsize=12, color=self.colors['text'], fontweight='bold')
        ax1.set_title('Tool Vocabulary Richness Evolution', fontsize=14, color=self.colors['text'], fontweight='bold', pad=10)
        
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)
        ax1.spines['bottom'].set_color(self.colors['text'])
        ax1.spines['left'].set_color(self.colors['text'])
        ax1.tick_params(colors=self.colors['text'])
        ax1.grid(alpha=0.2, color=self.colors['text'])
        
        ax2.set_facecolor(self.colors['background'])
        ax2.bar(x_pos, avg_words, color=self.colors['secondary'], alpha=0.8, edgecolor='white', linewidth=1)
        
        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(albums, rotation=30, ha='right', fontsize=11, color=self.colors['text'])
        ax2.set_ylabel('Avg Words per Song', fontsize=12, color=self.colors['text'], fontweight='bold')
        ax2.set_title('Tool Song Length Evolution (by word count)', fontsize=14, color=self.colors['text'], fontweight='bold', pad=10)
        
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        ax2.spines['bottom'].set_color(self.colors['text'])
        ax2.spines['left'].set_color(self.colors['text'])
        ax2.tick_params(colors=self.colors['text'])
        ax2.grid(alpha=0.2, color=self.colors['text'])
        
        plt.tight_layout()
        plt.savefig('tool_vocabulary_evolution.png', dpi=300, facecolor=self.colors['background'])
        print("✓ Saved: tool_vocabulary_evolution.png")
        plt.close()
    
    def create_all_visualizations(self):
        print("\n" + "="*60)
        print("GENERATING TOOL VISUALIZATION SUITE")
        print("="*60)
        
        try:
            self.create_cooccurrence_network()
            self.create_thematic_heatmap()
            self.create_wordcloud_by_album()
            self.create_bigram_frequency_chart()
            self.create_prediction_infographic()
            self.create_album_vocabulary_evolution()
            
            print("\n" + "="*60)
            print("ALL VISUALIZATIONS COMPLETE!")
            print("="*60)
            print("\nGenerated files:")
            print("  • tool_cooccurrence_network.png - Word relationship network")
            print("  • tool_thematic_heatmap.png - Theme frequency by album")
            print("  • tool_wordclouds_by_era.png - Thematic word clouds")
            print("  • tool_top_bigrams.png - Most common phrases")
            print("  • tool_prediction_infographic.png - Full prediction summary")
            print("  • tool_vocabulary_evolution.png - Vocabulary growth over time")
            
        except Exception as e:
            print(f"\nError generating visualizations: {e}")
            import traceback
            traceback.print_exc()

def main():
    print("="*60)
    print("TOOL LYRICS VISUALIZATION SUITE")
    print("="*60)
    print("\nThis script creates visual representations of Tool's")
    print("lyrical patterns and predictions for 'Augment the Flesh'")
    print("\nMake sure you've run tool_predictive_analysis.py first!")
    print("-"*60)
    
    try:
        visualizer = ToolVisualizer()
        visualizer.create_all_visualizations()
        
        print("\n✓ All visualizations saved successfully!")
        print("\nReview the PNG files to see Tool's compositional DNA visualized.")
        
    except FileNotFoundError:
        print("\nError: Could not find 'tool_predictive_analysis.json'")
        print("Please run 'tool_predictive_analysis.py' first to generate the data.")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()