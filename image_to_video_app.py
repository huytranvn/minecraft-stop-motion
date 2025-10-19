import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
from PIL import Image, ImageTk
import os
import threading


class ImageToVideoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Minecraft stop motion video generator")
        self.root.geometry("900x700")
        self.root.configure(bg="#f0f0f0")

        self.image_paths = []
        self.video_path = None
        self.is_playing = False
        self.video_thread = None

        self.setup_ui()

    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg="#f0f0f0", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = tk.Label(
            main_frame,
            text="Minecraft stop motion video generator",
            font=("Arial", 24, "bold"),
            bg="#f0f0f0",
            fg="#333333"
        )
        title_label.pack(pady=(0, 20))

        # Control panel
        control_frame = tk.Frame(main_frame, bg="#ffffff", relief=tk.RAISED, borderwidth=2)
        control_frame.pack(fill=tk.X, pady=(0, 20))

        # Image selection section
        image_section = tk.Frame(control_frame, bg="#ffffff", padx=15, pady=15)
        image_section.pack(fill=tk.X)

        select_btn = tk.Button(
            image_section,
            text="📁 Select Images",
            command=self.select_images,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2",
            relief=tk.FLAT
        )
        select_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.image_count_label = tk.Label(
            image_section,
            text="No images selected",
            font=("Arial", 11),
            bg="#ffffff",
            fg="#666666"
        )
        self.image_count_label.pack(side=tk.LEFT)

        # Delay input section
        delay_section = tk.Frame(control_frame, bg="#ffffff", padx=15, pady=15)
        delay_section.pack(fill=tk.X)

        delay_label = tk.Label(
            delay_section,
            text="Frame Delay (ms):",
            font=("Arial", 11),
            bg="#ffffff",
            fg="#333333"
        )
        delay_label.pack(side=tk.LEFT, padx=(0, 10))

        self.delay_entry = tk.Entry(
            delay_section,
            font=("Arial", 11),
            width=10,
            relief=tk.SOLID,
            borderwidth=1
        )
        self.delay_entry.insert(0, "500")
        self.delay_entry.pack(side=tk.LEFT, padx=(0, 20))

        # Create video button
        create_btn = tk.Button(
            delay_section,
            text="Generate Video",
            command=self.create_video,
            font=("Arial", 12),
            bg="#2196F3",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2",
            relief=tk.FLAT
        )
        create_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Play video button
        self.play_btn = tk.Button(
            delay_section,
            text="▶️ Play",
            command=self.toggle_video_playback,
            font=("Arial", 12),
            bg="#FF9800",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2",
            relief=tk.FLAT,
            state=tk.DISABLED
        )
        self.play_btn.pack(side=tk.LEFT)

        # Video display area
        video_frame = tk.Frame(main_frame, bg="#000000", relief=tk.SUNKEN, borderwidth=2)
        video_frame.pack(fill=tk.BOTH, expand=True)

        self.video_label = tk.Label(
            video_frame,
            text="Video will be displayed here",
            font=("Arial", 14),
            bg="#000000",
            fg="#ffffff"
        )
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Status bar
        self.status_label = tk.Label(
            main_frame,
            text="Ready",
            font=("Arial", 10),
            bg="#f0f0f0",
            fg="#666666",
            anchor=tk.W
        )
        self.status_label.pack(fill=tk.X, pady=(10, 0))

    def select_images(self):
        """Open file dialog to select multiple images"""
        file_paths = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff"),
                ("All files", "*.*")
            ]
        )

        if file_paths:
            self.image_paths = sorted(list(file_paths))
            count = len(self.image_paths)
            self.image_count_label.config(
                text=f"{count} image{'s' if count != 1 else ''} selected"
            )
            self.status_label.config(text=f"Selected {count} images")

            # Display first image as preview
            if count > 0:
                self.display_image(self.image_paths[0])

    def display_image(self, image_path):
        """Display an image in the video label"""
        try:
            img = Image.open(image_path)

            # Resize to fit display area while maintaining aspect ratio
            display_width = 860
            display_height = 400
            img.thumbnail((display_width, display_height), Image.Resampling.LANCZOS)

            photo = ImageTk.PhotoImage(img)
            self.video_label.config(image=photo, text="")
            self.video_label.image = photo  # Keep a reference
        except Exception as e:
            messagebox.showerror("Error", f"Failed to display image: {str(e)}")

    def create_video(self):
        """Create a video from selected images"""
        if not self.image_paths:
            messagebox.showwarning("Warning", "Please select images first!")
            return

        try:
            delay_ms = int(self.delay_entry.get())
            if delay_ms <= 0:
                raise ValueError("Delay must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive number for delay!")
            return

        # Ask where to save the video
        video_path = filedialog.asksaveasfilename(
            title="Save Video As",
            defaultextension=".mp4",
            filetypes=[("MP4 files", "*.mp4"), ("AVI files", "*.avi")]
        )

        if not video_path:
            return

        self.status_label.config(text="Creating video...")
        self.root.update()

        try:
            # Read first image to get dimensions
            first_img = cv2.imread(self.image_paths[0])
            height, width, _ = first_img.shape

            # Calculate FPS from delay
            fps = 1000.0 / delay_ms

            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video_writer = cv2.VideoWriter(video_path, fourcc, fps, (width, height))

            # Add each image to the video
            for i, img_path in enumerate(self.image_paths):
                self.status_label.config(
                    text=f"Processing image {i+1}/{len(self.image_paths)}..."
                )
                self.root.update()

                img = cv2.imread(img_path)
                if img is None:
                    continue

                # Resize if dimensions don't match
                if img.shape[:2] != (height, width):
                    img = cv2.resize(img, (width, height))

                video_writer.write(img)

            video_writer.release()

            self.video_path = video_path
            self.play_btn.config(state=tk.NORMAL)
            self.status_label.config(text=f"Video created successfully: {os.path.basename(video_path)}")
            messagebox.showinfo("Success", f"Video created successfully!\n{video_path}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to create video: {str(e)}")
            self.status_label.config(text="Error creating video")

    def toggle_video_playback(self):
        """Toggle video playback"""
        if self.is_playing:
            self.stop_video()
        else:
            self.play_video()

    def play_video(self):
        """Play the created video"""
        if not self.video_path or not os.path.exists(self.video_path):
            messagebox.showwarning("Warning", "No video to play! Create a video first.")
            return

        self.is_playing = True
        self.play_btn.config(text="⏸️ Stop Video")
        self.status_label.config(text="Playing video...")

        # Play video in a separate thread
        self.video_thread = threading.Thread(target=self._play_video_thread, daemon=True)
        self.video_thread.start()

    def stop_video(self):
        """Stop video playback"""
        self.is_playing = False
        self.play_btn.config(text="▶️ Play Video")
        self.status_label.config(text="Video stopped")

    def _play_video_thread(self):
        """Thread function to play video"""
        try:
            cap = cv2.VideoCapture(self.video_path)

            while self.is_playing:
                ret, frame = cap.read()

                if not ret:
                    # Loop the video
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue

                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Convert to PIL Image
                img = Image.fromarray(frame_rgb)

                # Resize to fit display area
                display_width = 860
                display_height = 400
                img.thumbnail((display_width, display_height), Image.Resampling.LANCZOS)

                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(img)

                # Update label in main thread
                self.video_label.config(image=photo, text="")
                self.video_label.image = photo

                # Get FPS and calculate delay
                fps = cap.get(cv2.CAP_PROP_FPS)
                delay = int(1000 / fps) if fps > 0 else 30

                # Sleep for frame delay
                import time
                time.sleep(delay / 1000.0)

            cap.release()

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to play video: {str(e)}"))
            self.is_playing = False
            self.root.after(0, lambda: self.play_btn.config(text="▶️ Play Video"))
            self.root.after(0, lambda: self.status_label.config(text="Error playing video"))


def main():
    root = tk.Tk()
    app = ImageToVideoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

