import cv2
import face_recognition
import pandas as pd
import os
from datetime import datetime

# ---------------- LOAD ALL KNOWN FACES ----------------
known_face_encodings = []
known_face_names = []

for filename in os.listdir("known_faces"):

    if filename.endswith(".jpg") or filename.endswith(".png"):

        image_path = os.path.join("known_faces", filename)

        image = face_recognition.load_image_file(image_path)

        encodings = face_recognition.face_encodings(image)

        if len(encodings) > 0:

            known_face_encodings.append(encodings[0])

            name = os.path.splitext(filename)[0]

            known_face_names.append(name)

# ---------------- ATTENDANCE LIST ----------------
attendance_list = []

# ---------------- CAMERA START ----------------
cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()

    if not ret:
        break

    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    face_locations = face_recognition.face_locations(
        rgb_frame
    )

    face_encodings = face_recognition.face_encodings(
        rgb_frame,
        face_locations
    )

    for (top, right, bottom, left), face_encoding in zip(
        face_locations,
        face_encodings
    ):

        matches = face_recognition.compare_faces(
            known_face_encodings,
            face_encoding
        )

        name = "Unknown"

        if True in matches:

            match_index = matches.index(True)

            name = known_face_names[match_index]

            now = datetime.now()

            time_string = now.strftime("%H:%M:%S")

            date_string = now.strftime("%d-%m-%Y")

            if name not in [i[1] for i in attendance_list]:

                record_id = len(attendance_list) + 1

                attendance_list.append(
                    [
                        record_id,
                        name,
                        time_string,
                        date_string,
                        "Present"
                    ]
                )

                df = pd.DataFrame(
                    attendance_list,
                    columns=[
                        "ID",
                        "Name",
                        "Time",
                        "Date",
                        "Status"
                    ]
                )

                df.to_csv(
                    "attendance.csv",
                    index=False
                )

        # ---------------- FACE BOX ----------------
        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            (0, 255, 0),
            2
        )

        # ---------------- NAME BOX ----------------
        cv2.rectangle(
            frame,
            (left, bottom - 35),
            (right, bottom),
            (0, 255, 0),
            cv2.FILLED
        )

        # ---------------- NAME DISPLAY ----------------
        cv2.putText(
            frame,
            name,
            (left + 6, bottom - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

    # ---------------- CURRENT TIME ----------------
    current_time = datetime.now().strftime("%H:%M:%S")

    cv2.putText(
        frame,
        f"Time: {current_time}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 0),
        2
    )

    # ---------------- TITLE ----------------
    cv2.putText(
        frame,
        "Face Attendance System",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow(
        "Attendance System",
        frame
    )

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()