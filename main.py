import cv2
import face_recognition
import pandas as pd
import os
from datetime import datetime

# ---------------- LOAD FACES ----------------

known_face_encodings = []
known_face_names = []

print("Loading Known Faces...")

for file in os.listdir("known_faces"):

    path = os.path.join("known_faces", file)

    try:
        img = face_recognition.load_image_file(path)
        encodings = face_recognition.face_encodings(img)

        if len(encodings) > 0:
            known_face_encodings.append(encodings[0])
            known_face_names.append(os.path.splitext(file)[0])

            print(f"Loaded: {file}")
        else:
            print(f"No Face Found: {file}")

    except Exception as e:
        print(f"Error Loading {file}: {e}")

print(f"\nTotal Faces Loaded: {len(known_face_names)}")
print("Names:", known_face_names)

# ---------------- LOAD CSV ----------------

if not os.path.exists("attendance.csv"):
    df = pd.DataFrame(
        columns=["ID", "Name", "Time", "Date", "Status"]
    )
    df.to_csv("attendance.csv", index=False)

df = pd.read_csv("attendance.csv")

# ---------------- CAMERA ----------------

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Camera Error")
    exit()

# ---------------- FACE RECOGNITION ----------------

while True:

    ret, frame = cap.read()

    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    faces = face_recognition.face_locations(rgb)
    face_encodings = face_recognition.face_encodings(rgb, faces)

    for (top, right, bottom, left), face_encoding in zip(
        faces,
        face_encodings
    ):

        name = "Unknown"

        if len(known_face_encodings) > 0:

            face_distances = face_recognition.face_distance(
                known_face_encodings,
                face_encoding
            )

            print("Distances:", face_distances)

            best_match_index = face_distances.argmin()

            print(
                "Best Match:",
                known_face_names[best_match_index]
            )

            print(
                "Distance:",
                face_distances[best_match_index]
            )

            # 0.60 threshold
            if face_distances[best_match_index] < 0.60:

                name = known_face_names[
                    best_match_index
                ]

                now = datetime.now()

                date = now.strftime("%d-%m-%Y")
                time = now.strftime("%H:%M:%S")

                already = df[
                    (df["Name"] == name) &
                    (df["Date"] == date)
                ]

                if len(already) == 0:

                    new_record = pd.DataFrame(
                        [[
                            len(df) + 1,
                            name,
                            time,
                            date,
                            "Present"
                        ]],
                        columns=[
                            "ID",
                            "Name",
                            "Time",
                            "Date",
                            "Status"
                        ]
                    )

                    df = pd.concat(
                        [df, new_record],
                        ignore_index=True
                    )

                    df.to_csv(
                        "attendance.csv",
                        index=False
                    )

                    print(
                        f"{name} Marked Present"
                    )

        print("Detected:", name)

        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            name,
            (left, bottom + 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

    cv2.imshow(
        "Kusuma Face Attendance System",
        frame
    )

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()