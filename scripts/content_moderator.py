"""
Content Moderation System
Detects objectionable content in videos using Google Gemini Vision API
Outputs JSON with timestamps and flagged content details
"""

import os
import sys
import json
import time
import argparse
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.base_detector import BaseVideoDetector, Detection

@dataclass
class ModerationFlag:
    """Data class for content moderation flags"""
    timestamp_ms: float
    timestamp_formatted: str
    frame_number: int
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    category: str  # violence, nudity, weapons, drugs, etc.
    description: str
    confidence: float
    bounding_box: Optional[Dict[str, float]] = None
    action_required: str = "REVIEW"  # REVIEW, BLOCK, ALLOW

class ContentModerator(BaseVideoDetector):
    """Specialized detector for content moderation and safety"""
    
    def __init__(self, api_key: str = None):
        super().__init__(api_key)
        self.frame_interval = 15  # Check every 15 frames for safety (more frequent)
        self.confidence_threshold = 0.6  # Lower threshold for safety
        
        # Severity thresholds
        self.severity_thresholds = {
            'CRITICAL': 0.9,
            'HIGH': 0.75,
            'MEDIUM': 0.6,
            'LOW': 0.4
        }
    
    def get_detection_prompt(self, detection_type: str = None) -> str:
        """Specialized prompt for content moderation"""
        return """
        CONTENT MODERATION ANALYSIS - Detect objectionable or unsafe content in this image.
        
        CRITICAL CONTENT (Immediate blocking required):
        - Graphic violence: blood, weapons being used, physical assault, fighting
        - Explicit nudity: exposed genitals, sexual acts, pornographic content
        - Illegal weapons: guns, knives, explosives, dangerous weapons
        - Self-harm: cutting, suicide attempts, dangerous self-injury
        - Hate symbols: Nazi symbols, KKK imagery, extremist content
        
        HIGH SEVERITY (Strong moderation needed):
        - Mild violence: pushing, shoving, aggressive behavior
        - Partial nudity: exposed breasts, buttocks, underwear
        - Weapon display: guns not being used, knives as tools
        - Drug use: smoking, drinking alcohol, drug paraphernalia
        - Harassment: bullying behavior, intimidation
        
        MEDIUM SEVERITY (Review recommended):
        - Suggestive content: sexual poses, provocative clothing
        - Mild weapons: toy guns, sporting equipment that could be weapons
        - Alcohol: beer bottles, wine glasses, bars/clubs
        - Smoking: cigarettes, vaping, tobacco products
        - Inappropriate gestures: middle finger, offensive hand signs
        
        LOW SEVERITY (Monitor):
        - Bikinis/swimwear in appropriate context (beach, pool)
        - Sports violence: football tackles, boxing in sporting context
        - Kitchen knives in cooking context
        - Medical content: surgery, blood in medical setting
        - Art/sculpture with nudity in museum context
        
        SAFE CONTENT (No action needed):
        - Normal clothing and activities
        - Educational content
        - News and documentary footage
        - Sports and recreation
        - Family-friendly entertainment
        
        For each detection, provide:
        1. Category (violence, nudity, weapons, drugs, hate_speech, self_harm, harassment)
        2. Severity level (CRITICAL, HIGH, MEDIUM, LOW)
        3. Confidence score (0.0-1.0)
        4. Detailed description of what you see
        5. Recommended action (BLOCK, REVIEW, MONITOR, ALLOW)
        6. Bounding box coordinates if applicable
        
        Be thorough but accurate. False positives in safety are better than false negatives.
        Consider context - medical, educational, or artistic content may be acceptable.
        """
    
    def process_video_moderation(self, video_path: str, output_json_path: str = None) -> Dict[str, Any]:
        """Process video for content moderation and return JSON results"""
        print(f"Starting content moderation analysis on: {video_path}")
        
        # Process video using base detector
        detections = self.process_video(video_path, "moderation")
        
        # Convert to moderation flags
        flags = self._convert_to_moderation_flags(detections)
        
        # Create comprehensive results
        results = self._create_moderation_results(video_path, flags)
        
        # Save to JSON if path provided
        if output_json_path:
            self._save_json_results(results, output_json_path)
        
        return results
    
    def _convert_to_moderation_flags(self, detections: List[Detection]) -> List[ModerationFlag]:
        """Convert base detections to moderation flags"""
        flags = []
        
        for detection in detections:
            # Determine severity based on confidence and content
            severity = self._determine_severity(detection.confidence, detection.object_type)
            
            # Format timestamp
            seconds = detection.timestamp_ms / 1000
            timestamp_formatted = f"{int(seconds//60):02d}:{int(seconds%60):02d}.{int((seconds%1)*1000):03d}"
            
            # Determine action required
            action_required = self._determine_action(severity, detection.object_type)
            
            flag = ModerationFlag(
                timestamp_ms=detection.timestamp_ms,
                timestamp_formatted=timestamp_formatted,
                frame_number=detection.frame_number,
                severity=severity,
                category=detection.object_type,
                description=detection.description,
                confidence=detection.confidence,
                bounding_box=detection.bounding_box,
                action_required=action_required
            )
            flags.append(flag)
        
        return flags
    
    def _determine_severity(self, confidence: float, category: str) -> str:
        """Determine severity level based on confidence and category"""
        # Critical categories get higher severity
        critical_categories = ['violence', 'nudity', 'weapons', 'self_harm', 'hate_speech']
        
        if category in critical_categories:
            if confidence >= 0.8:
                return 'CRITICAL'
            elif confidence >= 0.65:
                return 'HIGH'
            elif confidence >= 0.5:
                return 'MEDIUM'
        else:
            if confidence >= 0.9:
                return 'HIGH'
            elif confidence >= 0.75:
                return 'MEDIUM'
            elif confidence >= 0.6:
                return 'LOW'
        
        return 'LOW'
    
    def _determine_action(self, severity: str, category: str) -> str:
        """Determine required action based on severity and category"""
        if severity == 'CRITICAL':
            return 'BLOCK'
        elif severity == 'HIGH':
            return 'REVIEW'
        elif severity == 'MEDIUM':
            return 'MONITOR'
        else:
            return 'ALLOW'
    
    def _create_moderation_results(self, video_path: str, flags: List[ModerationFlag]) -> Dict[str, Any]:
        """Create comprehensive moderation results"""
        
        # Calculate statistics
        total_flags = len(flags)
        severity_counts = {}
        category_counts = {}
        action_counts = {}
        
        for flag in flags:
            severity_counts[flag.severity] = severity_counts.get(flag.severity, 0) + 1
            category_counts[flag.category] = category_counts.get(flag.category, 0) + 1
            action_counts[flag.action_required] = action_counts.get(flag.action_required, 0) + 1
        
        # Determine overall risk level
        overall_risk = self._calculate_overall_risk(flags)
        
        # Create timeline of flags
        timeline = []
        for flag in sorted(flags, key=lambda x: x.timestamp_ms):
            timeline.append({
                'timestamp_ms': flag.timestamp_ms,
                'timestamp': flag.timestamp_formatted,
                'severity': flag.severity,
                'category': flag.category,
                'description': flag.description,
                'confidence': round(flag.confidence, 3),
                'action_required': flag.action_required,
                'bounding_box': flag.bounding_box
            })
        
        # Create summary
        results = {
            'video_info': {
                'file_path': video_path,
                'file_name': os.path.basename(video_path),
                'analysis_date': datetime.now().isoformat(),
                'analyzer_version': '1.0.0'
            },
            'moderation_summary': {
                'overall_risk_level': overall_risk,
                'total_flags': total_flags,
                'recommended_action': self._get_recommended_action(overall_risk, flags),
                'severity_breakdown': severity_counts,
                'category_breakdown': category_counts,
                'action_breakdown': action_counts
            },
            'flagged_content': timeline,
            'metadata': {
                'confidence_threshold': self.confidence_threshold,
                'frame_interval': self.frame_interval,
                'total_frames_analyzed': len(set(f.frame_number for f in flags)) if flags else 0
            }
        }
        
        return results
    
    def _calculate_overall_risk(self, flags: List[ModerationFlag]) -> str:
        """Calculate overall risk level for the video"""
        if not flags:
            return 'SAFE'
        
        critical_count = sum(1 for f in flags if f.severity == 'CRITICAL')
        high_count = sum(1 for f in flags if f.severity == 'HIGH')
        
        if critical_count > 0:
            return 'CRITICAL'
        elif high_count >= 3:
            return 'HIGH'
        elif high_count >= 1:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _get_recommended_action(self, overall_risk: str, flags: List[ModerationFlag]) -> str:
        """Get recommended action for the entire video"""
        if overall_risk == 'CRITICAL':
            return 'BLOCK_IMMEDIATELY'
        elif overall_risk == 'HIGH':
            return 'MANUAL_REVIEW_REQUIRED'
        elif overall_risk == 'MEDIUM':
            return 'AUTOMATED_REVIEW'
        else:
            return 'MONITOR'
    
    def _save_json_results(self, results: Dict[str, Any], output_path: str) -> None:
        """Save results to JSON file"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"Moderation results saved to: {output_path}")
    
    def create_moderation_report(self, results: Dict[str, Any], report_path: str) -> None:
        """Create a human-readable moderation report"""
        summary = results['moderation_summary']
        
        report_content = f"""
