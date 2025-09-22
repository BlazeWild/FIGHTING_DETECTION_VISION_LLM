"""
Base Video Detection System using Google Gemini Vision API
Supports multiple detection types: activities, people, objects, vehicles
"""

import os
import cv2
import json
import time
import base64
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Detection:
    """Data class for detection results"""
    timestamp_ms: float
    frame_number: int
    object_type: str
    confidence: float
    description: str
    bounding_box: Optional[Dict[str, float]] = None
    frame_path: Optional[str] = None

class BaseVideoDetector:
    """Base class for video detection using Gemini Vision API"""
    
    def __init__(self, api_key: str = None):
        """Initialize the detector with Google AI API key"""
        self.api_key = api_key or os.getenv('GOOGLE_API_KEY')
        if not self.api_key:
            raise ValueError("Google API key is required. Set GOOGLE_API_KEY in .env file")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        
        # Detection parameters
        self.frame_interval = 30  # Analyze every 30th frame by default
        self.confidence_threshold = 0.7
        self.max_frame_size = (640, 480)  # Resize frames for faster processing
        
    def extract_frames(self, video_path: str, output_dir: str) -> List[Tuple[str, float, int]]:
        """Extract frames from video at specified intervals"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration_ms = (total_frames / fps) * 1000
        
        logger.info(f"Video info: {total_frames} frames, {fps} FPS, {duration_ms/1000:.2f}s duration")
        
        frames_info = []
        frame_count = 0
        
        os.makedirs(output_dir, exist_ok=True)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            if frame_count % self.frame_interval == 0:
                # Resize frame for faster processing
                frame_resized = cv2.resize(frame, self.max_frame_size)
                
                timestamp_ms = (frame_count / fps) * 1000
                frame_filename = f"frame_{frame_count:06d}.jpg"
                frame_path = os.path.join(output_dir, frame_filename)
                
                cv2.imwrite(frame_path, frame_resized)
                frames_info.append((frame_path, timestamp_ms, frame_count))
                
                logger.info(f"Extracted frame {frame_count} at {timestamp_ms:.0f}ms")
            
            frame_count += 1
        
        cap.release()
        logger.info(f"Extracted {len(frames_info)} frames for analysis")
        return frames_info
    
    def encode_image(self, image_path: str) -> str:
        """Encode image to base64 for API"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def analyze_frame(self, image_path: str, detection_prompt: str) -> Dict[str, Any]:
        """Analyze a single frame using Gemini Vision API"""
        try:
            # Read and prepare the image
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Create the prompt for analysis
            full_prompt = f"""
            {detection_prompt}
            
            Please analyze this image and provide a JSON response with the following structure:
            {{
                "detections": [
                    {{
                        "object_type": "type of object/activity detected",
                        "confidence": 0.95,
                        "description": "detailed description of what you see",
                        "bounding_box": {{
                            "x": 0.1,
                            "y": 0.2,
                            "width": 0.3,
                            "height": 0.4
                        }}
                    }}
                ],
                "summary": "overall description of the scene"
            }}
            
            Only return valid JSON. If nothing relevant is detected, return empty detections array.
            """
            
            # Prepare the image for the model
            image_part = {
                "mime_type": "image/jpeg",
                "data": image_data
            }
            
            # Generate response
            response = self.model.generate_content([full_prompt, image_part])
            
            # Parse JSON response
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3]
            elif response_text.startswith('```'):
                response_text = response_text[3:-3]
            
            try:
                result = json.loads(response_text)
                return result
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse JSON response: {response_text}")
                return {"detections": [], "summary": "Failed to parse response"}
                
        except Exception as e:
            logger.error(f"Error analyzing frame {image_path}: {str(e)}")
            return {"detections": [], "summary": f"Error: {str(e)}"}
    
    def process_video(self, video_path: str, detection_type: str, output_dir: str = None) -> List[Detection]:
        """Process entire video and return detections"""
        if output_dir is None:
            output_dir = os.path.join(os.path.dirname(video_path), f"frames_{int(time.time())}")
        
        # Extract frames
        frames_info = self.extract_frames(video_path, output_dir)
        
        # Get detection prompt based on type
        detection_prompt = self.get_detection_prompt(detection_type)
        
        detections = []
        
        for i, (frame_path, timestamp_ms, frame_number) in enumerate(frames_info):
            logger.info(f"Analyzing frame {i+1}/{len(frames_info)}: {frame_path}")
            
            # Analyze frame
            result = self.analyze_frame(frame_path, detection_prompt)
            
            # Process detections
            for detection_data in result.get("detections", []):
                detection = Detection(
                    timestamp_ms=timestamp_ms,
                    frame_number=frame_number,
                    object_type=detection_data.get("object_type", "unknown"),
                    confidence=detection_data.get("confidence", 0.0),
                    description=detection_data.get("description", ""),
                    bounding_box=detection_data.get("bounding_box"),
                    frame_path=frame_path
                )
                
                if detection.confidence >= self.confidence_threshold:
                    detections.append(detection)
            
            # Add delay to avoid rate limiting
            time.sleep(1)
        
        logger.info(f"Analysis complete. Found {len(detections)} detections")
        return detections
    
    def get_detection_prompt(self, detection_type: str) -> str:
        """Get detection prompt based on detection type"""
        prompts = {
            "activities": """
            Analyze this image for human activities and actions. Look for:
            - Sports activities (running, jumping, playing sports)
            - Work activities (typing, reading, cooking, cleaning)
            - Social activities (talking, meeting, celebrations)
            - Movement activities (walking, dancing, exercising)
            - Any other human behaviors or activities
            
            Provide confidence scores and describe what activity is happening.
            """,
            
            "people": """
            Analyze this image for people and human detection. Look for:
            - Individual people in the scene
            - Groups of people
            - People's poses and positions
            - Age groups (children, adults, elderly) if clearly visible
            - Any distinctive characteristics
            
            Provide confidence scores and describe the people detected.
            """,
            
            "objects": """
            Analyze this image for objects and items. Look for:
            - Common household objects
            - Technology devices (phones, computers, cameras)
            - Furniture and appliances
            - Tools and equipment
            - Vehicles
            - Any other notable objects
            
            Provide confidence scores and describe the objects detected.
            """,
            
            "vehicles": """
            Analyze this image specifically for vehicles and transportation. Look for:
            - Cars, trucks, motorcycles
            - Bicycles and scooters
            - Buses and public transport
            - Aircraft and boats (if visible)
            - Any other vehicles or transportation methods
            
            Provide confidence scores and describe the vehicles detected.
            """,
            
            "brands_logos": """
            Analyze this image for brands, logos, and commercial signage. Look for:
            - Company logos and brand names
            - Store signs and advertisements
            - Product packaging and labels
            - Commercial signage
            - Any visible text or branding
            
            Provide confidence scores and describe the brands/logos detected.
            """
        }
        
        return prompts.get(detection_type, prompts["objects"])

# Example usage and testing
if __name__ == "__main__":
    # Test the detector
    detector = BaseVideoDetector()
    
    # Example: Process a video file
    video_path = "sample_video.mp4"  # Replace with actual video path
    if os.path.exists(video_path):
        detections = detector.process_video(video_path, "activities")
        
        for detection in detections:
            print(f"Time: {detection.timestamp_ms:.0f}ms")
            print(f"Type: {detection.object_type}")
            print(f"Confidence: {detection.confidence:.2f}")
            print(f"Description: {detection.description}")
            print("-" * 50)