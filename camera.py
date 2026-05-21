"""
Module caméra universel.
- Sur PC Windows       : utilise OpenCV (cv2.VideoCapture)
- Sur Raspberry Pi 4   : utilise Picamera2 (AI Camera IMX500)

Pour activer le mode Raspberry Pi, mettre USE_PICAMERA = True dans config.py
"""
import cv2
import numpy as np
from config import CAMERA_INDEX, USE_PICAMERA

_picam = None
_opencv_cam = None


def init_camera():
    """Initialise la caméra selon la plateforme."""
    global _picam, _opencv_cam
    if USE_PICAMERA:
        from picamera2 import Picamera2
        _picam = Picamera2()
        config = _picam.create_preview_configuration(
            main={"size": (1280, 720), "format": "RGB888"}
        )
        _picam.configure(config)
        _picam.start()
        print("[Camera] Picamera2 (IMX500) initialisee")
    else:
        _opencv_cam = cv2.VideoCapture(CAMERA_INDEX)
        print("[Camera] OpenCV VideoCapture initialisee")


def read_frame():
    """
    Lit une frame depuis la caméra.
    Retourne (success: bool, frame: np.ndarray BGR)
    """
    if USE_PICAMERA:
        if _picam is None:
            return False, None
        frame_rgb = _picam.capture_array()
        # Picamera2 retourne RGB, OpenCV attend BGR
        frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
        return True, frame_bgr
    else:
        if _opencv_cam is None:
            return False, None
        return _opencv_cam.read()


def release_camera():
    """Libère les ressources caméra."""
    global _picam, _opencv_cam
    if USE_PICAMERA and _picam:
        _picam.stop()
        _picam = None
    elif _opencv_cam:
        _opencv_cam.release()
        _opencv_cam = None


def gen_frames_mjpeg():
    """
    Générateur de frames MJPEG pour le stream Flask /video.
    """
    init_camera()
    try:
        while True:
            success, frame = read_frame()
            if not success:
                break
            _, buffer = cv2.imencode('.jpg', frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
    finally:
        release_camera()