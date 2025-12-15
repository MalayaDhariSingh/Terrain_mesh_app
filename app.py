import streamlit as st
import cv2
import numpy as np
import os
import tempfile
import json
import pandas as pd
import plotly.graph_objects as go
from pdf2image import convert_from_path

# Import backend logic
from src.terrain_builder import TerrainBuilder
from src.ocr_reader import ElevationReader
from src.preprocessor import PDFPreprocessor 

# --- PAGE CONFIG ---
st.set_page_config(page_title="Terra-Former Pro", page_icon="🏗️", layout="wide")

# --- SESSION STATE ---
if 'elevation_df' not in st.session_state:
    st.session_state.elevation_df = pd.DataFrame(columns=["x", "y", "value"])
if 'processed_image' not in st.session_state:
    st.session_state.processed_image = None
if 'original_image' not in st.session_state:
    st.session_state.original_image = None
if 'last_file' not in st.session_state:
    st.session_state.last_file = None

# --- HELPER FUNCTIONS ---

def auto_crop_map(image):
    """Automatically finds map border and crops out title blocks."""
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Invert to find white lines on black
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours: return image 

    largest_contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest_contour)

    img_h, img_w = image.shape[:2]
    # If the box is tiny (noise), don't crop
    if w < img_w * 0.2 or h < img_h * 0.2: return image

    padding = 10
    crop_x = max(0, x - padding)
    crop_y = max(0, y - padding)
    crop_w = min(img_w, w + 2*padding)
    crop_h = min(img_h, h + 2*padding)

    return image[crop_y:crop_y+crop_h, crop_x:crop_x+crop_w]

def process_uploaded_file(uploaded_file):
    """Handles PDF/Images, Resizes, and Auto-Crops."""
    image = None
    # 1. Handle PDF
    if "pdf" in uploaded_file.type:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_pdf:
            tmp_pdf.write(uploaded_file.getvalue())
            tmp_pdf_path = tmp_pdf.name
        try:
            processor = PDFPreprocessor(dpi=150) 
            images = processor.convert_to_images(tmp_pdf_path)
            if images: image = images[0]
        except Exception as e: st.error(f"PDF Error: {e}")
        finally:
            if os.path.exists(tmp_pdf_path): os.remove(tmp_pdf_path)
    # 2. Handle Images
    else:
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, 1)

    if image is not None:
        try:
            image = auto_crop_map(image)
            # Resize Safety Valve (Max 2500px)
            h, w = image.shape[:2]
            max_dim = 2500 
            if h > max_dim or w > max_dim:
                scale = max_dim / max(h, w)
                image = cv2.resize(image, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
        except Exception: pass
            
    return image

def preprocess_image(image, block_size, c_val):
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    if block_size % 2 == 0: block_size += 1
    
    try:
        return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, block_size, c_val)
    except: return gray

def visualize_mesh(mesh, color_scale):
    if hasattr(mesh, 'vertices') and hasattr(mesh, 'faces'):
        x, y, z = mesh.vertices[:, 0], mesh.vertices[:, 1], mesh.vertices[:, 2]
        i, j, k = mesh.faces[:, 0], mesh.faces[:, 1], mesh.faces[:, 2]
        
        fig = go.Figure(data=[
            go.Mesh3d(
                x=x, y=y, z=z, i=i, j=j, k=k,
                colorscale=color_scale, intensity=z, showscale=True,
                flatshading=True,
                lighting=dict(ambient=0.5, diffuse=0.8, roughness=0.5)
            )
        ])
        fig.update_layout(scene=dict(aspectmode='data'), margin=dict(l=0, r=0, b=0, t=0))
        return fig
    else: return go.Figure()

# --- SIDEBAR ---
with st.sidebar:
    st.header("🛠️ Tuning & Clean Up")
    block_size = st.slider("Filter Block Size", 11, 99, 51, step=2) 
    c_val = st.slider("Contrast Threshold", 0, 50, 8) 
    
    st.divider()
    st.header("🧱 Stability Controls")
    interp_method = st.radio("Terrain Style", ["Linear (Safe)", "Cubic (Smooth)"], index=0)
    
    if st.button("🧹 Remove Outliers"):
        df = st.session_state.elevation_df
        if not df.empty and 'value' in df.columns:
            df['value'] = pd.to_numeric(df['value'], errors='coerce')
            df = df.dropna()
            if len(df) > 1:
                cutoff = 2.0 * df['value'].std()
                mean = df['value'].mean()
                clean_df = df[(df['value'] >= mean - cutoff) & (df['value'] <= mean + cutoff)]
                st.session_state.elevation_df = clean_df
                st.success("Outliers removed!")
                st.rerun()

    st.divider()
    color_scale = st.selectbox("Color Map", ["Earth", "Viridis", "Jet", "Blues_r"])
    z_scale = st.slider("Vertical Exaggeration", 0.1, 5.0, 1.0)

