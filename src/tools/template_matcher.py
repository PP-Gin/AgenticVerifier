import torch
from PIL import Image
import numpy as np
from typing import List, Dict, Optional
import faiss

# Try to import CLIP, fallback to mock mode if not available
try:
    import clip
    CLIP_AVAILABLE = True
except ImportError:
    CLIP_AVAILABLE = False
    print("⚠ CLIP not available - install with: pip install git+https://github.com/openai/CLIP.git")

class TemplateMatcher:
    """CLIP-based template matching for payment layouts"""
    
    def __init__(self):
        # Load CLIP model
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.mock_mode = not CLIP_AVAILABLE
        
        if not self.mock_mode:
            try:
                self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
                print(f"✓ CLIP model loaded on {self.device}")
            except Exception as e:
                print(f"⚠ CLIP loading failed: {e}")
                self.mock_mode = True
        
        if self.mock_mode:
            print("  Running in mock mode for template matching")
            self.model = None
            self.preprocess = None
        
        # Initialize FAISS index
        self.index = None
        self.templates = []
        
    def add_template(self, image_path: str, template_id: str):
        """Add a legitimate payment template"""
        if self.mock_mode:
            # Store mock template
            self.templates.append({
                'id': template_id,
                'features': np.random.randn(1, 512).astype('float32'),
                'path': image_path
            })
            self._rebuild_index()
            return
        
        # Load and preprocess image
        image = Image.open(image_path)
        image_input = self.preprocess(image).unsqueeze(0).to(self.device)
        
        # Extract features
        with torch.no_grad():
            features = self.model.encode_image(image_input)
            features = features / features.norm(dim=-1, keepdim=True)
        
        # Store template
        self.templates.append({
            'id': template_id,
            'features': features.cpu().numpy(),
            'path': image_path
        })
        
        # Rebuild FAISS index
        self._rebuild_index()
    
    def _rebuild_index(self):
        """Rebuild FAISS index from templates"""
        if not self.templates:
            return
        
        # Stack all features
        features = np.vstack([t['features'] for t in self.templates])
        
        # Create FAISS index
        dimension = features.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner product (cosine similarity)
        self.index.add(features.astype('float32'))
    
    def check_template(self, image_path: str, top_k: int = 3) -> List[Dict]:
        """Check if image matches known templates"""
        if self.index is None:
            return []
        
        if self.mock_mode:
            # Return mock results
            similarities = np.random.uniform(0.7, 0.95, min(top_k, len(self.templates)))
            results = []
            for i, sim in enumerate(similarities):
                if i < len(self.templates):
                    results.append({
                        'template_id': self.templates[i]['id'],
                        'similarity': float(sim),
                        'template_path': self.templates[i]['path']
                    })
            return results
        
        # Extract features from query image
        image = Image.open(image_path)
        image_input = self.preprocess(image).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            features = self.model.encode_image(image_input)
            features = features / features.norm(dim=-1, keepdim=True)
        
        # Search in FAISS
        features_np = features.cpu().numpy().astype('float32')
        similarities, indices = self.index.search(features_np, min(top_k, len(self.templates)))
        
        # Format results
        results = []
        for sim, idx in zip(similarities[0], indices[0]):
            results.append({
                'template_id': self.templates[idx]['id'],
                'similarity': float(sim),
                'template_path': self.templates[idx]['path']
            })
        
        return results
    
    def is_legitimate_layout(
        self, 
        image_path: str, 
        threshold: float = 0.85
    ) -> bool:
        """Check if image matches legitimate payment layout"""
        results = self.check_template(image_path, top_k=1)
        
        if not results:
            return False
        
        return results[0]['similarity'] >= threshold

# Test
if __name__ == "__main__":
    matcher = TemplateMatcher()
    print("✓ Template Matcher initialized")
