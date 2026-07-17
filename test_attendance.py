import cv2
import sys
import time
import recognition
import encoding
import utils
print('=' * 50)
print('  ATTENDANCE SYSTEM TEST')
print('=' * 50)
print()
print('[1/5] Loading face encodings...')
data = encoding.load_encodings()
if data is None or len(data['encodings']) == 0:
    print('  ERROR: No encodings found!')
    print("  Run: python3 -c 'import encoding; encoding.update_encodings_if_needed()'")
    sys.exit(1)
print(f"  OK - {len(data['names'])} student(s): {data['names']}")
print()
print('[2/5] Connecting to camera...')
url = '0'
cam = recognition.connect_to_camera(url)
if cam is None:
    print('  ERROR: Cannot connect!')
    print(f'  URL: {url}')
    print('  Make sure the IP Webcam app is running on your phone.')
    sys.exit(1)
print('  OK - Camera connected')
print()
print('[3/5] Looking for your face... (this may take ~15 seconds)')
print('  Make sure your face is clearly visible in the camera!')
print()
found_name = None
attempts = 0
max_attempts = 20
for i in range(max_attempts):
    ret, frame = cam.read()
    if not ret:
        continue
    small = cv2.resize(frame, (0, 0), fx=0.35, fy=0.35)
    face_locs, rgb = recognition.find_faces_in_frame(small)
    attempts += 1
    if len(face_locs) > 0:
        encs = recognition.get_face_encodings(rgb, face_locs)
        names = recognition.recognize_faces(data['encodings'], data['names'], encs)
        if names[0] != 'Unknown':
            found_name = names[0]
            print(f'  Attempt {attempts}: FOUND -> {found_name}')
            break
        else:
            distances = recognition.face_recognition.face_distance(data['encodings'], encs[0])
            best = min(distances) if len(distances) > 0 else 999
            print(f'  Attempt {attempts}: Unknown face (closest: {best:.3f}, need < 0.6)')
    elif i == 0 or i % 4 == 0:
        print(f'  Attempt {attempts}: No face detected...')
recognition.release_camera(cam)
print()
print('[4/5] Result:')
if found_name:
    print(f'  RECOGNIZED as: {found_name}')
    print()
    print('[5/5] Saving attendance...')
    csv_path = utils.get_todays_csv_path()
    already = utils.load_attendance_records(csv_path)
    if found_name in already:
        print(f'  {found_name} was already marked today.')
        print(f'  File: {csv_path}')
    else:
        utils.save_attendance_to_csv(found_name, csv_path)
        print(f'  Marked PRESENT: {found_name}')
        print(f'  Saved to: {csv_path}')
else:
    print('  NOT FOUND - No face was recognized after {attempts} attempts.')
    print()
    print('TROUBLESHOOTING:')
    print('  1. Make sure your face is well-lit and facing the camera')
    print('  2. Make sure your face fills at least 1/4 of the frame')
    print('  3. Check that the IP Webcam app shows your face')
    print('  4. The photos used for encoding should show your face clearly')
print()
print('=' * 50)
print('  TEST COMPLETE')
print('=' * 50)