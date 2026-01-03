
import cv2
import numpy as np
import os

# Create outputs directory
os.makedirs("outputs", exist_ok=True)

# Test Image 1: Large white crack (should trigger HIGH risk)
img1 = np.zeros((480, 640, 3), dtype=np.uint8)
cv2.rectangle(img1, (100, 100), (500, 350), (255, 255, 255), -1)
cv2.imwrite("outputs/test_large_crack.png", img1)
print("✅ Created test_large_crack.png (should be HIGH risk)")

# Test Image 2: Medium crack
img2 = np.zeros((480, 640, 3), dtype=np.uint8)
cv2.rectangle(img2, (200, 200), (350, 280), (255, 255, 255), -1)
cv2.imwrite("outputs/test_medium_crack.png", img2)
print("✅ Created test_medium_crack.png (should be MEDIUM risk)")

# Test Image 3: Small crack
img3 = np.zeros((480, 640, 3), dtype=np.uint8)
cv2.rectangle(img3, (250, 250), (290, 270), (255, 255, 255), -1)
cv2.imwrite("outputs/test_small_crack.png", img3)
print("✅ Created test_small_crack.png (should be LOW risk)")

# Test Image 4: No crack (black image)
img4 = np.zeros((480, 640, 3), dtype=np.uint8)
cv2.imwrite("outputs/test_no_crack.png", img4)
print("✅ Created test_no_crack.png (should detect NO crack)")
