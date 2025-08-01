
import tkinter as tk
from tkinter import messagebox
import cv2
import face_recognition
import os
import numpy as np
import sqlite3
from datetime import datetime
import csv
import threading

# Database setup
conn = sqlite3.connect('attendance.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    date TEXT,
    time TEXT
)''')
conn.commit()
conn.close()

# Load known faces
def load_known_faces(path="known_faces"):
    known_encodings = []
    known_names = []
    for filename in os.listdir(path):
        if filename.endswith(".jpg") or filename.endswith(".png"):
            img = face_recognition.load_image_file(f"{path}/{filename}")
            encoding = face_recognition.face_encodings(img)
            if encoding:
                known_encodings.append(encoding[0])
                known_names.append(os.path.splitext(filename)[0])
    return known_encodings, known_names

def mark_attendance(name):
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    c.execute("SELECT * FROM attendance WHERE name=? AND date=?", (name, date))
    result = c.fetchone()
    if not result:
        c.execute("INSERT INTO attendance (name, date, time) VALUES (?, ?, ?)", (name, date, time))
        conn.commit()
    conn.close()

def export_to_csv():
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    c.execute("SELECT * FROM attendance")
    rows = c.fetchall()
    with open("attendance_report.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Name", "Date", "Time"])
        writer.writerows(rows)
    conn.close()
    messagebox.showinfo("Export", "Attendance exported to attendance_report.csv")

def recognize_faces():
    known_encodings, known_names = load_known_faces()
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        for face_encoding, face_location in zip(face_encodings, face_locations):
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            name = "Unknown"

            face_distances = face_recognition.face_distance(known_encodings, face_encoding)
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index]:
                name = known_names[best_match_index]
                mark_attendance(name)

            top, right, bottom, left = [v*4 for v in face_location]
            cv2.rectangle(frame, (left, top), (right, bottom), (0,255,0), 2)
            cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        cv2.imshow("Face Recognition Attendance", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

def run_face_recognition_thread():
    t = threading.Thread(target=recognize_faces)
    t.start()

# GUI Setup
root = tk.Tk()
root.title("Face Recognition Attendance")
root.geometry("400x300")

tk.Button(root, text="Start Attendance", command=run_face_recognition_thread, height=2, width=20).pack(pady=20)
tk.Button(root, text="Export to CSV", command=export_to_csv, height=2, width=20).pack(pady=10)
tk.Button(root, text="Exit", command=root.quit, height=2, width=20).pack(pady=10)

root.mainloop()
