import cv2
import os
import numpy as np  # <--- Added this missing line
from src.preprocessor import PDFPreprocessor
from src.segmentor import MapSegmentor

# Setup
os.makedirs("data/intermediate", exist_ok=True)
loader = PDFPreprocessor(dpi=300)
segmentor = MapSegmentor()

# Load Data (Make sure this PDF exists!)
pdf_path = "data/input/sample_map.pdf" 

try:
    # 1. Get Image
    print("Loading PDF...")
    images = loader.convert_to_images(pdf_path)
    
    if images:
        raw_img = images[0]
        
        # 2. Run Segmentation
        print("Segmenting lines...")
        mask = segmentor.segment_lines(raw_img)
        
        # 3. Save Comparison
        # We stack them side-by-side: [Original (Gray)] | [Mask]
        gray_original = cv2.cvtColor(raw_img, cv2.COLOR_BGR2GRAY)
        comparison = np.hstack((gray_original, mask))
        
        output_path = "data/intermediate/segmentation_check.png"
        cv2.imwrite(output_path, comparison)
        
        print(f"Done! Open {output_path} to see if the lines are isolated.")
    else:
        print("No images found in PDF.")

except Exception as e:
    print(f"Error: {e}")