import cv2
import numpy as np
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class FaceDetector:
    def __init__(self):
        # Use OpenCV's Haar cascade for face detection as fallback
        try:
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            logger.info("OpenCV face detector initialized")
        except Exception as e:
            logger.error(f"Face detector initialization failed: {e}")
            self.face_cascade = None
    
    def detect_faces_in_frame(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in a single frame using OpenCV Haar cascades
        Returns list of bounding boxes as (x, y, width, height)
        """
        try:
            if self.face_cascade is None:
                return []
            
            # Convert to grayscale for detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces_rect = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            # Convert to list of tuples
            faces = [(x, y, w, h) for (x, y, w, h) in faces_rect]
            
            return faces
        except Exception as e:
            logger.error(f"Face detection error: {e}")
            return []
    
    def get_largest_face(self, faces: List[Tuple[int, int, int, int]]) -> Optional[Tuple[int, int, int, int]]:
        """Get the largest face from detected faces"""
        if not faces:
            return None
        
        largest_face = max(faces, key=lambda x: x[2] * x[3])  # width * height
        return largest_face
    
    def crop_face(self, frame: np.ndarray, face_bbox: Tuple[int, int, int, int], 
                  target_size: Tuple[int, int] = (96, 96)) -> Optional[np.ndarray]:
        """
        Crop and resize face from frame
        Returns face image resized to target_size
        """
        try:
            x, y, w, h = face_bbox
            
            # Add padding around face
            padding = 20
            x = max(0, x - padding)
            y = max(0, y - padding)
            w = min(frame.shape[1] - x, w + 2 * padding)
            h = min(frame.shape[0] - y, h + 2 * padding)
            
            # Crop face
            face_crop = frame[y:y+h, x:x+w]
            
            if face_crop.size == 0:
                return None
            
            # Resize to target size
            face_resized = cv2.resize(face_crop, target_size)
            return face_resized
            
        except Exception as e:
            logger.error(f"Face cropping error: {e}")
            return None
    
    def process_video_faces(self, video_path: str, max_frames: int = None) -> List[np.ndarray]:
        """
        Process all frames in video and extract faces
        Returns list of face images
        """
        try:
            cap = cv2.VideoCapture(video_path)
            faces = []
            frame_count = 0
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                if max_frames and frame_count >= max_frames:
                    break
                
                # Detect faces in frame
                detected_faces = self.detect_faces_in_frame(frame)
                
                if detected_faces:
                    # Get largest face
                    largest_face = self.get_largest_face(detected_faces)
                    
                    # Crop and resize face
                    face_crop = self.crop_face(frame, largest_face)
                    
                    if face_crop is not None:
                        faces.append(face_crop)
                
                frame_count += 1
                
                # Log progress every 100 frames
                if frame_count % 100 == 0:
                    logger.info(f"Processed {frame_count} frames, found {len(faces)} faces")
            
            cap.release()
            logger.info(f"Face processing complete: {len(faces)} faces extracted from {frame_count} frames")
            return faces
            
        except Exception as e:
            logger.error(f"Video face processing error: {e}")
            return []
    
    def __del__(self):
        # No cleanup needed for OpenCV Haar cascades
        pass