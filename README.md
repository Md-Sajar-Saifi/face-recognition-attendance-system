# Face Recognition Attendance System

A web-based **Face Recognition Attendance System** built with **Python (Flask, OpenCV, SQLite)** and **HTML/CSS/JavaScript**. It allows administrators to register student details, capture face samples via webcam, train an LBPH face recognition model, automatically mark daily attendance through real-time face detection, and generate course- and section-wise attendance sheets.

---

## Features

- **User Authentication:** Secure account registration and login using hashed passwords (`Werkzeug`) stored in SQLite.
- **System Dashboard:** Clean 8-module interface for navigating Student Details, Face Recognition, Attendance, Train Data, and more.
- **Student Management:** Add and store student records (Department, Course, Year, Semester, Student ID, Name, Division, Roll No) and view registered students live.
- **Webcam Face Sample Capture:** Captures 50 grayscale face samples per student using OpenCV Haar Cascade detection (automatically downloads the model file if missing).
- **Model Training:** Trains a Local Binary Patterns Histograms (LBPH) face recognizer and saves the trained model (`trainer.yml`) and label mappings (`labels.json`).
- **Real-Time Face Recognition & Auto-Attendance:** Identifies students through the webcam, displays name and match percentage, and logs daily attendance while preventing duplicate entries on the same day.
- **Daily Attendance Sheet:** Filters and displays today's attendance by course and section with Roll No, Name, Section, and Time In.
- **One-Click Auto Setup:** Built-in launcher scripts automatically check/install Python 3, set up a virtual environment, install all dependencies, start the server, and open the browser.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3, Flask, Flask-CORS, Werkzeug |
| **Computer Vision / ML** | OpenCV (`opencv-contrib-python`), NumPy, Pillow |
| **Database** | SQLite (`sqlite3`) |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript (Fetch API), Font Awesome, Google Fonts (Poppins) |

---

## Project Structure

```text
face-recognition-attendance-system/
├── app.py                   # Flask backend server, SQLite setup & OpenCV API routes
├── run_windows.bat          # One-click auto installer & launcher for Windows
├── run_linux_mac.sh         # One-click auto installer & launcher for Linux / macOS
├── templates/
│   ├── index.html           # Login ("Get Started") page
│   ├── register.html        # Account registration page
│   ├── dashboard.html       # 8-module system dashboard
│   ├── student_details.html # Student registration & face sample capture page
│   └── attendance.html      # Course & section daily attendance sheet
├── requirements.txt         # Python dependencies
├── .gitignore               # Excludes database, face images, and generated model files
├── LICENSE                  # MIT License
└── README.md                # Project documentation
```

---

## Quick Start (One-Click Setup & Run)

Download the project (click the green **Code** button -> **Download ZIP**, then extract it), or clone it via Git:

```bash
git clone https://github.com/<your-username>/face-recognition-attendance-system.git
cd face-recognition-attendance-system
```

### For Windows Users
Simply **double-click `run_windows.bat`**.
- Automatically checks for Python 3 (installs it via `winget` or opens the official [Python Download Page](https://www.python.org/downloads/) if missing).
- Creates a virtual environment and installs all packages from `requirements.txt`.
- Starts the Flask server and opens `http://127.0.0.1:5000` in your browser automatically.

### For Ubuntu / Linux / macOS Users
Open a terminal inside the project folder and run:
```bash
bash run_linux_mac.sh
```
- Automatically checks/installs `python3`, `python3-pip`, and `python3-venv` if missing.
- Creates a virtual environment, installs all dependencies, launches the server, and opens `http://127.0.0.1:5000` in your browser.

---

## Manual Setup (Alternative)

If you prefer setting up manually:

1. Install [Python 3.8+](https://www.python.org/downloads/).
2. Create and activate a virtual environment:
   ```bash
   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python app.py
   ```
5. Open `http://127.0.0.1:5000` in your browser.

---

## Usage Workflow

1. **Register & Login:** Open `http://127.0.0.1:5000`, click **Register** to create an account, then sign in via **Get started**.
2. **Add Student Details:** From the Dashboard, open **Student Details**, fill in the student's course, division, roll number, ID, and name, then click **Save**.
3. **Capture Face Samples:** With the Student ID and Name filled in, click **Take Photo** and look at the webcam until 50 samples are captured.
4. **Train Model:** Return to the Dashboard and click **Train Data** to train the LBPH recognizer.
5. **Mark Attendance:** Click **Face Recognition** on the Dashboard. Once recognized, attendance is automatically recorded for today.
6. **View Attendance Sheet:** Click **Attendance**, select the Course, enter the Section/Division, and click **Generate Sheet**.

---

## Screenshots

> Add screenshots of your application inside a `screenshots/` folder and link them below:

- **Login Page:** `![Login Page](screenshots/login.png)`
- **System Dashboard:** `![Dashboard](screenshots/dashboard.png)`
- **Student Details:** `![Student Details](screenshots/student_details.png)`
- **Daily Attendance Sheet:** `![Attendance Sheet](screenshots/attendance.png)`

---

## Privacy & Security Note

Personal face samples (`dataset/`), local SQLite records (`users.db`), and generated model files (`trainer.yml`, `labels.json`) are intentionally excluded via `.gitignore` so sensitive student data is never pushed to GitHub.

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
