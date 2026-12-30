"""Flask backend for the Face Recognition Attendance System."""

import json
import os
import sqlite3
import time
import urllib.request
from datetime import datetime

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from PIL import Image
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
CORS(app)

DB_PATH = "users.db"
DATASET_DIR = "dataset"
CASCADE_FILE = "haarcascade_frontalface_default.xml"
CASCADE_URL = (
    "https://raw.githubusercontent.com/opencv/opencv/master/"
    "data/haarcascades/haarcascade_frontalface_default.xml"
)
TRAINER_FILE = "trainer.yml"
LABELS_FILE = "labels.json"


def get_db_connection():
    """Return a new SQLite database connection."""
    return sqlite3.connect(DB_PATH)


def init_db():
    """Initialize required SQLite database tables."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                roll_no TEXT,
                department TEXT,
                course TEXT,
                year TEXT,
                semester TEXT,
                division TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                name TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL
            )
            """
        )
        conn.commit()


def ensure_cascade_file():
    """Ensure the Haar Cascade XML file exists locally, downloading it if needed."""
    if not os.path.exists(CASCADE_FILE):
        urllib.request.urlretrieve(CASCADE_URL, CASCADE_FILE)
    detector = cv2.CascadeClassifier(CASCADE_FILE)
    if detector.empty():
        raise RuntimeError("Failed to load Haar Cascade face detection model.")
    return detector


init_db()


# --- FRONTEND PAGE ROUTES ---
@app.route("/")
@app.route("/index.html")
def serve_login():
    """Serve the login (Get Started) page."""
    return render_template("index.html")


@app.route("/register.html")
def serve_register():
    """Serve the account registration page."""
    return render_template("register.html")


@app.route("/dashboard.html")
def serve_dashboard():
    """Serve the main system dashboard page."""
    return render_template("dashboard.html")


@app.route("/student_details.html")
def serve_student_details():
    """Serve the student management page."""
    return render_template("student_details.html")


@app.route("/attendance.html")
def serve_attendance():
    """Serve the daily attendance sheet page."""
    return render_template("attendance.html")


# --- AUTHENTICATION API ---
@app.route("/register", methods=["POST"])
def register():
    """Register a new user account with a hashed password."""
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"message": "Username and password are required."}), 400

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            conn.commit()
        return jsonify({"message": "Account created successfully!"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"message": "Username already exists."}), 400
    except Exception as exc:
        return jsonify({"message": f"Registration error: {exc}"}), 500


@app.route("/login", methods=["POST"])
def login():
    """Authenticate an existing user."""
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT password FROM users WHERE username = ?",
            (username,),
        )
        result = cursor.fetchone()

    if result and check_password_hash(result[0], password):
        return jsonify({"message": "Login successful!"}), 200
    return jsonify({"message": "Invalid username or password!"}), 401


# --- STUDENT MANAGEMENT API ---
@app.route("/add_student", methods=["POST"])
def add_student():
    """Add a new student record to the database."""
    data = request.get_json() or {}
    student_id = (data.get("student_id") or "").strip()
    name = (data.get("name") or "").strip()

    if not student_id or not name:
        return jsonify({"message": "Student ID and Name are required."}), 400

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO students (
                    student_id, name, roll_no, department,
                    course, year, semester, division
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    student_id,
                    name,
                    (data.get("roll_no") or "").strip(),
                    data.get("department"),
                    data.get("course"),
                    data.get("year"),
                    data.get("semester"),
                    (data.get("division") or "").strip(),
                ),
            )
            conn.commit()
        return jsonify({"message": "Student record saved successfully!"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"message": "Error: Student ID already exists!"}), 400
    except Exception as exc:
        return jsonify({"message": f"Database error: {exc}"}), 500


