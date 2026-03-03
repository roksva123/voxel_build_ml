import pygame
from pygame.locals import *
import cv2
import numpy as np
import sys
import time
from OpenGL.GL import *
from OpenGL.GLU import *

import config
from voxel.world import VoxelWorld
from voxel.renderer import VoxelRenderer
from camera.controller import Camera3D
from hand.tracker import HandTracker
from hand.gesture import GestureRecognizer
from hand.mapper import CoordinateMapper
from ui.overlay import UIOverlay

def main():
    # 1. Init Pygame & OpenGL
    pygame.init()
    pygame.display.set_caption(config.WINDOW_TITLE)
    display = (config.FRAME_WIDTH, config.FRAME_HEIGHT) # Ubah ukuran window agar sesuai dengan kamera
    
    # OPENGL | DOUBLEBUF | RESIZABLE
    screen = pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    
    # Init Background Texture
    bg_texture = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, bg_texture)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    # 2. Init Subsystems
    voxel_world = VoxelWorld()
    renderer = VoxelRenderer(display)
    camera = Camera3D()
    tracker = HandTracker()
    ui = UIOverlay()
    
    # Webcam
    cap = cv2.VideoCapture(config.WEBCAM_ID)
    if not cap.isOpened():
        print(f"\nError: Tidak bisa membuka kamera dengan ID/URL: {config.WEBCAM_ID}")
        print("Pastikan kamera terhubung atau URL IP Webcam benar.\n")
        sys.exit(1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

    # State
    clock = pygame.time.Clock()
    running = True
    current_color_idx = 0
    
    # Camera Control State
    last_palm_center = None
    
    while running:
        dt = clock.tick(config.FPS_TARGET)
        fps = clock.get_fps()
        
        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q: running = False
                if event.key == pygame.K_r: camera.reset()
                if event.key == pygame.K_c: voxel_world.clear_all()
                if event.key == pygame.K_s: voxel_world.export_obj("output.obj")
                if event.key == pygame.K_SPACE: pygame.image.save(screen, "screenshot.png")
                # Color shortcuts
                if pygame.K_1 <= event.key <= pygame.K_6:
                    current_color_idx = (event.key - pygame.K_1) % len(config.COLOR_ORDER)

        # --- Vision Processing ---
        ret, frame = cap.read()
        if not ret:
            continue
            
        # Flip frame for mirror effect in UI, but keep original for processing if needed
        # MediaPipe works best on RGB.
        # We will draw on 'frame' (BGR) then convert to texture.
        
        # The new process method returns the annotated frame and the data
        frame, hands_data = tracker.process(frame)

        # Logic Variables
        left_hand = None
        right_hand = None
        
        for hand in hands_data:
            if hand["type"] == "Left": left_hand = hand
            if hand["type"] == "Right": right_hand = hand

        # --- LEFT HAND: CAMERA ---
        cam_action = "IDLE"
        if left_hand:
            lm = left_hand["lm_list"]
            palm_center = lm[9] # Middle MCP as center approx
            
            # Convert to pixel coords for smoothing logic
            cx, cy = int(palm_center[0] * config.FRAME_WIDTH), int(palm_center[1] * config.FRAME_HEIGHT)
            
            if GestureRecognizer.is_open_palm(lm):
                camera.reset()
                cam_action = "RESET"
                last_palm_center = None
            elif GestureRecognizer.is_pinch(lm):
                # Zoom
                dist = GestureRecognizer.calculate_distance(lm[4], lm[8])
                # Simple zoom logic: pinch tight = zoom in? 
                # Spec says: Pinch Left -> Zoom In, Open Wide -> Zoom Out.
                # Let's use pinch distance relative to a threshold
                if dist < 0.03: 
                    camera.zoom(1.0) # Zoom In
                    cam_action = "ZOOM IN"
                else:
                    camera.zoom(-1.0) # Zoom Out
                    cam_action = "ZOOM OUT"
            else:
                # Rotate
                if last_palm_center:
                    dx = cx - last_palm_center[0]
                    dy = cy - last_palm_center[1]
                    
                    if abs(dx) > config.DEAD_ZONE or abs(dy) > config.DEAD_ZONE:
                        # Invert X for natural rotation feeling
                        camera.rotate(-dx * 0.2, dy * 0.2)
                        cam_action = "ROTATING"
                
                last_palm_center = (cx, cy)
        else:
            last_palm_center = None

        camera.update()

        # --- RIGHT HAND: VOXEL ---
        voxel_action = "IDLE"
        ghost_pos = None
        current_color_name = config.COLOR_ORDER[current_color_idx]
        current_rgb = config.COLORS[current_color_name]

        if right_hand:
            lm = right_hand["lm_list"]
            
            # Mapping
            idx_tip = lm[8]
            palm_size = GestureRecognizer.get_palm_size(lm)
            
            gx, gy, gz = CoordinateMapper.map_hand_to_grid(idx_tip[0], idx_tip[1], palm_size)
            ghost_pos = (gx, gy, gz, current_rgb)
            
            # Gestures
            if GestureRecognizer.is_fist(lm):
                voxel_world.remove_voxel(gx, gy, gz)
                voxel_action = "DELETE"
            elif GestureRecognizer.is_peace_sign(lm):
                # Debounce color change could be added here
                # For now, just show status
                voxel_action = "COLOR CHANGE (Use Keys 1-6)" 
                # Auto cycle slow? Let's stick to keyboard for reliability or complex gesture logic
                # Spec says: Peace -> Change Color.
                # To prevent rapid cycling, we'd need a timer. 
                # Implementing simple frame counter for debounce:
                if int(time.time() * 2) % 2 == 0: # Change every 0.5s if held
                     current_color_idx = (current_color_idx + 1) % len(config.COLOR_ORDER)
            elif GestureRecognizer.is_pinch(lm):
                voxel_world.place_voxel(gx, gy, gz, current_rgb)
                voxel_action = "PLACING"
                ui.draw_pointer(frame, idx_tip[0], idx_tip[1], True)
            else:
                # Pointer Mode
                voxel_action = "POINTER"
                ui.draw_pointer(frame, idx_tip[0], idx_tip[1], False)

        ui.draw_status(frame, f"L:{cam_action} R:{voxel_action}", voxel_action, 
                       str(ghost_pos[:3]) if ghost_pos else "-", 
                       current_color_name, 
                       fps)
        
        if left_hand: ui.draw_hand_info(frame, "Left", cam_action, cam_action != "IDLE")
        if right_hand: ui.draw_hand_info(frame, "Right", voxel_action, voxel_action != "IDLE")

        # --- RENDER BACKGROUND (CAMERA FEED) ---
        # 1. Prepare Image Data
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_rgb = cv2.flip(frame_rgb, 1) # Mirror flip agar gerakan natural
        
        bg_h, bg_w, _ = frame_rgb.shape
        bg_data = frame_rgb.tobytes()
        
        # 2. Setup Ortho Projection
        glViewport(0, 0, config.FRAME_WIDTH, config.FRAME_HEIGHT)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, 1, 1, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        # 3. Draw Textured Quad (Fast & Compatible)
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, bg_texture)
        
        # Upload texture
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, bg_w, bg_h, 0, GL_RGB, GL_UNSIGNED_BYTE, bg_data)
        
        glColor3f(1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(0, 0)
        glTexCoord2f(1, 0); glVertex2f(1, 0)
        glTexCoord2f(1, 1); glVertex2f(1, 1)
        glTexCoord2f(0, 1); glVertex2f(0, 1)
        glEnd()
        
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        
        # Restore matrices
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()

        # --- RENDER 3D (FOREGROUND) ---
        renderer.resize(config.FRAME_WIDTH, config.FRAME_HEIGHT)
        renderer.draw(camera, voxel_world, ghost_pos)

        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