# --- MAIN APP ---
st.title("🏗️ Terra-Former: Construction Estimator")

uploaded_file = st.file_uploader("Upload Blueprint (PDF/JPG)", type=['jpg', 'png', 'pdf'])

if uploaded_file is not None:
    if st.session_state.original_image is None or st.session_state.last_file != uploaded_file.name:
        with st.spinner("Processing file..."):
            img = process_uploaded_file(uploaded_file)
            st.session_state.original_image = img
            st.session_state.last_file = uploaded_file.name
            st.session_state.elevation_df = pd.DataFrame(columns=["x", "y", "value"])

    original_image = st.session_state.original_image

    if original_image is not None:
        # VISUALS
        col1, col2 = st.columns(2)
        processed = preprocess_image(original_image, block_size, c_val)
        with col1: st.image(original_image, caption="Original", use_container_width=True)
        with col2: st.image(processed, caption="AI Vision", use_container_width=True)

        st.divider()

        # SCANNING
        c_scan, c_edit = st.columns([1, 2])
        with c_scan:
            if st.button("🔍 Scan for Points"):
                ocr = ElevationReader(use_gpu=False)
                elevations = ocr.find_elevations(original_image)
                data = [{"x": e['center'][0], "y": e['center'][1], "value": e['value']} for e in elevations]
                st.session_state.elevation_df = pd.DataFrame(data)
                st.success(f"Found {len(data)} points.")
        
        with c_edit:
            st.write("Verify Data:")
            edited_df = st.data_editor(st.session_state.elevation_df, num_rows="dynamic", key="editor")

        # GENERATION
        if st.button("🚀 Generate Site Model"):
            if len(edited_df) < 3: st.error("Need at least 3 points.")
            else:
                with st.spinner("Engineering the Site Model..."):
                    # Safe Data Prep
                    points = []
                    for _, row in edited_df.iterrows():
                        try:
                            points.append({
                                "center": (int(row['x']), int(row['y'])),
                                "value": float(row['value']) * z_scale
                            })
                        except: continue
                    
                    # Temp Files
                    t_json = os.path.join(tempfile.gettempdir(), "pts.json")
                    t_img = os.path.join(tempfile.gettempdir(), "map.png")
                    t_obj = os.path.join(tempfile.gettempdir(), "terrain.obj")
                    
                    with open(t_json, 'w') as f: json.dump(points, f)
                    cv2.imwrite(t_img, original_image)

                    try:
                        builder = TerrainBuilder()
                        method = 'cubic' if 'Cubic' in interp_method else 'linear'
                        mesh = builder.generate_mesh(t_img, t_json, t_obj, interpolation=method)
                        
                        st.subheader("🚧 Construction Dashboard")
                        tab1, tab2, tab3 = st.tabs(["3D View", "Dirt Math (Cut/Fill)", "Flood Risk"])
                        
                        # Tab 1: 3D
                        with tab1:
                            st.plotly_chart(visualize_mesh(mesh, color_scale), use_container_width=True)
                        
                        # Tab 2: Dirt Math
                        with tab2:
                            c1, c2 = st.columns(2)
                            with c1: map_w = st.number_input("Real Map Width (ft)", value=100.0)
                            with c2: 
                                min_z, max_z = mesh.vertices[:, 2].min(), mesh.vertices[:, 2].max()
                                target_h = st.slider("Target Grade (ft)", float(min_z), float(max_z), float((min_z+max_z)/2))
                            
                            cut, fill, net = builder.calculate_cut_fill(mesh, target_h, map_w)
                            m1, m2, m3 = st.columns(3)
                            m1.metric("🔪 Cut", f"{cut} cu.yds")
                            m2.metric("🚛 Fill", f"{fill} cu.yds")
                            m3.metric("Net", f"{net} cu.yds", delta_color="off")
                        
                        # Tab 3: Flood
                        with tab3:
                            st.write("🌊 **Low Point Analysis (Blue = Risk)**")
                            st.plotly_chart(visualize_mesh(mesh, "Blues_r"), use_container_width=True)

                        with open(t_obj, "rb") as f:
                            st.download_button("📥 Download OBJ", f, "site_model.obj")
                            
                    except Exception as e: st.error(f"Build Failed: {e}")