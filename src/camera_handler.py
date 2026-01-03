
import cv2
import os

class CameraHandler:
    def __init__(self):
        self.cap = None
        self.device_index = 0
        self.is_active = False  # Camera state: OFF by default

    def find_camera(self):
        """Attempts to find an available camera index. optimization: Checks 0 and 1 with DSHOW first."""
        # Fast path for index 0 (Autodetect or DirectShow)
        for index in [0, 1]:
            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    self.device_index = index
                    cap.release()
                    return True
                cap.release()
        
        # Fallback scan
        for index in range(2, 5):
            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    self.device_index = index
                    cap.release()
                    return True
                cap.release()
        return False

    def start_camera(self):
        """Start the camera stream."""
        if self.is_active:
            return {"success": True, "message": "Camera already active"}
        
        if not self.find_camera():
            return {"success": False, "error": "No camera device found"}
        
        self.cap = cv2.VideoCapture(self.device_index, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            return {"success": False, "error": "Failed to open camera"}
        
        self.is_active = True
        print(f"📹 Camera ON (device index: {self.device_index})")
        return {"success": True, "message": f"Camera started on device {self.device_index}"}

    def stop_camera(self):
        """Stop the camera stream and release hardware."""
        if not self.is_active:
            return {"success": True, "message": "Camera already inactive"}
        
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        
        self.is_active = False
        print("📹 Camera OFF - Hardware released")
        return {"success": True, "message": "Camera stopped and released"}

    def get_status(self):
        """Get current camera status."""
        return {
            "active": self.is_active,
            "device_index": self.device_index if self.is_active else None
        }

    def read_frame(self):
        """
        Reads a raw frame from the camera.
        Returns: (frame_bytes, frame_array) or (None, None)
        """
        if not self.is_active or self.cap is None or not self.cap.isOpened():
            return None
            
        ret, frame = self.cap.read()
        if not ret:
            return None
        return frame

    def capture_frame(self, output_path="outputs/camera_capture.png"):
        """
        Captures a single frame from the laptop camera and saves it.
        """
        if not self.is_active:
            return None, "Error: Camera is not active. Please turn on the camera first."
        
        if self.cap is None:
            return None, "Error: Camera not initialized."
        
        if not self.cap.isOpened():
            return None, f"Error: Could not open camera at index {self.device_index}."

        # Clear buffer to get the freshest frame
        for _ in range(5):
            self.cap.read()
            
        ret, frame = self.cap.read()
        if not ret:
            return None, "Error: Could not read frame from camera."

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cv2.imwrite(output_path, frame)
        
        return output_path, None

    def release(self):
        """Release camera resources."""
        if self.cap:
            self.cap.release()
            self.cap = None
        self.is_active = False

camera = CameraHandler()
