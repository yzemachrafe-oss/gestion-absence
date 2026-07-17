import os
import pickle
import face_recognition
import numpy as np
ENCODINGS_FILE = 'encodings.pkl'

def try_all_rotations(image):
    for rotation in range(4):
        if rotation == 0:
            test_image = image
        else:
            test_image = np.ascontiguousarray(np.rot90(image, k=rotation))
        encodings = face_recognition.face_encodings(test_image)
        if len(encodings) > 0:
            return encodings[0]
    return None

def generate_encodings(base_path='raw_photos'):
    all_encodings = []
    all_names = []
    for folder_name in os.listdir(base_path):
        folder_path = os.path.join(base_path, folder_name)
        if not os.path.isdir(folder_path):
            continue
        for filename in os.listdir(folder_path):
            if not filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            image_path = os.path.join(folder_path, filename)
            image = face_recognition.load_image_file(image_path)
            encoding = try_all_rotations(image)
            if encoding is not None:
                all_encodings.append(encoding)
                all_names.append(folder_name)
                break
    return {'encodings': all_encodings, 'names': all_names}

def save_encodings(data, filepath=ENCODINGS_FILE):
    with open(filepath, 'wb') as file:
        pickle.dump(data, file)

def load_encodings(filepath=ENCODINGS_FILE):
    if not os.path.isfile(filepath):
        return None
    with open(filepath, 'rb') as file:
        data = pickle.load(file)
    return data

def update_encodings_if_needed(base_path='raw_photos'):
    data = load_encodings()
    if data is None:
        data = generate_encodings(base_path)
        save_encodings(data)
    return data