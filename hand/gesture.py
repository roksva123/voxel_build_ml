import math
import config

class GestureRecognizer:
    @staticmethod
    def calculate_distance(p1, p2):
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

    @staticmethod
    def is_pinch(lm_list):
        """Thumb tip (4) and Index tip (8) close together."""
        dist = GestureRecognizer.calculate_distance(lm_list[4], lm_list[8])
        return dist < config.PINCH_THRESHOLD

    @staticmethod
    def is_fist(lm_list):
        """Fingertips (8,12,16,20) below PIP joints (6,10,14,18) relative to wrist."""
        # Simplified: Check if fingertips are close to palm center (approx landmark 0 or 9)
        # Or check if tip is lower than pip (y coordinate check depends on orientation)
        
        # Robust method: Check distance of tips to wrist vs PIP to wrist
        wrist = lm_list[0]
        fingers_folded = 0
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        
        for tip, pip in zip(tips, pips):
            dist_tip = GestureRecognizer.calculate_distance(lm_list[tip], wrist)
            dist_pip = GestureRecognizer.calculate_distance(lm_list[pip], wrist)
            if dist_tip < dist_pip:
                fingers_folded += 1
        
        return fingers_folded >= 3 # At least 3 fingers folded (excluding thumb)

    @staticmethod
    def is_open_palm(lm_list):
        """All fingers extended."""
        wrist = lm_list[0]
        fingers_extended = 0
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        
        for tip, pip in zip(tips, pips):
            dist_tip = GestureRecognizer.calculate_distance(lm_list[tip], wrist)
            dist_pip = GestureRecognizer.calculate_distance(lm_list[pip], wrist)
            if dist_tip > dist_pip:
                fingers_extended += 1
        
        return fingers_extended == 4 # 4 fingers extended

    @staticmethod
    def is_peace_sign(lm_list):
        """Index and Middle extended, others folded."""
        wrist = lm_list[0]
        
        # Index & Middle extended
        idx_ext = GestureRecognizer.calculate_distance(lm_list[8], wrist) > GestureRecognizer.calculate_distance(lm_list[6], wrist)
        mid_ext = GestureRecognizer.calculate_distance(lm_list[12], wrist) > GestureRecognizer.calculate_distance(lm_list[10], wrist)
        
        # Ring & Pinky folded
        ring_fold = GestureRecognizer.calculate_distance(lm_list[16], wrist) < GestureRecognizer.calculate_distance(lm_list[14], wrist)
        pinky_fold = GestureRecognizer.calculate_distance(lm_list[20], wrist) < GestureRecognizer.calculate_distance(lm_list[18], wrist)
        
        return idx_ext and mid_ext and ring_fold and pinky_fold

    @staticmethod
    def get_palm_size(lm_list):
        """Distance between wrist (0) and Middle MCP (9)."""
        return GestureRecognizer.calculate_distance(lm_list[0], lm_list[9])
