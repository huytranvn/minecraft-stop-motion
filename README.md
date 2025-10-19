# Image to Video Converter

## Features

- 📁 **Select Multiple Images**: Choose multiple image files at once
- ⏱️ **Custom Frame Delay**: Set the delay between frames in milliseconds
- 🎬 **Video Creation**: Generate MP4 or AVI videos from your images
- ▶️ **Play Video Player**: Play and preview your created videos directly in the app

## Installation

1. Make sure you have Python 3.14 or higher installed

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python image_to_video_app.py
```

2. Click **"📁 Select Images"** to choose your images
   - Supports: JPG, JPEG, PNG, BMP, GIF, TIFF formats
   - Multiple images can be selected at once

3. Enter the **Frame Delay** in milliseconds
   - Default is 500ms (0.5 seconds per frame)
   - Lower values = faster playback

4. Click **"🎬 Generate Video"** to generate your video
   - Choose a save location and filename
   - The app will process all images and create the video

5. Click **"▶️ Play "** to watch your creation
   - Video will loop automatically
   - Click again to stop playback

## Requirements

- Python 3.14
- opencv-python
- Pillow
