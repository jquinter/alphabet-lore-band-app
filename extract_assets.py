import os
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor

# Load optimal solos
with open('raw_assets/optimal_solos.json') as f:
    solos = json.load(f)

# Create asset directories
os.makedirs('assets/audio', exist_ok=True)
os.makedirs('assets/images', exist_ok=True)

loop_duration = 6.434649

def extract_character_assets(c):
    cid = c['id']
    start_time = c['start']
    
    # We will expand the window slightly or keep it at loop_duration.
    # To keep it perfectly in sync, we use exactly loop_duration.
    duration = loop_duration
    
    x, y, w, h = c['x'], c['y'], c['w'], c['h']
    
    # Files
    audio_path = f"assets/audio/sound_{cid}.mp3"
    webp_path = f"assets/images/anim_{cid}.webp"
    static_path = f"assets/images/static_{cid}.png"
    
    # 1. Extract Audio
    audio_cmd = [
        'ffmpeg', '-y',
        '-ss', f"{start_time:.3f}",
        '-t', f"{duration:.3f}",
        '-i', 'raw_assets/video.mp4',
        '-vn',
        '-acodec', 'libmp3lame',
        '-ar', '44100',
        '-ac', '2',
        '-ab', '128k',
        audio_path
    ]
    
    # 2. Extract Animated WebP
    # We crop the bounding box, scale to a maximum width of 120 pixels, reduce frame rate to 15fps to save space, and loop infinitely.
    video_cmd = [
        'ffmpeg', '-y',
        '-ss', f"{start_time:.3f}",
        '-t', f"{duration:.3f}",
        '-i', 'raw_assets/video.mp4',
        '-filter_complex', f"[0:v]crop={w}:{h}:{x}:{y},scale=120:-2[cropped]",
        '-map', '[cropped]',
        '-an',
        '-r', '15',
        '-loop', '0',
        '-q:v', '70',
        webp_path
    ]
    
    # 3. Extract Static PNG (first frame of the clip)
    static_cmd = [
        'ffmpeg', '-y',
        '-ss', f"{start_time:.3f}",
        '-i', 'raw_assets/video.mp4',
        '-vframes', '1',
        '-filter_complex', f"[0:v]crop={w}:{h}:{x}:{y},scale=120:-2[cropped]",
        '-map', '[cropped]',
        static_path
    ]
    
    # Run commands
    subprocess.run(audio_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(video_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(static_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    print(f"Extracted assets for Character {cid} (Row {c['row']}, Col {c['col']})")

print("Starting asset extraction for 81 characters...")
# Run extraction in parallel using ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=4) as executor:
    executor.map(extract_character_assets, solos)

print("Asset extraction completed successfully!")
