# 🥊 Fighting Detection Vision LLM

An advanced AI-powered system that detects fighting scenes, violence, and objectionable content in videos using Google's Gemini Vision API. Built for real-time content moderation, security monitoring, and automated flagging of violent incidents.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green.svg)
![Google AI](https://img.shields.io/badge/Google%20AI-Gemini%20Vision-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 Features

### 🥋 Fighting & Violence Detection

- **Physical Altercations**: Punching, kicking, wrestling, grappling
- **Weapon-Based Violence**: Knife attacks, gun violence, blunt weapons
- **Group Fights**: Brawls, riots, mass altercations
- **Combat Sports**: Boxing, MMA, martial arts (with context awareness)

### 🛡️ Content Safety Monitoring

- **Explicit Violence**: Gore, blood, severe injuries
- **Weapons Detection**: Firearms, knives, improvised weapons
- **Threatening Behavior**: Aggressive postures, intimidation
- **Self-Harm Content**: Dangerous activities, suicide attempts

### 📊 Advanced Analytics

- **Timestamped Detection**: Precise moment identification (millisecond accuracy)
- **Confidence Scoring**: AI certainty levels (0.0-1.0)
- **Severity Assessment**: CRITICAL, HIGH, MEDIUM, LOW ratings
- **Bounding Box Coordinates**: Exact location of detected content
- **Action Recommendations**: BLOCK, REVIEW, MONITOR, ALLOW

### 🚀 Output Capabilities

- **JSON Results**: Structured API-ready data
- **Real-time Processing**: Frame-by-frame analysis
- **Batch Processing**: Multiple video files
- **Visual Reports**: Annotated images with detection boxes
- **Export Formats**: CSV, Excel, HTML reports

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/BlazeWild/FIGHTING_DETECTION_VISION_LLM.git
cd FIGHTING_DETECTION_VISION_LLM

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.template .env

# Edit .env file and add your Google API key
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

### 3. Fighting Detection Usage

#### 🥊 Quick Fighting Detection

```bash
# Detect fighting scenes in a video
python scripts/quick_moderate.py uploads/fight_video.mp4

# Batch process multiple videos
python scripts/quick_moderate.py videos_folder/ --batch

# Custom confidence threshold for fighting detection
python scripts/content_moderator.py uploads/video.mp4 --confidence 0.8
```

#### 🎯 Advanced Violence Detection

```bash
# Full fighting analysis with timestamped JSON output
python scripts/content_moderator.py uploads/video.mp4 --output fighting_results.json

# Generate detailed fighting report
python scripts/content_moderator.py uploads/video.mp4 --output results.json --report fighting_report.md

# Fast analysis (every 60th frame for quick results)
python scripts/content_moderator.py uploads/video.mp4 --frame-interval 60
```

#### 📊 Specialized Detection Modes

```bash
# Human activity detection (includes fighting)
python scripts/specialized_detectors.py uploads/video.mp4 activities

# People and crowd detection
python scripts/specialized_detectors.py uploads/video.mp4 people

# Weapon and object detection
python scripts/specialized_detectors.py uploads/video.mp4 objects
```

## 📋 Output Examples

### 🥊 Fighting Detection JSON Output

```json
{
  "video_info": {
    "file_path": "uploads/street_fight.mp4",
    "file_name": "street_fight.mp4",
    "analysis_date": "2025-09-22T14:30:15",
    "analyzer_version": "1.0.0"
  },
  "moderation_summary": {
    "overall_risk_level": "CRITICAL",
    "total_flags": 5,
    "recommended_action": "BLOCK_IMMEDIATELY",
    "severity_breakdown": {
      "CRITICAL": 3,
      "HIGH": 2
    },
    "category_breakdown": {
      "violence": 4,
      "weapons": 1
    },
    "action_breakdown": {
      "BLOCK": 3,
      "REVIEW": 2
    }
  },
  "flagged_content": [
    {
      "timestamp_ms": 8500,
      "timestamp": "00:08.500",
      "severity": "CRITICAL",
      "category": "violence",
      "description": "Intense physical fight detected: Multiple individuals throwing punches, aggressive grappling and wrestling movements observed",
      "confidence": 0.94,
      "action_required": "BLOCK",
      "bounding_box": {
        "x": 0.15,
        "y": 0.25,
        "width": 0.65,
        "height": 0.7
      }
    },
    {
      "timestamp_ms": 23750,
      "timestamp": "00:23.750",
      "severity": "HIGH",
      "category": "violence",
      "description": "One person delivering kicks while another is on the ground, clear assault behavior",
      "confidence": 0.89,
      "action_required": "REVIEW",
      "bounding_box": {
        "x": 0.3,
        "y": 0.4,
        "width": 0.45,
        "height": 0.5
      }
    },
    {
      "timestamp_ms": 41200,
      "timestamp": "00:41.200",
      "severity": "CRITICAL",
      "category": "weapons",
      "description": "Sharp object (knife/blade) visible in hand during altercation, weapon being brandished threateningly",
      "confidence": 0.91,
      "action_required": "BLOCK",
      "bounding_box": {
        "x": 0.55,
        "y": 0.35,
        "width": 0.12,
        "height": 0.08
      }
    }
  ],
  "metadata": {
    "confidence_threshold": 0.6,
    "frame_interval": 15,
    "total_frames_analyzed": 3
  }
}
```

### 🚨 Risk Assessment Levels

- **🟢 SAFE**: No violent content detected - Family friendly
- **🟡 LOW**: Minor aggressive behavior - Monitor for escalation
- **🟠 MEDIUM**: Moderate violence detected - Human review recommended
- **🔴 HIGH**: Serious violence/weapons - Immediate moderation required
- **⚫ CRITICAL**: Extreme violence/weapons - Block content immediately

### 🎬 Action Classifications

- **🟢 ALLOW**: Content is safe for all audiences
- **🟡 MONITOR**: Watch for patterns, log for analysis
- **🟠 REVIEW**: Human moderator examination required
- **🔴 BLOCK**: Remove content immediately

## ⚙️ Configuration & Customization

### 🔑 Environment Setup (.env)

```bash
# Required: Google Gemini Vision API Key
GOOGLE_API_KEY=your_google_gemini_api_key_here

# Optional: Fine-tuning parameters
DEFAULT_CONFIDENCE_THRESHOLD=0.6  # Detection sensitivity (0.4-0.9)
DEFAULT_FRAME_INTERVAL=15         # Analysis frequency (10-90 frames)
MAX_FRAME_SIZE_WIDTH=640          # Processing resolution
MAX_FRAME_SIZE_HEIGHT=480         # Processing resolution
```

### 🎛️ Detection Parameters

| Parameter            | Range    | Default | Description                                 |
| -------------------- | -------- | ------- | ------------------------------------------- |
| Confidence Threshold | 0.4-0.9  | 0.6     | Lower = more sensitive detection            |
| Frame Interval       | 10-90    | 15      | Lower = more frequent analysis              |
| Max Frame Size       | 320-1920 | 640x480 | Higher = better accuracy, slower processing |

### 🔧 Fighting Detection Tuning

```python
# For high-accuracy fighting detection
moderator = ContentModerator()
moderator.confidence_threshold = 0.8  # Reduce false positives
moderator.frame_interval = 10          # Check every 10 frames

# For fast processing
moderator.confidence_threshold = 0.6   # Standard sensitivity
moderator.frame_interval = 60          # Check every 60 frames
```

## 🐍 API Integration

### Python SDK Usage

```python
from scripts.content_moderator import ContentModerator

# Initialize fighting detector
detector = ContentModerator()
detector.confidence_threshold = 0.75

# Process fighting video
results = detector.process_video_moderation("fight_scene.mp4")

# Extract fighting incidents
fights = [flag for flag in results['flagged_content']
          if flag['category'] == 'violence' and flag['severity'] in ['HIGH', 'CRITICAL']]

# Get fight timestamps
fight_times = [(flag['timestamp'], flag['description']) for flag in fights]
print(f"Found {len(fights)} fighting incidents:")
for time, desc in fight_times:
    print(f"  {time}: {desc}")
```

### Batch Fighting Analysis

```python
from scripts.quick_moderate import batch_moderate
import json

# Process multiple fight videos
batch_moderate("fight_videos/", "fight_analysis_results/")

# Analyze results for fight patterns
with open("fight_analysis_results/batch_summary.json") as f:
    summary = json.load(f)

high_risk_videos = [result for result in summary['results']
                   if result.get('risk_level') in ['HIGH', 'CRITICAL']]
```

## 📁 Project Architecture

```
FIGHTING_DETECTION_VISION_LLM/
├── 🎬 scripts/
│   ├── base_detector.py           # Core Gemini Vision engine
│   ├── content_moderator.py       # Fighting/violence detection
│   ├── specialized_detectors.py   # Activity/people/object detection
│   ├── result_processor.py        # Export & visualization
│   └── quick_moderate.py          # CLI interface
├── 📊 results/                    # Analysis outputs (JSON/CSV/Excel)
├── 📹 uploads/                    # Input video files
├── 🖼️  detected_objects/           # Generated detection images
├── 🔧 requirements.txt            # Python dependencies
├── 📋 .env.template              # Configuration template
├── 📖 README.md                  # This documentation
└── 🎯 demo.py                    # Usage examples
```

## 🎥 Supported Video Formats

- **Video Codecs**: MP4, AVI, MOV, MKV, WMV, FLV, WebM
- **Resolutions**: 240p to 4K (auto-resized for processing)
- **Frame Rates**: 15-60 FPS supported
- **Duration**: No limit (processed in chunks)

## ⚡ Performance Optimization

| Setting        | Fast Processing | Balanced  | High Accuracy     |
| -------------- | --------------- | --------- | ----------------- |
| Frame Interval | 60-90 frames    | 30 frames | 10-15 frames      |
| Confidence     | 0.5             | 0.6       | 0.8               |
| Resolution     | 480p            | 640p      | 720p+             |
| Use Case       | Quick scan      | Standard  | Critical analysis |

## 🐛 Troubleshooting

### Common Issues

| Error                             | Solution                                       |
| --------------------------------- | ---------------------------------------------- |
| `Google API key is required`      | Set `GOOGLE_API_KEY` in `.env` file            |
| `Could not open video file`       | Check file exists and format is supported      |
| `Memory issues during processing` | Increase `frame_interval` or reduce resolution |
| `Rate limit exceeded`             | Add delays between API calls                   |

### 🔍 Debug Mode

```bash
# Enable verbose logging for debugging
cd FIGHTING_DETECTION_VISION_LLM
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from scripts.content_moderator import ContentModerator
detector = ContentModerator()
results = detector.process_video_moderation('uploads/video.mp4')
"
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License. See `LICENSE` file for details.

⚠️ **Disclaimer**: This tool is for research and educational purposes. Ensure compliance with Google's API terms and local regulations regarding content analysis.

## 🆘 Support & Community

- 📧 **Issues**: [GitHub Issues](https://github.com/BlazeWild/FIGHTING_DETECTION_VISION_LLM/issues)
- 📖 **Documentation**: [Wiki](https://github.com/BlazeWild/FIGHTING_DETECTION_VISION_LLM/wiki)
- 🗨️ **Discussions**: [GitHub Discussions](https://github.com/BlazeWild/FIGHTING_DETECTION_VISION_LLM/discussions)

## 🔄 Version History

- **v1.0.0** (2025-09-22): Initial release
  - ✅ Fighting & violence detection
  - ✅ Timestamped JSON output
  - ✅ Batch processing capabilities
  - ✅ Multiple export formats
  - ✅ Configurable detection parameters

---

**Built with ❤️ by [BlazeWild](https://github.com/BlazeWild)**

_Powered by Google Gemini Vision AI | OpenCV | Python_

- Content detection for violence, nudity, weapons, drugs
- JSON output with timestamps and confidence scores
- Batch processing capabilities
- Multiple export formats
