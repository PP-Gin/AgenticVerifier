import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application settings"""
    
    # Paths
    PROJECT_ROOT: Path = Path(__file__).parent.parent
    DATA_DIR: Path = PROJECT_ROOT / "data"
    MODELS_DIR: Path = PROJECT_ROOT / "models"
    TRUFOR_PATH: Path = PROJECT_ROOT / "external" / "TruFor"
    
    # Model settings
    VLM_MODEL: str = "Qwen/Qwen2-VL-2B-Instruct"
    DEVICE: str = "cuda"
    MAX_MEMORY: Optional[str] = "10GB"
    
    # TruFor settings
    TRUFOR_WEIGHTS: Path = TRUFOR_PATH / "weights" / "trufor.pth.tar"
    
    # OCR settings
    OCR_BACKEND: str = "easyocr"  # "easyocr" or "paddleocr"
    OCR_LANGUAGES: list = ["en"]
    
    # Agent settings
    MAX_ITERATIONS: int = 5
    TEMPERATURE: float = 0.1
    TOP_P: float = 0.9
    
    # Thresholds
    TAMPERING_THRESHOLD: float = 0.5
    SIMILARITY_THRESHOLD: float = 0.85
    
    # Demo settings
    DEMO_PORT: int = 7860
    SHARE_DEMO: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create global settings instance
settings = Settings()

# Ensure directories exist
settings.DATA_DIR.mkdir(exist_ok=True)
settings.MODELS_DIR.mkdir(exist_ok=True)
