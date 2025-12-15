import cv2
import numpy as np
import os

def create_golden_sample():
    # 1. Setup a white canvas (1000x1000)
    img = np.zeros((1000, 1000), dtype=np.uint8)
    img.fill(255) # Make it white

    center = (500, 500)
    
    # 2. Draw Concentric Circles (The "Hill")
    # We will draw 5 rings representing elevation
    radii = [400, 320, 240, 160, 80]
    elevations = [100, 200, 300, 400, 500]

    print("Generating Golden Sample Map...")

    for r, elev in zip(radii, elevations):
        # Draw the contour line (Black, thickness 3)
        cv2.circle(img, center, r, (0, 0, 0), 3)
        
        # Draw the text "On the line" (simulating a real map)
        # We put a white box behind the text so the line doesn't cut through it
        text = str(elev)
        font = cv2.FONT_HERSHEY_SIMPLEX
        scale = 1.0
        thickness = 2
        
        # Calculate text position (slightly offset to the right)
        text_size = cv2.getTextSize(text, font, scale, thickness)[0]
        text_x = center[0] + r - (text_size[0] // 2)
        text_y = center[1] 
        
        # Draw white rectangle (eraser) behind text
        cv2.rectangle(img, 
                     (text_x - 5, text_y - text_size[1] - 5), 
                     (text_x + text_size[0] + 5, text_y + 5), 
                     (255, 255, 255), -1)
                     
        # Write the number (Black)
        cv2.putText(img, text, (text_x, text_y), font, scale, (0, 0, 0), thickness)

    # 3. Save it
    os.makedirs("data/input", exist_ok=True)
    output_path = "data/input/golden_sample.png"
    cv2.imwrite(output_path, img)
    print(f"Success! Created clean map at: {output_path}")

if __name__ == "__main__":
    create_golden_sample()