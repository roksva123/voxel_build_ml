import math
import config

class Camera3D:
    def __init__(self):
        self.yaw = -45.0
        self.pitch = 30.0
        self.distance = 40.0
        self.target = [config.GRID_SIZE / 2, config.GRID_SIZE / 2, config.GRID_SIZE / 2]
        
        # Smoothing variables
        self.target_yaw = self.yaw
        self.target_pitch = self.pitch
        self.target_distance = self.distance

    def rotate(self, delta_yaw: float, delta_pitch: float):
        self.target_yaw += delta_yaw * config.ROTATE_SPEED
        self.target_pitch += delta_pitch * config.ROTATE_SPEED
        
        # Clamp pitch
        self.target_pitch = max(-89.0, min(89.0, self.target_pitch))

    def zoom(self, factor: float):
        """Factor > 0 zoom in, < 0 zoom out"""
        self.target_distance -= factor * config.ZOOM_SPEED * 10
        self.target_distance = max(config.CAMERA_DISTANCE_MIN, 
                                   min(config.CAMERA_DISTANCE_MAX, self.target_distance))

    def reset(self):
        self.target_yaw = -45.0
        self.target_pitch = 30.0
        self.target_distance = 40.0

    def update(self):
        """Apply smoothing (Linear Interpolation)"""
        lerp = config.LERP_FACTOR
        self.yaw += (self.target_yaw - self.yaw) * lerp
        self.pitch += (self.target_pitch - self.pitch) * lerp
        self.distance += (self.target_distance - self.distance) * lerp

    def get_position(self):
        """Convert Spherical to Cartesian"""
        rad_yaw = math.radians(self.yaw)
        rad_pitch = math.radians(self.pitch)
        
        x = self.target[0] + self.distance * math.cos(rad_pitch) * math.sin(rad_yaw)
        y = self.target[1] + self.distance * math.sin(rad_pitch)
        z = self.target[2] + self.distance * math.cos(rad_pitch) * math.cos(rad_yaw)
        
        # OpenGL Y is up usually, but here we map Y to height
        # Adjust coordinate system if necessary based on Renderer
        return (x, y, z)
