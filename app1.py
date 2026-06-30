import os
import threading
import time
import cv2
import pyautogui
from datetime import datetime
from flask import Flask, jsonify, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from ultralytics import YOLO
from flask_socketio import SocketIO   # ✅ ADDED

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
socketio = SocketIO(app)   # ✅ ADDED

# -----------------------------------
# Ensure scre folder exists
# -----------------------------------
if not os.path.exists('scre'):
    os.makedirs('scre')

# -----------------------------------
# Load YOLO Model
# -----------------------------------
model = YOLO("best.pt")

running = False
warning_triggered = False   # ✅ ADDED
screenshot_count = {"educational": 0, "non-educational": 0}

# -----------------------------------
# Models
# -----------------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)

class Screenshots(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    detected_objects = db.Column(db.String(255), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# -----------------------------------
# Email Function (same as yours)
# -----------------------------------
def send_email(counts):

    sender_email = "amolpatil250499@gmail.com"
    receiver_email = "rudraamolpatil@gmail.com"
    app_password = "xchh lxno piuc ugah"  # 🔥 Paste your 16-char app password here

    subject = "🚨 NON EDUCATIONAL CONTENT ALERT"
    body = f"""
WARNING TRIGGERED!

Educational Count: {counts['educational']}
Non-Educational Count: {counts['non-educational']}

Monitoring System Alert.
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, app_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
        print("✅ Email Sent Successfully")
    except Exception as e:
        print("❌ Email Error:", e)

# -----------------------------------
# SCREENSHOT FUNCTION
# -----------------------------------
def capture_screenshots():

    global running, screenshot_count, warning_triggered

    screenshot_count = {"educational": 0, "non-educational": 0}
    warning_triggered = False

    while running:

        filename = f"scre/screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)

        results = model.predict(source=filename, conf=0.45, save=False)

        for result in results:
            for box in result.boxes:

                clsID = int(box.cls[0])
                class_list = ["educational", "non-educational"]
                object_name = class_list[clsID]

                screenshot_count[object_name] += 1

                print("Detected:", object_name)
                print("Count:", screenshot_count)

                # 🚨 ONLY NON-EDUCATIONAL ALERT
                if object_name == "non-educational" and screenshot_count["non-educational"] > 3 and not warning_triggered:

                    warning_triggered = True
                    running = False

                    print("🚨 NON EDUCATIONAL ALERT TRIGGERED")

                    # 🔊 PLAY SIREN (BACKEND)
                    try:
                        playsound("static/sounds/siren.mp3")
                    except Exception as e:
                        print("Sound Error:", e)

                    # SEND POPUP
                    socketio.emit("show_warning", {
                        "class_name": "Non-Educational",
                        "count": screenshot_count["non-educational"]
                    })

                    # SEND EMAIL
                    send_email(screenshot_count)

                    return

        time.sleep(15)

    print("Monitoring stopped.")
        
# Routes (Same as yours)
# -----------------------------------
@app.route("/start", methods=["POST"])
def start_monitoring():
    global running
    if not running:
        running = True
        thread = threading.Thread(target=capture_screenshots)
        thread.start()
    return jsonify({"status": "Monitoring Started"})

@app.route("/stop", methods=["POST"])
def stop_monitoring():
    global running
    running = False
    return jsonify({"status": "Monitoring Stopped"})





@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            flash('Login successful!', 'success')
            session['user_id'] = user.id
            return redirect(url_for('userhome'))
        else:
            flash('Login failed. Check your email and password.', 'danger')
    return render_template('login.html')

@app.route('/register/', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password == confirm_password:
            hashed_password = generate_password_hash(password)
            new_user = User(username=username, email=email, password=hashed_password)
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! You can now log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Passwords do not match.', 'danger')

    return render_template('register.html')

@app.route('/logout/')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))




@app.route("/test")
def test():
    return render_template("test1.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/userhome")
def userhome():
    return render_template("userhome.html")



import cv2
import numpy as np
import pyttsx3
import os
import datetime as dt
import matplotlib.pyplot as plt
from EAR_calculator import *
from imutils import face_utils
from imutils.video import VideoStream
import imutils
import dlib
import time
import argparse
from playsound import playsound
import os
import numpy as np
import pandas as pd
import pyttsx3
from matplotlib import style



@app.route("/hello", methods=['GET', 'POST'])
def index():
    style.use('fivethirtyeight')

    def assure_path_exists(path):
        dir = os.path.dirname(path)
        if not os.path.exists(dir):
            os.makedirs(dir)

    engine = pyttsx3.init()

    ear_list = []
    total_ear = []
    mar_list = []
    total_mar = []
    ts = []
    total_ts = []

    ap = argparse.ArgumentParser()
    ap.add_argument("-p", "--shape_predictor", required=True, help="path to dlib's facial landmark predictor")
    ap.add_argument("-r", "--picamera", type=int, default=-1, help="whether raspberry pi camera shall be used or not")
    args = vars(ap.parse_args())

    EAR_THRESHOLD = 0.3
    CONSECUTIVE_FRAMES = 20
    MAR_THRESHOLD = 14

    BLINK_COUNT = 0
    FRAME_COUNT = 0

    detector = dlib.get_frontal_face_detector()

    args["shape_predictor"] = "shape_predictor_68_face_landmarks.dat"
    predictor = dlib.shape_predictor(args["shape_predictor"])

    (lstart, lend) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
    (rstart, rend) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]
    (mstart, mend) = face_utils.FACIAL_LANDMARKS_IDXS["mouth"]

    print("[INFO] Loading Camera.....")
    vs = VideoStream(usePiCamera=args["picamera"] > 0).start()
    time.sleep(2)

    count_sleep = 0
    count_yawn = 0

    yolo_weights_path = "yolov3.weights"
    yolo_config_path = "yolov3.cfg"

    try:
        net = cv2.dnn.readNet(yolo_weights_path, yolo_config_path)
        layer_names = net.getLayerNames()
        unconnected_layers = net.getUnconnectedOutLayers()
        output_layers = [layer_names[i - 1] for i in unconnected_layers]
    except cv2.error as e:
        print("Error loading YOLO network:", e)

    classes = []
    with open("coco.names", "r") as f:
        classes = [line.strip() for line in f.readlines()]
    colors = np.random.uniform(0, 255, size=(len(classes), 3))

    warning_count = 0

    while True:
        frame = vs.read()
        cv2.putText(frame, "PRESS 'q' TO EXIT", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 3)
        frame = imutils.resize(frame, width=500)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rects = detector(frame, 1)

        for (i, rect) in enumerate(rects):
            shape = predictor(gray, rect)
            shape = face_utils.shape_to_np(shape)

            (x, y, w, h) = face_utils.rect_to_bb(rect)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, "Student", (x - 10, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            leftEye = shape[lstart:lend]
            rightEye = shape[rstart:rend]
            mouth = shape[mstart:mend]

            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)
            EAR = (leftEAR + rightEAR) / 2.0
            ear_list.append(EAR)

            ts.append(dt.datetime.now().strftime('%H:%M:%S.%f'))
            leftEyeHull = cv2.convexHull(leftEye)
            rightEyeHull = cv2.convexHull(rightEye)
            cv2.drawContours(frame, [leftEyeHull], -1, (0, 255, 0), 1)
            cv2.drawContours(frame, [rightEyeHull], -1, (0, 255, 0), 1)
            cv2.drawContours(frame, [mouth], -1, (0, 255, 0), 1)

            MAR = mouth_aspect_ratio(mouth)
            mar_list.append(MAR / 10)

            height, width, channels = frame.shape
            blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
            net.setInput(blob)
            outs = net.forward(output_layers)

            class_ids = []
            confidences = []
            boxes = []
            for out in outs:
                for detection in out:
                    scores = detection[5:]
                    class_id = np.argmax(scores)
                    confidence = scores[class_id]
                    if confidence > 0.5:
                        center_x = int(detection[0] * width)
                        center_y = int(detection[1] * height)
                        w = int(detection[2] * width)
                        h = int(detection[3] * height)
                        x = int(center_x - w / 2)
                        y = int(center_y - h / 2)
                        boxes.append([x, y, w, h])
                        confidences.append(float(confidence))
                        class_ids.append(class_id)

            indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
            font = cv2.FONT_HERSHEY_SIMPLEX
            for i in range(len(boxes)):
                if i in indexes:
                    x, y, w, h = boxes[i]
                    label = str(classes[class_ids[i]])
                    color = colors[i]
                    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                    cv2.putText(frame, label, (x, y + 30), font, 1, color, 3)

            if EAR < EAR_THRESHOLD:
                FRAME_COUNT += 1

                cv2.drawContours(frame, [leftEyeHull], -1, (0, 0, 255), 1)
                cv2.drawContours(frame, [rightEyeHull], -1, (0, 0, 255), 1)

                if FRAME_COUNT >= CONSECUTIVE_FRAMES:
                    count_sleep += 1
                    cv2.imwrite("dataset/frame_sleep%d.jpg" % count_sleep, frame)
                    engine.say("warning Alert!")
                    engine.runAndWait()
                    cv2.putText(frame, "warning ALERT!", (270, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    if warning_count >= 3:
                        cv2.destroyAllWindows()
                        vs.stop()
                        return redirect(url_for('userhome'))
                    else:
                        warning_count += 1
            else:
                if FRAME_COUNT >= CONSECUTIVE_FRAMES:
                    playsound('sound files/alarm.mp3')
                    engine.say("Warning!")
                    engine.runAndWait()
                FRAME_COUNT = 0

            if MAR > MAR_THRESHOLD:
                count_yawn += 1
                cv2.drawContours(frame, [mouth], -1, (0, 0, 255), 1)
                cv2.putText(frame, "slpping ALERT!", (270, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                cv2.imwrite("dataset/frame_yawn%d.jpg" % count_yawn, frame)
                
                playsound('sound files/alarm.mp3')
                playsound('sound files/alarm.mp3')
                engine.say("speaking Alert!")
                engine.runAndWait()
                if warning_count >= 3:
                    cv2.destroyAllWindows()
                    vs.stop()
                    return redirect(url_for('home'))
                else:
                    warning_count += 1

        for i in ear_list:
            total_ear.append(i)
        for i in mar_list:
            total_mar.append(i)
        for i in ts:
            total_ts.append(i)

        cv2.imshow("Output", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break

    a = total_ear
    b = total_mar
    c = total_ts

    df = pd.DataFrame({"EAR": a, "MAR": b, "TIME": c})
    df.to_csv("op_webcam.csv", index=False)
    df = pd.read_csv("op_webcam.csv")

    cv2.destroyAllWindows()
    vs.stop()

    return redirect(url_for('userhome'))








# ----------------------------
# Run
# ----------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    socketio.run(app, debug=True)
