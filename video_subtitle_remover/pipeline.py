"""
Main Processing Pipeline
Orchestrates the subtitle removal process
"""

import os
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Callable, Dict, List
import numpy as np
import cv2

from modules import VideoProcessor, SubtitleDetector, Inpainter
from config import TEMP_DIR, OUTPUT_DIR


class SubtitleRemovalPipeline:
    """Main pipeline for removing subtitles from videos"""

    def __init__(
        self,
        video_path: str,
        output_path: Optional[str] = None,
        languages: List[str] = ['en', 'it'],
        inpaint_method: str = 'telea',
        gpu: bool = False
    ):
        """
        Initialize pipeline

        Args:
            video_path: Path to input video
            output_path: Path for output video (auto-generated if None)
            languages: OCR languages
            inpaint_method: Inpainting method ('telea', 'ns', 'hybrid')
            gpu: Use GPU for OCR
        """
        self.video_path = video_path
        self.languages = languages
        self.inpaint_method = inpaint_method
        self.gpu = gpu

        # Generate output path if not provided
        if output_path is None:
            video_name = Path(video_path).stem
            self.output_path = os.path.join(
                OUTPUT_DIR,
                f"{video_name}_no_subs.mp4"
            )
        else:
            self.output_path = output_path

        # Initialize components
        self.video_processor = VideoProcessor(video_path)
        self.subtitle_detector = SubtitleDetector(languages=languages, gpu=gpu)
        self.inpainter = Inpainter(method=inpaint_method)

        # Working directory
        self.work_dir = tempfile.mkdtemp(dir=TEMP_DIR)
        self.frames_dir = os.path.join(self.work_dir, 'frames')
        self.processed_dir = os.path.join(self.work_dir, 'processed')
        os.makedirs(self.frames_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)

    def get_video_info(self) -> Dict:
        """Get information about the input video"""
        return self.video_processor.get_video_info()

    def preview_detection(self, num_frames: int = 5) -> List[np.ndarray]:
        """
        Generate preview images showing subtitle detection

        Args:
            num_frames: Number of preview frames

        Returns:
            List of preview images with detections visualized
        """
        sample_frames = self.video_processor.extract_sample_frames(num_frames)
        previews = []

        for frame in sample_frames:
            # Detect subtitles
            detections = self.subtitle_detector.detect_text_regions(frame)

            # Visualize
            preview = self.subtitle_detector.visualize_detections(frame, detections)
            previews.append(preview)

        return previews

    def preview_inpainting(self, num_frames: int = 3) -> List[Dict[str, np.ndarray]]:
        """
        Generate preview showing before/after inpainting

        Args:
            num_frames: Number of preview frames

        Returns:
            List of dicts with 'original', 'mask', 'inpainted', 'comparison'
        """
        sample_frames = self.video_processor.extract_sample_frames(num_frames)
        previews = []

        for frame in sample_frames:
            # Detect subtitles
            detections = self.subtitle_detector.detect_text_regions(frame)

            # Create mask
            mask = self.subtitle_detector.create_subtitle_mask(frame, detections)

            # Inpaint
            inpainted = self.inpainter.inpaint_with_preprocessing(frame, mask)

            # Create comparison
            comparison = self.inpainter.create_comparison_image(frame, inpainted, mask)

            previews.append({
                'original': frame,
                'mask': mask,
                'inpainted': inpainted,
                'comparison': comparison
            })

        return previews

    def process_video(
        self,
        progress_callback: Optional[Callable[[float, str], None]] = None,
        skip_frames: int = 1
    ) -> str:
        """
        Process entire video to remove subtitles

        Args:
            progress_callback: Callback function(progress, status)
            skip_frames: Process every Nth frame (1=all frames)

        Returns:
            Path to output video
        """
        try:
            # Step 1: Extract audio
            if progress_callback:
                progress_callback(0.05, "Extracting audio...")

            audio_path = os.path.join(self.work_dir, 'audio.aac')
            audio_path = self.video_processor.extract_audio(audio_path)

            # Step 2: Extract frames
            if progress_callback:
                progress_callback(0.1, "Extracting frames...")

            frame_files = self.video_processor.extract_frames(
                self.frames_dir,
                skip_frames=skip_frames
            )

            total_frames = len(frame_files)

            # Step 3: Process frames
            if progress_callback:
                progress_callback(0.2, "Processing frames...")

            for i, frame_file in enumerate(frame_files):
                # Read frame
                frame = cv2.imread(frame_file)

                # Detect subtitles
                detections = self.subtitle_detector.detect_text_regions(frame)

                # Create mask
                mask = self.subtitle_detector.create_subtitle_mask(frame, detections)

                # Inpaint
                if np.sum(mask) > 0:  # Only inpaint if subtitles detected
                    processed = self.inpainter.inpaint_with_preprocessing(frame, mask)
                else:
                    processed = frame

                # Save processed frame
                output_frame_path = os.path.join(
                    self.processed_dir,
                    os.path.basename(frame_file)
                )
                cv2.imwrite(output_frame_path, processed)

                # Update progress
                if progress_callback and i % 10 == 0:
                    progress = 0.2 + (i / total_frames) * 0.7
                    progress_callback(
                        progress,
                        f"Processing frame {i + 1}/{total_frames}"
                    )

            # Step 4: Reconstruct video
            if progress_callback:
                progress_callback(0.9, "Reconstructing video...")

            self.video_processor.create_video_from_frames(
                self.processed_dir,
                self.output_path,
                audio_path=audio_path
            )

            # Step 5: Cleanup
            if progress_callback:
                progress_callback(1.0, "Complete!")

            return self.output_path

        except Exception as e:
            raise Exception(f"Processing failed: {str(e)}")

    def process_region_only(
        self,
        region: tuple[int, int, int, int],
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> str:
        """
        Process video but only remove subtitles in specified region

        Args:
            region: (x, y, width, height) region to process
            progress_callback: Progress callback

        Returns:
            Path to output video
        """
        x, y, w, h = region

        try:
            # Extract audio
            if progress_callback:
                progress_callback(0.05, "Extracting audio...")

            audio_path = os.path.join(self.work_dir, 'audio.aac')
            audio_path = self.video_processor.extract_audio(audio_path)

            # Extract frames
            if progress_callback:
                progress_callback(0.1, "Extracting frames...")

            frame_files = self.video_processor.extract_frames(self.frames_dir)
            total_frames = len(frame_files)

            # Process frames
            if progress_callback:
                progress_callback(0.2, "Processing frames...")

            for i, frame_file in enumerate(frame_files):
                frame = cv2.imread(frame_file)

                # Create mask for region
                mask = np.zeros(frame.shape[:2], dtype=np.uint8)
                mask[y:y + h, x:x + w] = 255

                # Detect text in region
                region_frame = frame[y:y + h, x:x + w]
                detections = self.subtitle_detector.detect_text_regions(
                    region_frame,
                    bottom_region_only=False
                )

                # Refine mask based on detections
                if detections:
                    region_mask = self.subtitle_detector.create_subtitle_mask(
                        region_frame,
                        detections
                    )
                    mask[y:y + h, x:x + w] = region_mask

                # Inpaint
                if np.sum(mask) > 0:
                    processed = self.inpainter.inpaint_with_preprocessing(frame, mask)
                else:
                    processed = frame

                # Save
                output_frame_path = os.path.join(
                    self.processed_dir,
                    os.path.basename(frame_file)
                )
                cv2.imwrite(output_frame_path, processed)

                # Progress
                if progress_callback and i % 10 == 0:
                    progress = 0.2 + (i / total_frames) * 0.7
                    progress_callback(progress, f"Processing frame {i + 1}/{total_frames}")

            # Reconstruct
            if progress_callback:
                progress_callback(0.9, "Reconstructing video...")

            self.video_processor.create_video_from_frames(
                self.processed_dir,
                self.output_path,
                audio_path=audio_path
            )

            if progress_callback:
                progress_callback(1.0, "Complete!")

            return self.output_path

        except Exception as e:
            raise Exception(f"Processing failed: {str(e)}")

    def cleanup(self):
        """Clean up temporary files"""
        if os.path.exists(self.work_dir):
            shutil.rmtree(self.work_dir)

    def __del__(self):
        """Cleanup on deletion"""
        self.cleanup()
