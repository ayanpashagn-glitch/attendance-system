# import argparse
# import cv2

# from attendance import AttendanceSystem
# from face_engine import FaceEngine


# def main():
#     parser = argparse.ArgumentParser(description="OpenCV face-recognition attendance")
#     parser.add_argument("--camera", default="0", help="Camera index, e.g. 0 or 1")
#     parser.add_argument("--threshold", type=float, default=50.0, help="LBPH distance threshold; lower is stricter")
#     args = parser.parse_args()

#     source = int(args.camera) if str(args.camera).isdigit() else args.camera
#     cam = cv2.VideoCapture(source)
#     if not cam.isOpened():
#         raise RuntimeError(f"Could not open camera: {args.camera}")

#     attendance = AttendanceSystem("attendance.csv")
#     engine = FaceEngine("images", "models/lbph.yml")

#     print("Attendance camera started. Press Q to quit.")
#     while True:
#         ok, frame = cam.read()
#         if not ok:
#             break
#         frame = engine.process(frame, attendance.mark_present, args.threshold)
#         cv2.putText(frame, f"Present today: {len(attendance.attendance_set)}", (10, 30),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
#         cv2.imshow("Attendance System - Q to quit", frame)
#         if cv2.waitKey(1) & 0xFF == ord("q"):
#             break

#     cam.release()
#     cv2.destroyAllWindows()


# if __name__ == "__main__":
#     main()

import argparse
import os
from datetime import datetime

import cv2

from attendance import AttendanceSystem
from face_engine import FaceEngine


def create_session_file():
    """
    Create a completely new attendance file for every
    time the attendance system is started.
    """

    os.makedirs("attendance", exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    return os.path.join(
        "attendance",
        f"attendance_{timestamp}.csv"
    )


def main():

    parser = argparse.ArgumentParser(
        description="OpenCV face-recognition attendance"
    )

    parser.add_argument(
        "--camera",
        default="0",
        help="Camera index, e.g. 0 or 1"
    )

    parser.add_argument(
        "--threshold",
        type=float,
        default=50.0,
        help="LBPH distance threshold; lower is stricter"
    )

    args = parser.parse_args()

    source = (
        int(args.camera)
        if str(args.camera).isdigit()
        else args.camera
    )

    # --------------------------------------------------
    # Create NEW attendance file for THIS session
    # --------------------------------------------------

    log_path = create_session_file()

    print()
    print("======================================")
    print("       ATTENDANCE SESSION STARTED")
    print("======================================")
    print(f"Attendance file: {log_path}")
    print(f"Camera: {args.camera}")
    print(f"Threshold: {args.threshold}")
    print("======================================")
    print()

    # --------------------------------------------------
    # Open camera
    # --------------------------------------------------

    cam = cv2.VideoCapture(source)

    if not cam.isOpened():
        raise RuntimeError(
            f"Could not open camera: {args.camera}"
        )

    # --------------------------------------------------
    # Attendance system
    # --------------------------------------------------

    attendance = AttendanceSystem(log_path)

    # --------------------------------------------------
    # Face recognition engine
    # --------------------------------------------------

    engine = FaceEngine(
        "images",
        "models/lbph.yml"
    )

    print("Attendance camera started.")
    print("Press Q to quit.")
    print()

    # --------------------------------------------------
    # Camera loop
    # --------------------------------------------------

    while True:

        ok, frame = cam.read()

        if not ok:
            print("Could not read camera frame.")
            break

        frame = engine.process(
            frame,
            attendance.mark_present,
            args.threshold
        )

        # --------------------------------------------------
        # Display current session count
        # --------------------------------------------------

        cv2.putText(
            frame,
            f"Present this session: "
            f"{len(attendance.attendance_set)}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow(
            "Attendance System - Q to quit",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    cam.release()
    cv2.destroyAllWindows()

    print()
    print("======================================")
    print("       ATTENDANCE SESSION FINISHED")
    print("======================================")
    print(
        f"Present: "
        f"{len(attendance.attendance_set)}"
    )
    print(
        f"Saved to: {log_path}"
    )
    print("======================================")


if __name__ == "__main__":
    main()