"""
Inpainting Module
Removes subtitles from frames using various inpainting techniques
"""

import cv2
import numpy as np
from typing import Optional, Literal
from pathlib import Path


class Inpainter:
    """Handles subtitle removal using inpainting techniques"""

    def __init__(
        self,
        method: Literal['telea', 'ns', 'hybrid'] = 'telea',
        radius: int = 3
    ):
        """
        Initialize inpainter

        Args:
            method: Inpainting method ('telea', 'ns', or 'hybrid')
            radius: Inpainting radius
        """
        self.method = method
        self.radius = radius

    def inpaint(
        self,
        frame: np.ndarray,
        mask: np.ndarray,
        method: Optional[str] = None
    ) -> np.ndarray:
        """
        Inpaint frame to remove subtitles

        Args:
            frame: Input frame
            mask: Binary mask (white=inpaint, black=keep)
            method: Override default method

        Returns:
            Inpainted frame
        """
        if method is None:
            method = self.method

        # Ensure mask is binary
        _, mask = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)

        if method == 'telea':
            return self._inpaint_telea(frame, mask)
        elif method == 'ns':
            return self._inpaint_ns(frame, mask)
        elif method == 'hybrid':
            return self._inpaint_hybrid(frame, mask)
        else:
            raise ValueError(f"Unknown inpainting method: {method}")

    def _inpaint_telea(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Telea inpainting algorithm
        Fast and good for small regions
        """
        return cv2.inpaint(frame, mask, self.radius, cv2.INPAINT_TELEA)

    def _inpaint_ns(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Navier-Stokes based inpainting
        Better for larger regions but slower
        """
        return cv2.inpaint(frame, mask, self.radius, cv2.INPAINT_NS)

    def _inpaint_hybrid(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Hybrid approach: use both methods and blend
        """
        result_telea = cv2.inpaint(frame, mask, self.radius, cv2.INPAINT_TELEA)
        result_ns = cv2.inpaint(frame, mask, self.radius, cv2.INPAINT_NS)

        # Blend results
        return cv2.addWeighted(result_telea, 0.5, result_ns, 0.5, 0)

    def inpaint_with_preprocessing(
        self,
        frame: np.ndarray,
        mask: np.ndarray
    ) -> np.ndarray:
        """
        Inpaint with preprocessing for better results

        Args:
            frame: Input frame
            mask: Binary mask

        Returns:
            Inpainted frame
        """
        # Dilate mask slightly to ensure complete coverage
        kernel = np.ones((3, 3), np.uint8)
        mask_dilated = cv2.dilate(mask, kernel, iterations=1)

        # Apply inpainting
        result = self.inpaint(frame, mask_dilated)

        # Apply slight blur to blend edges
        result = self._blend_edges(frame, result, mask_dilated)

        return result

    def _blend_edges(
        self,
        original: np.ndarray,
        inpainted: np.ndarray,
        mask: np.ndarray,
        blend_width: int = 5
    ) -> np.ndarray:
        """
        Blend edges between original and inpainted regions

        Args:
            original: Original frame
            inpainted: Inpainted frame
            mask: Inpainting mask
            blend_width: Width of blend region

        Returns:
            Blended frame
        """
        # Create gradient mask for blending
        mask_float = mask.astype(float) / 255.0

        # Dilate mask for blending region
        kernel = np.ones((blend_width * 2, blend_width * 2), np.uint8)
        mask_dilated = cv2.dilate(mask, kernel, iterations=1)

        # Create blend mask
        blend_mask = cv2.GaussianBlur(mask_dilated.astype(float), (15, 15), 0) / 255.0
        blend_mask = np.stack([blend_mask] * 3, axis=2)

        # Blend
        result = (inpainted * blend_mask + original * (1 - blend_mask)).astype(np.uint8)

        return result

    def batch_inpaint(
        self,
        frames: list[np.ndarray],
        masks: list[np.ndarray],
        show_progress: bool = True
    ) -> list[np.ndarray]:
        """
        Inpaint multiple frames

        Args:
            frames: List of input frames
            masks: List of corresponding masks
            show_progress: Whether to show progress

        Returns:
            List of inpainted frames
        """
        if len(frames) != len(masks):
            raise ValueError("Number of frames and masks must match")

        results = []

        for i, (frame, mask) in enumerate(zip(frames, masks)):
            if show_progress and i % 10 == 0:
                print(f"Inpainting frame {i + 1}/{len(frames)}")

            result = self.inpaint_with_preprocessing(frame, mask)
            results.append(result)

        return results

    def remove_static_region(
        self,
        frame: np.ndarray,
        region: tuple[int, int, int, int]
    ) -> np.ndarray:
        """
        Remove a static region (e.g., logo, watermark)

        Args:
            frame: Input frame
            region: (x, y, width, height) of region to remove

        Returns:
            Inpainted frame
        """
        x, y, w, h = region

        # Create mask for region
        mask = np.zeros(frame.shape[:2], dtype=np.uint8)
        mask[y:y + h, x:x + w] = 255

        return self.inpaint_with_preprocessing(frame, mask)

    def smart_inpaint(
        self,
        frame: np.ndarray,
        mask: np.ndarray,
        use_adaptive: bool = True
    ) -> np.ndarray:
        """
        Smart inpainting that adapts to content

        Args:
            frame: Input frame
            mask: Binary mask
            use_adaptive: Use adaptive method selection

        Returns:
            Inpainted frame
        """
        if not use_adaptive:
            return self.inpaint_with_preprocessing(frame, mask)

        # Calculate mask area
        mask_area = np.sum(mask > 0)
        total_area = mask.shape[0] * mask.shape[1]
        mask_ratio = mask_area / total_area

        # Choose method based on mask size
        if mask_ratio < 0.05:
            # Small region: use fast Telea
            method = 'telea'
        elif mask_ratio < 0.15:
            # Medium region: use NS
            method = 'ns'
        else:
            # Large region: use hybrid
            method = 'hybrid'

        return self.inpaint(frame, mask, method=method)

    def create_comparison_image(
        self,
        original: np.ndarray,
        inpainted: np.ndarray,
        mask: np.ndarray
    ) -> np.ndarray:
        """
        Create side-by-side comparison image

        Args:
            original: Original frame
            inpainted: Inpainted frame
            mask: Mask used

        Returns:
            Comparison image
        """
        # Create mask visualization
        mask_vis = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        mask_vis[mask > 0] = [0, 255, 0]  # Green for inpaint regions

        # Overlay mask on original
        original_with_mask = cv2.addWeighted(original, 0.7, mask_vis, 0.3, 0)

        # Concatenate images
        comparison = np.hstack([original_with_mask, inpainted])

        # Add labels
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(comparison, 'Original + Mask', (10, 30),
                    font, 1, (255, 255, 255), 2)
        cv2.putText(comparison, 'Inpainted', (original.shape[1] + 10, 30),
                    font, 1, (255, 255, 255), 2)

        return comparison
