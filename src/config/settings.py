import os
from typing import Dict, Any

class Settings:
    """Configuración global del sistema GeoDetect."""
    DEFAULT_MIN_AREA: int = 3500
    DEFAULT_MAX_SHAPES: int = 3
    DEFAULT_GAUSSIAN_BLUR_KERNEL: int = 5
    DEFAULT_CANNY_LOW: int = 50
    DEFAULT_CANNY_HIGH: int = 150
    
    CAPTURES_DIR: str = "captures"
    ASSETS_DIR: str = "assets"

    @classmethod
    def initialize_directories(cls) -> None:
        """Crea los directorios necesarios si no existen."""
        os.makedirs(cls.CAPTURES_DIR, exist_ok=True)
        os.makedirs(cls.ASSETS_DIR, exist_ok=True)