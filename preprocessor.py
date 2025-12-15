import numpy as np
from pdf2image import convert_from_path
import cv2
import os

class PDFPreprocessor:
    def __init__(self, dpi=300):
        """
        Initialize the preprocessor.
        :param dpi: Dots Per Inch. Higher = more detail for contour lines. 
                    300 is standard for engineering drawings.
        """
        self.dpi = dpi

    def convert_to_images(self, pdf_path):
        # CHANGE THIS to the exact path where you extracted the 'bin' folder
        # Example: r"C:\Program Files\poppler-24.08.0\Library\bin"
        # Make sure the folder you point to has 'pdftoppm.exe' inside it!
        POPPLER_PATH = r"C:\Users\dhari\Downloads\poppler-25.12.0\Library\bin" 

        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found at: {pdf_path}")

        print(f"Converting {pdf_path} at {self.dpi} DPI...")
        
        # We add the poppler_path argument here
        pil_images = convert_from_path(pdf_path, dpi=self.dpi, poppler_path=POPPLER_PATH)
        
        # ... rest of the code stays the same ...
        
        opencv_images = []

        for i, pil_img in enumerate(pil_images):
            # 2. Convert PIL (RGB) to NumPy Array (RGB)
            numpy_img = np.array(pil_img)

            # 3. Convert RGB to BGR (OpenCV standard)
            # OpenCV uses BGR color order, while PIL uses RGB. 
            # If we skip this, blue and red colors will be swapped.
            cv_img = cv2.cvtColor(numpy_img, cv2.COLOR_RGB2BGR)
            
            opencv_images.append(cv_img)
            print(f" - Processed Page {i+1}")

        return opencv_images

    def save_debug_image(self, image, output_path, name="debug"):
        """
        Helper to save intermediate images to check our work.
        """
        filename = os.path.join(output_path, f"{name}.png")
        cv2.imwrite(filename, image)
        print(f"Saved debug image: {filename}")