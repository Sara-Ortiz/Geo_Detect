import cv2
import numpy as np
from typing import Tuple

class FrameProcessor:
    """Clase responsable de las transformaciones iniciales y de filtrado del frame."""
    
    def __init__(self, blur_kernel: int = 5, canny_low: int = 50, canny_high: int = 150):
        self.blur_kernel = (blur_kernel, blur_kernel) if blur_kernel % 2 != 0 else (5, 5)
        self.canny_low = canny_low
        self.canny_high = canny_high

    def process(self, frame: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Ejecuta el pipeline de procesamiento digital de imágenes:
        Escala de grises -> Desenfoque Gaussiano -> Detección de Bordes Canny.
        """
        if frame is None:
            raise ValueError("El frame proporcionado está vacío.")
            
        grayscale = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(grayscale, self.blur_kernel, 0)
        edged = cv2.Canny(blurred, self.canny_low, self.canny_high)
        
        # Dilatación y erosión ligera para cerrar brechas en los bordes (RN-03/RN-05)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        edged = cv2.dilate(edged, kernel, iterations=1)
        edged = cv2.erode(edged, kernel, iterations=1)
        
        return grayscale, blurred, edged