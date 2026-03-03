import numpy as np
import os
from typing import List, Tuple
import config

class VoxelWorld:
    def __init__(self):
        # Grid: X, Y, Z, Channels (R, G, B, Occupied)
        # Occupied: 0 = Empty, 1 = Filled
        self.grid_size = config.GRID_SIZE
        self.grid = np.zeros((self.grid_size, self.grid_size, self.grid_size, 4), dtype=np.uint8)
        self.modified = True  # Flag untuk update renderer

    def place_voxel(self, x: int, y: int, z: int, color: Tuple[int, int, int]):
        """Menempatkan voxel pada koordinat tertentu."""
        if self._is_valid(x, y, z):
            # Cek jika sudah ada voxel dengan warna sama, skip update
            current = self.grid[x, y, z]
            if current[3] == 1 and np.array_equal(current[:3], color):
                return
            
            self.grid[x, y, z] = [*color, 1]
            self.modified = True

    def remove_voxel(self, x: int, y: int, z: int):
        """Menghapus voxel pada koordinat tertentu."""
        if self._is_valid(x, y, z):
            if self.grid[x, y, z, 3] == 1:
                self.grid[x, y, z] = [0, 0, 0, 0]
                self.modified = True

    def clear_all(self):
        """Menghapus semua voxel."""
        self.grid.fill(0)
        self.modified = True

    def _is_valid(self, x: int, y: int, z: int) -> bool:
        return 0 <= x < self.grid_size and \
               0 <= y < self.grid_size and \
               0 <= z < self.grid_size

    def get_occupied_voxels(self) -> List[Tuple[int, int, int, Tuple[int, int, int]]]:
        """Mengembalikan list voxel yang aktif untuk rendering/export."""
        # Menggunakan numpy where untuk performa
        indices = np.argwhere(self.grid[:, :, :, 3] == 1)
        voxels = []
        for x, y, z in indices:
            color = tuple(self.grid[x, y, z, :3])
            voxels.append((x, y, z, color))
        return voxels

    def export_npy(self, filename: str):
        os.makedirs(config.EXPORT_DIR, exist_ok=True)
        path = os.path.join(config.EXPORT_DIR, filename)
        np.save(path, self.grid)
        print(f"Saved to {path}")

    def export_obj(self, filename: str):
        """Export sederhana ke format Wavefront OBJ."""
        os.makedirs(config.EXPORT_DIR, exist_ok=True)
        path = os.path.join(config.EXPORT_DIR, filename)
        
        voxels = self.get_occupied_voxels()
        vertices = []
        faces = []
        
        # Definisi kubus unit sederhana
        cube_verts = [
            (0,0,0), (1,0,0), (1,1,0), (0,1,0), # Front
            (0,0,1), (1,0,1), (1,1,1), (0,1,1)  # Back
        ]
        # (Implementasi full OBJ export akan sangat panjang, 
        # ini placeholder fungsionalitas dasar)
        with open(path, 'w') as f:
            f.write(f"# Voxel Builder Export - {len(voxels)} voxels\n")
            for x, y, z, c in voxels:
                # Tulis sebagai point cloud untuk simplisitas di snippet ini
                f.write(f"v {x} {y} {z} {c[0]/255} {c[1]/255} {c[2]/255}\n")
        print(f"Exported OBJ (Point Cloud) to {path}")
