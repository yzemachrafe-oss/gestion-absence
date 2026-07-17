import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import shutil
import cv2
from PIL import Image, ImageTk
import utils
import encoding
import recognition

class AttendanceApp:

    def __init__(self):
        self.window = tk.Tk()
        self.window.title('Système de Présence par Reconnaissance Faciale')
        self.window.geometry('900x750')
        self.camera = None
        self.marked_today = []
        self.encoding_data = encoding.update_encodings_if_needed()
        self._build_registration_section()
        self._build_encoding_section()
        self._build_attendance_section()

    def _build_registration_section(self):
        frame = tk.LabelFrame(self.window, text='1. Enregistrer un Étudiant', padx=10, pady=10)
        frame.pack(fill='x', padx=10, pady=5)
        tk.Label(frame, text='Nom :').grid(row=0, column=0, sticky='w', pady=5)
        self.name_entry = tk.Entry(frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)
        self.select_btn = tk.Button(frame, text='Sélectionner Images (3-5)', command=self._select_images)
        self.select_btn.grid(row=1, column=0, pady=5)
        self.images_label = tk.Label(frame, text='Aucune image sélectionnée', fg='gray')
        self.images_label.grid(row=1, column=1, sticky='w', padx=5)
        self.register_btn = tk.Button(frame, text='Enregistrer', command=self._register_student, bg='#4CAF50', fg='white')
        self.register_btn.grid(row=2, column=0, columnspan=2, pady=10)
        self.selected_images = []

    def _build_encoding_section(self):
        frame = tk.LabelFrame(self.window, text='2. Encodages Faciaux', padx=10, pady=10)
        frame.pack(fill='x', padx=10, pady=5)
        student_count = len(self.encoding_data['names']) if self.encoding_data else 0
        self.encoding_label = tk.Label(frame, text=f'Étudiants connus : {student_count}')
        self.encoding_label.pack(anchor='w', pady=5)
        self.update_enc_btn = tk.Button(frame, text='Mettre à Jour', command=self._update_encodings, bg='#2196F3', fg='white')
        self.update_enc_btn.pack(pady=5)

    def _build_attendance_section(self):
        frame = tk.LabelFrame(self.window, text='3. Prendre les Présences', padx=10, pady=10)
        frame.pack(fill='both', expand=True, padx=10, pady=5)

        tk.Label(frame, text='Caméra :').grid(row=0, column=0, sticky='w', pady=5)
        self.camera_url = tk.Entry(frame, width=40)
        self.camera_url.insert(0, '0')
        self.camera_url.grid(row=0, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(frame)
        btn_frame.grid(row=1, column=0, columnspan=3, pady=5)
        self.start_btn = tk.Button(btn_frame, text='Démarrer', command=self._start_attendance, bg='#4CAF50', fg='white', width=18)
        self.start_btn.pack(side='left', padx=5)
        self.stop_btn = tk.Button(btn_frame, text='Arrêter', command=self._stop_attendance, bg='#f44336', fg='white', width=18, state='disabled')
        self.stop_btn.pack(side='left', padx=5)
        self.reset_btn = tk.Button(btn_frame, text="Réinit. Aujourd'hui", command=self._reset_today, bg='#FF9800', fg='white', width=14)
        self.reset_btn.pack(side='left', padx=5)

        self.status_label = tk.Label(frame, text='Prêt', fg='gray', font=('Arial', 10))
        self.status_label.grid(row=2, column=0, columnspan=3, sticky='w', padx=5)

        video_frame = tk.LabelFrame(frame, text='Aperçu vidéo', padx=5, pady=5)
        video_frame.grid(row=3, column=0, columnspan=2, sticky='nsew', padx=(0, 5))

        self.video_label = tk.Label(video_frame, bg='black')
        self.video_label.pack()

        log_frame = tk.LabelFrame(frame, text='Journal', padx=5, pady=5)
        log_frame.grid(row=3, column=2, sticky='nsew')

        self.results_text = tk.Text(log_frame, height=18, width=35, state='disabled')
        self.results_text.pack(side='left', fill='both', expand=True)
        scrollbar = tk.Scrollbar(log_frame, command=self.results_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.results_text.config(yscrollcommand=scrollbar.set)

        frame.columnconfigure(0, weight=0)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=1)
        frame.rowconfigure(3, weight=1)

        self.frame_count = 0
        self.frame_label = tk.Label(frame, text='Images : 0', fg='gray')
        self.frame_label.grid(row=4, column=0, sticky='w', padx=5, pady=(2, 0))

    def _select_images(self):
        files = filedialog.askopenfilenames(title='Sélectionnez 3-5 images', filetypes=[('Images', ('*.jpg', '*.jpeg', '*.png'))])
        if not files:
            return
        for f in files:
            if f not in self.selected_images:
                self.selected_images.append(f)
        count = len(self.selected_images)
        if count > 5:
            self.selected_images = self.selected_images[:5]
            count = 5
            messagebox.showwarning('Limite', 'Maximum 5 images. Les 5 premières ont été gardées.')
        self.images_label.config(text=f'{count} image(s) sélectionnée(s)', fg='green')

    def _register_student(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror('Erreur', 'Veuillez entrer un nom.')
            return
        if len(self.selected_images) < 3:
            messagebox.showerror('Erreur', 'Sélectionnez au moins 3 images.')
            return
        if len(self.selected_images) > 5:
            messagebox.showerror('Erreur', 'Sélectionnez au maximum 5 images.')
            return
        student_folder = os.path.join('raw_photos', name)
        os.makedirs(student_folder, exist_ok=True)
        for img_path in self.selected_images:
            filename = os.path.basename(img_path)
            destination = os.path.join(student_folder, filename)
            shutil.copy(img_path, destination)
        messagebox.showinfo('Succès', f"Étudiant '{name}' enregistré avec {len(self.selected_images)} images !")
        self.name_entry.delete(0, tk.END)
        self.selected_images = []
        self.images_label.config(text='Aucune image sélectionnée', fg='gray')
        self._update_encodings()

    def _update_encodings(self):
        self.encoding_data = encoding.generate_encodings()
        encoding.save_encodings(self.encoding_data)
        count = len(self.encoding_data['names'])
        self.encoding_label.config(text=f'Étudiants connus : {count}')
        messagebox.showinfo('Mis à jour', f'Encodages mis à jour. {count} étudiant(s) trouvé(s).')

    def _start_attendance(self):
        url = self.camera_url.get().strip()
        if not url:
            messagebox.showerror('Erreur', 'Veuillez entrer une caméra.')
            return
        if not self.encoding_data or len(self.encoding_data['encodings']) == 0:
            messagebox.showerror('Erreur', "Aucun encodage trouvé. Enregistrez d'abord un étudiant.")
            return
        self.camera = recognition.connect_to_camera(url)
        if self.camera is None:
            messagebox.showerror('Erreur', 'Connexion à la caméra impossible.\nVérifiez l\'URL et l\'alimentation.')
            return
        csv_path = utils.get_todays_csv_path()
        self.marked_today = utils.load_attendance_records(csv_path)
        self.start_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self._log_result('Présence démarrée. Recherche de visages...')
        self._process_frame()

    def _process_frame(self):
        import time as time_module
        if self.camera is None:
            return
        self.frame_count += 1
        self.status_label.config(text=f'Analyse image {self.frame_count}...', fg='blue')
        self.frame_label.config(text=f'Images : {self.frame_count}')
        self.window.update()
        detect_start = time_module.time()
        frame = recognition.get_frame_from_camera(self.camera)
        if frame is None:
            self._log_result('Image illisible. Vérifiez la caméra.')
            self._stop_attendance()
            return
        face_locations, rgb_frame = recognition.find_faces_in_frame(frame)
        detect_time = time_module.time() - detect_start

        names = []
        if len(face_locations) > 0:
            face_encodings = recognition.get_face_encodings(rgb_frame, face_locations)
            names = recognition.recognize_faces(self.encoding_data['encodings'], self.encoding_data['names'], face_encodings)
            for name in names:
                if name != 'Unknown':
                    if name not in self.marked_today:
                        csv_path = utils.get_todays_csv_path()
                        utils.save_attendance_to_csv(name, csv_path)
                        self.marked_today.append(name)
                        self._log_result(f'Présent : {name}')
                        self.status_label.config(text=f'Trouvé : {name} - Présent !', fg='green')
                    else:
                        self.status_label.config(text=f'Trouvé : {name} (déjà marqué)', fg='green')
                else:
                    self.status_label.config(text=f'Visage inconnu détecté', fg='orange')
        elif self.frame_count <= 1 or self.frame_count % 5 == 0:
            self.status_label.config(text=f'Aucun visage (image {self.frame_count}, {detect_time:.1f}s)', fg='gray')

        display_frame = cv2.resize(frame, (320, 240))
        sf_y = 240 / frame.shape[0]
        sf_x = 320 / frame.shape[1]
        for (top, right, bottom, left), name in zip(face_locations, names):
            top = int(top * sf_y)
            right = int(right * sf_x)
            bottom = int(bottom * sf_y)
            left = int(left * sf_x)
            color = (0, 255, 0) if name != 'Unknown' else (0, 0, 255)
            cv2.rectangle(display_frame, (left, top), (right, bottom), color, 2)
            cv2.putText(display_frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        display_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(display_rgb)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.config(image=imgtk)
        wait_ms = max(100, int(800 - detect_time * 1000))
        self.window.after(wait_ms, self._process_frame)

    def _stop_attendance(self):
        if self.camera is not None:
            recognition.release_camera(self.camera)
            self.camera = None
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.frame_count = 0
        self.status_label.config(text='Prêt', fg='gray')
        self.frame_label.config(text='Images : 0')
        self.video_label.config(image='', bg='black')
        self._log_result('--- Arrêt ---')

        csv_path = utils.get_todays_csv_path()
        self.marked_today = utils.load_attendance_records(csv_path)

        all_students = self.encoding_data['names'] if self.encoding_data else []
        presents = [s for s in all_students if s in self.marked_today]
        absents = [s for s in all_students if s not in self.marked_today]

        self._log_result(f'Présent(s) : {len(presents)}/{len(all_students)}')
        for s in presents:
            self._log_result(f'  + {s}')
        for s in absents:
            self._log_result(f'  - {s}')

    def _reset_today(self):
        csv_path = utils.get_todays_csv_path()
        if os.path.isfile(csv_path):
            os.remove(csv_path)
            self._log_result(f'Supprimé : {csv_path}')
        self.marked_today = []
        self._log_result('Présences du jour réinitialisées.')

    def _log_result(self, message):
        self.results_text.config(state='normal')
        self.results_text.insert(tk.END, message + '\n')
        self.results_text.see(tk.END)
        self.results_text.config(state='disabled')

    def run(self):
        self.window.mainloop()
