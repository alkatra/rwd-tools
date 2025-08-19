import pyrealsense2 as rs
import numpy as np
import cv2
from flask import Flask, Response

# Initialize Flask web server
app = Flask(__name__)

# Configure RealSense pipeline
pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
pipeline.start(config)

def generate_frames():
    """Generator function to capture frames and yield them as JPEGs."""
    while True:
        # Wait for a new frame
        frames = pipeline.wait_for_frames()
        color_frame = frames.get_color_frame()
        if not color_frame:
            continue

        # Convert RealSense frame to a NumPy array (OpenCV format)
        color_image = np.asanyarray(color_frame.get_data())

        # Encode the frame as a JPEG image
        (flag, encodedImage) = cv2.imencode(".jpg", color_image)
        if not flag:
            continue

        # Yield the output frame in the byte format
        yield(b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + 
              bytearray(encodedImage) + b'\r\n')

@app.route("/")
def video_feed():
    """Route to the video streaming generator function."""
    return Response(generate_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

if __name__ == '__main__':
    # Start the web server
    # Use host='0.0.0.0' to make it accessible on your network
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True, use_reloader=False)
