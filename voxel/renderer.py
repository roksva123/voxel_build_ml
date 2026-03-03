from OpenGL.GL import *
from OpenGL.GLU import *
import pygame
import config

class VoxelRenderer:
    def __init__(self, display_size):
        self.display_size = display_size
        self.display_list = None
        
        # Init OpenGL
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_CULL_FACE)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        
        # Light position
        glLightfv(GL_LIGHT0, GL_POSITION,  (100, 100, 100, 1.0))
        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.2, 0.2, 0.2, 1.0))
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.8, 0.8, 0.8, 1.0))

    def resize(self, width, height):
        glViewport(0, 0, width, height)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, (width / height), 0.1, 500.0)
        glMatrixMode(GL_MODELVIEW)

    def update_mesh(self, voxel_world):
        """Regenerate display list if world changed."""
        if self.display_list:
            glDeleteLists(self.display_list, 1)
        
        self.display_list = glGenLists(1)
        glNewList(self.display_list, GL_COMPILE)
        
        glBegin(GL_QUADS)
        voxels = voxel_world.get_occupied_voxels()
        
        # Simple cube geometry
        # Centered at 0,0,0 to 1,1,1
        offsets = [
            (0,0,0), (1,0,0), (1,1,0), (0,1,0), # Front
            (0,0,1), (1,0,1), (1,1,1), (0,1,1)  # Back
        ]
        faces = [
            (0,1,2,3), (5,4,7,6), # Front, Back
            (4,0,3,7), (1,5,6,2), # Left, Right
            (3,2,6,7), (4,5,1,0)  # Top, Bottom
        ]
        normals = [
            (0,0,-1), (0,0,1),
            (-1,0,0), (1,0,0),
            (0,1,0), (0,-1,0)
        ]

        for x, y, z, color in voxels:
            glColor3ub(*color)
            for i, face in enumerate(faces):
                glNormal3f(*normals[i])
                for vert_idx in face:
                    vx, vy, vz = offsets[vert_idx]
                    glVertex3f(x + vx, y + vy, z + vz)
        
        glEnd()
        glEndList()
        voxel_world.modified = False

    def draw(self, camera, voxel_world, ghost_voxel=None):
        # Hanya clear depth buffer, bukan color buffer, agar background kamera tetap terlihat
        glClear(GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Camera LookAt
        cam_pos = camera.get_position()
        gluLookAt(cam_pos[0], cam_pos[1], cam_pos[2],
                  camera.target[0], camera.target[1], camera.target[2],
                  0, 1, 0)

        # Draw Grid Box (Wireframe)
        glDisable(GL_LIGHTING)
        glColor3f(0.3, 0.3, 0.3)
        sz = config.GRID_SIZE
        glBegin(GL_LINES)
        # Simple bounding box
        points = [(0,0,0), (sz,0,0), (sz,sz,0), (0,sz,0),
                  (0,0,sz), (sz,0,sz), (sz,sz,sz), (0,sz,sz)]
        edges = [(0,1),(1,2),(2,3),(3,0), (4,5),(5,6),(6,7),(7,4),
                 (0,4),(1,5),(2,6),(3,7)]
        for e in edges:
            glVertex3f(*points[e[0]])
            glVertex3f(*points[e[1]])
        glEnd()
        glEnable(GL_LIGHTING)

        # Draw Voxels
        if voxel_world.modified:
            self.update_mesh(voxel_world)
        if self.display_list:
            glCallList(self.display_list)

        # Draw Ghost Voxel (Preview)
        if ghost_voxel:
            gx, gy, gz, gcolor = ghost_voxel
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4ub(gcolor[0], gcolor[1], gcolor[2], 128)
            
            glPushMatrix()
            glTranslatef(gx, gy, gz)
            glScalef(1.05, 1.05, 1.05) # Slightly larger
            
            # Draw a simple cube for ghost
            # (Reusing immediate mode for single ghost is fine)
            glBegin(GL_QUADS)
            # ... (Simplified cube drawing for ghost, omitting for brevity, 
            # usually same as above but without loop)
            # Just drawing a wireframe cube for ghost is cleaner
            glEnd()
            
            glDisable(GL_LIGHTING)
            glColor3ub(*gcolor)
            glLineWidth(2.0)
            glBegin(GL_LINES)
            
            # Define offsets for ghost voxel (unit cube)
            offsets = [
                (0,0,0), (1,0,0), (1,1,0), (0,1,0), # Front
                (0,0,1), (1,0,1), (1,1,1), (0,1,1)  # Back
            ]
            
            for e in edges:
                # Local coords 0..1
                p1 = offsets[e[0]]
                p2 = offsets[e[1]]
                glVertex3f(*p1)
                glVertex3f(*p2)
            glEnd()
            glLineWidth(1.0)
            glEnable(GL_LIGHTING)
            
            glPopMatrix()
            glDisable(GL_BLEND)
