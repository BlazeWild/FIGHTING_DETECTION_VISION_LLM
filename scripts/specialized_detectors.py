"""
Activity Detection System
Specialized for detecting human activities and behaviors in videos
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.base_detector import BaseVideoDetector, Detection
from scripts.result_processor import ResultProcessor
from typing import List
import argparse

class ActivityDetector(BaseVideoDetector):
    """Specialized detector for human activities"""
    
    def __init__(self, api_key: str = None):
        super().__init__(api_key)
        self.frame_interval = 45  # Check every 45 frames for activities
        
    def get_detection_prompt(self, detection_type: str = None) -> str:
        """Custom prompt for activity detection"""
        return """
        Analyze this image for human activities and behaviors. Focus on:
        
        PHYSICAL ACTIVITIES:
        - Sports: running, jumping, swimming, playing ball games, cycling
        - Exercise: yoga, weightlifting, stretching, aerobics, dancing
        - Movement: walking, climbing, crawling, sitting, standing
        
        WORK ACTIVITIES:
        - Office work: typing, reading, writing, phone calls, meetings
        - Manual work: construction, cooking, cleaning, gardening, repairs
        - Creative work: painting, playing instruments, crafting
        
        SOCIAL ACTIVITIES:
        - Communication: talking, gesturing, presentations, discussions
        - Entertainment: watching TV/movies, gaming, celebrations, parties
        - Learning: studying, teaching, demonstrations
        
        DAILY ACTIVITIES:
        - Eating, drinking, sleeping, personal care
        - Shopping, traveling, waiting
        - Playing, relaxing, contemplating
        
        For each activity detected:
        1. Identify the specific activity type
        2. Provide confidence level (0.0-1.0)
        3. Describe what exactly is happening
        4. Note number of people involved
        5. Estimate bounding box coordinates (normalized 0-1)
        
        Be specific about actions and movements you observe.
        """

class PeopleDetector(BaseVideoDetector):
    """Specialized detector for people and human presence"""
    
    def __init__(self, api_key: str = None):
        super().__init__(api_key)
        self.frame_interval = 60  # Check every 60 frames for people
        
    def get_detection_prompt(self, detection_type: str = None) -> str:
        """Custom prompt for people detection"""
        return """
        Analyze this image for people and human presence. Focus on:
        
        HUMAN DETECTION:
        - Individual people (count and describe)
        - Groups and crowds
        - Partial visibility (heads, hands, silhouettes)
        
        DEMOGRAPHICS (if clearly visible):
        - Age groups: children, teenagers, adults, elderly
        - Gender presentation (if obvious)
        - Clothing style and colors
        
        POSES AND POSITIONS:
        - Standing, sitting, lying, walking, running
        - Arm and hand positions
        - Facial directions (facing camera, profile, back)
        - Interactions between people
        
        CONTEXT:
        - Indoor vs outdoor settings
        - Professional vs casual environments
        - Group dynamics and social situations
        
        For each person detected:
        1. Person identifier (Person 1, Person 2, etc.)
        2. Confidence level (0.0-1.0)
        3. Position and pose description
        4. Visible characteristics
        5. Bounding box coordinates (normalized 0-1)
        
        Count accurately and describe what you can clearly observe.
        """

class ObjectDetector(BaseVideoDetector):
    """Specialized detector for objects and items"""
    
    def __init__(self, api_key: str = None):
        super().__init__(api_key)
        self.frame_interval = 90  # Check every 90 frames for objects
        
    def get_detection_prompt(self, detection_type: str = None) -> str:
        """Custom prompt for object detection"""
        return """
        Analyze this image for objects, items, and equipment. Focus on:
        
        TECHNOLOGY:
        - Devices: smartphones, laptops, tablets, cameras, TVs
        - Computers and gaming equipment
        - Audio/video equipment and accessories
        
        FURNITURE & HOUSEHOLD:
        - Seating: chairs, sofas, benches, stools
        - Tables, desks, shelves, cabinets
        - Appliances: refrigerators, microwaves, washing machines
        - Lighting fixtures and decorations
        
        TOOLS & EQUIPMENT:
        - Kitchen utensils and cookware
        - Office supplies and stationery
        - Sports equipment and gym gear
        - Musical instruments
        - Art and craft supplies
        
        PERSONAL ITEMS:
        - Bags, purses, backpacks, luggage
        - Clothing and accessories
        - Books, documents, papers
        - Food and beverages
        
        OUTDOOR ITEMS:
        - Garden tools and plants
        - Street furniture and signs
        - Construction equipment
        
        For each object detected:
        1. Object category and specific type
        2. Confidence level (0.0-1.0)
        3. Size and position description
        4. Color and material if visible
        5. Bounding box coordinates (normalized 0-1)
        
        Be specific about object types and their apparent function.
        """

class VehicleDetector(BaseVideoDetector):
    """Specialized detector for vehicles and transportation"""
    
    def __init__(self, api_key: str = None):
        super().__init__(api_key)
        self.frame_interval = 30  # Check every 30 frames for vehicles (they move fast)
        
    def get_detection_prompt(self, detection_type: str = None) -> str:
        """Custom prompt for vehicle detection"""
        return """
        Analyze this image for vehicles and transportation methods. Focus on:
        
        ROAD VEHICLES:
        - Cars: sedans, hatchbacks, SUVs, coupes, convertibles
        - Commercial: trucks, vans, delivery vehicles, buses
        - Motorcycles: bikes, scooters, mopeds
        - Emergency: police cars, ambulances, fire trucks
        
        ALTERNATIVE TRANSPORT:
        - Bicycles: regular bikes, e-bikes, mountain bikes
        - Personal mobility: scooters, skateboards, wheelchairs
        - Public transport: buses, trams, trains (if visible)
        
        SPECIALIZED VEHICLES:
        - Construction: excavators, bulldozers, cranes
        - Agricultural: tractors, harvesters, farm equipment
        - Aviation: planes, helicopters (if visible)
        - Marine: boats, ships (if visible)
        
        VEHICLE DETAILS:
        - Color and approximate size
        - Brand/model if clearly visible
        - License plates (note presence, don't read numbers)
        - Movement direction and speed (stationary/moving)
        - Damage or special modifications
        
        For each vehicle detected:
        1. Vehicle type and category
        2. Confidence level (0.0-1.0)
        3. Color and size description
        4. Position and orientation
        5. Bounding box coordinates (normalized 0-1)
        
        Focus on clearly identifiable vehicles and their characteristics.
        """

def main():
    """Command line interface for specialized detectors"""
    parser = argparse.ArgumentParser(description='Specialized Video Detection System')
    parser.add_argument('video_path', help='Path to video file')
    parser.add_argument('detection_type', choices=['activities', 'people', 'objects', 'vehicles'],
                       help='Type of detection to perform')
    parser.add_argument('--output-dir', default='results', help='Output directory for results')
    parser.add_argument('--confidence', type=float, default=0.7, help='Confidence threshold')
    
    args = parser.parse_args()
    
    # Initialize appropriate detector
    detectors = {
        'activities': ActivityDetector(),
        'people': PeopleDetector(),
        'objects': ObjectDetector(),
        'vehicles': VehicleDetector()
    }
    
    detector = detectors[args.detection_type]
    detector.confidence_threshold = args.confidence
    
    # Process video
    print(f"Starting {args.detection_type} detection on {args.video_path}")
    detections = detector.process_video(args.video_path, args.detection_type)
    
    # Process results
    processor = ResultProcessor()
    
    # Generate output files
    timestamp = int(time.time())
    base_name = f"{args.detection_type}_detection_{timestamp}"
    
    # Save to CSV
    csv_path = os.path.join(args.output_dir, f"{base_name}.csv")
    processor.save_to_csv(detections, csv_path)
    print(f"Results saved to CSV: {csv_path}")
    
    # Save to Excel
    excel_path = os.path.join(args.output_dir, f"{base_name}.xlsx")
    processor.save_to_excel(detections, excel_path)
    print(f"Results saved to Excel: {excel_path}")
    
    # Generate detection images
    images_dir = os.path.join(args.output_dir, f"{base_name}_images")
    processor.generate_detection_images(detections, images_dir)
    print(f"Detection images saved to: {images_dir}")
    
    print(f"\nSummary: Found {len(detections)} {args.detection_type} detections")

if __name__ == "__main__":
    import time
    main()