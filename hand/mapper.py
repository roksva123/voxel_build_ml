import config
import numpy as np

class CoordinateMapper:
    @staticmethod
    def map_hand_to_grid(x_norm, y_norm, palm_size):
        """
        Map normalized screen coordinates (0-1) to Voxel Grid coordinates.
        """
        # X Mapping: Screen X (0-1) -> Grid X (0-31)
        # Flip X because webcam is mirrored usually
        grid_x = int((1.0 - x_norm) * config.GRID_SIZE)
        
        # Y Mapping: Screen Y (0-1) -> Grid Y (31-0) (Invert because screen Y is down)
        grid_y = int((1.0 - y_norm) * config.GRID_SIZE)
        
        # Z Mapping: Based on palm size
        # Larger palm = Closer = Smaller Z (Front)
        # Smaller palm = Farther = Larger Z (Back)
        
        # Normalize palm size deviation from reference
        z_factor = (config.PALM_SIZE_REF - palm_size) * 100 # Scale factor
        
        # Base Z is middle
        base_z = config.GRID_SIZE / 2
        grid_z = int(base_z + z_factor)
        
        # Clamp values
        grid_x = max(0, min(config.GRID_SIZE - 1, grid_x))
        grid_y = max(0, min(config.GRID_SIZE - 1, grid_y))
        grid_z = max(0, min(config.GRID_SIZE - 1, grid_z))
        
        return grid_x, grid_y, grid_z