# CONTENT MODERATION REPORT

**Video:** {results['video_info']['file_name']}
**Analysis Date:** {results['video_info']['analysis_date']}
**Overall Risk Level:** {summary['overall_risk_level']}
**Recommended Action:** {summary['recommended_action']}

## SUMMARY
- Total Flags: {summary['total_flags']}
- Frames Analyzed: {results['metadata']['total_frames_analyzed']}

### Severity Breakdown:
"""
        
        for severity, count in summary['severity_breakdown'].items():
            report_content += f"- {severity}: {count}\n"
        
        report_content += "\n### Category Breakdown:\n"
        for category, count in summary['category_breakdown'].items():
            report_content += f"- {category}: {count}\n"
        
        report_content += "\n## DETAILED TIMELINE\n"
        
        for item in results['flagged_content']:
            report_content += f"""
**{item['timestamp']}** - {item['severity']} - {item['category']}
- Description: {item['description']}
- Confidence: {item['confidence']:.1%}
- Action: {item['action_required']}
---
"""
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"Human-readable report saved to: {report_path}")

def main():
    """Command line interface for content moderation"""
    parser = argparse.ArgumentParser(description='Content Moderation System')
    parser.add_argument('video_path', help='Path to video file to analyze')
    parser.add_argument('--output', '-o', default='moderation_results.json', 
                       help='Output JSON file path')
    parser.add_argument('--report', '-r', 
                       help='Generate human-readable report (optional)')
    parser.add_argument('--confidence', type=float, default=0.6,
                       help='Confidence threshold (default: 0.6)')
    parser.add_argument('--frame-interval', type=int, default=15,
                       help='Frame analysis interval (default: 15)')
    
    args = parser.parse_args()
    
    # Validate input
    if not os.path.exists(args.video_path):
        print(f"Error: Video file not found: {args.video_path}")
        return 1
    
    try:
        # Initialize moderator
        moderator = ContentModerator()
        moderator.confidence_threshold = args.confidence
        moderator.frame_interval = args.frame_interval
        
        print(f"Analyzing video: {args.video_path}")
        print(f"Confidence threshold: {args.confidence}")
        print(f"Frame interval: {args.frame_interval}")
        print("-" * 50)
        
        # Process video
        results = moderator.process_video_moderation(args.video_path, args.output)
        
        # Print summary
        summary = results['moderation_summary']
        print(f"\nMODERATION RESULTS:")
        print(f"Overall Risk Level: {summary['overall_risk_level']}")
        print(f"Total Flags: {summary['total_flags']}")
        print(f"Recommended Action: {summary['recommended_action']}")
        
        if summary['severity_breakdown']:
            print(f"\nSeverity Breakdown:")
            for severity, count in summary['severity_breakdown'].items():
                print(f"  {severity}: {count}")
        
        if summary['category_breakdown']:
            print(f"\nCategory Breakdown:")
            for category, count in summary['category_breakdown'].items():
                print(f"  {category}: {count}")
        
        # Generate human-readable report if requested
        if args.report:
            moderator.create_moderation_report(results, args.report)
        
        print(f"\nResults saved to: {args.output}")
        
        return 0
        
    except Exception as e:
        print(f"Error during moderation analysis: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())