from flask import Flask, Response, request
from datetime import datetime

app = Flask(__name__)
latest_frame = None  # holds the most recent uploaded frame

@app.route('/upload', methods=['POST'])
def upload():
    global latest_frame
    latest_frame = request.data  # store raw image bytes
    return "OK"

def mjpeg_stream():
    global latest_frame
    while True:
        if latest_frame:
            yield (b'--frame\r\n'
                   b'Content-Type: image/png\r\n\r\n' + latest_frame + b'\r\n')
        else:
            # wait until first frame arrives
            import time; time.sleep(0.1)

@app.route('/')
def index():
    return """
    <html>
    <head>
        <title>Live Stream</title>
        <style>
            body { margin:0; background:black; overflow:hidden; }
            img { width:100vw; height:100vh; object-fit:contain; display:block; }
        </style>
    </head>
    <body>
        <img src="/stream">
    </body>
    </html>
    """

@app.route('/stream')
def stream():
    return Response(mjpeg_stream(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, threaded=True)
