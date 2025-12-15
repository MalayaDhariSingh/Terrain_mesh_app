import cv2
import os
import json
import numpy as np
from src.ocr_reader import ElevationReader

# --- HELPER: Handles 'int32' errors for JSON saving ---
class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NumpyEncoder, self).default(obj)

# --- BULLETPROOF PATH SETUP ---
current_file = os.path.abspath(__file__)
project_root = os.path.dirname(current_file) 
image_path = os.path.join(project_root, "data", "input", "golden_sample.png")

print(f"Looking for image at: {image_path}")

ocr = ElevationReader(use_gpu=False) 

try:
    if not os.path.exists(image_path):
        print("\n[ERROR] File not found!")
        print("Did you run 'python generate_test_map.py' yet?")
    else:
        print("Loading Image...")
        raw_img = cv2.imread(image_path)
        
        if raw_img is not None:
            print("Scanning for elevation numbers...")
            elevations = ocr.find_elevations(raw_img)
            
            print(f"Found {len(elevations)} elevation points.")
            for e in elevations:
                print(f" - Height: {e['value']} at {e['center']}")
                
            # Save visualization
            vis_path = os.path.join(project_root, "data", "intermediate", "ocr_check_golden.png")
            vis_img = ocr.visualize(raw_img, elevations)
            cv2.imwrite(vis_path, vis_img)
            
            # Save JSON (using the NumpyEncoder to fix the error)
            json_path = os.path.join(project_root, "data", "elevation_points.json")
            with open(json_path, "w") as f:
                # cls=NumpyEncoder is the fix!
                json.dump(elevations, f, cls=NumpyEncoder, indent=4) 
            print(f"Saved points to {json_path}")
            
        else:
            print("Image could not be read by OpenCV.")

except Exception as e:
    print(f"Error: {e}")