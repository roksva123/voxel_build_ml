import cv2
import config

class UIOverlay:
    def __init__(self):
        self.font = cv2.FONT_HERSHEY_SIMPLEX

    def draw_status(self, frame, mode, gesture_name, pos, color_name, fps):
        # Background bar
        h, w, _ = frame.shape
        cv2.rectangle(frame, (0, h-60), (w, h), (0, 0, 0), -1)
        
        # Text info
        text_top = f"MODE: {mode} | GESTURE: {gesture_name} | FPS: {int(fps)}"
        text_bot = f"POS: {pos} | COLOR: {color_name}"
        
        cv2.putText(frame, text_top, (10, h-35), self.font, 0.6, (255, 255, 255), 1)
        cv2.putText(frame, text_bot, (10, h-10), self.font, 0.6, config.COLORS.get(color_name, (255,255,255)), 1)

    def draw_hand_info(self, frame, hand_type, action, is_active):
        """Draw label near hand."""
        # This would require passing hand centroid, simplified here to fixed positions
        color = (0, 255, 0) if is_active else (0, 255, 255)
        
        if hand_type == "Left":
            pos = (10, 30)
            align = "L-CAM: "
        else:
            pos = (config.FRAME_WIDTH - 200, 30)
            align = "R-VOXEL: "
            
        cv2.putText(frame, align + action, pos, self.font, 0.7, color, 2)

    def draw_pointer(self, frame, x_norm, y_norm, is_pinching):
        """Draw crosshair on webcam feed representing mapped position."""
        x = int((1.0 - x_norm) * config.FRAME_WIDTH) # Flip X
        y = int(y_norm * config.FRAME_HEIGHT)
        
        color = (0, 0, 255) if is_pinching else (255, 255, 0)
        size = 10
        
        cv2.line(frame, (x - size, y), (x + size, y), color, 2)
        cv2.line(frame, (x, y - size), (x, y + size), color, 2)
        
        if is_pinching:
            cv2.circle(frame, (x, y), size + 5, color, 2)