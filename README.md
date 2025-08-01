# Attendance Tracker with Face Recognition

## Description
A desktop GUI-based smart attendance system using Python, OpenCV, face recognition, and SQLite. The system uses the webcam to identify known faces and automatically marks attendance with timestamps.

## Features
- Live face detection and recognition
- SQLite-based storage
- GUI built with Tkinter
- CSV export
- Threaded camera to keep GUI responsive

## How to Run
1. Install dependencies:
```bash
pip install opencv-python face_recognition numpy
```

2. Place known face images (JPG/PNG) in the `known_faces/` folder.

3. Run the application:
```bash
python main.py
```

4. Press 'q' to quit webcam.

## Folder Structure
- known_faces/: contains labeled face images (name.jpg)

## Author
Aparna Chamoli