@app.route("/get_students", methods=["GET"])
def get_students():
    """Fetch all students for display in the table."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name, division FROM students")
        rows = cursor.fetchall()

    students = [{"name": row[0], "division": row[1]} for row in rows]
    return jsonify(students), 200


# --- FACE RECOGNITION & ATTENDANCE API ---
@app.route("/take_photo", methods=["POST"])
def take_photo():
    """Capture 50 grayscale face samples for a student using the webcam."""
    data = request.get_json() or {}
    student_id = (data.get("student_id") or "").strip()
    name = (data.get("name") or "").strip()

    if not student_id or not name:
        return jsonify({"message": "Please fill in Student ID and Name first!"}), 400

    os.makedirs(DATASET_DIR, exist_ok=True)
    cam = None

    try:
        face_detector = ensure_cascade_file()
        cam = cv2.VideoCapture(0)
        time.sleep(2)

        count = 0
        while True:
            ret, img = cam.read()
            if not ret:
                continue

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_detector.detectMultiScale(gray, 1.3, 5)

            for x, y, w, h in faces:
                cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 2)
                count += 1
                file_path = os.path.join(
                    DATASET_DIR, f"{name}_{student_id}_{count}.jpg"
                )
                cv2.imwrite(file_path, gray[y : y + h, x : x + w])

            cv2.imshow("Taking Photo Samples", img)
            if (cv2.waitKey(100) & 0xFF == 27) or count >= 50:
                break

        return jsonify({"message": f"50 face samples saved for {name}!"}), 200
    except Exception as exc:
        return jsonify({"message": f"Camera error: {exc}"}), 500
    finally:
        if cam is not None:
            cam.release()
        cv2.destroyAllWindows()


@app.route("/train_data", methods=["GET"])
def train_data():
    """Train the LBPH face recognition model using collected face samples."""
    if not os.path.exists(DATASET_DIR) or not os.listdir(DATASET_DIR):
        return (
            jsonify(
                {"message": "No photos found! Please capture photo samples first."}
            ),
            400,
        )

    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        detector = ensure_cascade_file()

        face_samples = []
        ids = []
        label_map = {}
        current_id = 1
        student_id_to_int = {}

        image_paths = [
            os.path.join(DATASET_DIR, filename)
            for filename in os.listdir(DATASET_DIR)
            if filename.lower().endswith(".jpg")
        ]

        for image_path in image_paths:
            img_numpy = np.array(Image.open(image_path).convert("L"), "uint8")
            parts = os.path.basename(image_path).split("_")
            if len(parts) < 3:
                continue

            name, student_id = parts[0], parts[1]

            if student_id not in student_id_to_int:
                student_id_to_int[student_id] = current_id
                label_map[current_id] = {"name": name, "student_id": student_id}
                current_id += 1

            int_id = student_id_to_int[student_id]
            for x, y, w, h in detector.detectMultiScale(img_numpy):
                face_samples.append(img_numpy[y : y + h, x : x + w])
                ids.append(int_id)

        if not face_samples:
            return (
                jsonify({"message": "No valid faces detected in the dataset."}),
                400,
            )

        recognizer.train(face_samples, np.array(ids))
        recognizer.write(TRAINER_FILE)

        with open(LABELS_FILE, "w", encoding="utf-8") as file:
            json.dump(label_map, file, indent=2)

        return jsonify({"message": "AI model trained successfully!"}), 200
    except Exception as exc:
        return jsonify({"message": f"Training error: {exc}"}), 500


@app.route("/recognize_face", methods=["GET"])
def recognize_face():
    """Recognize a student via webcam and automatically mark daily attendance."""
    if not os.path.exists(TRAINER_FILE) or not os.path.exists(LABELS_FILE):
        return jsonify({"message": "Please train the data first!"}), 400

    cam = None
    recognized_student = None
    start_time = None

    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(TRAINER_FILE)

        with open(LABELS_FILE, "r", encoding="utf-8") as file:
            label_map = json.load(file)

        detector = ensure_cascade_file()
        cam = cv2.VideoCapture(0)
        time.sleep(2)

        while True:
            ret, img = cam.read()
            if not ret:
                continue

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            for x, y, w, h in detector.detectMultiScale(gray, 1.3, 5):
                cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
                predicted_id, confidence = recognizer.predict(
                    gray[y : y + h, x : x + w]
                )

                if confidence < 75:
                    user = label_map.get(str(predicted_id))
                    if user:
                        label_text = f"{user['name']} ({100 - round(confidence)}%)"
                        cv2.putText(
                            img,
                            label_text,
                            (x + 5, y - 5),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
                            (255, 255, 255),
                            2,
                        )
                        if not recognized_student:
                            recognized_student = user
                            start_time = time.time()
                else:
                    cv2.putText(
                        img,
                        "Unknown",
                        (x + 5, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 0, 255),
                        2,
                    )

            cv2.imshow("Face Recognition", img)

            if recognized_student and (time.time() - start_time > 3.0):
                break
            if cv2.waitKey(1) & 0xFF == 27:
                break
    except Exception as exc:
        return jsonify({"message": f"Recognition error: {exc}"}), 500
    finally:
        if cam is not None:
            cam.release()
        cv2.destroyAllWindows()

    if not recognized_student:
        return jsonify({"message": "Face not recognized. Please try again."}), 400

    student_id = recognized_student["student_id"]
    name = recognized_student["name"]
    now = datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M:%S")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM attendance WHERE student_id = ? AND date = ?",
            (student_id, current_date),
        )
        if cursor.fetchone():
            return (
                jsonify(
                    {"message": f"Attendance already marked for {name} today!"}
                ),
                200,
            )

        cursor.execute(
            """
            INSERT INTO attendance (student_id, name, date, time)
            VALUES (?, ?, ?, ?)
            """,
            (student_id, name, current_date, current_time),
        )
        conn.commit()

    return (
        jsonify(
            {
                "message": (
                    f"Face recognized! Attendance marked for {name} "
                    f"at {current_time}."
                )
            }
        ),
        200,
    )


@app.route("/get_attendance", methods=["POST"])
def get_attendance():
    """Fetch today's attendance sheet filtered by course and section."""
    data = request.get_json() or {}
    course = data.get("course")
    division = (data.get("division") or "").strip()
    today = datetime.now().strftime("%Y-%m-%d")

    query = """
        SELECT s.name, s.roll_no, s.division, a.time
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE s.course = ? AND s.division = ? AND a.date = ?
    """

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (course, division, today))
        records = cursor.fetchall()

    attendance_list = [
        {
            "name": row[0],
            "roll_no": row[1],
            "division": row[2],
            "time": row[3],
        }
        for row in records
    ]
    return jsonify(attendance_list), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
