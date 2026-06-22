import cv2
import numpy as np
import time
from typing import List, Dict, Any
from av import VideoFrame
from src.processing.frame_processor import FrameProcessor
from src.detection.shape_detector import ShapeDetector

class VideoProcessor:
    """
    Procesador de vídeo callback para streamlit-webrtc.
    Procesa frames de forma asíncrona garantizando baja latencia.
    """
    # Almacén de métricas estáticas compartidas para lectura desde la UI de Streamlit
    latest_metrics: Dict[str, Any] = {
        "fps": 0.0,
        "counts": {"Triángulo": 0, "Cuadrado": 0, "Rectángulo": 0, "Pentágono": 0},
        "total": 0,
        "last_frame_processed": None
    }
    
    # Configuración dinámica compartida mutable desde el panel de control
    config: Dict[str, Any] = {
        "min_area": 3500,
        "max_shapes": 3,
        "blur_kernel": 5,
        "canny_low": 50,
        "canny_high": 150
    }

    def __init__(self) -> None:
        self.last_time = time.time()

    def recv(self, frame: VideoFrame) -> VideoFrame:
        """Punto de entrada de procesamiento por cada fotograma recibido de la cámara."""
        img = frame.to_ndarray(format="bgr24")
        start_time = time.time()
        
        # Inicializar procesadores con configuraciones actuales
        processor = FrameProcessor(
            blur_kernel=self.config["blur_kernel"],
            canny_low=self.config["canny_low"],
            canny_high=self.config["canny_high"]
        )
        detector = ShapeDetector(
            min_area=self.config["min_area"],
            max_shapes=self.config["max_shapes"]
        )
        
        # Pipeline de Visión Artificial
        _, _, edged = processor.process(img)
        shapes = detector.detect_and_classify(edged)
        
        # Reiniciar contadores locales del frame actual
        current_counts = {"Triángulo": 0, "Cuadrado": 0, "Rectángulo": 0, "Pentágono": 0}
        
        # Renderizado de capas visuales sobre el frame original
        for shape in shapes:
            name = shape["name"]
            current_counts[name] = current_counts.get(name, 0) + 1
            
            # Dibujar contornos dinámicos de la figura en verde
            cv2.drawContours(img, [shape["approx"]], -1, (0, 255, 0), 3)
            
            # Dibujar punto central
            cX, cY = shape["centroid"]
            cv2.circle(img, (cX, cY), 5, (0, 0, 255), -1)
            
            # Renderizar etiqueta descriptiva en tiempo real (RN-07)
            cv2.putText(img, name, (cX - 20, cY - 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
        # Calcular FPS de ejecución de manera robusta
        end_time = time.time()
        fps = 1.0 / (end_time - self.last_time if (end_time - self.last_time) > 0 else 0.001)
        self.last_time = end_time
        
        # Actualización atómica de métricas globales legibles por la UI
        VideoProcessor.latest_metrics["fps"] = round(fps, 1)
        VideoProcessor.latest_metrics["counts"] = current_counts
        VideoProcessor.latest_metrics["total"] = sum(current_counts.values())
        VideoProcessor.latest_metrics["last_frame_processed"] = img.copy()
        
        return VideoFrame.from_ndarray(img, format="bgr24")