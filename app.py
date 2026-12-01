"""
Human Movement Tracking
Tracks a person's body pose from a webcam using MediaPipe Pose and OpenCV.

Run:
    python app.py
Press:
    q - quit
    s - save a screenshot
"""

import time
from collections import deque
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np


WINDOW_NAME = "Human Movement Tracking"
TRAIL_LENGTH = 120


def main():
    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise RuntimeError(
            "Could not open the webcam. Check that a camera is connected "
            "and that this app has camera permission."
        )

    trail = deque(maxlen=TRAIL_LENGTH)
    previous_center = None
    total_movement = 0.0
    previous_time = time.time()

    # Complexity 1 provides a useful balance between speed and accuracy.
    with mp_pose.Pose(
        static_image_mode=False,
        model_complexity=1,
        smooth_landmarks=True,
        enable_segmentation=False,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    ) as pose:
        try:
            while True:
                ok, frame = camera.read()
                if not ok:
                    print("Unable to read a frame from the webcam.")
                    break

                frame = cv2.flip(frame, 1)
                height, width = frame.shape[:2]
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                rgb_frame.flags.writeable = False
                result = pose.process(rgb_frame)
                rgb_frame.flags.writeable = True

                if result.pose_landmarks:
                    landmarks = result.pose_landmarks
                    mp_drawing.draw_landmarks(
                        frame,
                        landmarks,
                        mp_pose.POSE_CONNECTIONS,
                        landmark_drawing_spec=mp_drawing.DrawingSpec(
                            color=(80, 220, 100), thickness=2, circle_radius=2
                        ),
                        connection_drawing_spec=mp_drawing.DrawingSpec(
                            color=(255, 180, 50), thickness=2
                        ),
                    )

                    # Track the midpoint between the left and right hips.
                    left_hip = landmarks.landmark[mp_pose.PoseLandmark.LEFT_HIP]
                    right_hip = landmarks.landmark[mp_pose.PoseLandmark.RIGHT_HIP]

                    if left_hip.visibility > 0.5 and right_hip.visibility > 0.5:
                        center = (
                            int((left_hip.x + right_hip.x) * 0.5 * width),
                            int((left_hip.y + right_hip.y) * 0.5 * height),
                        )

                        if previous_center is not None:
                            step = float(np.linalg.norm(
                                np.array(center, dtype=float)
                                - np.array(previous_center, dtype=float)
                            ))
                            total_movement += step

                        previous_center = center
                        trail.append(center)

                        for index in range(1, len(trail)):
                            cv2.line(
                                frame, trail[index - 1], trail[index],
                                (0, 255, 255), 2
                            )
                        cv2.circle(frame, center, 7, (0, 0, 255), -1)
                        cv2.putText(
                            frame, "Tracked body center",
                            (center[0] + 10, center[1] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2
                        )
                else:
                    previous_center = None

                now = time.time()
                fps = 1.0 / max(now - previous_time, 1e-6)
                previous_time = now

                cv2.rectangle(frame, (10, 10), (310, 105), (25, 25, 25), -1)
                cv2.putText(
                    frame, f"Movement: {total_movement:.0f} px",
                    (22, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                    (255, 255, 255), 2
                )
                cv2.putText(
                    frame, f"FPS: {fps:.1f}",
                    (22, 72), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (180, 230, 255), 2
                )
                cv2.putText(
                    frame, "Q: quit | S: screenshot",
                    (22, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.42,
                    (200, 200, 200), 1
                )

                cv2.imshow(WINDOW_NAME, frame)
                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break
                if key == ord("s"):
                    filename = Path(f"movement_tracking_{int(time.time())}.jpg")
                    if cv2.imwrite(str(filename), frame):
                        print(f"Screenshot saved: {filename.resolve()}")

        finally:
            camera.release()
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
