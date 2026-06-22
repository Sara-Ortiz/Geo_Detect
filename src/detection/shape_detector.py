import cv2
import numpy as np
from typing import List, Dict, Any, Tuple

class ShapeDetector:
    """Analiza contornos geométricos cerrados y los clasifica (RN-01, RN-02, RN-03)."""

    def __init__(self, min_area: int = 3500, max_shapes: int = 3):
        self.min_area = min_area
        self.max_shapes = max_shapes

    def detect_and_classify(self, edged_frame: np.ndarray) -> List[Dict[str, Any]]:
        """Busca contornos, filtra por área y clasifica las figuras por sus vértices."""
        contours, _ = cv2.findContours(edged_frame, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        detected_shapes: List[Dict[str, Any]] = []
        
        # Filtrar contornos válidos basados en el área mínima (RN-01)
        valid_contours = [c for c in contours if cv2.contourArea(c) >= self.min_area]
        
        # Ordenar de mayor a menor tamaño y limitar al máximo permitido simultáneamente (RN-02)
        valid_contours = sorted(valid_contours, key=cv2.contourArea, reverse=True)[:self.max_shapes]
        
        for contour in valid_contours:
            area = cv2.contourArea(contour)
            # Calcular el perímetro para la aproximación del polígono
            peri = cv2.arcLength(contour, True)
            # Aproximación de curvas con tolerancia épsilon (Douglas-Peucker)
            approx = cv2.approxPolyDP(contour, 0.04 * peri, True)
            
            # Verificar que sea una figura cerrada correctamente (RN-03)
            if not cv2.isContourConvex(approx):
                # Omitir si no es completamente convexo (evita distorsiones complejas o ruido visual)
                continue

            vertices_count = len(approx)
            shape_name = "Desconocido"
            
            # Clasificación geométrica exacta (RN-06)
            if vertices_count == 3:
                shape_name = "Triángulo"
            elif vertices_count == 4:
                # Distinguir entre Cuadrado y Rectángulo mediante la relación de aspecto
                x, y, w, h = cv2.boundingRect(approx)
                aspect_ratio = float(w) / h
                if 0.95 <= aspect_ratio <= 1.05:
                    shape_name = "Cuadrado"
                else:
                    shape_name = "Rectángulo"
            elif vertices_count == 5:
                shape_name = "Pentágono"
            else:
                continue # Omitir otras figuras no mapeadas para cumplir la especificación estricta

            detected_shapes.append({
                "name": shape_name,
                "contour": contour,
                "approx": approx,
                "area": area,
                "centroid": self._get_centroid(approx)
            })
            
        return detected_shapes

    def _get_centroid(self, approx: np.ndarray) -> Tuple[int, int]:
        """Calcula el centro geométrico de la figura para posicionar la etiqueta."""
        M = cv2.moments(approx)
        if M["m00"] != 0:
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
        else:
            cX, cY = approx[0][0][0], approx[0][0][1]
        return cX, cY