import os
import csv
from datetime import datetime

def get_student_folders(base_path='raw_photos'):
    student_names = []
    for item in os.listdir(base_path):
        item_path = os.path.join(base_path, item)
        if os.path.isdir(item_path):
            student_names.append(item)
    return student_names

def get_images_in_folder(folder_path):
    images = []
    valid_extensions = ('.jpg', '.jpeg', '.png')
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(valid_extensions):
            full_path = os.path.join(folder_path, filename)
            images.append(full_path)
    return images

def save_attendance_to_csv(student_name, csv_path):
    today = datetime.now().strftime('%Y-%m-%d')
    now_time = datetime.now().strftime('%H:%M:%S')
    file_exists = os.path.isfile(csv_path)
    with open(csv_path, mode='a', newline='') as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(['Name', 'Date', 'Time'])
        writer.writerow([student_name, today, now_time])

def load_attendance_records(csv_path):
    marked_names = []
    if not os.path.isfile(csv_path):
        return marked_names
    with open(csv_path, mode='r') as file:
        reader = csv.reader(file)
        next(reader, None)
        for row in reader:
            if len(row) >= 1:
                marked_names.append(row[0])
    return marked_names

def get_todays_csv_path():
    today = datetime.now().strftime('%Y-%m-%d')
    filename = f'attendance_{today}.csv'
    return os.path.join('attendance_records', filename)