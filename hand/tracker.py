import mediapipe as mp
import cv2
import config
import time
import os
import sys
import urllib.request

# New MediaPipe Tasks API imports
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class HandTracker:
    def __init__(self):
        model_path = 'hand_landmarker.task'
        if not os.path.exists(model_path):
            print(f"Model '{model_path}' not found. Downloading...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            try:
                urllib.request.urlretrieve(url, model_path)
                print("Download successful!")
            except Exception as e:
                print(f"\nCRITICAL ERROR: Could not download model automatically: {e}")
                print(f"Please manually download from: {url}")
                sys.exit(1)
            
        # Using the new MediaPipe Tasks API
        # The user must download 'hand_landmarker.task' and place it in the root folder.
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.7,
            min_tracking_confidence=0.5,
        )
        self.landmarker = vision.HandLandmarker.create_from_options(options)

    def _draw_landmarks(self, image, landmarks):
        h, w, _ = image.shape
        # Simple connections for visualization
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (0, 9), (9, 10), (10, 11), (11, 12),
            (0, 13), (13, 14), (14, 15), (15, 16),
            (0, 17), (17, 18), (18, 19), (19, 20)
        ]
        
        for start_idx, end_idx in connections:
            start = landmarks[start_idx]
            end = landmarks[end_idx]
            cv2.line(image, (int(start.x * w), int(start.y * h)), (int(end.x * w), int(end.y * h)), (224, 224, 224), 2)
            
        for lm in landmarks:
            cv2.circle(image, (int(lm.x * w), int(lm.y * h)), 4, (0, 255, 0), -1)

    def process(self, frame):
        """
        Process a video frame to detect hand landmarks.
        Returns an annotated frame and structured hand data.
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)

        # Timestamp is required for video mode
        timestamp_ms = int(time.time() * 1000)
        
        detection_result = self.landmarker.detect_for_video(mp_image, timestamp_ms)

        annotated_image = frame.copy()
        hands_data = []
        
        if detection_result.hand_landmarks:
            for idx, hand_landmarks in enumerate(detection_result.hand_landmarks):
                self._draw_landmarks(annotated_image, hand_landmarks)
                handedness = detection_result.handedness[idx][0].category_name
                hands_data.append({
                    "landmarks": hand_landmarks,
                    "type": handedness,
                    "lm_list": [(lm.x, lm.y, lm.z) for lm in hand_landmarks]
                })
                
        return annotated_image, hands_data
