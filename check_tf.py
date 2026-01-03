import os
print(f"CWD: {os.getcwd()}")
try:
    import tensorflow as tf
    print(f"TensorFlow Version: {tf.__version__}")
except ImportError as e:
    print(f"TensorFlow Import Error: {e}")

models_dir = os.path.join(os.getcwd(), 'models')
unet_path = os.path.join(models_dir, "unet_crack_segmentation.h5")
print(f"Checking U-Net Path: {unet_path}")
print(f"Exists? {os.path.exists(unet_path)}")
