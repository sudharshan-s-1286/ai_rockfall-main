
import numpy as np

def extract_features(box, severity_label, segmentation_results):
    """
    Extracts numerical features from the crack detection and segmentation results.
    Features:
    - Crack size (Area)
    - Crack density (Area / Bounding Box Area)
    - Orientation (Major Axis Angle - mocked for now)
    - Length / Width ratio
    """
    x1, y1, x2, y2 = box
    box_w = x2 - x1
    box_h = y2 - y1
    box_area = box_w * box_h
    
    crack_area = segmentation_results.get("area_px", 0)
    crack_length = segmentation_results.get("height_px", 0) # approximation
    crack_width = segmentation_results.get("width_px", 0) # approximation
    
    density = crack_area / box_area if box_area > 0 else 0
    aspect_ratio = crack_length / crack_width if crack_width > 0 else 0
    
    # Mocking orientation and density variation
    orientation = np.arctan2(crack_length, crack_width) * 180 / np.pi
    
    # Map severity label to numeric
    severity_map = {"Small": 1, "Medium": 2, "Large": 3, "Unknown": 0}
    severity_num = severity_map.get(severity_label, 0)
    
    features = {
        "crack_size": float(crack_area),
        "crack_density": float(density),
        "orientation": float(orientation),
        "length_width_ratio": float(aspect_ratio),
        "severity_score": float(severity_num)
    }
    
    return features
