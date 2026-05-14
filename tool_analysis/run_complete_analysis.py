import sys
import os

def check_dependencies():
    required = ['lyricsgenius', 'matplotlib', 'networkx', 'wordcloud', 'numpy', 'seaborn']
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print("Missing required packages:")
        for pkg in missing:
            print(f"  • {pkg}")
        print("\nInstall them with:")
        print("  pip install -r requirements.txt")
        return False
    
    return True

def main():
    print("="*70)
    print("TOOL LYRICS: COMPLETE ANALYSIS PIPELINE")
    print("Predictive Analysis for 'Augment the Flesh'")
    print("="*70)
    
    if not check_dependencies():
        return
    
    print("\nThis pipeline will:")
    print("  1. Fetch all Tool lyrics from Genius")
    print("  2. Analyze patterns, themes, and structures")
    print("  3. Generate predictions for 'Augment the Flesh'")
    print("  4. Create 6 detailed visualizations")
    print("\n" + "-"*70)
    
    api_token = input("\nEnter your Genius API token: ").strip()
    
    if not api_token:
        print("Error: No API token provided.")
        print("Get one at: https://genius.com/api-clients")
        return
    
    try:
        print("\n" + "="*70)
        print("STEP 1: RUNNING PREDICTIVE ANALYSIS")
        print("="*70)
        
        from tool_predictive_analysis import ToolLyricsAnalyzer
        
        analyzer = ToolLyricsAnalyzer(api_token)
        analyzer.generate_report()
        
        print("\n✓ Analysis complete!")
        
        print("\n" + "="*70)
        print("STEP 2: GENERATING VISUALIZATIONS")
        print("="*70)
        
        from tool_visualizations import ToolVisualizer
        
        visualizer = ToolVisualizer()
        visualizer.create_all_visualizations()
        
        print("\n✓ Visualizations complete!")
        
        print("\n" + "="*70)
        print("PIPELINE COMPLETE!")
        print("="*70)
        
        print("\n📊 DATA FILES:")
        print("  • tool_predictive_analysis.json - Complete analysis data")
        print("  • tool_prediction_report.txt - Human-readable report")
        
        print("\n🎨 VISUALIZATIONS:")
        print("  • tool_cooccurrence_network.png - Word relationship network")
        print("  • tool_thematic_heatmap.png - Theme evolution by album")
        print("  • tool_wordclouds_by_era.png - Era-based word clouds")
        print("  • tool_top_bigrams.png - Most common phrases")
        print("  • tool_prediction_infographic.png - 'Augment the Flesh' predictions")
        print("  • tool_vocabulary_evolution.png - Vocabulary growth timeline")
        
        print("\n" + "="*70)
        print("Review the files to understand Tool's compositional DNA!")
        print("="*70)
        
    except KeyboardInterrupt:
        print("\n\nPipeline interrupted by user.")
    except Exception as e:
        print(f"\n\nError in pipeline: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
