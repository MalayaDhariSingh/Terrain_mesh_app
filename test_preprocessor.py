from src.preprocessor import PDFPreprocessor
import os

# Create output folder if not exists
os.makedirs("data/intermediate", exist_ok=True)

# Initialize
loader = PDFPreprocessor(dpi=300)

# RUN: Change this filename to whatever PDF you put in data/input/
pdf_file = "data/input/sample_map.pdf" 

try:
    images = loader.convert_to_images(pdf_file)
    
    # Save the first page to check quality
    if images:
        loader.save_debug_image(images[0], "data/intermediate", "page_1_raw")
        print("Success! Check data/intermediate/page_1_raw.png")
    else:
        print("No images extracted.")

except Exception as e:
    print(f"Error: {e}")