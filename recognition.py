import cv2
import face_recognition

def connect_to_camera(url):
    if url.isdigit():
        camera = cv2.VideoCapture(int(url), cv2.CAP_DSHOW)
    elif isinstance(url, int):
        camera = cv2.VideoCapture(url, cv2.CAP_DSHOW)
    else:
        camera = cv2.VideoCapture(url)
    if not camera.isOpened():
        return None
    return camera

def get_frame_from_camera(camera):
    success, frame = camera.read()
    if not success:
        return None
    small_frame = cv2.resize(frame, (0, 0), fx=0.35, fy=0.35)
    return small_frame

def find_faces_in_frame(frame):
    import numpy as np
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    if rgb_frame.mean() < 80:
        gamma = 1.6
        inv_gamma = 1.0 / gamma
        table = np.array([(i / 255.0) ** inv_gamma * 255 for i in range(256)]).astype('uint8')
        rgb_frame = cv2.LUT(rgb_frame, table)
    face_locations = face_recognition.face_locations(rgb_frame, model='hog')
    used_frame = rgb_frame
    if len(face_locations) == 0:
        face_locations = face_recognition.face_locations(rgb_frame, model='cnn', number_of_times_to_upsample=0)
    if len(face_locations) == 0:
        for rotation in range(1, 4):
            rotated = np.ascontiguousarray(np.rot90(rgb_frame, k=rotation))
            face_locations = face_recognition.face_locations(rotated, model='hog')
            if len(face_locations) == 0:
                face_locations = face_recognition.face_locations(rotated, model='cnn', number_of_times_to_upsample=0)
            if len(face_locations) > 0:
                used_frame = rotated
                break
    return (face_locations, used_frame)

def get_face_encodings(rgb_frame, face_locations):
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
    return face_encodings

def recognize_faces(known_encodings, known_names, face_encodings):
    recognized_names = []
    for face_encoding in face_encodings:
        distances = face_recognition.face_distance(known_encodings, face_encoding)
        best_index = int(distances.argmin())
        best_distance = distances[best_index]
        if best_distance < 0.6:
            name = known_names[best_index]
        else:
            name = 'Unknown'
        recognized_names.append(name)
    return recognized_names

def draw_results_on_frame(frame, face_locations, names):
    scale = 1.0 / 0.35
    for (top, right, bottom, left), name in zip(face_locations, names):
        top = top * scale
        right = right * scale
        bottom = bottom * scale
        left = left * scale
        if name == 'Unknown':
            color = (0, 0, 255)
        else:
            color = (0, 255, 0)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    return frame

def release_camera(camera):
    camera.release()