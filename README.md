# Human Movement Tracking

A real-time webcam application that detects human body pose landmarks and tracks
the movement of the midpoint between the person's hips. It displays a pose
skeleton, a movement trail, an approximate accumulated movement distance in
pixels, and the current frame rate.

## Features

- Real-time human pose detection using MediaPipe Pose
- Body landmark and skeleton visualization
- Hip-midpoint tracking with a movement trail
- Approximate accumulated movement in pixels
- FPS display
- Screenshot capture

## Project files

```text
human_movement_tracking/
├── app.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.9–3.11 recommended
- A webcam
- Windows, macOS, or Linux
- Permission for Python to access the webcam

## Setup

Open a terminal in this project folder.

Create and activate a virtual environment (recommended):

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

The webcam window will show the detected pose and movement information.

## Controls

- `q` — quit the application
- `s` — save the current frame as a JPG screenshot in the project folder

## How movement is measured

The app finds the midpoint of the left and right hip landmarks in each frame.
It adds the pixel distance between consecutive detected midpoint positions.
The displayed value is therefore an approximate **image-space movement
indicator**, not a real-world distance in metres. It can vary with camera
position, zoom, perspective, and the person's distance from the camera.

If the person is not detected, the tracking trail pauses until the pose is
detected again.

## Troubleshooting

- **Camera does not open:** close other apps using the webcam, check camera
  permissions, or change `cv2.VideoCapture(0)` to another camera index such
  as `1`.
- **Slow performance:** close other camera-intensive applications. You can
  change `model_complexity=1` to `model_complexity=0` in `app.py`.
- **Installation issues:** use a supported Python version (3.9–3.11 is
  recommended) and install packages inside a virtual environment.

## Privacy

Video is processed locally by the application. This project does not record
or upload video. A still image is saved only when you press `s`.
