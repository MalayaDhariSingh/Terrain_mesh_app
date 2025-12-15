import numpy as np
import json
import cv2
import trimesh
from scipy.interpolate import griddata
from scipy.spatial import Delaunay

class TerrainBuilder:
    def __init__(self):
        pass

    def generate_mesh(self, mask_path, points_json_path, output_obj="data/output/terrain.obj", interpolation='linear'):
        """
        Generates a 3D mesh from sparse elevation points.
        interpolation: 'linear' (Safe/Pointy) or 'cubic' (Smooth/Curvy)
        """
        # 1. Load Data
        mask = cv2.imread(mask_path, cv2.IMREAD_GRAYSCALE)
        
        with open(points_json_path, 'r') as f:
            points_data = json.load(f)

        known_x = []
        known_y = []
        known_z = []

        for p in points_data:
            known_x.append(p['center'][0])
            known_y.append(p['center'][1])
            known_z.append(p['value'])

        if not known_z:
            raise ValueError("No elevation points found!")

        # 2. Create Grid (Downscaled for speed)
        scale = 0.5 
        h, w = mask.shape
        small_h, small_w = int(h * scale), int(w * scale)
        
        grid_x, grid_y = np.meshgrid(
            np.arange(0, w, 1/scale), 
            np.arange(0, h, 1/scale)
        )
        grid_x = grid_x[:small_h, :small_w]
        grid_y = grid_y[:small_h, :small_w]

        # 3. INTERPOLATION
        print(f"Interpolating using {interpolation} method...")
        
        try:
            z_grid = griddata(
                (known_x, known_y), 
                known_z, 
                (grid_x, grid_y), 
                method=interpolation, 
                fill_value=np.mean(known_z) # Fill edges with average
            )
        except Exception:
            print("Complex interpolation failed, falling back to 'nearest'")
            z_grid = griddata(
                (known_x, known_y), 
                known_z, 
                (grid_x, grid_y), 
                method='nearest'
            )

        # Handle NaNs (Linear sometimes leaves holes)
        z_grid = np.nan_to_num(z_grid, nan=np.mean(known_z))

        # 4. Build Mesh
        vertices = np.column_stack((
            grid_x.flatten(), 
            grid_y.flatten(), 
            z_grid.flatten()
        ))
        
        tri = Delaunay(vertices[:, :2]) 
        faces = tri.simplices

        mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
        
        # Only smooth if cubic (aesthetic choice)
        if interpolation == 'cubic':
            trimesh.smoothing.filter_laplacian(mesh, iterations=1)

        mesh.export(output_obj)
        return mesh

    def calculate_cut_fill(self, mesh, target_height, map_width_ft):
        """
        Calculates Cut and Fill volumes based on a target grade.
        Returns: Cut (cu. yards), Fill (cu. yards), Net (cu. yards)
        """
        # 1. Get all Z values (heights)
        z_values = mesh.vertices[:, 2]
        
        # 2. Calculate Real-World Scale
        # We assume the mesh X-axis range equals the user's map width
        if len(mesh.bounds) < 2: return 0,0,0
            
        min_x, max_x = mesh.bounds[0][0], mesh.bounds[1][0]
        mesh_width_units = max_x - min_x
        
        if mesh_width_units == 0: return 0,0,0

        # Scale factor: How many feet is one mesh unit?
        scale_factor = map_width_ft / mesh_width_units
        
        # 3. Calculate Cell Area in square feet
        min_y, max_y = mesh.bounds[0][1], mesh.bounds[1][1]
        mesh_height_units = max_y - min_y
        
        real_area_sq_ft = (mesh_width_units * scale_factor) * (mesh_height_units * scale_factor)
        area_per_vertex = real_area_sq_ft / len(z_values)
        
        # 4. Dirt Math
        # Difference between current ground and target
        diffs = z_values - target_height
        
        # CUT: Ground is higher than target (Positive diff)
        cut_vol_ft3 = np.sum(diffs[diffs > 0]) * area_per_vertex
        
        # FILL: Ground is lower than target (Negative diff)
        fill_vol_ft3 = np.abs(np.sum(diffs[diffs < 0])) * area_per_vertex
        
        # Convert Cubic Feet to Cubic Yards (1 yard = 27 feet)
        cut_cy = cut_vol_ft3 / 27.0
        fill_cy = fill_vol_ft3 / 27.0
        
        return round(cut_cy, 2), round(fill_cy, 2), round(cut_cy - fill_cy, 2)