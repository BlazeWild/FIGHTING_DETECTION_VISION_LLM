"""
Result Processing System
Handles CSV/Excel export, image generation, and result analysis
"""

import os
import csv
import json
import shutil
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image, ImageDraw, ImageFont
import cv2

from base_detector import Detection

class ResultProcessor:
    """Process and export detection results"""
    
    def __init__(self):
        """Initialize result processor"""
        self.results_dir = "results"
        self.images_dir = "detected_objects"
        
    def save_to_csv(self, detections: List[Detection], output_path: str) -> None:
        """Save detections to CSV file"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'timestamp_ms', 'timestamp_formatted', 'frame_number', 
                'object_type', 'confidence', 'description',
                'bbox_x', 'bbox_y', 'bbox_width', 'bbox_height',
                'frame_path'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for detection in detections:
                # Format timestamp
                seconds = detection.timestamp_ms / 1000
                formatted_time = f"{int(seconds//60):02d}:{int(seconds%60):02d}.{int((seconds%1)*1000):03d}"
                
                # Extract bounding box coordinates
                bbox = detection.bounding_box or {}
                
                row = {
                    'timestamp_ms': detection.timestamp_ms,
                    'timestamp_formatted': formatted_time,
                    'frame_number': detection.frame_number,
                    'object_type': detection.object_type,
                    'confidence': detection.confidence,
                    'description': detection.description,
                    'bbox_x': bbox.get('x', ''),
                    'bbox_y': bbox.get('y', ''),
                    'bbox_width': bbox.get('width', ''),
                    'bbox_height': bbox.get('height', ''),
                    'frame_path': detection.frame_path or ''
                }
                writer.writerow(row)
        
        print(f"CSV export completed: {output_path}")
    
    def save_to_excel(self, detections: List[Detection], output_path: str) -> None:
        """Save detections to Excel file with formatting"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Prepare data for DataFrame
        data = []
        for detection in detections:
            seconds = detection.timestamp_ms / 1000
            formatted_time = f"{int(seconds//60):02d}:{int(seconds%60):02d}.{int((seconds%1)*1000):03d}"
            
            bbox = detection.bounding_box or {}
            
            data.append({
                'Timestamp (ms)': detection.timestamp_ms,
                'Timestamp': formatted_time,
                'Frame #': detection.frame_number,
                'Object Type': detection.object_type,
                'Confidence': detection.confidence,
                'Description': detection.description,
                'Bbox X': bbox.get('x', ''),
                'Bbox Y': bbox.get('y', ''),
                'Bbox Width': bbox.get('width', ''),
                'Bbox Height': bbox.get('height', ''),
                'Frame Path': detection.frame_path or ''
            })
        
        # Create DataFrame and save to Excel
        df = pd.DataFrame(data)
        
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Detections', index=False)
            
            # Get workbook and worksheet for formatting
            workbook = writer.book
            worksheet = writer.sheets['Detections']
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column = [cell for cell in column]
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column[0].column_letter].width = adjusted_width
        
        # Create summary sheet
        self._create_summary_sheet(detections, output_path)
        
        print(f"Excel export completed: {output_path}")
    
    def _create_summary_sheet(self, detections: List[Detection], excel_path: str) -> None:
        """Create summary sheet in Excel file"""
        # Analyze detections
        summary_data = self.analyze_detections(detections)
        
        # Load existing workbook
        with pd.ExcelWriter(excel_path, engine='openpyxl', mode='a') as writer:
            # Object type summary
            obj_summary = pd.DataFrame([
                {'Object Type': obj_type, 'Count': count, 'Avg Confidence': f"{conf:.3f}"}
                for obj_type, count, conf in summary_data['object_types']
            ])
            obj_summary.to_excel(writer, sheet_name='Summary', startrow=0, index=False)
            
            # Time distribution summary
            time_summary = pd.DataFrame([
                {'Time Range': time_range, 'Detections': count}
                for time_range, count in summary_data['time_distribution'].items()
            ])
            time_summary.to_excel(writer, sheet_name='Summary', startrow=len(obj_summary)+3, index=False)
            
            # Overall stats
            stats_data = [
                ['Total Detections', len(detections)],
                ['Unique Object Types', len(summary_data['object_types'])],
                ['Average Confidence', f"{summary_data['avg_confidence']:.3f}"],
                ['Video Duration (approx)', f"{summary_data['duration_ms']/1000:.1f}s"],
                ['Analysis Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
            ]
            stats_df = pd.DataFrame(stats_data, columns=['Metric', 'Value'])
            stats_df.to_excel(writer, sheet_name='Summary', startrow=len(obj_summary)+len(time_summary)+6, index=False)
    
    def analyze_detections(self, detections: List[Detection]) -> Dict[str, Any]:
        """Analyze detection results for summary statistics"""
        if not detections:
            return {
                'object_types': [],
                'time_distribution': {},
                'avg_confidence': 0.0,
                'duration_ms': 0
            }
        
        # Object type analysis
        type_counts = {}
        type_confidences = {}
        
        for detection in detections:
            obj_type = detection.object_type
            if obj_type not in type_counts:
                type_counts[obj_type] = 0
                type_confidences[obj_type] = []
            
            type_counts[obj_type] += 1
            type_confidences[obj_type].append(detection.confidence)
        
        object_types = [
            (obj_type, count, sum(type_confidences[obj_type])/len(type_confidences[obj_type]))
            for obj_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True)
        ]
        
        # Time distribution (group by minutes)
        time_distribution = {}
        for detection in detections:
            minute = int(detection.timestamp_ms / 60000)
            time_range = f"{minute}:00-{minute}:59"
            time_distribution[time_range] = time_distribution.get(time_range, 0) + 1
        
        # Overall statistics
        avg_confidence = sum(d.confidence for d in detections) / len(detections)
        duration_ms = max(d.timestamp_ms for d in detections) if detections else 0
        
        return {
            'object_types': object_types,
            'time_distribution': time_distribution,
            'avg_confidence': avg_confidence,
            'duration_ms': duration_ms
        }
    
    def generate_detection_images(self, detections: List[Detection], output_dir: str) -> None:
        """Generate images with bounding boxes for detected objects"""
        os.makedirs(output_dir, exist_ok=True)
        
        processed_frames = set()
        
        for i, detection in enumerate(detections):
            if not detection.frame_path or not os.path.exists(detection.frame_path):
                continue
            
            # Skip if we already processed this frame
            frame_key = f"{detection.frame_path}_{detection.object_type}"
            if frame_key in processed_frames:
                continue
            processed_frames.add(frame_key)
            
            try:
                # Load image
                image = cv2.imread(detection.frame_path)
                if image is None:
                    continue
                
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                height, width = image_rgb.shape[:2]
                
                # Create output image
                fig, ax = plt.subplots(1, figsize=(12, 8))
                ax.imshow(image_rgb)
                
                # Draw bounding box if available
                if detection.bounding_box:
                    bbox = detection.bounding_box
                    x = bbox.get('x', 0) * width
                    y = bbox.get('y', 0) * height
                    w = bbox.get('width', 0.1) * width
                    h = bbox.get('height', 0.1) * height
                    
                    # Create rectangle
                    rect = patches.Rectangle(
                        (x, y), w, h,
                        linewidth=3, edgecolor='red', facecolor='none'
                    )
                    ax.add_patch(rect)
                    
                    # Add label
                    label = f"{detection.object_type} ({detection.confidence:.2f})"
                    ax.text(x, y-10, label, fontsize=12, color='red', 
                           bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
                
                # Set title and remove axes
                ax.set_title(f"Detection: {detection.object_type} at {detection.timestamp_ms:.0f}ms", 
                           fontsize=14, fontweight='bold')
                ax.axis('off')
                
                # Save image
                output_filename = f"detection_{i+1:04d}_{detection.object_type}_{detection.timestamp_ms:.0f}ms.png"
                output_path = os.path.join(output_dir, output_filename)
                plt.savefig(output_path, dpi=150, bbox_inches='tight')
                plt.close()
                
            except Exception as e:
                print(f"Error generating image for detection {i}: {e}")
                continue
        
        print(f"Generated {len(processed_frames)} detection images in: {output_dir}")
    
    def create_detection_report(self, detections: List[Detection], output_path: str) -> None:
        """Create a comprehensive HTML report"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        summary = self.analyze_detections(detections)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Video Detection Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .summary {{ margin: 20px 0; }}
                .detection-table {{ border-collapse: collapse; width: 100%; }}
                .detection-table th, .detection-table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                .detection-table th {{ background-color: #f2f2f2; }}
                .stats {{ display: flex; gap: 20px; margin: 20px 0; }}
                .stat-box {{ background: #e8f4fd; padding: 15px; border-radius: 5px; flex: 1; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Video Detection Report</h1>
                <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <div class="stats">
                <div class="stat-box">
                    <h3>Total Detections</h3>
                    <h2>{len(detections)}</h2>
                </div>
                <div class="stat-box">
                    <h3>Object Types</h3>
                    <h2>{len(summary['object_types'])}</h2>
                </div>
                <div class="stat-box">
                    <h3>Avg Confidence</h3>
                    <h2>{summary['avg_confidence']:.1%}</h2>
                </div>
                <div class="stat-box">
                    <h3>Duration</h3>
                    <h2>{summary['duration_ms']/1000:.1f}s</h2>
                </div>
            </div>
            
            <div class="summary">
                <h2>Object Type Summary</h2>
                <table class="detection-table">
                    <tr><th>Object Type</th><th>Count</th><th>Avg Confidence</th></tr>
        """
        
        for obj_type, count, conf in summary['object_types']:
            html_content += f"<tr><td>{obj_type}</td><td>{count}</td><td>{conf:.1%}</td></tr>"
        
        html_content += """
                </table>
            </div>
            
            <div class="summary">
                <h2>All Detections</h2>
                <table class="detection-table">
                    <tr><th>Time</th><th>Object</th><th>Confidence</th><th>Description</th></tr>
        """
        
        for detection in detections:
            seconds = detection.timestamp_ms / 1000
            time_str = f"{int(seconds//60):02d}:{int(seconds%60):02d}.{int((seconds%1)*1000):03d}"
            html_content += f"""
                <tr>
                    <td>{time_str}</td>
                    <td>{detection.object_type}</td>
                    <td>{detection.confidence:.1%}</td>
                    <td>{detection.description[:100]}...</td>
                </tr>
            """
        
        html_content += """
                </table>
            </div>
        </body>
        </html>
        """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"HTML report generated: {output_path}")

def main():
    """Test the result processor"""
    # This would be used with actual detections
    pass

if __name__ == "__main__":
    main()