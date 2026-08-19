import os
import re
from collections import Counter, deque

import cv2
import numpy as np


class FaceEngine:
    def __init__(
        self,
        images_dir="images",
        model_path="models/lbph.yml",
        history_size=8,
        required_votes=5,
    ):
        self.images_dir = images_dir
        self.model_path = model_path

        # Recognition stability settings
        self.history_size = history_size
        self.required_votes = required_votes

        # Stores recent recognized names
        self.recent_predictions = deque(maxlen=history_size)

        # Known people
        self.label_to_name = {}
        self.name_to_label = {}

        # OpenCV LBPH recognizer
        if not hasattr(cv2, "face"):
            raise RuntimeError(
                "OpenCV face module is missing. "
                "Install opencv-contrib-python."
            )

        self.recognizer = cv2.face.LBPHFaceRecognizer_create(
            radius=1,
            neighbors=8,
            grid_x=8,
            grid_y=8,
        )

        # Haar detector
        cascade_path = os.path.join(
            cv2.data.haarcascades,
            "haarcascade_frontalface_default.xml",
        )

        self.detector = cv2.CascadeClassifier(cascade_path)

        if self.detector.empty():
            raise RuntimeError(
                f"Could not load Haar face detector:\n{cascade_path}"
            )

        self._train()

    # ---------------------------------------------------------
    # Convert filename into a person name
    # ---------------------------------------------------------
    def _person_name(self, filename):
        """
        Examples:

        Ayan.jpg       -> Ayan
        Ayan_1.jpg     -> Ayan
        Ayan_2.jpg     -> Ayan
        Veda_1.jpg     -> Veda
        Veda_2.jpg     -> Veda

        This allows multiple training images per person.
        """

        name = os.path.splitext(filename)[0]

        # Remove common numbering patterns:
        # _1, _2, _10
        name = re.sub(r"[_\-\s]\d+$", "", name)

        # Convert underscores to spaces
        name = name.replace("_", " ").strip()

        return name

    # ---------------------------------------------------------
    # Train LBPH
    # ---------------------------------------------------------
    def _train(self):

        if not os.path.isdir(self.images_dir):
            raise RuntimeError(
                f"Images directory not found: {self.images_dir}"
            )

        training_faces = []
        training_labels = []

        person_names = {}

        next_label = 0

        image_files = sorted(
            [
                f
                for f in os.listdir(self.images_dir)
                if f.lower().endswith(
                    (".jpg", ".jpeg", ".png", ".bmp")
                )
            ]
        )

        if not image_files:
            raise RuntimeError(
                f"No training images found in '{self.images_dir}'."
            )

        for filename in image_files:

            path = os.path.join(self.images_dir, filename)

            image = cv2.imread(path)

            if image is None:
                print(f"[WARNING] Could not read: {filename}")
                continue

            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            faces = self.detector.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(80, 80),
            )

            if len(faces) == 0:
                print(f"[WARNING] No face found in: {filename}")
                continue

            person_name = self._person_name(filename)

            # Assign one label to the person
            if person_name not in person_names:
                person_names[person_name] = next_label
                next_label += 1

            label = person_names[person_name]

            # Use the largest face in the training image
            faces = sorted(
                faces,
                key=lambda r: r[2] * r[3],
                reverse=True,
            )

            x, y, w, h = faces[0]

            face = gray[y:y + h, x:x + w]

            # Normalize training image
            face = cv2.resize(face, (200, 200))

            # Improve contrast
            face = cv2.equalizeHist(face)

            training_faces.append(face)
            training_labels.append(label)

            print(
                f"[TRAIN] {filename} -> {person_name}"
            )

        if not training_faces:
            raise RuntimeError(
                "No usable faces found in the images directory."
            )

        # Create mappings
        self.label_to_name = {
            label: name
            for name, label in person_names.items()
        }

        self.name_to_label = person_names

        # Train
        self.recognizer.train(
            training_faces,
            np.array(training_labels),
        )

        print()
        print("====================================")
        print("FACE RECOGNITION TRAINING COMPLETE")
        print("====================================")

        for name, label in person_names.items():
            count = training_labels.count(label)

            print(
                f"  {name}: {count} training image(s)"
            )

        print(
            f"Total people: {len(person_names)}"
        )

        print(
            f"Total training faces: {len(training_faces)}"
        )

        print("====================================")
        print()

        # Save model
        model_dir = os.path.dirname(self.model_path)

        if model_dir:
            os.makedirs(model_dir, exist_ok=True)

        self.recognizer.write(self.model_path)

    # ---------------------------------------------------------
    # Clear recognition history
    # ---------------------------------------------------------
    def _reset_history(self):
        self.recent_predictions.clear()

    # ---------------------------------------------------------
    # Stable recognition
    # ---------------------------------------------------------
    def _stable_prediction(self):

        if len(self.recent_predictions) < self.required_votes:
            return None

        counts = Counter(self.recent_predictions)

        name, votes = counts.most_common(1)[0]

        # Require enough matching predictions
        if votes >= self.required_votes:
            return name

        return None

    # ---------------------------------------------------------
    # Process webcam frame
    # ---------------------------------------------------------
    def process(
        self,
        frame,
        mark_present,
        threshold=50.0,
    ):

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY,
        )

        faces = self.detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=6,
            minSize=(80, 80),
        )

        # No faces
        if len(faces) == 0:
            self._reset_history()

            cv2.putText(
                frame,
                "NO FACE",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 165, 255),
                2,
            )

            return frame

        # Process each detected face
        for (x, y, w, h) in faces:

            face = gray[y:y + h, x:x + w]

            if face.size == 0:
                continue

            face = cv2.resize(
                face,
                (200, 200),
            )

            face = cv2.equalizeHist(face)

            label, confidence = self.recognizer.predict(face)

            # ---------------------------------------------
            # UNKNOWN PROTECTION
            # ---------------------------------------------
            if confidence > threshold:

                self.recent_predictions.append("UNKNOWN")

                name = "UNKNOWN"

                box_color = (0, 0, 255)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    box_color,
                    2,
                )

                cv2.putText(
                    frame,
                    f"UNKNOWN ({confidence:.1f})",
                    (x, max(y - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    box_color,
                    2,
                )

                continue

            # ---------------------------------------------
            # VALID RECOGNITION
            # ---------------------------------------------
            if label not in self.label_to_name:

                self.recent_predictions.append("UNKNOWN")

                continue

            name = self.label_to_name[label]

            self.recent_predictions.append(name)

            stable_name = self._stable_prediction()

            if stable_name == name:

                # Mark attendance ONLY after
                # consecutive-frame verification.
                mark_present(name)

            # ---------------------------------------------
            # Draw result
            # ---------------------------------------------
            box_color = (0, 255, 0)

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                box_color,
                2,
            )

            cv2.putText(
                frame,
                f"{name} {confidence:.1f}",
                (x, max(y - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                box_color,
                2,
            )

        # ---------------------------------------------
        # Stability indicator
        # ---------------------------------------------
        stable = self._stable_prediction()

        if stable:

            message = f"VERIFIED: {stable}"

            cv2.putText(
                frame,
                message,
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

        else:

            cv2.putText(
                frame,
                "VERIFYING...",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
            )

        return frame