import sys
import os
from pathlib import Path

# Add TruFor to path if it exists
trufor_path = Path(__file__).parent.parent.parent / "external" / "TruFor"
if trufor_path.exists():
    sys.path.append(str(trufor_path))

import torch
import numpy as np
from PIL import Image
import cv2
from dataclasses import dataclass
from typing import Tuple, Optional

@dataclass
class TamperingResult:
    """Tampering detection result"""
    confidence: float
    mask: np.ndarray
    is_tampered: bool
    tampered_regions: list

class TamperingDetector:
    """TruFor-based tampering detection"""
    
    def __init__(self, weights_path: Optional[str] = None):
        """Initialize tampering detector
        
        Note: This requires TruFor to be cloned in external/TruFor
        If TruFor is not available, detector will work in mock mode
        """
        self.mock_mode = False
        try:
            from test_docker import Detector
            self.detector = Detector(weights_path) if weights_path else Detector()
            print("✓ TruFor detector loaded")
        except ImportError:
            print("⚠ TruFor not found - running in mock mode")
            print("  Clone TruFor: git clone https://github.com/grip-unina/TruFor.git external/TruFor")
            self.mock_mode = True
            self.detector = None
        
    def detect(self, image_path: str, threshold: float = 0.5) -> TamperingResult:
        """Detect image tampering"""
        # Load image
        image = Image.open(image_path).convert('RGB')
        image_np = np.array(image)
        
        if self.mock_mode:
            # Mock detection for testing without TruFor
            confidence = np.random.uniform(0.1, 0.4)  # Low confidence (legitimate)
            mask = np.random.rand(image_np.shape[0], image_np.shape[1]) * 0.2
            is_tampered = False
            tampered_regions = []
        else:
            # Run actual detection
            confidence, mask = self.detector.detect(image_np)
            
            # Determine if tampered
            is_tampered = confidence > threshold
            
            # Extract tampered regions
            tampered_regions = self._extract_regions(mask, threshold=0.5)
        
        return TamperingResult(
            confidence=float(confidence),
            mask=mask,
            is_tampered=is_tampered,
            tampered_regions=tampered_regions
        )
    
    def _extract_regions(self, mask: np.ndarray, threshold: float = 0.5) -> list:
        """Extract bounding boxes of tampered regions"""
        # Threshold mask
        binary_mask = (mask > threshold).astype(np.uint8) * 255
        
        # Find contours
        contours, _ = cv2.findContours(
            binary_mask, 
            cv2.RETR_EXTERNAL, 
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Extract bounding boxes
        regions = []
        for contour in contours:
            if cv2.contourArea(contour) > 100:  # Filter small regions
                x, y, w, h = cv2.boundingRect(contour)
                regions.append({
                    'bbox': (x, y, x+w, y+h),
                    'area': w * h
                })
        
        return regions
    
    def visualize_tampering(
        self, 
        image_path: str, 
        result: TamperingResult
    ) -> np.ndarray:
        """Visualize tampering detection results"""
        # Load original image
        image = cv2.imread(image_path)
        
        # Create heatmap overlay
        mask_colored = cv2.applyColorMap(
            (result.mask * 255).astype(np.uint8), 
            cv2.COLORMAP_JET
        )
        
        # Resize mask if needed
        if mask_colored.shape[:2] != image.shape[:2]:
            mask_colored = cv2.resize(mask_colored, (image.shape[1], image.shape[0]))
        
        # Blend with original
        overlay = cv2.addWeighted(image, 0.6, mask_colored, 0.4, 0)
        
        # Draw bounding boxes
        for region in result.tampered_regions:
            x1, y1, x2, y2 = region['bbox']
            cv2.rectangle(overlay, (x1, y1), (x2, y2), (0, 0, 255), 3)
        
        # Add confidence text
        cv2.putText(
            overlay,
            f"Tampering Confidence: {result.confidence:.2%}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255) if result.is_tampered else (0, 255, 0),
            2
        )
        
        return overlay

# Test
if __name__ == "__main__":
    detector = TamperingDetector()
    print("✓ Tampering Detector initialized")
