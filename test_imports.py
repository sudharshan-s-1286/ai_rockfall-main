
try:
    import numpy
    print(f"✅ numpy version: {numpy.__version__}")
except ImportError:
    print("❌ numpy not found")

try:
    import pandas
    print(f"✅ pandas version: {pandas.__version__}")
except ImportError:
    print("❌ pandas not found")

try:
    import cv2
    print(f"✅ opencv-python version: {cv2.__version__}")
except ImportError:
    print("❌ opencv-python not found")

try:
    from ultralytics import YOLO
    print("✅ ultralytics found")
except ImportError as e:
    print(f"❌ ultralytics error: {e}")

try:
    import tensorflow as tf
    print(f"✅ tensorflow version: {tf.__version__}")
except ImportError as e:
    print(f"❌ tensorflow error: {e}")
