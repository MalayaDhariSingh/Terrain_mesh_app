import easyocr
import cv2
import numpy as np

class ElevationReader:
    def __init__(self, use_gpu=False):
        self.reader = easyocr.Reader(['en'], gpu=use_gpu)

    def find_elevations(self, image):
        """
        Scans image for numbers and returns cleaned x, y, value data.
        """
        results = self.reader.readtext(image)
        elevations = []

        for (bbox, text, prob) in results:
            # 1. Basic cleaning: Remove non-numeric characters (except decimals)
            clean_text = ''.join(c for c in text if c.isdigit() or c == '.')
            
            # 2. Safety check: avoid empty strings or single dots
            if not clean_text or clean_text == '.':
                continue
            
            try:
                value = float(clean_text)
                
                # 3. Logic Check: Ignore absurdly long numbers (phone numbers, coordinates)
                if value > 9999 or value < -1000: 
                    continue
                
                # Calculate center point
                (tl, tr, br, bl) = bbox
                center_x = int((tl[0] + br[0]) / 2)
                center_y = int((tl[1] + br[1]) / 2)

                elevations.append({
                    "center": (center_x, center_y),
                    "value": value
                })
            except ValueError:
                continue
        
        # --- NEW: AUTO-FILTERING STAGE ---
        if len(elevations) > 5:
            elevations = self.auto_filter_outliers(elevations)
            
        return elevations

    def auto_filter_outliers(self, data):
        """
        Uses IQR (Interquartile Range) to delete statistical anomalies automatically.
        """
        values = [d['value'] for d in data]
        
        # Calculate percentiles
        q1 = np.percentile(values, 25)
        q3 = np.percentile(values, 75)
        iqr = q3 - q1
        
        # Define "Normal" Range
        # We use a multiplier of 1.5 (standard) or higher if terrain is very hilly
        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)
        
        # Keep only points inside the safe zone
        clean_data = []
        for d in data:
            if lower_bound <= d['value'] <= upper_bound:
                clean_data.append(d)
        
        print(f"Auto-Clean: Removed {len(data) - len(clean_data)} outliers.")
        return clean_data

    def visualize(self, image, elevations):
        vis_img = image.copy()
        for e in elevations:
            cv2.circle(vis_img, e['center'], 5, (0, 0, 255), -1)
            cv2.putText(vis_img, str(e['value']), (e['center'][0] + 10, e['center'][1]),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        return vis_img