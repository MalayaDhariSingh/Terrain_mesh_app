import cv2
import numpy as np

class MapSegmentor:
    def __init__(self):
        pass

    def segment_lines(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # CHANGE: Increased block size from 11 to 41. 
        # This ignores the tiny "grain" of the paper/scan and focuses on real lines.
        binary_mask = cv2.adaptiveThreshold(
            gray, 255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 
            41, 5  # <-- Changed 11, 2 to 41, 5 (Less sensitive to noise)
        )

        # Remove tiny noise dots
        kernel = np.ones((2,2), np.uint8)
        clean_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
        return clean_mask