"""
Quick Content Moderation Script
Simple interface for content moderation with JSON output
"""

import os
import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))
from content_moderator import ContentModerator

def moderate_video(video_path: str, output_dir: str = "results") -> dict:
    """
    Moderate a video and return results
    
    Args:
        video_path: Path to video file
        output_dir: Directory to save results
    
    Returns:
        Dictionary with moderation results
    """
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize moderator
    moderator = ContentModerator()
    
    # Generate output filename
    video_name = Path(video_path).stem
    json_output = os.path.join(output_dir, f"{video_name}_moderation.json")
    
    # Process video
    print(f"🎥 Analyzing video: {video_path}")
    results = moderator.process_video_moderation(video_path, json_output)
    
    # Print quick summary
    summary = results['moderation_summary']
    print(f"\n📊 MODERATION SUMMARY")
    print(f"Risk Level: {summary['overall_risk_level']}")
    print(f"Total Flags: {summary['total_flags']}")
    print(f"Action Required: {summary['recommended_action']}")
    
    if results['flagged_content']:
        print(f"\n⚠️  FLAGGED CONTENT:")
        for flag in results['flagged_content'][:5]:  # Show first 5 flags
            print(f"  {flag['timestamp']} - {flag['severity']} - {flag['category']}")
            print(f"    {flag['description'][:80]}...")
        
        if len(results['flagged_content']) > 5:
            print(f"    ... and {len(results['flagged_content']) - 5} more flags")
    
    print(f"\n💾 Results saved to: {json_output}")
    return results

def batch_moderate(video_directory: str, output_dir: str = "batch_results"):
    """Moderate multiple videos in a directory"""
    
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']
    video_files = []
    
    for ext in video_extensions:
        video_files.extend(Path(video_directory).glob(f"*{ext}"))
    
    if not video_files:
        print(f"No video files found in {video_directory}")
        return
    
    print(f"Found {len(video_files)} video files to process")
    
    batch_results = []
    for video_file in video_files:
        print(f"\n{'='*60}")
        try:
            results = moderate_video(str(video_file), output_dir)
            batch_results.append({
                'file': str(video_file),
                'status': 'success',
                'risk_level': results['moderation_summary']['overall_risk_level'],
                'flags': results['moderation_summary']['total_flags']
            })
        except Exception as e:
            print(f"❌ Error processing {video_file}: {e}")
            batch_results.append({
                'file': str(video_file),
                'status': 'error',
                'error': str(e)
            })
    
    # Save batch summary
    batch_summary = {
        'processed_date': str(Path().absolute()),
        'total_videos': len(video_files),
        'results': batch_results
    }
    
    summary_file = os.path.join(output_dir, "batch_summary.json")
    with open(summary_file, 'w') as f:
        json.dump(batch_summary, f, indent=2)
    
    print(f"\n📋 Batch summary saved to: {summary_file}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Quick Content Moderation')
    parser.add_argument('input', help='Video file or directory path')
    parser.add_argument('--output', '-o', default='moderation_results', 
                       help='Output directory')
    parser.add_argument('--batch', action='store_true',
                       help='Process all videos in directory')
    
    args = parser.parse_args()
    
    if args.batch or os.path.isdir(args.input):
        batch_moderate(args.input, args.output)
    else:
        moderate_video(args.input, args.output)