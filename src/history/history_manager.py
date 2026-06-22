import os
import cv2
import json
import numpy as np
from datetime import datetime
from typing import List, Dict, Any
from src.config.settings import Settings

class HistoryManager:
    """Gestiona el almacenamiento local y persistencia de las capturas (RN-05)."""

    def __init__(self) -> None:
        Settings.initialize_directories()
        self.log_file = os.path.join(Settings.CAPTURES_DIR, "metadata.json")
        self._ensure_metadata_exists()

    def _ensure_metadata_exists(self) -> None:
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump([], f)

    def save_capture(self, frame: np.ndarray, detections: Dict[str, int]) -> bool:
        """Guarda la imagen procesada junto con su registro histórico."""
        # Validar la regla de negocio: no almacenar capturas sin detecciones (RN-05)
        if frame is None or sum(detections.values()) == 0:
            return False

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"cap_{timestamp}.png"
        filepath = os.path.join(Settings.CAPTURES_DIR, filename)
        
        # Persistir la imagen físicamente en disco
        success = cv2.imwrite(filepath, frame)
        if not success:
            return False

        # Actualizar índice de metadatos JSON
        try:
            with open(self.log_file, 'r+', encoding='utf-8') as f:
                data = json.load(f)
                new_entry = {
                    "id": timestamp,
                    "image_path": filepath,
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "detections": detections,
                    "total": sum(detections.values())
                }
                data.append(new_entry)
                f.seek(0)
                json.dump(data, f, indent=4, ensure_ascii=False)
            return True
        except Exception:
            return False

    def load_history(self) -> List[Dict[str, Any]]:
        """Recupera el historial cronológico inverso de capturas."""
        if not os.path.exists(self.log_file):
            return []
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
                return sorted(history, key=lambda x: x['id'], reverse=True)
        except Exception:
            return []