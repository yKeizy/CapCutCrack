"""
Subtitle Detection Module
Uses OCR to detect and locate subtitles in video frames
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict
import easyocr
from pathlib import Path


class SubtitleDetector:
    """Detects subtitle regions in video frames using OCR"""

    def __init__(self, languages: List[str] = ['en', 'it'], gpu: bool = False):
        """
        Initialize subtitle detector

        Args:
            languages: List of languages to detect (e.g., ['en', 'it'])
            gpu: Whether to use GPU acceleration
        """
        self.languages = languages
        self.gpu = gpu
        self.reader = None
        self._init_reader()

    def _init_reader(self):
        """Initialize EasyOCR reader"""
        try:
            self.reader = easyocr.Reader(self.languages, gpu=self.gpu)
        except Exception as e:
            print(f"Warning: Could not initialize EasyOCR with {self.languages}: {e}")
            print("Falling back to English only")
            self.reader = easyocr.Reader(['en'], gpu=self.gpu)

    def detect_text_regions(
        self,
        frame: np.ndarray,
        confidence_threshold: float = 0.5,
        bottom_region_only: bool = True
    ) -> List[Dict]:
        """
        Detect text regions in a frame

        Args:
            frame: Input frame
            confidence_threshold: Minimum confidence for detection
            bottom_region_only: Only look in bottom 30% of frame

        Returns:
            List of detected text regions with bounding boxes
        """
        # Crop to bottom region if specified
        if bottom_region_only:
            height = frame.shape[0]
            crop_y = int(height * 0.7)
            working_frame = frame[crop_y:, :]
            y_offset = crop_y
        else:
            working_frame = frame
            y_offset = 0

        # Detect text
        try:
            results = self.reader.readtext(working_frame)
        except Exception as e:
            print(f"OCR detection error: {e}")
            return []

        # Process results
        detections = []
        for bbox, text, confidence in results:
            if confidence >= confidence_threshold:
                # Convert bbox to integers and adjust for crop
                bbox = np.array(bbox, dtype=np.int32)
                bbox[:, 1] += y_offset  # Adjust y coordinates

                x_min = int(bbox[:, 0].min())
                y_min = int(bbox[:, 1].min())
                x_max = int(bbox[:, 0].max())
                y_max = int(bbox[:, 1].max())

                detections.append({
                    'bbox': (x_min, y_min, x_max, y_max),
                    'text': text,
                    'confidence': confidence,
                    'polygon': bbox
                })

        return detections

    def create_subtitle_mask(
        self,
        frame: np.ndarray,
        detections: List[Dict],
        padding: int = 10,
        merge_nearby: bool = True,
        merge_distance: int = 20
    ) -> np.ndarray:
        """
        Create a binary mask for subtitle regions

        Args:
            frame: Input frame
            detections: List of text detections
            padding: Pixels to add around detected regions
            merge_nearby: Whether to merge nearby detections
            merge_distance: Max distance to merge boxes

        Returns:
            Binary mask (white=subtitle, black=background)
        """
        mask = np.zeros(frame.shape[:2], dtype=np.uint8)

        if not detections:
            return mask

        # Get all bounding boxes
        boxes = [d['bbox'] for d in detections]

        # Merge nearby boxes if requested
        if merge_nearby and len(boxes) > 1:
            boxes = self._merge_boxes(boxes, merge_distance)

        # Draw filled rectangles on mask
        for box in boxes:
            x_min, y_min, x_max, y_max = box
            # Add padding
            x_min = max(0, x_min - padding)
            y_min = max(0, y_min - padding)
            x_max = min(frame.shape[1], x_max + padding)
            y_max = min(frame.shape[0], y_max + padding)

            cv2.rectangle(mask, (x_min, y_min), (x_max, y_max), 255, -1)

        return mask

    def _merge_boxes(
        self,
        boxes: List[Tuple[int, int, int, int]],
        max_distance: int
    ) -> List[Tuple[int, int, int, int]]:
        """
        Merge nearby bounding boxes

        Args:
            boxes: List of (x_min, y_min, x_max, y_max) tuples
            max_distance: Maximum distance to merge boxes

        Returns:
            List of merged boxes
        """
        if len(boxes) <= 1:
            return boxes

        merged = []
        used = set()

        for i, box1 in enumerate(boxes):
            if i in used:
                continue

            x_min, y_min, x_max, y_max = box1

            # Try to merge with other boxes
            for j, box2 in enumerate(boxes[i + 1:], start=i + 1):
                if j in used:
                    continue

                x_min2, y_min2, x_max2, y_max2 = box2

                # Check if boxes are close enough
                if self._boxes_nearby(box1, box2, max_distance):
                    # Merge boxes
                    x_min = min(x_min, x_min2)
                    y_min = min(y_min, y_min2)
                    x_max = max(x_max, x_max2)
                    y_max = max(y_max, y_max2)
                    used.add(j)

            merged.append((x_min, y_min, x_max, y_max))
            used.add(i)

        return merged

    def _boxes_nearby(
        self,
        box1: Tuple[int, int, int, int],
        box2: Tuple[int, int, int, int],
        max_distance: int
    ) -> bool:
        """Check if two boxes are close enough to merge"""
        x_min1, y_min1, x_max1, y_max1 = box1
        x_min2, y_min2, x_max2, y_max2 = box2

        # Calculate center points
        cx1, cy1 = (x_min1 + x_max1) / 2, (y_min1 + y_max1) / 2
        cx2, cy2 = (x_min2 + x_max2) / 2, (y_min2 + y_max2) / 2

        # Check vertical alignment (subtitles are usually on same line)
        if abs(cy1 - cy2) > max_distance:
            return False

        # Check horizontal distance
        h_distance = min(abs(x_max1 - x_min2), abs(x_max2 - x_min1))
        if h_distance > max_distance:
            return False

        return True

    def detect_subtitle_region_auto(
        self,
        frames: List[np.ndarray],
        min_detections: int = 3
    ) -> Optional[Tuple[int, int, int, int]]:
        """
        Automatically detect the most common subtitle region across frames

        Args:
            frames: List of sample frames
            min_detections: Minimum frames with detections to be valid

        Returns:
            (x, y, width, height) of subtitle region or None
        """
        all_boxes = []

        for frame in frames:
            detections = self.detect_text_regions(frame)
            for det in detections:
                all_boxes.append(det['bbox'])

        if len(all_boxes) < min_detections:
            return None

        # Find bounding box that encompasses most detections
        if all_boxes:
            x_min = min(box[0] for box in all_boxes)
            y_min = min(box[1] for box in all_boxes)
            x_max = max(box[2] for box in all_boxes)
            y_max = max(box[3] for box in all_boxes)

            return (x_min, y_min, x_max - x_min, y_max - y_min)

        return None

    def visualize_detections(
        self,
        frame: np.ndarray,
        detections: List[Dict]
    ) -> np.ndarray:
        """
        Visualize detected text regions on frame

        Args:
            frame: Input frame
            detections: List of detections

        Returns:
            Frame with visualizations
        """
        output = frame.copy()

        for det in detections:
            x_min, y_min, x_max, y_max = det['bbox']

            # Draw bounding box
            cv2.rectangle(output, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)

            # Add text label
            label = f"{det['text'][:20]} ({det['confidence']:.2f})"
            cv2.putText(
                output, label, (x_min, y_min - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
            )

        return output
