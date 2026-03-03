# Window & Display
WINDOW_TITLE = "Voxel Builder 3D - Hand Gesture Control"
FRAME_WIDTH = 640   # Lebar webcam feed
FRAME_HEIGHT = 480  # Tinggi webcam feed
WINDOW_WIDTH = FRAME_WIDTH  # Ukuran window sama dengan kamera
WINDOW_HEIGHT = FRAME_HEIGHT # Ukuran window sama dengan kamera
FPS_TARGET = 30

# Voxel Grid
GRID_SIZE = 32
VOXEL_UNIT = 1.0

# Camera Control (Left Hand)
SMOOTH_WINDOW = 5
DEAD_ZONE = 20      # Pixel threshold
ROTATE_SPEED = 1.5
ZOOM_SPEED = 0.5
LERP_FACTOR = 0.1
CAMERA_DISTANCE_MIN = 2.0
CAMERA_DISTANCE_MAX = 60.0

# Hand Interaction (Right Hand)
PINCH_THRESHOLD = 0.05  # Normalized distance
DEPTH_MIN = 0
DEPTH_MAX = GRID_SIZE - 1
PALM_SIZE_REF = 0.15    # Referensi ukuran telapak tangan (normalized) untuk depth Z

# Colors (R, G, B)
COLORS = {
    "white": (255, 255, 255),
    "red": (220, 60, 60),
    "green": (60, 180, 60),
    "blue": (60, 100, 220),
    "yellow": (220, 200, 60),
    "gray": (120, 120, 120),
}

COLOR_ORDER = ["red", "green", "blue", "yellow", "white", "gray"]

# System
# ID Kamera: 0 (Default/Laptop), 1 (External/DroidCam)
# Atau URL stream: "http://192.168.1.x:8080/video" (IP Webcam)
WEBCAM_ID = 0
EXPORT_DIR = "exports"