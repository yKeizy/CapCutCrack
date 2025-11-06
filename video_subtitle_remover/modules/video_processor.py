"""
Video Processing Module
Handles frame extraction, video reconstruction, and audio preservation
"""

import cv2
import subprocess
import os
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional
import tempfile
import shutil

class VideoProcessor:
    """Handles all video-related operations"""

    def __init__(self, video_path: str):
        """
        Initialize video processor

        Args:
            video_path: Path to input video file
        """
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)

        if not self.cap.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")

        # Get video properties
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.duration = self.frame_count / self.fps if self.fps > 0 else 0

    def get_video_info(self) -> dict:
        """Get video information"""
        return {
            'fps': self.fps,
            'frame_count': self.frame_count,
            'width': self.width,
            'height': self.height,
            'duration': self.duration,
            'duration_str': f"{int(self.duration // 60)}:{int(self.duration % 60):02d}"
        }

    def extract_frames(self, output_dir: str, skip_frames: int = 1) -> List[str]:
        """
        Extract frames from video

        Args:
            output_dir: Directory to save frames
            skip_frames: Extract every Nth frame (1 = all frames)

        Returns:
            List of frame file paths
        """
        os.makedirs(output_dir, exist_ok=True)
        frame_paths = []

        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset to start
        frame_idx = 0
        saved_idx = 0

        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            if frame_idx % skip_frames == 0:
                frame_path = os.path.join(output_dir, f"frame_{saved_idx:06d}.png")
                cv2.imwrite(frame_path, frame)
                frame_paths.append(frame_path)
                saved_idx += 1

            frame_idx += 1

        return frame_paths

    def extract_sample_frames(self, count: int = 5) -> List[np.ndarray]:
        """
        Extract sample frames evenly distributed throughout the video

        Args:
            count: Number of sample frames to extract

        Returns:
            List of frame arrays
        """
        frames = []
        step = max(1, self.frame_count // (count + 1))

        for i in range(1, count + 1):
            frame_number = i * step
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = self.cap.read()
            if ret:
                frames.append(frame)

        return frames

    def get_frame(self, frame_number: int) -> Optional[np.ndarray]:
        """Get a specific frame by number"""
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = self.cap.read()
        return frame if ret else None

    def create_video_from_frames(
        self,
        frame_dir: str,
        output_path: str,
        audio_path: Optional[str] = None,
        fps: Optional[float] = None
    ) -> str:
        """
        Create video from processed frames

        Args:
            frame_dir: Directory containing frames
            output_path: Output video path
            audio_path: Path to audio file to merge
            fps: Frame rate (uses original if None)

        Returns:
            Path to output video
        """
        if fps is None:
            fps = self.fps

        # Get sorted frame list
        frame_files = sorted([
            f for f in os.listdir(frame_dir)
            if f.endswith(('.png', '.jpg', '.jpeg'))
        ])

        if not frame_files:
            raise ValueError("No frames found in directory")

        # Create temporary video without audio
        temp_video = tempfile.NamedTemporaryFile(suffix='.mp4', delete=False).name

        # Read first frame to get dimensions
        first_frame = cv2.imread(os.path.join(frame_dir, frame_files[0]))
        height, width = first_frame.shape[:2]

        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(temp_video, fourcc, fps, (width, height))

        # Write frames
        for frame_file in frame_files:
            frame_path = os.path.join(frame_dir, frame_file)
            frame = cv2.imread(frame_path)
            out.write(frame)

        out.release()

        # Merge with audio using ffmpeg
        if audio_path and os.path.exists(audio_path):
            cmd = [
                'ffmpeg', '-y',
                '-i', temp_video,
                '-i', audio_path,
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-strict', 'experimental',
                '-shortest',
                output_path
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            os.remove(temp_video)
        else:
            # Just convert to h264
            cmd = [
                'ffmpeg', '-y',
                '-i', temp_video,
                '-c:v', 'libx264',
                output_path
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            os.remove(temp_video)

        return output_path

    def extract_audio(self, output_path: str) -> str:
        """
        Extract audio from video

        Args:
            output_path: Path to save audio file

        Returns:
            Path to audio file
        """
        cmd = [
            'ffmpeg', '-y',
            '-i', self.video_path,
            '-vn',  # No video
            '-acodec', 'copy',
            output_path
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError:
            # Video might not have audio
            return None

    def detect_subtitle_region(self, sample_frames: int = 10) -> Tuple[int, int, int, int]:
        """
        Automatically detect the region where subtitles appear
        Uses the bottom portion of the frame

        Args:
            sample_frames: Number of frames to analyze

        Returns:
            (x, y, width, height) of subtitle region
        """
        # For simplicity, assume subtitles are in bottom 20% of frame
        subtitle_height = int(self.height * 0.2)

        return (0, self.height - subtitle_height, self.width, subtitle_height)

    def __del__(self):
        """Clean up resources"""
        if hasattr(self, 'cap'):
            self.cap.release()
