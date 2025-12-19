import easyocr
import cv2
import numpy as np
from PIL import Image
from typing import List, Dict, Tuple
from dataclasses import dataclass

@dataclass
class OCRResult:
    """OCR result structure"""
    text: str
    bbox: Tuple[int, int, int, int]
    confidence: float

class OCRTool:
    """OCR extraction tool"""
    
    def __init__(self, languages: List[str] = ['en']):
        self.reader = easyocr.Reader(languages)
        
    def extract_text(self, image_path: str) -> List[OCRResult]:
        """Extract text from image"""
        # Read image
        image = cv2.imread(image_path)
        
        # Run OCR
        results = self.reader.readtext(image)
        
        # Parse results
        ocr_results = []
        for bbox, text, conf in results:
            # Convert bbox to x1, y1, x2, y2
            x1 = int(min(point[0] for point in bbox))
            y1 = int(min(point[1] for point in bbox))
            x2 = int(max(point[0] for point in bbox))
            y2 = int(max(point[1] for point in bbox))
            
            ocr_results.append(OCRResult(
                text=text,
                bbox=(x1, y1, x2, y2),
                confidence=conf
            ))
        
        return ocr_results
    
    def extract_structured_data(self, results: List[OCRResult]) -> Dict[str, str]:
        """Extract structured payment information"""
        data = {
            "amount": None,
            "date": None,
            "reference": None,
            "recipient": None,
            "sender": None
        }
        
        # Simple heuristic extraction
        for result in results:
            text = result.text.lower()
            
            # Amount detection (simple pattern)
            if any(curr in text for curr in ['$', '£', '€', '₹', 'usd', 'eur', 'gbp']):
                data["amount"] = result.text
            
            # Date detection (simple pattern)
            if any(char.isdigit() for char in text) and ('/' in text or '-' in text):
                if len([c for c in text if c.isdigit()]) >= 4:  # At least 4 digits
                    data["date"] = result.text
            
            # Reference detection
            if 'ref' in text or 'transaction' in text or 'txn' in text:
                data["reference"] = result.text
        
        return data
    
    def visualize_ocr(self, image_path: str, results: List[OCRResult]) -> np.ndarray:
        """Visualize OCR results on image"""
        image = cv2.imread(image_path)
        
        for result in results:
            x1, y1, x2, y2 = result.bbox
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                image, 
                f"{result.text[:20]} ({result.confidence:.2f})",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )
        
        return image

# Test
if __name__ == "__main__":
    ocr = OCRTool()
    print("✓ OCR Tool initialized")
