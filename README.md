🏔️ Terra-Former: 2D Topo to 3D Construction Estimator

<img width="1917" height="907" alt="image" src="https://github.com/user-attachments/assets/9a8915fc-edae-4d12-be43-03bdfa91ab0b" />

https://www.linkedin.com/posts/malaya-dhari-singh-888490395_constructiontech-civilengineering-ai-activity-7406364764257390593-DAIJ?utm_source=share&utm_medium=member_desktop&rcm=ACoAAGERnegB1fHyhvLvuQDIzP-3asKbDMbHG6Q

Terra-Former is an AI-powered engineering tool that converts 2D topographic maps (PDFs, Blueprints, Images) into interactive 3D terrain models. Beyond simple visualization, it serves as a construction estimation workbench, allowing engineers to calculate "Cut & Fill" volumes, analyze drainage patterns, and export models for CAD/BIM software.

🚀 Key Features
📄 Universal Input: Drag-and-drop support for PDF, JPG, and PNG files.

✂️ Smart Preprocessing: Automatically detects map borders and crops out title blocks/margins. Includes "Sim2Real" image tuning to handle noisy construction scans.

👁️ AI Elevation Extraction: Uses Optical Character Recognition (OCR) to read elevation numbers directly from contour lines.

🧹 Intelligent Cleaning:

Auto-Filter: Uses Interquartile Range (IQR) statistics to automatically remove OCR errors (e.g., reading a year "2024" as an elevation).

Human-in-the-Loop: Interactive spreadsheet to manually verify and edit elevation points before generation.

🏗️ Construction Estimation ("Dirt Math"):

Cut & Fill: Calculate exact cubic yards of earthmoving required to reach a specific target grade.

Site Balancing: Real-time feedback to help planners balance cut/fill volumes to zero.

🌊 Flood Risk Analysis: Visualizes potential water ponding areas based on terrain lows.

📦 Export Ready: Downloads standard .obj mesh files compatible with Blender, AutoCAD, Revit, and Unity.

🛠️ Installation
1. Clone the Repository
Bash

git clone https://github.com/yourusername/terra-former.git
cd terra-former
2. Install Python Dependencies
It is recommended to use a virtual environment.

Bash

pip install -r requirements.txt
(If you don't have a requirements.txt yet, create one with the contents listed below)

3. Install System Dependencies (Important!)
This project uses pdf2image, which requires Poppler to be installed on your system.

Windows:

Download the latest binary from Poppler for Windows.

Extract the zip file.

Add the bin/ folder to your System PATH environment variable.

Mac: brew install poppler

Linux: sudo apt-get install poppler-utils

📦 Requirements
Create a file named requirements.txt with these dependencies:

Plaintext

streamlit
opencv-python-headless
numpy
pandas
scipy
trimesh
easyocr
pdf2image
plotly
▶️ How to Run
Navigate to the project folder in your terminal.

Run the Streamlit app:

Bash

streamlit run app.py
The application will open automatically in your web browser (usually at http://localhost:8501).

📖 User Guide
Step 1: Upload & Tune
Upload your map. The "AI Vision" preview shows what the computer sees.

Use the Image Tuning sidebar to adjust contrast until the background is white and lines are crisp black.

Step 2: Scan & Verify
Click "Scan for Points". The AI will find text labels.

Check the Data Table. Use the "Remove Outliers" button to auto-delete bad data (like years or phone numbers).

Tip: Sort the table by "Value" to quickly find massive spikes.

Step 3: Generate & Analyze
Click "Generate Site Model".

3D View: Rotate and zoom to inspect the terrain.

Dirt Math Tab: Enter the Real Map Width (in feet) and adjust the Target Grade slider to see how much dirt needs to be moved.

Flood Risk Tab: Check for blue areas that indicate low spots where water might pool.

📂 Project Structure
Plaintext

terra-former/
├── data/                  # Temp storage for processing
├── src/
│   ├── __init__.py
│   ├── ocr_reader.py      # EasyOCR logic & statistical filtering
│   ├── preprocessor.py    # PDF conversion & image thresholding
│   └── terrain_builder.py # 3D math, interpolation, & volume calc
├── app.py                 # Main Streamlit interface
├── requirements.txt       # Python dependencies
└── README.md              # Documentation
🤝 Contributing
Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.
