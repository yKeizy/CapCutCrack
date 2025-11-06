"""
Configuration settings for Video Subtitle Remover
"""

import os

# Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
TEMP_DIR = os.path.join(BASE_DIR, "temp")

# Ensure directories exist
for directory in [UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR]:
    os.makedirs(directory, exist_ok=True)

# Video settings
SUPPORTED_FORMATS = ['.mp4', '.mov', '.avi', '.mkv', '.flv', '.wmv']
MAX_VIDEO_SIZE_MB = 500
DEFAULT_FPS = 30

# OCR settings
OCR_LANGUAGES = ['it', 'en']  # Italian and English
OCR_CONFIDENCE_THRESHOLD = 0.5
SUBTITLE_DETECTION_REGION = 0.2  # Bottom 20% of frame

# Inpainting settings
INPAINTING_METHODS = {
    'telea': 'cv2.INPAINT_TELEA',
    'ns': 'cv2.INPAINT_NS',
    'lama': 'LaMa (requires model download)'
}
DEFAULT_INPAINTING_METHOD = 'telea'
INPAINT_RADIUS = 3

# Processing settings
BATCH_SIZE = 30  # Process frames in batches
PREVIEW_FRAME_COUNT = 5  # Number of frames to show in preview

# UI settings
APP_TITLE = "Video Subtitle Remover 🎬"
APP_DESCRIPTION = "Rimuovi automaticamente i sottotitoli hardcoded dai tuoi video"
MAX_PREVIEW_WIDTH = 800
