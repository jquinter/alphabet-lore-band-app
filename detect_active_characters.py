import cv2
import numpy as np
import json

# Load coordinates
with open('raw_assets/contours_coordinates.json') as f:
    coords = json.load(f)

# Load video
cap = cv2.VideoCapture('raw_assets/video.mp4')
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
duration = total_frames / fps

print(f"Video loaded: {duration:.2f}s, {fps} fps")

# We will sample at 2 frames per second to be fast
sample_interval = int(fps / 2) if fps >= 2 else 1

active_log = []

ret, prev_frame = cap.read()
if not ret:
    print("Error reading video")
    exit(1)

prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)

frame_idx = 0
sampled_seconds = []
motion_matrix = [] # rows: seconds, cols: characters

while True:
    # Skip to next sample
    frame_idx += sample_interval
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ret, frame = cap.read()
    if not ret:
        break
        
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(gray, prev_gray)
    
    current_sec = frame_idx / fps
    sampled_seconds.append(current_sec)
    
    char_motions = []
    for c in coords:
        x, y, w, h = c['x'], c['y'], c['w'], c['h']
        # Crop character diff
        crop_diff = diff[y:y+h, x:x+w]
        mean_diff = np.mean(crop_diff)
        char_motions.append(mean_diff)
        
    motion_matrix.append(char_motions)
    prev_gray = gray
    
    if frame_idx % (sample_interval * 20) == 0:
        print(f"Processed up to {current_sec:.1f}s / {duration:.1f}s")
        # Let's break early if we have enough or process the whole thing.
        # Actually, let's process the whole video to find all solos!
        # But wait, 20 minutes is 1200 seconds * 2 fps = 2400 frames. It should be very fast (a few seconds).

cap.release()

motion_matrix = np.array(motion_matrix) # Shape: (NumSamples, NumCharacters)
sampled_seconds = np.array(sampled_seconds)

# Let's define a threshold for "active".
# Let's look at the distribution of motion values.
# Characters that are static have very low mean diff (e.g. < 0.5 or < 1.0)
# Characters that are moving have higher mean diff (e.g. > 2.0)
threshold = 1.0 # default threshold, can adjust based on data

# Let's find intervals where exactly one character is active.
solos = {}
for i, c in enumerate(coords):
    solos[c['id']] = []

for sample_idx, sec in enumerate(sampled_seconds):
    active_chars = []
    for c_idx, c in enumerate(coords):
        if motion_matrix[sample_idx, c_idx] > threshold:
            active_chars.append(c['id'])
            
    if len(active_chars) == 1:
        char_id = active_chars[0]
        solos[char_id].append(sec)

print("\nSolo intervals found:")
for char_id, secs in solos.items():
    if secs:
        # Group consecutive seconds
        ranges = []
        start = None
        for j in range(len(secs)):
            if start is None:
                start = secs[j]
            if j == len(secs) - 1 or secs[j+1] > secs[j] + 2.0: # gap of more than 2 seconds
                end = secs[j]
                ranges.append((start, end))
                start = None
        print(f"Character {char_id} (Row {coords[char_id-1]['row']}, Col {coords[char_id-1]['col']}) has solos at: {ranges}")
    else:
        print(f"Character {char_id} has NO solos.")

# Save results
with open('raw_assets/motion_data.json', 'w') as f:
    json.dump({
        'sampled_seconds': list(sampled_seconds),
        'motion_matrix': motion_matrix.tolist(),
        'coords': coords
    }, f)

print("Saved motion data to motion_data.json")
