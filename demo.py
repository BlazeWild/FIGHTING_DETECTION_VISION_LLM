"""
Sample Usage Examples for Content Moderation System
Demonstrates different ways to use the system
"""

import os
import sys
import json
from pathlib import Path

# Add scripts to path
sys.path.append(str(Path(__file__).parent / "scripts"))

def demo_content_moderation():
    """Demo content moderation with sample video"""
    print("🎬 Content Moderation Demo")
    print("=" * 50)
    
    # Example video path (replace with actual video)
    sample_video = "sample_video.mp4"  # You'll need to provide this
    
    if not os.path.exists(sample_video):
        print(f"⚠️  Sample video not found: {sample_video}")
        print("Please provide a video file to test with.")
        return
    
    from scripts.content_moderator import ContentModerator
    
    # Initialize moderator
    moderator = ContentModerator()
    
    # Configure for demonstration
    moderator.confidence_threshold = 0.6
    moderator.frame_interval = 30  # Analyze every 30th frame
    
    print(f"📹 Analyzing: {sample_video}")
    print(f"⚙️  Confidence threshold: {moderator.confidence_threshold}")
    print(f"⚙️  Frame interval: {moderator.frame_interval}")
    
    # Process the video
    results = moderator.process_video_moderation(sample_video, "demo_results.json")
    
    # Display results
    print("\n📊 RESULTS")
    print("-" * 30)
    
    summary = results['moderation_summary']
    print(f"Risk Level: {summary['overall_risk_level']}")
    print(f"Total Flags: {summary['total_flags']}")
    print(f"Recommended Action: {summary['recommended_action']}")
    
    if results['flagged_content']:
        print(f"\n⚠️  FLAGGED CONTENT:")
        for i, flag in enumerate(results['flagged_content'][:3], 1):
            print(f"{i}. {flag['timestamp']} - {flag['severity']} - {flag['category']}")
            print(f"   Description: {flag['description'][:60]}...")
            print(f"   Confidence: {flag['confidence']:.1%}")
            print()

def demo_batch_processing():
    """Demo batch processing of multiple videos"""
    print("\n🔄 Batch Processing Demo")
    print("=" * 50)
    
    # Create sample video directory structure
    video_dir = "sample_videos"
    os.makedirs(video_dir, exist_ok=True)
    
    print(f"📁 Looking for videos in: {video_dir}")
    
    # List video files
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv']
    video_files = []
    
    for ext in video_extensions:
        video_files.extend(Path(video_dir).glob(f"*{ext}"))
    
    if not video_files:
        print("⚠️  No video files found in sample_videos directory")
        print("Add some video files to test batch processing")
        return
    
    print(f"Found {len(video_files)} video files")
    
    from scripts.quick_moderate import batch_moderate
    
    # Process all videos
    batch_moderate(video_dir, "batch_demo_results")

def create_sample_json_output():
    """Create a sample JSON output to show format"""
    sample_results = {
        "video_info": {
            "file_path": "sample_video.mp4",
            "file_name": "sample_video.mp4",
            "analysis_date": "2025-09-22T14:30:15.123456",
            "analyzer_version": "1.0.0"
        },
        "moderation_summary": {
            "overall_risk_level": "MEDIUM",
            "total_flags": 2,
            "recommended_action": "AUTOMATED_REVIEW",
            "severity_breakdown": {
                "MEDIUM": 1,
                "LOW": 1
            },
            "category_breakdown": {
                "violence": 1,
                "weapons": 1
            },
            "action_breakdown": {
                "REVIEW": 1,
                "MONITOR": 1
            }
        },
        "flagged_content": [
            {
                "timestamp_ms": 15750.0,
                "timestamp": "00:15.750",
                "severity": "MEDIUM",
                "category": "violence",
                "description": "Two individuals engaged in physical altercation, pushing and shoving observed",
                "confidence": 0.732,
                "action_required": "REVIEW",
                "bounding_box": {
                    "x": 0.25,
                    "y": 0.35,
                    "width": 0.45,
                    "height": 0.55
                }
            },
            {
                "timestamp_ms": 28200.0,
                "timestamp": "00:28.200",
                "severity": "LOW",
                "category": "weapons",
                "description": "Kitchen knife visible on counter in cooking context, appears to be food preparation",
                "confidence": 0.642,
                "action_required": "MONITOR",
                "bounding_box": {
                    "x": 0.65,
                    "y": 0.42,
                    "width": 0.15,
                    "height": 0.08
                }
            }
        ],
        "metadata": {
            "confidence_threshold": 0.6,
            "frame_interval": 30,
            "total_frames_analyzed": 2
        }
    }
    
    # Save sample output
    with open("sample_output.json", "w", encoding='utf-8') as f:
        json.dump(sample_results, f, indent=2, ensure_ascii=False)
    
    print("\n📄 Sample JSON Output Created")
    print("=" * 50)
    print("File: sample_output.json")
    print("\nStructure:")
    print("├── video_info: Basic file and analysis information")
    print("├── moderation_summary: Overall risk assessment and statistics")
    print("├── flagged_content: Detailed list of each flagged moment")
    print("└── metadata: Analysis configuration and technical details")
    
    print(f"\nSample shows {sample_results['moderation_summary']['total_flags']} flags:")
    for flag in sample_results['flagged_content']:
        print(f"  • {flag['timestamp']} - {flag['category']} ({flag['severity']})")

def show_usage_examples():
    """Show command line usage examples"""
    print("\n💻 Command Line Usage Examples")
    print("=" * 50)
    
    examples = [
        {
            "title": "Basic Content Moderation",
            "command": "python scripts/quick_moderate.py video.mp4",
            "description": "Analyze single video with default settings"
        },
        {
            "title": "Batch Processing", 
            "command": "python scripts/quick_moderate.py videos_folder/ --batch",
            "description": "Process all videos in a directory"
        },
        {
            "title": "Custom Output Directory",
            "command": "python scripts/quick_moderate.py video.mp4 --output results/",
            "description": "Save results to specific directory"
        },
        {
            "title": "Advanced Moderation",
            "command": "python scripts/content_moderator.py video.mp4 --confidence 0.7 --output detailed.json",
            "description": "Use custom confidence threshold"
        },
        {
            "title": "Generate Report",
            "command": "python scripts/content_moderator.py video.mp4 --report report.md",
            "description": "Create human-readable markdown report"
        },
        {
            "title": "Activity Detection",
            "command": "python scripts/specialized_detectors.py video.mp4 activities",
            "description": "Detect human activities and behaviors"
        }
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"{i}. {example['title']}")
        print(f"   Command: {example['command']}")
        print(f"   Purpose: {example['description']}")
        print()

def main():
    """Run all demonstrations"""
    print("🚀 Vision Detection System - Demo & Examples")
    print("=" * 60)
    
    # Create sample JSON to show output format
    create_sample_json_output()
    
    # Show usage examples
    show_usage_examples()
    
    # Try to run actual demos if videos are available
    print("\n🎯 To run live demos:")
    print("1. Add video files to test with")
    print("2. Set up your .env file with Google API key") 
    print("3. Install requirements: pip install -r requirements.txt")
    print("4. Run: python demo.py")
    
    # Uncomment these to run actual processing (requires video files and API key)
    # demo_content_moderation()
    # demo_batch_processing()

if __name__ == "__main__":
    main()