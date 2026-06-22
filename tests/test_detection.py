import unittest
import numpy as np
import cv2
from src.processing.frame_processor import FrameProcessor
from src.detection.shape_detector import ShapeDetector

class TestGeoDetectPipeline(unittest.TestCase):
    """Batería de pruebas unitarias automatizadas para verificar la precisión geométrica."""

    def setUp(self) -> None:
        self.processor = FrameProcessor()
        self.detector = ShapeDetector(min_area=1000, max_shapes=3)

    def test_synthetic_triangle_detection(self) -> None:
        """Verifica que un triángulo sintético ideal se clasifique correctamente."""
        # Crear un lienzo sintético oscuro
        canvas = np.zeros((400, 400, 3), dtype=np.uint8)
        
        # Definir los puntos de un triángulo regular
        points = np.array([[200, 100], [100, 300], [300, 300]], dtype=np.int32)
        cv2.fillPoly(canvas, [points], (255, 255, 255))
        
        # Procesar
        _, _, edged = self.processor.process(canvas)
        shapes = self.detector.detect_and_classify(edged)
        
        self.assertTrue(len(shapes) > 0, "No se detectaron figuras en el lienzo.")
        self.assertEqual(shapes[0]["name"], "Triángulo", f"Se clasificó erróneamente como {shapes[0]['name']}")

    def test_min_area_business_rule(self) -> None:
        """Verifica el cumplimiento de la regla de negocio RN-01 (Ignorar áreas pequeñas)."""
        canvas = np.zeros((400, 400, 3), dtype=np.uint8)
        # Dibujar un cuadrado extremadamente pequeño (20x20 = 400px de área)
        cv2.rectangle(canvas, (10, 10), (30, 30), (255, 255, 255), -1)
        
        strict_detector = ShapeDetector(min_area=3500)
        _, _, edged = self.processor.process(canvas)
        shapes = strict_detector.detect_and_classify(edged)
        
        self.assertEqual(len(shapes), 0, "Se procesó una figura que viola el umbral de área mínima (RN-01).")

if __name__ == "__main__":
    unittest.main()